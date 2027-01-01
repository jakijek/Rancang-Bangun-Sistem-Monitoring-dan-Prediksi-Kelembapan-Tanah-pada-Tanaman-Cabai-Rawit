from datetime import UTC, datetime, timedelta
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from phase01_support import ApiCase, V1, reading, temporary_settings
from plantiq_api.database import Database, utc_text
from plantiq_api.main import create_app
from plantiq_api.prediction import SimulationProvider


class TwoSensorCompatibility(ApiCase):
    def test_statistics_only_include_valid_active_measurements_in_scope(self):
        owner = self.owner()
        plant = self.create_plant(owner)
        device = self.device(owner, plant)
        url = V1 + f"/plants/{plant['id']}/readings/statistics"
        self.assertEqual(self.expect(self.client.get(url, headers=owner), 200)["valid_count"], 0)
        for sample in (reading(sample_id="legacy-stats", soil_moisture_pct=40),
                       reading(sample_id="active-stats", soil_moisture_pct=60),
                       reading(sample_id="invalid-stats", soil_moisture_pct=10, quality="INVALID")):
            if sample["sample_id"] != "legacy-stats":
                del sample["light_lux"]
            self.expect(self.send(device, sample), 201)
        stats = self.expect(self.client.get(url, headers=owner, params={"device_id": device["id"]}), 200)
        self.assertEqual((stats["source"], stats["valid_count"]), ("SIMULASI", 2))
        self.assertEqual(stats["soil_moisture_pct"], {"minimum": 40, "maximum": 60, "average": 50})
        self.assertEqual(set(stats), {"source", "valid_count", "soil_moisture_pct", "temperature_c", "humidity_pct"})
        empty = self.expect(self.client.get(url, headers=owner, params={"end": "2000-01-01T00:00:00Z"}), 200)
        self.assertEqual(empty["soil_moisture_pct"], {"minimum": None, "maximum": None, "average": None})
        self.expect(self.client.get(url, headers=self.owner("stats-outsider")), 404)
        self.expect(self.client.get(url, headers=owner,
            params={"start": "2001-01-01T00:00:00Z", "end": "2000-01-01T00:00:00Z"}), 422)

    def test_upgrade_0005_preserves_lux_and_forecast_ids_and_accepts_three_measurements(self):
        owner = self.owner()
        plant = self.create_plant(owner)
        device = self.device(owner, plant)
        legacy = reading(soil_moisture_pct=26, light_lux=733)
        with TemporaryDirectory() as directory:
            settings = temporary_settings(directory, android_push_enabled=True, android_push_allow_simulation=True)
            db = Database(settings)
            migrations = db._migration_sources()
            try:
                with (
                    patch.object(Database, "_migration_sources", return_value=migrations[:5]),
                    patch.object(SimulationProvider, "version", "1"),
                ):
                    self.assertEqual(db.migrate(), 5)
                    from plantiq_api.inventory import create_device, create_plant
                    from plantiq_api.schemas import DeviceCreate, PlantCreate, ProvisionUser
                    from plantiq_api.security import issue_token, provision_user
                    credential = issue_token()
                    legacy_owner = provision_user(db, ProvisionUser(username="legacy", display_name="Legacy", password=credential))
                    legacy_plant = create_plant(db, legacy_owner.id, PlantCreate(name=plant["name"]))
                    legacy_device = create_device(db, settings, legacy_owner.id, DeviceCreate(plant_id=legacy_plant.id,
                        device_identifier=device["device_identifier"], device_name="Legacy ESP32", device_kind="VIRTUAL"))
                    installation_id = str(uuid4())
                    with TestClient(create_app(settings)) as client:
                        login = self.expect(client.post(V1 + "/auth/login",
                            json={"username": "legacy", "password": credential}), 200)
                        account_auth = {"Authorization": f"Bearer {login['access_token']}"}
                        self.expect(client.post(V1 + "/mobile/installations/register", headers=account_auth, json={
                            "installation_id": installation_id, "push_token": f"ExpoPushToken[{issue_token()}]",
                            "enabled": True, "simulation_opt_in": True,
                        }), 200)
                        initial = self.expect(client.post(V1 + "/readings", json=legacy,
                            headers={"X-Device-Token": legacy_device.device_token}), 201)
                with db.engine.begin() as conn:
                    alert_id = conn.exec_driver_sql(
                        "INSERT INTO alert_episodes (plant_id, parameter, severity, opened_at, source) "
                        "VALUES (?, 'light', 'WARNING', ?, 'SIMULASI')",
                        (legacy_plant.id, legacy["timestamp"]),
                    ).lastrowid
                    event_id = conn.exec_driver_sql(
                        "INSERT INTO notification_events "
                        "(event_key, episode_id, plant_id, parameter, event_type, severity, threshold_snapshot, "
                        "config_version, reading_id, message, source, created_at) "
                        "VALUES ('historical-light', ?, ?, 'light', 'ABOVE_MAXIMUM', 'WARNING', '{}', "
                        "1, ?, 'Historical light alert', 'SIMULASI', ?)",
                        (alert_id, legacy_plant.id, initial["id"], legacy["timestamp"]),
                    ).lastrowid
                    conn.exec_driver_sql(
                        "INSERT INTO delivery_outbox (event_id, channel, recipient_reference, delivery_status, "
                        "delivery_scope, created_at, updated_at) "
                        "VALUES (?, 'TELEGRAM', ?, 'PENDING', 'SIMULATION_ONLY', ?, ?)",
                        (event_id, legacy_owner.id, legacy["timestamp"], legacy["timestamp"]),
                    )
                with db.engine.connect() as conn:
                    prior = conn.exec_driver_sql("SELECT id, source_reading_id FROM predictions").all()
                    self.assertTrue(prior)
                self.assertEqual(db.migrate(), 6)
                self.assertEqual(db.migrate(), 6)
                with db.engine.connect() as conn:
                    self.assertEqual(conn.exec_driver_sql("SELECT id, source_reading_id FROM predictions").all(), prior)
                    self.assertEqual(conn.exec_driver_sql("PRAGMA foreign_key_check").all(), [])
                    self.assertEqual(conn.exec_driver_sql("PRAGMA integrity_check").scalar(), "ok")
                    self.assertEqual(conn.exec_driver_sql(
                        "SELECT resolution_reason FROM alert_episodes WHERE id=?", (alert_id,)
                    ).scalar(), "PARAMETER_RETIRED")
                    self.assertEqual(conn.exec_driver_sql(
                        "SELECT delivery_status FROM delivery_outbox WHERE event_id=?", (event_id,)
                    ).scalar(), "DISABLED")
                    self.assertEqual(conn.exec_driver_sql(
                        "SELECT event_type FROM notification_events WHERE parameter='light'"
                    ).scalars().all(), ["ABOVE_MAXIMUM"])
                with TestClient(create_app(settings)) as client:
                    headers = {"X-Device-Token": legacy_device.device_token}
                    self.assertEqual(self.expect(client.post(V1 + "/readings", json=legacy, headers=headers), 200), initial)
                    installation = self.expect(client.get(V1 + f"/mobile/installations/{installation_id}",
                        headers=account_auth), 200)
                    self.assertTrue(installation["registered"])
                    self.assertTrue(installation["session_current"])
                    old = self.expect(client.get(V1 + f"/plants/{legacy_plant.id}/predictions",
                        headers=account_auth), 200)
                    self.assertEqual(old["prediction"]["provider_version"], "1")
                    fresh = reading(sample_id="without-light")
                    del fresh["light_lux"]
                    saved = self.expect(client.post(V1 + "/readings", json=fresh, headers=headers), 201)
                    self.assertIsNone(saved["light_lux"])
                    self.expect(client.post(V1 + "/readings", json=fresh, headers=headers), 200)
            finally:
                db.engine.dispose()

    def test_three_sensor_prediction_fixture_uses_only_causal_data(self):
        owner = self.owner()
        plant = self.create_plant(owner)
        device = self.device(owner, plant)
        url = V1 + f"/plants/{plant['id']}/predictions"
        now = datetime.now(UTC)
        cases = [(46, 42, 38, "NORMAL", 27, 65), (42, 34, 26, "EARLY_WARNING", 27, 65),
                 (28, 25, 22, "LOW_MOISTURE", 27, 65), (46, 42, 34, "NORMAL", 42, 35),
                 (50, 45, 40, "NORMAL", 27, 65)]
        for index, (previous, current, forecast, status, temperature, humidity) in enumerate(cases):
            measurement = now + timedelta(seconds=index)
            for phase, soil, timestamp in (("prior", previous, measurement - timedelta(minutes=30)),
                    ("current", current, measurement)):
                sample = reading(sample_id=f"forecast-{index}-{phase}", session_id=f"fixture-{index}",
                    scenario_id="normal", timestamp=utc_text(timestamp), soil_moisture_pct=soil,
                    temperature_c=temperature, humidity_pct=humidity)
                del sample["light_lux"]
                self.expect(self.send(device, sample), 201)
            result = self.expect(self.client.get(url, headers=owner), 200)
            self.assertEqual(result["recommendation"]["status"], status)
            self.assertEqual(result["prediction"]["predicted_soil_moisture_pct"], forecast)
            self.assertEqual(result["prediction"]["provider_version"], "2")
            self.assertEqual(result["prediction"]["source_timestamp"], utc_text(measurement))
            self.assertEqual(result["prediction"]["target_timestamp"], utc_text(measurement + timedelta(minutes=30)))
