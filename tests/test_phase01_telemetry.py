"""Telemetry validation, idempotency, history, freshness and mode isolation."""
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta, timezone
from threading import Barrier

from fastapi.testclient import TestClient
from sqlalchemy import func, select

from phase01_support import ApiCase, PASSWORD, V1, reading, temporary_settings
from plantiq_api.config import Mode
from plantiq_api.database import Database, utc_text
from plantiq_api.main import create_app
from plantiq_api.models import Device, Reading
from plantiq_api.schemas import ProvisionUser
from plantiq_api.security import provision_user


class TelemetryTests(ApiCase):
    settings_overrides = {"device_stale_after_seconds": 90}

    def setUp(self):
        super().setUp()
        self.headers = self.owner()
        self.plant = self.create_plant(self.headers)
        self.device_record = self.device(self.headers, self.plant)
        self.plant_url = V1 + f"/plants/{self.plant['id']}"

    def test_valid_telemetry_utc_provenance_adc_and_sensor_ranges(self):
        measured = datetime.now(timezone(timedelta(hours=7)))
        payload = reading(timestamp=measured.isoformat(), soil_adc=4095, soil_moisture_pct=0,
                          humidity_pct=0, light_lux=0, temperature_c=0,
                          session_id="test-session", scenario_id="test-normal")
        persisted = self.expect(self.send(self.device_record, payload), 201)
        self.assertEqual(persisted["timestamp"], utc_text(measured))
        self.assertGreaterEqual(persisted["received_at"], persisted["timestamp"])
        self.assertEqual(persisted["created_at"], persisted["received_at"])
        self.assertEqual(persisted["source"], "SIMULASI")
        self.assertEqual(persisted["plant_id"], self.plant["id"])
        self.assertEqual(persisted["calibration_version"], "fixture-v1")
        self.assertEqual((persisted["soil_adc"], persisted["soil_moisture_pct"], persisted["temperature_c"],
                          persisted["humidity_pct"], persisted["light_lux"]), (4095, 0, 0, 0, 0))
        with self.db.session() as db:
            stored = db.get(Reading, persisted["id"])
            self.assertEqual((stored.source, stored.session_id, stored.scenario_id),
                             ("SIMULASI", "test-session", "test-normal"))
        self.expect(self.send(self.device_record, reading(sample_id="cold", temperature_c=-39)), 201)
        self.expect(self.send(self.device_record, reading(sample_id="hot", temperature_c=90)), 201)

    def test_invalid_payload_values_types_timestamp_and_missing_fields(self):
        base = reading()
        for change in (
            {"soil_moisture_pct": 100.1}, {"soil_moisture_pct": -1}, {"humidity_pct": 101}, {"humidity_pct": -1},
            {"temperature_c": -41}, {"temperature_c": 126}, {"light_lux": -1}, {"soil_adc": -1}, {"soil_adc": 4096},
            {"soil_adc": 2.5}, {"temperature_c": "31.2"}, {"light_lux": True}, {"soil_adc": False},
            {"temperature_c": None}, {"timestamp": "not-a-date"}, {"timestamp": "2026-01-02T12:00:00"},
            {"timestamp": "0001-01-01T00:00:00+01:00"}, {"timestamp": 1000},
            {"timestamp": utc_text(datetime.now(UTC) + timedelta(minutes=5))}, {"sample_id": ""}, {"sample_id": "a"*129},
            {"calibration_version": "spaces invalid"}, {"quality": "UNKNOWN"}, {"plant_id": 9},
            {"database_url": "sqlite:///other.sqlite3"},
        ):
            with self.subTest(fields=list(change)):
                self.expect(self.send(self.device_record, {**base, **change}), 422)
        for field in ("temperature_c", "humidity_pct", "light_lux", "soil_moisture_pct", "timestamp", "sample_id"):
            with self.subTest(missing=field):
                self.expect(self.send(self.device_record, {key: value for key, value in base.items() if key != field}), 422)

    def test_non_finite_json_numbers_are_rejected_without_echo(self):
        import json
        for nonfinite in ("NaN", "Infinity", "-Infinity", "1e999"):
            body = json.dumps(reading(temperature_c="NON_FINITE")).replace('"NON_FINITE"', nonfinite)
            response = self.client.post(V1 + "/readings", content=body, headers={
                "Content-Type": "application/json", "X-Device-Token": self.device_record["device_token"],
            })
            self.expect(response, 422)
            self.assertNotIn(nonfinite, response.text)

    def test_source_spoofing_id_mismatch_and_missing_auth(self):
        self.expect(self.send(self.device_record, reading(source="REAL")), 403)
        self.expect(self.send(self.device_record, reading(device_id="another-device")), 403)
        self.expect(self.client.post(V1 + "/readings", json=reading()), 401)
        self.assertEqual(self.expect(self.client.get(self.plant_url + "/readings", headers=self.headers), 200)["items"], [])

    def test_idempotent_retry_normalized_timestamp_and_conflict(self):
        payload = reading()
        first = self.expect(self.send(self.device_record, payload), 201)
        duplicate = self.expect(self.send(self.device_record, {
            **payload, "source": "SIMULASI", "quality": "VALID", "soil_moisture_pct": 35.0,
            "timestamp": datetime.fromisoformat(payload["timestamp"]).astimezone(timezone(timedelta(hours=7))).isoformat(),
        }), 200)
        self.assertEqual(first, duplicate)
        conflict = self.expect(self.send(self.device_record, {**payload, "soil_moisture_pct": 36}), 409)
        self.assertEqual(conflict["error"]["code"], "SAMPLE_CONFLICT")
        history = self.expect(self.client.get(self.plant_url + "/readings", headers=self.headers), 200)
        self.assertEqual(history["items"], [first])

    def test_concurrent_duplicates_across_two_app_instances(self):
        payload = reading()
        barrier = Barrier(4, timeout=8)
        with TestClient(create_app(self.settings)) as other_client:
            def submit(index):
                client = self.client if index % 2 else other_client
                barrier.wait()
                return client.post(V1 + "/readings", json=payload, headers={"X-Device-Token": self.device_record["device_token"]})

            with ThreadPoolExecutor(max_workers=4) as executor:
                results = list(executor.map(submit, range(4)))
        self.assertEqual(sorted(response.status_code for response in results), [200, 200, 200, 201])
        self.assertEqual(len({response.json()["id"] for response in results}), 1)
        with self.db.session() as session:
            self.assertEqual(session.scalar(select(func.count()).select_from(Reading)), 1)

    def test_ingest_transaction_failure_rolls_back_sample_and_device_update(self):
        with self.db.engine.begin() as conn:
            conn.exec_driver_sql(
                "CREATE TRIGGER reject_fixture_seen BEFORE UPDATE OF last_seen_at ON devices "
                "BEGIN SELECT RAISE(ABORT, 'fixture private database details'); END"
            )
        with self.assertLogs("plantiq.api", level="ERROR") as messages:
            failed = self.send(self.device_record, reading())
        self.expect(failed, 500)
        for actual in [failed.text, *messages.output]:
            self.assertNotIn("fixture private database details", actual)
            self.assertNotIn(self.device_record["device_token"], actual)
        with self.db.session() as session:
            self.assertEqual(session.scalar(select(func.count()).select_from(Reading)), 0)
            self.assertIsNone(session.get(Device, self.device_record["id"]).last_seen_at)
        with self.db.engine.begin() as conn:
            conn.exec_driver_sql("DROP TRIGGER reject_fixture_seen")
        self.expect(self.send(self.device_record, reading()), 201)

    def test_empty_invalid_recent_stale_and_offline_are_distinct(self):
        url = self.plant_url + "/latest"
        def get_latest():
            return self.expect(self.client.get(url, headers=self.headers), 200)

        empty = get_latest()
        self.assertEqual(empty["stale_after_seconds"], 90)
        self.assertIsNone(empty["latest_received"])
        self.assertIsNone(empty["latest_valid"])
        self.assertEqual(empty["latest_valid_state"]["freshness"], "NO_DATA")
        self.assertEqual(empty["devices"][0]["status"], "NEVER_SEEN")
        current = self.expect(self.send(self.device_record, reading()), 201)
        self.assertEqual(get_latest()["latest_valid_state"]["freshness"], "FRESH")
        invalid = self.expect(self.send(self.device_record, reading(
            sample_id="invalid", quality="invalid", soil_moisture_pct=None, humidity_pct=0,
        )), 201)
        state = get_latest()
        self.assertEqual(state["devices"][0]["status"], "ONLINE")
        self.assertEqual(state["latest_valid"], current)
        self.assertEqual(state["latest_received"], invalid)
        self.assertEqual(state["latest_received_state"]["quality"], "INVALID")
        self.assertIsNone(invalid["soil_moisture_pct"])
        self.assertEqual(invalid["humidity_pct"], 0)
        old = utc_text(datetime.now(UTC) - timedelta(seconds=180))
        backlog = reading(sample_id="backlog", timestamp=old)
        self.expect(self.send(self.device_record, backlog), 201)
        state = get_latest()
        self.assertEqual((state["latest_received_state"]["freshness"], state["devices"][0]["status"]), ("STALE", "ONLINE"))
        self.assertEqual(state["latest_valid"]["id"], current["id"])
        with self.db.session(write=True) as session:
            session.connection().exec_driver_sql("UPDATE devices SET last_seen_at = ?", (old,))
        self.assertEqual(get_latest()["devices"][0]["status"], "OFFLINE")
        self.expect(self.send(self.device_record, backlog), 200)
        self.assertEqual(get_latest()["devices"][0]["status"], "ONLINE")
        self.assertEqual(get_latest()["latest_received_state"]["freshness"], "STALE")

    def test_history_bounds_order_filter_and_historical_association(self):
        base = datetime.now(UTC) - timedelta(seconds=30)
        timestamp = utc_text(base)
        later = utc_text(base + timedelta(seconds=2))
        for sample, item_time in [("a", timestamp), ("b", timestamp), ("c", later)]:
            self.expect(self.send(self.device_record, reading(sample_id=sample, timestamp=item_time)), 201)
        url = self.plant_url + "/readings"
        page = self.expect(self.client.get(url, headers=self.headers, params={"limit": 2}), 200)
        self.assertTrue(page["has_more"])
        self.assertEqual([row["sample_id"] for row in page["items"]], ["c", "b"])
        end_page = self.expect(self.client.get(url, headers=self.headers, params={"limit": 2, "offset": 2}), 200)
        self.assertFalse(end_page["has_more"])
        self.assertEqual([row["sample_id"] for row in end_page["items"]], ["a"])
        filtered = self.expect(self.client.get(url, headers=self.headers, params={
            "start": base.astimezone(timezone(timedelta(hours=7))).isoformat(), "end": timestamp,
        }), 200)
        self.assertEqual([row["sample_id"] for row in filtered["items"]], ["b", "a"])
        for params in ({"limit": 101}, {"limit": 0}, {"offset": -1}, {"offset": 1000001},
                       {"start": later, "end": timestamp}, {"start": "2026-01-01T00:00:00"}):
            self.expect(self.client.get(url, headers=self.headers, params=params), 422)
        new_plant = self.create_plant(self.headers, "Pot dua")
        self.expect(self.client.patch(V1 + f"/devices/{self.device_record['id']}", headers=self.headers,
                                      json={"plant_id": new_plant["id"]}), 200)
        retry = self.expect(self.send(self.device_record, reading(sample_id="c", timestamp=later)), 200)
        self.assertEqual(retry["plant_id"], self.plant["id"])
        after_move = self.expect(self.send(self.device_record, reading(sample_id="moved")), 201)
        self.assertEqual(after_move["plant_id"], new_plant["id"])
        self.assertEqual(len(self.expect(self.client.get(url, headers=self.headers), 200)["items"]), 3)

    def test_both_modes_write_only_to_their_bound_database(self):
        sim_input = reading(sample_id="simulation-fixture")
        self.expect(self.send(self.device_record, sim_input), 201)
        real = temporary_settings(self.directory, Mode.REAL)
        real_db = Database(real)
        self.addCleanup(real_db.engine.dispose)
        real_db.migrate()
        provision_user(real_db, ProvisionUser(username="owner", password=PASSWORD, display_name="Test owner"))
        real_client = self.stack.enter_context(TestClient(create_app(real)))
        real_login = self.expect(real_client.post(V1 + "/auth/login", json={"username": "owner", "password": PASSWORD}), 200)
        real_headers = {"Authorization": f"Bearer {real_login['access_token']}"}
        self.expect(real_client.get(V1 + "/auth/me", headers=self.headers), 401)
        self.expect(self.client.get(V1 + "/auth/me", headers=real_headers), 401)
        plant = self.expect(real_client.post(V1 + "/plants", headers=real_headers, json={"name": "Temporary fixture"}), 201)
        device_input = {"device_identifier": "physical-fixture", "device_name": "fixture only",
                        "device_kind": "PHYSICAL", "plant_id": plant["id"]}
        self.expect(real_client.post(V1 + "/devices", headers=real_headers, json={**device_input, "device_kind": "VIRTUAL"}), 403)
        real_device = self.expect(real_client.post(V1 + "/devices", headers=real_headers, json=device_input), 201)
        real_token = {"X-Device-Token": real_device["device_token"]}
        self.expect(real_client.post(V1 + "/readings", json=sim_input, headers={
            "X-Device-Token": self.device_record["device_token"],
        }), 401)
        real_fixture = reading(device_id="physical-fixture", sample_id="temporary-real-mode-fixture")
        self.expect(self.client.post(V1 + "/readings", json=real_fixture, headers=real_token), 401)
        self.expect(real_client.post(V1 + "/readings", json={**real_fixture, "source": "SIMULASI"}, headers=real_token), 403)
        self.expect(real_client.post(V1 + "/readings", json={**real_fixture, "scenario_id": "sim"}, headers=real_token), 422)
        self.expect(real_client.post(V1 + "/readings", json={**real_fixture, "soil_adc": None}, headers=real_token), 422)
        saved = self.expect(real_client.post(V1 + "/readings", json=real_fixture, headers=real_token, params={
            "database_url": self.settings.database_url,
        }), 201)
        self.assertEqual(saved["source"], "REAL")  # Synthetic test input in a disposable REAL-mode database.
        with real_db.session() as db:
            self.assertEqual(set(db.scalars(select(Reading.sample_id))), {"temporary-real-mode-fixture"})
        with self.db.session() as db:
            self.assertEqual(set(db.scalars(select(Reading.sample_id))), {"simulation-fixture"})
