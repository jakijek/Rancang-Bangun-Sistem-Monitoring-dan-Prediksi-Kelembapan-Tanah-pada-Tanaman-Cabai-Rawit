"""Process-level acceptance using live loopback HTTP and disposable SQLite."""
from datetime import UTC, datetime, timedelta
import json
from time import monotonic, sleep
from unittest import TestCase

from phase01_support import reading, temporary_settings
from plantiq_api.config import Mode
from simulator_runtime_support import RuntimeHarness, lose_first_acknowledgement
from simulator_support import DEVICE, V1


class SimulatorRuntimeTests(RuntimeHarness, TestCase):
    def provision(self, client, kind="VIRTUAL", identifier=DEVICE):
        owner = self.login(client, "runtime-owner")
        plant = self.response(client.post(V1 + "/plants", headers=owner, json={"name": "Simulator fixture"}), 201)
        options = {"plant_id": plant["id"], "device_identifier": identifier, "device_name": "Fixture", "device_kind": kind}
        device = self.response(client.post(V1 + "/devices", headers=owner, json=options), 201)
        plant_path = V1 + f"/plants/{plant['id']}"
        return owner, options, device, plant_path

    def get_history(self, client, owner, path):
        payload = self.response(client.get(path + "/readings", headers=owner, params={"limit": 100}), 200)
        self.assertFalse(payload["has_more"])
        return payload["items"]

    def get_latest(self, client, owner, path):
        return self.response(client.get(path + "/latest", headers=owner), 200)

    def wait_latest(self, client, owner, path, predicate, *, timeout=8):
        limit = monotonic() + timeout
        while monotonic() < limit:
            latest = self.get_latest(client, owner, path)
            if predicate(latest):
                return latest
            sleep(.075)
        self.fail("Expected device/freshness state was not observed in time.")

    def assert_new_readings(self, client, owner, path, previous, summary, amount):
        rows = self.get_history(client, owner, path)
        self.assertEqual(len(rows), len(previous) + amount)
        new = [row for row in rows if row["id"] not in {item["id"] for item in previous}]
        self.assertEqual(len(new), amount)
        self.assertEqual(len({row["sample_id"] for row in rows}), len(rows))
        for row in new:
            self.assertEqual((row["session_id"], row["source"], row["device_id"]),
                             (summary["session_id"], "SIMULASI", DEVICE))
        self.report(summary, amount)
        return sorted(new, key=lambda row: row["sample_id"])

    @staticmethod
    def report(summary, unique):
        fields = ("scenario", "samples_generated", "http_attempts", "samples_accepted", "samples_rejected",
                  "samples_failed", "rejected_responses", "idempotent_responses", "retry_attempts", "exit_code")
        print("PHASE02_RUNTIME " + json.dumps({**{field: summary[field] for field in fields},
                                               "unique_readings_by_history": unique}), flush=True)

    def test_cli_real_http_profiles_faults_timeout_retry_and_restart(self):
        self.setup_database()
        with self.server() as (client, before_logs):
            owner, options, device, path = self.provision(client)
            token = device["device_token"]
            api = str(client.base_url)
            header = {"X-Device-Token": token}
            self.response(client.get(V1 + "/telemetry/capabilities"), 401)
            capability = client.get(V1 + "/telemetry/capabilities", headers=header)
            self.assertEqual(capability.headers["Cache-Control"], "no-store")
            self.assertEqual(self.response(capability, 200), {
                "mode": "SIMULATION", "source": "SIMULASI", "device_identifier": DEVICE, "device_kind": "VIRTUAL",
            })
            self.assertEqual(self.get_latest(client, owner, path)["devices"][0]["status"], "NEVER_SEEN")
            self.assertEqual(self.get_history(client, owner, path), [])

            normal = self.scenario(api, token, "normal", 10)
            samples = self.assert_new_readings(client, owner, path, [], normal, 10)
            self.assertEqual((normal["samples_generated"], normal["samples_accepted"], normal["http_attempts"]), (10, 10, 10))
            self.assertEqual([row["plant_id"] for row in samples], [options["plant_id"]] * 10)
            for row in samples:
                self.assertEqual((row["soil_moisture_pct"], row["temperature_c"], row["humidity_pct"],
                                  row["light_lux"], row["soil_adc"]), (62, 27.4, 74, 9800, 1556))
                measured = datetime.fromisoformat(row["timestamp"])
                self.assertEqual(measured.utcoffset(), timedelta(0))
                self.assertLessEqual(measured, datetime.fromisoformat(row["received_at"]))
            self.assertEqual(self.get_latest(client, owner, path)["latest_received"]["sample_id"], samples[-1]["sample_id"])

            for profile, soil in (
                ("drying", [45, 42, 38, 35, 32, 29]), ("watering-recovery", [35, 39, 46, 52, 55]),
                ("watering-still-low", [24, 25, 26, 27]), ("before-watering", [35]), ("waiting-for-next-sample", [35]),
            ):
                before = self.get_history(client, owner, path)
                summary = self.scenario(api, token, profile, len(soil), additional=("--delay-seconds", ".08"))
                self.assertEqual((summary["samples_generated"], summary["samples_accepted"]), (len(soil), len(soil)))
                self.assertEqual([row["soil_moisture_pct"] for row in
                                  self.assert_new_readings(client, owner, path, before, summary, len(soil))], soil)
                if profile == "waiting-for-next-sample":
                    self.assertGreaterEqual(summary["runtime_seconds"], .08)

            before = self.get_history(client, owner, path)
            duplicate = self.scenario(api, token, "duplicate")
            saved, = self.assert_new_readings(client, owner, path, before, duplicate, 1)
            self.assertEqual((duplicate["http_attempts"], duplicate["idempotent_responses"]), (2, 1))
            replay_fields = ("sample_id", "timestamp", "device_id", "soil_adc", "soil_moisture_pct",
                             "temperature_c", "humidity_pct", "light_lux", "quality", "source",
                             "calibration_version", "session_id", "scenario_id")
            replay = {key: saved[key] for key in replay_fields}
            before = self.get_history(client, owner, path)
            self.assertEqual(self.response(client.post(V1 + "/readings", json=replay, headers=header), 200), saved)
            self.assertEqual(self.get_history(client, owner, path), before)
            conflict = self.scenario(api, token, "conflicting-duplicate")
            self.assertEqual((conflict["http_attempts"], conflict["rejected_responses"]), (2, 1))
            self.assert_new_readings(client, owner, path, before, conflict, 1)

            for fault in ("invalid-soil", "invalid-rh", "negative-lux", "missing-field", "invalid-timestamp",
                          "wrong-device", "source-spoofing"):
                before = self.get_history(client, owner, path)
                result = self.scenario(api, token, fault)
                self.assertEqual((result["samples_rejected"], result["retry_attempts"], result["http_attempts"]), (1, 0, 1))
                self.assert_new_readings(client, owner, path, before, result, 0)
            before = self.get_history(client, owner, path)
            previous_valid = self.get_latest(client, owner, path)["latest_valid"]
            invalid = self.scenario(api, token, "structured-invalid")
            invalid_row, = self.assert_new_readings(client, owner, path, before, invalid, 1)
            self.assertEqual((invalid_row["quality"], invalid_row["soil_moisture_pct"]), ("INVALID", None))
            self.assertEqual(self.get_latest(client, owner, path)["latest_valid"], previous_valid)

            before = self.get_history(client, owner, path)
            with lose_first_acknowledgement(api) as (proxy, observed):
                timed_out = self.scenario(proxy, token, "normal", additional=(
                    "--timeout", ".35", "--retry-backoff", ".02", "--max-retries", "2",
                ))
            self.assertEqual([status for _, status in observed], [201, 200])
            self.assertEqual(observed[0][0], observed[1][0])
            self.assertEqual((timed_out["retry_attempts"], timed_out["idempotent_responses"]), (1, 1))
            self.assert_new_readings(client, owner, path, before, timed_out, 1)
            outsider = self.login(client, "runtime-other")
            self.response(client.get(path + "/readings", headers=outsider), 404)
            self.response(client.get(path + "/latest", headers=outsider), 404)
            before_restart = self.get_history(client, owner, path)

        with self.server() as (client, after_logs):
            self.assertEqual(self.get_history(client, owner, path), before_restart)
            endpoint = V1 + f"/devices/{device['id']}"
            rotated = self.response(client.post(endpoint + "/rotate-credential", headers=owner), 200)["device_token"]
            self.assertNotEqual(rotated, token)
            old = self.scenario(str(client.base_url), token, "normal", expected=1)
            self.assertEqual((old["error"], old["http_attempts"], old["samples_generated"]), ("device_authentication_failed", 0, 0))
            new = self.scenario(str(client.base_url), rotated, "normal")
            self.assert_new_readings(client, owner, path, before_restart, new, 1)
            self.response(client.post(endpoint + "/deactivate", headers=owner), 204)
            inactive = self.scenario(str(client.base_url), rotated, "normal", expected=1)
            self.assertEqual((inactive["error"], inactive["http_attempts"]), ("device_authentication_failed", 0))
        for secret in (token, rotated, self.password):
            self.assertNotIn(secret, "".join(before_logs + after_logs))
        print(f"PHASE02_RESTART preserved_unique_readings={len(before_restart)}", flush=True)

    def test_works_after_offline_gap_and_exits_on_real_interrupt(self):
        self.setup_database()
        with self.server() as (client, _logs):
            owner, _options, device, path = self.provision(client)
            token = device["device_token"]
            api = str(client.base_url)
            latest = self.get_latest(client, owner, path)
            self.assertEqual((latest["devices"][0]["status"], latest["stale_after_seconds"]), ("NEVER_SEEN", 1))
            with self.simulator_process(api, token, "offline-reconnect", 2, ("--offline-seconds", "3.0")) as process:
                first = self.wait_latest(client, owner, path, lambda data: data["devices"][0]["status"] == "ONLINE")
                stale = self.wait_latest(client, owner, path, lambda data: data["devices"][0]["status"] == "OFFLINE")
                self.assertEqual(stale["latest_valid_state"]["freshness"], "STALE")
                self.assertEqual(stale["latest_received"], first["latest_received"])
                self.assertEqual(len(self.get_history(client, owner, path)), 1)
                stdout, stderr = process.communicate(timeout=12)
                summary = self.check_cli(stdout, stderr, process.returncode, 0, token)
            after = self.get_latest(client, owner, path)
            self.assertEqual((after["devices"][0]["status"], after["latest_valid_state"]["freshness"]), ("ONLINE", "FRESH"))
            self.assertNotEqual(after["latest_received"]["sample_id"], first["latest_received"]["sample_id"])
            self.assertEqual((summary["samples_accepted"], summary["http_attempts"]), (2, 2))
            self.assert_new_readings(client, owner, path, [], summary, 2)

            backlog = reading(device_id=DEVICE, sample_id="runtime-old-fixture", source="SIMULASI",
                              timestamp=(datetime.now(UTC) - timedelta(minutes=5)).isoformat())
            self.response(client.post(V1 + "/readings", headers={"X-Device-Token": token}, json=backlog), 201)
            state = self.get_latest(client, owner, path)
            self.assertEqual((state["devices"][0]["status"], state["latest_received_state"]["freshness"]), ("ONLINE", "STALE"))
            before = self.get_history(client, owner, path)
            with self.simulator_process(api, token, "normal", None, ("--continuous", "--interval", "300"),
                                        isolated_console=True) as process:
                self.wait_latest(client, owner, path, lambda data: data["latest_received"]["scenario_id"] == "normal")
                self.interrupt_simulator(process)
                stdout, stderr = process.communicate(timeout=8)
                stopped = self.check_cli(stdout, stderr, process.returncode, 130, token)
            self.assertEqual((stopped["status"], stopped["samples_generated"], stopped["samples_accepted"]),
                             ("interrupted", 1, 1))
            self.assert_new_readings(client, owner, path, before, stopped, 1)
        print("PHASE02_OFFLINE never_seen=PASS offline_stale=PASS reconnect_fresh=PASS backlog_stale=PASS ctrl_c=130",
              flush=True)

    def test_runtime_refuses_real_mode_physical_token_and_unbound_identifier(self):
        self.setup_database()
        with self.server() as (client, _logs):
            owner, _options, virtual, path = self.provision(client)
            token = virtual["device_token"]
            mismatch = self.scenario(str(client.base_url), token, "normal", expected=1, identifier="other-fixture")
            self.assertEqual((mismatch["error"], mismatch["http_attempts"]), ("virtual_device_mismatch", 0))
            self.assertEqual(self.get_history(client, owner, path), [])

        real = temporary_settings(self.settings.database_path.parent, Mode.REAL)
        self.env.update(APP_MODE="REAL", DATABASE_URL=real.database_url, APP_SECRET=real.app_secret.get_secret_value())
        self.setup_database(mode="REAL")
        with self.server() as (client, _logs):
            owner, options, physical, path = self.provision(client, kind="PHYSICAL")
            self.response(client.post(V1 + "/devices", headers=owner, json={
                **options, "device_identifier": "other-virtual", "device_kind": "VIRTUAL",
            }), 403)
            cross_mode = self.scenario(str(client.base_url), token, "normal", expected=1)
            self.assertEqual((cross_mode["error"], cross_mode["http_attempts"]), ("device_authentication_failed", 0))
            real_refusal = self.scenario(str(client.base_url), physical["device_token"], "normal", expected=1)
            self.assertEqual((real_refusal["error"], real_refusal["http_attempts"]), ("real_target_refused", 0))
            self.response(client.post(V1 + "/readings", headers={"X-Device-Token": physical["device_token"]},
                                      json=reading(device_id=DEVICE, source="SIMULASI")), 403)
            self.assertEqual(self.get_history(client, owner, path), [])
        print("PHASE02_MODE_ISOLATION real_unique_readings=0 telemetry_attempts_from_simulator=0", flush=True)
