"""Persisted prediction, alert transitions, verification and ownership."""
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from phase01_support import ApiCase, V1, reading, temporary_settings
from plantiq_api import decisions, prediction, thresholds
from plantiq_api.config import Mode
from plantiq_api.database import Database, utc_text
from plantiq_api.main import create_app
from plantiq_api.schemas import ProvisionUser
from plantiq_api.security import provision_user


class DecisionsTests(ApiCase):
    settings_overrides = {"device_stale_after_seconds": 10}

    def setUp(self):
        super().setUp()
        self.auth = self.owner()
        self.plant = self.create_plant(self.auth)
        self.device_data = self.device(self.auth, self.plant)
        self.url = V1 + f"/plants/{self.plant['id']}/"
        self.count = 0

    def ingest(self, soil=35, scenario="early-warning-profile", status=201, **changes):
        self.count += 1
        payload = reading(sample_id=f"sample-{self.count}",
                          **({"soil_moisture_pct": soil, "scenario_id": scenario} | changes))
        return self.expect(self.send(self.device_data, payload), status), payload

    def get(self, path, **query):
        return self.expect(self.client.get(self.url + path, headers=self.auth, params=query), 200)

    def post_water(self, key="watering-001", status=201, **fields):
        return self.expect(self.client.post(self.url + "watering", headers=self.auth,
                           json={"idempotency_key": key, **fields}), status)

    def configure(self, version, **fields):
        return self.expect(self.client.put(self.url + "thresholds", headers=self.auth,
            json=dict(thresholds.DEFAULTS.model_dump(), expected_version=version) | fields), 200)

    def rows(self, table):
        with self.db.engine.connect() as conn:
            return [dict(row) for row in conn.exec_driver_sql(f"SELECT * FROM {table} ORDER BY 1").mappings()]

    def test_related_prediction_bounds_threshold_and_read_only_polling(self):
        row, duplicate = self.ingest()
        first = self.get("predictions")
        forecast = first["prediction"]
        self.assertEqual(first["recommendation"]["status"], "EARLY_WARNING")
        self.assertEqual((forecast["source_reading_id"], forecast["predicted_soil_moisture_pct"],
                          forecast["source"], forecast["model_provider"]), (row["id"], 28, "SIMULASI", "SIMULATION"))
        self.assertEqual(datetime.fromisoformat(forecast["target_timestamp"]) - datetime.fromisoformat(row["timestamp"]),
                         timedelta(minutes=30))
        self.expect(self.send(self.device_data, duplicate), 200)
        self.assertEqual(self.get("predictions"), first)
        self.assertEqual(len(self.rows("predictions")), 1)
        self.assertEqual(len(self.rows("alert_episodes")), 1)
        self.assertEqual(len(self.rows("delivery_outbox")), 2)
        self.configure(1, soil_min_pct=35)
        after = self.get("predictions")
        self.assertEqual(after["prediction"], forecast)
        self.assertEqual(after["recommendation"]["status"], "LOW_MOISTURE")
        events = self.get("notifications")["items"]
        self.assertEqual([(e["event_type"], e["config_version"]) for e in events], [("LOW_MOISTURE", 2), ("EARLY_WARNING", 1)])
        self.assertEqual(self.get("notifications", limit=1, offset=1)["items"], events[1:])
        self.ingest(2, scenario="drying")
        self.assertEqual(self.get("predictions")["prediction"]["predicted_soil_moisture_pct"], 0)
        self.assertEqual(len(self.rows("alert_episodes")), 1)
        self.assertEqual(len(self.rows("notification_events")), 2)

    def test_watering_waits_for_new_evidence_and_keeps_history(self):
        sample, _ = self.ingest()
        saved = self.post_water(volume_ml=50, note=" <b>Catatan</b> ")
        self.assertEqual(saved["source"], "SIMULASI")
        self.assertEqual(saved["initial_reading_id"], sample["id"])
        self.assertEqual(saved, self.post_water(status=200, volume_ml=50, note="<b>Catatan</b>"))
        self.assertEqual(self.post_water(status=409, volume_ml=51)["error"]["code"], "WATERING_KEY_CONFLICT")
        self.assertEqual(self.post_water("watering-002", status=409)["error"]["code"], "WATERING_PENDING")
        self.assertEqual(self.get("latest")["latest_valid"], sample)
        self.assertEqual(len(self.get("notifications")["active_alerts"]), 1)
        self.configure(1, soil_min_pct=25)
        old = utc_text(datetime.now(UTC) - timedelta(minutes=2))
        self.ingest(80, "normal", timestamp=old)
        self.ingest(None, "structured-invalid", quality="INVALID")
        self.assertEqual(self.get("watering")["pending"]["id"], saved["id"])
        self.assertEqual(self.get("predictions")["recommendation"]["status"], "UNKNOWN")
        resolved_sample, duplicate = self.ingest(39, "watering-recovery")
        result = self.get("watering")["items"][0]
        self.assertEqual(result["verification_status"], "VERIFIED_RECOVERED")
        self.assertEqual(result["verified_reading_id"], resolved_sample["id"])
        self.assertEqual(result["verified_prediction_id"], self.get("predictions")["prediction"]["id"])
        self.assertEqual(self.get("notifications")["active_alerts"], [])
        self.expect(self.send(self.device_data, duplicate), 200)
        self.ingest(75, "normal")
        self.assertEqual(sum(e["event_type"] == "RECOVERY" for e in self.get("notifications")["items"]), 1)
        self.assertEqual(self.get("watering")["items"], [result])
        self.assertTrue(all(row["delivery_status"] == "PENDING" and row["delivery_scope"] == "SIMULATION_ONLY"
                            and row["delivered_at"] is None for row in self.rows("delivery_outbox")))

    def test_still_low_from_current_or_forecast_and_new_watering_allowed(self):
        self.ingest()
        self.post_water()
        self.ingest()
        self.assertEqual(self.get("watering")["items"][0]["verification_result"], "EARLY_WARNING")
        self.post_water("watering-002")
        self.ingest(24, "watering-still-low")
        state = self.get("watering")
        self.assertEqual([log["verification_status"] for log in state["items"]], ["VERIFIED_STILL_LOW"] * 2)
        self.assertEqual(state["items"][0]["verification_result"], "LOW_MOISTURE")
        self.assertEqual(len(self.get("notifications")["active_alerts"]), 1)
        self.ingest(52, "watering-recovery")
        self.assertEqual(self.get("notifications")["active_alerts"], [])
        self.assertEqual(self.get("watering")["items"], state["items"])
        self.ingest(24, "low-moisture")
        self.assertEqual(len(self.rows("alert_episodes")), 2)

    def test_environment_independent_configuration_and_physical_recovery(self):
        self.ingest(62, "normal", temperature_c=40, humidity_pct=35, light_lux=0)
        self.assertEqual({e["parameter"] for e in self.get("notifications")["active_alerts"]},
                         {"temperature", "humidity"})
        self.configure(1, temperature_enabled=False, light_enabled=True, light_min_lux=10)
        self.ingest(62, "normal", humidity_pct=35, light_lux=50000)
        self.ingest(62, "normal", humidity_pct=60, light_lux=100)
        events = self.get("notifications")["items"]
        self.assertEqual({(e["parameter"], e["resolution_reason"]) for e in events if e["resolved_at"]}, {
            ("temperature", "CONFIGURATION_DISABLED"),
            ("humidity", "FRESH_READING_IN_RANGE"), ("light", "FRESH_READING_IN_RANGE"),
        })
        self.assertEqual(self.get("notifications")["active_alerts"], [])

    def test_equality_stale_unavailable_and_environment_config_resolution(self):
        self.assertEqual(self.get("predictions")["recommendation"]["status"], "UNKNOWN")
        self.ingest(37, temperature_c=40, humidity_pct=90)
        self.assertEqual(self.get("predictions")["recommendation"]["status"], "EARLY_WARNING")
        self.assertEqual(self.get("predictions")["prediction"]["predicted_soil_moisture_pct"], 30)
        self.configure(1, temperature_max_c=40, humidity_max_pct=95)
        events = self.get("notifications")["items"]
        self.assertEqual({(e["parameter"], e["resolution_reason"]) for e in events if e["resolved_at"]},
                         {("temperature", "CONFIGURATION_CHANGED"), ("humidity", "CONFIGURATION_CHANGED")})
        self.post_water()
        with self.db.engine.begin() as conn:
            conn.exec_driver_sql("UPDATE devices SET last_seen_at = '2001-01-01T00:00:00Z'")
        self.assertEqual(self.get("predictions")["recommendation"]["status"], "STALE")
        self.assertEqual(self.get("predictions")["prediction_status"], "UNAVAILABLE")
        self.assertEqual(len(self.get("notifications")["active_alerts"]), 1)
        self.assertIsNotNone(self.get("watering")["pending"])
        self.ingest(95, "normal", temperature_c=43)
        self.assertEqual(self.get("watering")["items"][0]["verification_status"], "VERIFIED_RECOVERED")
        self.assertEqual([e["parameter"] for e in self.get("notifications")["active_alerts"]], ["temperature"])
        self.ingest(None, "structured-invalid", quality="INVALID")
        self.assertEqual([e["parameter"] for e in self.get("notifications")["active_alerts"]], ["temperature"])

    def test_light_bounds_and_outbox_uniqueness_under_concurrent_ingest(self):
        self.configure(1, light_enabled=True, light_min_lux=10, light_max_lux=100)
        self.ingest(62, "normal", light_lux=0)
        self.assertEqual(self.get("notifications")["active_alerts"][0]["severity"], "BELOW_MINIMUM")
        self.ingest(62, "normal", light_lux=10)
        self.assertEqual(self.get("notifications")["active_alerts"], [])
        sample = reading(sample_id="concurrent", soil_moisture_pct=30, light_lux=101)
        with ThreadPoolExecutor(2) as workers:
            responses = list(workers.map(lambda _: self.send(self.device_data, sample), range(2)))
        self.assertEqual(sorted(result.status_code for result in responses), [200, 201])
        self.assertEqual({item["parameter"] for item in self.get("notifications")["active_alerts"]}, {"soil", "light"})
        self.ingest(62, "normal", light_lux=100)
        self.assertEqual(self.get("notifications")["active_alerts"], [])
        outbox = self.rows("delivery_outbox")
        self.assertEqual(len({(row["event_id"], row["channel"], row["recipient_reference"]) for row in outbox}), len(outbox))

    def test_failed_processing_rolls_back_prediction_alert_and_outbox_then_retries(self):
        original_emit = decisions.emit
        def fail_after_emit(*args, **kwargs):
            original_emit(*args, **kwargs)
            args[0].flush()
            raise RuntimeError("fixture failure")
        with patch("plantiq_api.decisions.emit", side_effect=fail_after_emit):
            accepted, _ = self.ingest()
        self.assertEqual(self.get("latest")["latest_valid"]["id"], accepted["id"])
        for table in ("predictions", "alert_episodes", "notification_events", "delivery_outbox"):
            self.assertEqual(self.rows(table), [])
        self.assertEqual(self.rows("prediction_jobs")[0]["attempts"], 1)
        with self.db.engine.begin() as conn:
            conn.exec_driver_sql("UPDATE prediction_jobs SET next_attempt_at = '2000-01-01T00:00:00Z'")
        decisions.process_due(self.db, self.settings)
        self.assertEqual(self.rows("prediction_jobs"), [])
        self.assertEqual(len(self.rows("delivery_outbox")), 2)
        self.assertEqual(self.get("predictions")["recommendation"]["status"], "EARLY_WARNING")

    def test_authorization_payload_and_preferences(self):
        outsider = self.owner("outsider")
        for endpoint in ("predictions", "watering", "notifications"):
            for auth, status in [(None, 401), (outsider, 404),
                                 ({"Authorization": "Bearer " + self.device_data["device_token"]}, 401)]:
                self.expect(self.client.get(self.url + endpoint, headers=auth), status)
        self.expect(self.client.post(self.url + "watering", headers=outsider, json={"idempotency_key": "watering-001"}), 404)
        for bad in [{"source": "REAL"}, {"note": "a" * 201}, {"volume_ml": 0}, {"volume_ml": "10"},
                    {"verification_status": "VERIFIED_RECOVERED"}, {"occurred_at": "2030-01-01T10:00"},
                    {"occurred_at": utc_text(datetime.now(UTC) + timedelta(hours=1))}]:
            self.post_water(status=422, **bad)
        self.assertEqual(self.rows("watering_logs"), [])
        payload = {"telegram_enabled": False, "android_push_enabled": True}
        url = self.url + "notifications/preferences"
        self.expect(self.client.put(url, headers=outsider, json=payload), 404)
        self.expect(self.client.put(url, headers=self.auth, json=payload), 200)
        self.ingest()
        self.assertEqual(self.get("notifications")["delivery_preferences"], payload)
        self.assertFalse(self.get("notifications")["delivery_available"])
        self.assertEqual(len(self.get("notifications")["active_alerts"]), 1)
        self.assertEqual({r["channel"]: r["delivery_status"] for r in self.rows("delivery_outbox")},
                         {"TELEGRAM": "DISABLED", "ANDROID_PUSH": "PENDING"})
        self.expect(self.client.put(url, headers=self.auth, json=payload | {"android_push_enabled": False}), 200)
        self.assertTrue(all(r["delivery_status"] == "DISABLED" for r in self.rows("delivery_outbox")))

    def test_concurrent_watering_and_historical_prediction_do_not_rewind(self):
        latest, _ = self.ingest(62, "normal")
        self.ingest(20, "drying", timestamp=utc_text(datetime.now(UTC) - timedelta(seconds=2)))
        feed = self.get("predictions")
        self.assertEqual(feed["prediction"]["source_reading_id"], latest["id"])
        self.assertEqual(len(feed["items"]), 2)
        self.assertEqual(self.get("notifications")["active_alerts"], [])
        def submit(_):
            return self.client.post(self.url + "watering", headers=self.auth, json={"idempotency_key": "watering-001"})
        with ThreadPoolExecutor(2) as workers:
            results = list(workers.map(submit, range(2)))
        self.assertEqual(sorted(r.status_code for r in results), [200, 201])
        self.assertEqual(results[0].json(), results[1].json())
        self.assertEqual(len(self.rows("watering_logs")), 1)

    def test_real_has_no_simulated_estimate_or_false_recovery(self):
        real = temporary_settings(self.directory, Mode.REAL)
        db = Database(real)
        self.addCleanup(db.engine.dispose)
        db.migrate()
        from phase01_support import PASSWORD
        provision_user(db, ProvisionUser(username="physical", password=PASSWORD, display_name="Fixture"))
        with TestClient(create_app(real)) as client:
            account = self.expect(client.post(V1 + "/auth/login", json={"username": "physical", "password": PASSWORD}), 200)
            auth = {"Authorization": "Bearer " + account["access_token"]}
            plant = self.expect(client.post(V1 + "/plants", headers=auth, json={"name": "REAL fixture"}), 201)
            url = V1 + f"/plants/{plant['id']}/"
            self.expect(client.post(V1 + "/devices", headers=auth, json={
                "plant_id": plant["id"], "device_identifier": "virtual", "device_name": "Test", "device_kind": "VIRTUAL",
            }), 403)
            device = self.expect(client.post(V1 + "/devices", headers=auth, json={
                "plant_id": plant["id"], "device_identifier": "physical", "device_name": "Test", "device_kind": "PHYSICAL",
            }), 201)
            self.expect(client.post(url + "watering", headers=auth, json={"idempotency_key": "watering-real"}), 201)
            self.expect(client.post(V1 + "/readings", headers={"X-Device-Token": device["device_token"]},
                json=reading(device_id="physical", source="REAL", soil_moisture_pct=50)), 201)
            feed = self.expect(client.get(url + "predictions", headers=auth), 200)
            self.assertEqual((feed["source"], feed["prediction_status"], feed["unavailable_reason"]),
                             ("REAL", "UNAVAILABLE", "REAL_MODEL_UNAVAILABLE"))
            self.assertIsNone(feed["prediction"]["predicted_soil_moisture_pct"])
            self.assertEqual(self.expect(client.get(url + "watering", headers=auth), 200)["pending"]["source"], "REAL")
            self.expect(client.post(V1 + "/readings", headers={"X-Device-Token": device["device_token"]},
                json=reading(device_id="physical", sample_id="physical-low", source="REAL", soil_moisture_pct=30)), 201)
            self.assertEqual(self.expect(client.get(url + "predictions", headers=auth), 200)["recommendation"]["status"], "LOW_MOISTURE")
            self.assertEqual(self.expect(client.get(url + "notifications", headers=auth), 200)["active_alerts"][0]["source"], "REAL")
            self.expect(client.get(url + "predictions", headers=self.auth), 401)
        self.assertIsInstance(prediction.provider(real), prediction.UnavailableModel)


class DecisionMigrationTests(TestCase):
    def test_upgrade_0002_keeps_threshold_version_and_phase01_records(self):
        from phase01_support import PASSWORD
        from plantiq_api.inventory import create_device, create_plant
        from plantiq_api.schemas import DeviceCreate, LoginInput, PlantCreate, ReadingInput
        from plantiq_api.models import Reading
        from plantiq_api.security import login

        directory = self.enterContext(TemporaryDirectory())
        settings = temporary_settings(directory)
        db = Database(settings)
        self.addCleanup(db.engine.dispose)
        current = db._migration_sources()
        with patch.object(db, "_migration_sources", return_value=current[:2]):
            self.assertEqual(db.migrate(), 2)
        user = provision_user(db, ProvisionUser(username="legacy", password=PASSWORD, display_name="Legacy"))
        login(db, settings, LoginInput(username="legacy", password=PASSWORD), "127.0.0.1")
        plant = create_plant(db, user.id, PlantCreate(name="Cabai lama"))
        device = create_device(db, settings, user.id, DeviceCreate(plant_id=plant.id,
            device_identifier="sim-001", device_name="Legacy", device_kind="VIRTUAL"))
        config = thresholds.save(db, user.id, plant.id, 1, thresholds.DEFAULTS.model_copy(update={"soil_min_pct": 42}))
        self.assertEqual(config.config_version, 2)
        sample = ReadingInput.model_validate(reading())
        stamp = utc_text(sample.timestamp)
        with db.session(write=True) as session:
            session.add(Reading(**sample.model_dump(exclude={"device_id", "source", "timestamp"}), plant_id=plant.id,
                device_id=device.id, device_identifier=sample.device_id, timestamp=stamp, received_at=stamp,
                created_at=stamp, payload_hash="legacy-fixture", source="SIMULASI"))
        def retained():
            with db.engine.connect() as connection:
                return {name: connection.exec_driver_sql("SELECT * FROM " + name).all() for name in
                        ("users", "auth_sessions", "plants", "devices", "sensor_readings", "threshold_settings")}
        before = retained()
        self.assertEqual(db.migrate(), 4)
        self.assertEqual(db.migrate(), 4)
        self.assertEqual(retained(), before)
        with db.engine.connect() as connection:
            self.assertEqual(connection.exec_driver_sql("PRAGMA foreign_key_check").all(), [])
            self.assertEqual(connection.exec_driver_sql("SELECT count(*) FROM predictions").scalar_one(), 0)
