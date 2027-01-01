"""Threshold defaults, validation, authorization, migration and current status."""
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
import json
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from phase01_support import ApiCase, V1, reading, temporary_settings
from plantiq_api import inventory, thresholds
from plantiq_api.config import Mode
from plantiq_api.database import Database, utc_text
from plantiq_api.main import create_app
from plantiq_api.models import Reading
from plantiq_api.schemas import DeviceCreate, PlantCreate, ReadingInput


class ThresholdApiTests(ApiCase):
    def setUp(self):
        super().setUp()
        self.auth = self.owner()
        self.plant = self.create_plant(self.auth)
        self.base = V1 + f"/plants/{self.plant['id']}"
        self.url = self.base + "/thresholds"
        self.default = thresholds.DEFAULTS.model_dump()

    def get(self):
        return self.expect(self.client.get(self.url, headers=self.auth), 200)

    def put(self, version=1, **changes):
        return self.client.put(self.url, headers=self.auth, json=dict(self.default, expected_version=version) | changes)

    def test_defaults_noop_reset_and_history_preservation(self):
        initial = self.get()
        self.assertEqual(initial["config_version"], 1)
        self.assertEqual({key: initial[key] for key in self.default}, self.default)
        self.assertEqual(self.get(), initial)
        self.assertEqual(self.expect(self.put(), 200), initial)
        device = self.device(self.auth, self.plant)
        self.expect(self.send(device, reading()), 201)
        history = self.expect(self.client.get(self.base + "/readings", headers=self.auth), 200)
        changed = self.expect(self.put(soil_min_pct=99, temperature_min_c=-12.1, humidity_max_pct=90.2,
                                       light_min_lux=5, light_enabled=True), 200)
        self.assertEqual((changed["config_version"], changed["temperature_min_c"], changed["humidity_max_pct"],
                          changed["light_min_lux"], changed["light_enabled"]), (2, -12.1, 90.2, 0, False))
        self.expect(self.put(soil_min_pct=1), 409)
        stale = self.client.post(self.url + "/reset", headers=self.auth, json={"expected_version": 1})
        self.assertEqual(self.expect(stale, 409)["error"]["code"], "THRESHOLD_VERSION_CONFLICT")
        self.assertEqual(self.get(), changed)
        minimum = self.expect(self.put(version=2, soil_min_pct=1), 200)
        self.assertEqual(minimum["soil_min_pct"], 1)
        reset = self.expect(self.client.post(self.url + "/reset", headers=self.auth, json={"expected_version": 3}), 200)
        self.assertEqual(reset["config_version"], 4)
        self.assertEqual({key: reset[key] for key in self.default}, self.default)
        self.assertEqual(self.expect(self.client.get(self.base + "/readings", headers=self.auth), 200), history)

    def test_invalid_payloads_leave_time_and_version_unchanged(self):
        initial = self.get()
        cases = [
            *({"soil_min_pct": value} for value in (0, 100, -1, 30.1, 30.0, None, True, "30")),
            {"temperature_min_c": -20.1}, {"temperature_max_c": 80.1}, {"temperature_min_c": 20.01},
            {"humidity_min_pct": -0.1}, {"humidity_max_pct": 100.1}, {"humidity_max_pct": 85.11},
            {"light_min_lux": -1}, {"light_max_lux": 65536}, {"light_max_lux": 5.5},
            {"humidity_enabled": 1}, {"light_enabled": "false"}, {"temperature_enabled": None},
            {"expected_version": False}, {"expected_version": 0}, {"expected_version": 2**53},
            {"config_version": 9}, {"plant_id": 19}, {"created_at": "invalid"},
        ]
        cases.extend({field: value} for field, values in (
            ("temperature_max_c", (20, 19)), ("humidity_max_pct", (50, 49)), ("light_min_lux", (30000, 30001)),
        ) for value in values)
        for changes in cases:
            with self.subTest(changes=changes):
                self.expect(self.put(**changes), 422)
        for value in ("NaN", "Infinity", "-Infinity", "1e999"):
            raw = json.dumps(dict(self.default, expected_version=1)).replace('"temperature_min_c": 20.0',
                                                                           '"temperature_min_c": ' + value)
            response = self.client.put(self.url, headers={**self.auth, "Content-Type": "application/json"}, content=raw)
            self.expect(response, 422)
        self.expect(self.client.put(self.url, headers=self.auth, json={"expected_version": 1}), 422)
        self.assertEqual(self.get(), initial)

    def test_authenticated_owner_and_protected_inventory(self):
        outsider = self.owner("outside")
        device = self.device(self.auth, self.plant)
        forged = {"Authorization": "Bearer " + device["device_token"]}
        payload = dict(self.default, expected_version=1)
        for method, path, fields in (("GET", self.url, {}), ("PUT", self.url, {"json": payload}),
                                      ("POST", self.url + "/reset", {"json": {"expected_version": 1}})):
            for headers, status in (({}, 401), (forged, 401), (outsider, 404)):
                self.expect(self.client.request(method, path, headers=headers, **fields), status)
        device_path = V1 + f"/devices/{device['id']}"
        self.expect(self.client.patch(device_path, headers=outsider, json={"device_name": "Blocked"}), 404)
        self.expect(self.client.patch(device_path, headers=self.auth, json={"device_kind": "PHYSICAL"}), 422)
        self.expect(self.client.patch(device_path, headers=self.auth, json={"device_identifier": "other"}), 422)
        self.expect(self.client.patch(self.base, headers=outsider, json={"name": "Blocked"}), 404)
        self.expect(self.client.patch(self.base, headers=self.auth, json={"name": "  "}), 422)
        self.expect(self.client.patch(self.base, headers=self.auth, json={"name": "A" * 101}), 422)
        self.expect(self.client.post(V1 + "/auth/logout", headers=self.auth), 204)
        self.expect(self.client.get(self.url, headers=self.auth), 401)

    def test_current_boundaries_and_quality(self):
        device = self.device(self.auth, self.plant)
        self.expect(self.put(light_enabled=True, light_min_lux=10), 200)
        def latest():
            return self.expect(self.client.get(self.base + "/latest", headers=self.auth), 200)
        self.assertTrue(all(latest()["threshold_status"][field]["status"] == "UNKNOWN" for field in ("soil", "temperature", "humidity")))
        for index, (values, expected) in enumerate([
            ((31, 20, 50, 10), ("ABOVE_THRESHOLD", "WITHIN_RANGE", "WITHIN_RANGE", "DISABLED")),
            ((30, 35, 85, 30000), ("AT_OR_BELOW_THRESHOLD", "WITHIN_RANGE", "WITHIN_RANGE", "DISABLED")),
            ((29, 19.9, 49.9, 0), ("AT_OR_BELOW_THRESHOLD", "BELOW_MINIMUM", "BELOW_MINIMUM", "DISABLED")),
            ((0, 35.1, 85.1, 30001), ("AT_OR_BELOW_THRESHOLD", "ABOVE_MAXIMUM", "ABOVE_MAXIMUM", "DISABLED")),
        ]):
            result = self.expect(self.send(device, reading(sample_id=f"edge-{index}",
                **dict(zip(("soil_moisture_pct", "temperature_c", "humidity_pct", "light_lux"), values)))), 201)
            response = latest()
            self.assertEqual(response["latest_valid"], result)
            self.assertEqual(response["devices"][0]["last_valid_at"], result["timestamp"])
            self.assertEqual(tuple(status["status"] for status in response["threshold_status"].values()), expected)
        invalid = reading(sample_id="bad", quality="INVALID", soil_moisture_pct=None)
        self.expect(self.send(device, invalid), 201)
        self.assertEqual(latest()["latest_valid"], result)
        self.assertEqual(latest()["threshold_status"]["soil"]["status"], "UNKNOWN")
        self.expect(self.put(1, temperature_enabled=False, humidity_enabled=False, light_enabled=False), 200)
        self.assertEqual([latest()["threshold_status"][name]["status"] for name in ("temperature", "humidity", "light")],
                         ["DISABLED"] * 3)
        with self.db.session(write=True) as session:
            session.connection().exec_driver_sql("UPDATE devices SET last_seen_at = ?", ("2001-01-01T00:00:00Z",))
        offline = latest()
        self.assertEqual(offline["devices"][0]["status"], "OFFLINE")
        self.assertEqual(offline["threshold_status"]["soil"]["status"], "UNKNOWN")
        old = reading(sample_id="stale", timestamp=utc_text(datetime.now(UTC) - timedelta(hours=2)))
        self.expect(self.send(device, old), 201)
        self.assertEqual(latest()["latest_received_state"]["freshness"], "STALE")
        self.assertEqual(latest()["threshold_status"]["soil"]["status"], "UNKNOWN")

    def test_concurrent_updates_commit_once(self):
        def update(value):
            return self.put(soil_min_pct=value)
        with ThreadPoolExecutor(2) as workers:
            outcomes = list(workers.map(update, [40, 45]))
        self.assertEqual(sorted(response.status_code for response in outcomes), [200, 409])
        winner = next(response.json() for response in outcomes if response.status_code == 200)
        self.assertEqual(winner["config_version"], 2)
        self.assertEqual(self.get(), winner)

    def test_simulation_and_real_settings_are_separate(self):
        settings = temporary_settings(self.directory, Mode.REAL)
        real_db = Database(settings)
        self.addCleanup(real_db.engine.dispose)
        real_db.migrate()
        user = self.provision("fixture")
        # Identical numeric plant IDs are valid in independent mode databases.
        from phase01_support import PASSWORD
        from plantiq_api.schemas import ProvisionUser
        from plantiq_api.security import provision_user
        owner = provision_user(real_db, ProvisionUser(username="fixture", password=PASSWORD, display_name=user.username))
        real_plant = inventory.create_plant(real_db, owner.id, PlantCreate(name="REAL fixture"))
        self.assertEqual(real_plant.id, self.plant["id"])
        with TestClient(create_app(settings)) as client:
            login = self.expect(client.post(V1 + "/auth/login", json={"username": "fixture", "password": PASSWORD}), 200)
            real_auth = {"Authorization": "Bearer " + login["access_token"]}
            before = self.expect(client.get(self.url, headers=real_auth), 200)
            self.expect(client.get(self.url, headers=self.auth), 401)
            self.expect(self.put(soil_min_pct=40), 200)
            self.assertEqual(self.expect(client.get(self.url, headers=real_auth), 200), before)
            self.expect(self.client.post(self.url + "/reset", headers=self.auth, json={"expected_version": 2}), 200)
            self.assertEqual(self.expect(client.get(self.url, headers=real_auth), 200), before)


class LegacyThresholdMigrationTests(TestCase):
    def test_backfill_constraints_rerun_and_concurrent_initialization(self):
        directory = self.enterContext(TemporaryDirectory())
        settings = temporary_settings(directory)
        db = Database(settings)
        self.addCleanup(db.engine.dispose)
        original = db._migration_sources()
        with patch.object(db, "_migration_sources", return_value=original[:1]):
            self.assertEqual(db.migrate(), 1)
        from phase01_support import PASSWORD
        from plantiq_api.schemas import ProvisionUser
        from plantiq_api.security import provision_user
        owner = provision_user(db, ProvisionUser(username="legacy", password=PASSWORD, display_name="Legacy"))
        plant = inventory.create_plant(db, owner.id, PlantCreate(name="Cabai legacy"))
        device = inventory.create_device(db, settings, owner.id, DeviceCreate(
            plant_id=plant.id, device_identifier="sim-001", device_name="Legacy", device_kind="VIRTUAL"))
        data = ReadingInput.model_validate(reading())
        stamp = utc_text(data.timestamp)
        with db.session(write=True) as session:
            row = data.model_dump(exclude={"device_id", "source", "timestamp"})
            session.add(Reading(**row, device_id=device.id, plant_id=plant.id, device_identifier=data.device_id,
                                source="SIMULASI", timestamp=stamp, received_at=stamp, created_at=stamp,
                                payload_hash="legacy-fixture"))
        def records():
            with db.engine.connect() as conn:
                return {table: conn.exec_driver_sql("SELECT * FROM " + table).all()
                        for table in ("users", "plants", "devices", "sensor_readings")}
        before = records()
        with ThreadPoolExecutor(2) as workers:
            self.assertEqual(list(workers.map(lambda _: db.migrate(), range(2))), [6, 6])
        self.assertEqual(records(), before)
        config = thresholds.get(db, owner.id, plant.id)
        self.assertEqual(config.model_dump(include=set(thresholds.DEFAULTS.model_dump())), thresholds.DEFAULTS.model_dump())
        with ThreadPoolExecutor(4) as workers:
            plants = list(workers.map(lambda i: inventory.create_plant(db, owner.id, PlantCreate(name=f"New {i}")), range(4)))
        with db.engine.connect() as conn:
            self.assertEqual(conn.exec_driver_sql("SELECT count(*) FROM threshold_settings").scalar_one(), 5)
        for new in plants:
            self.assertEqual(thresholds.get(db, owner.id, new.id).config_version, 1)
        date = utc_text(datetime.now(UTC))
        for target in (plant.id, 999999):
            with self.assertRaises(IntegrityError), db.engine.begin() as conn:
                conn.exec_driver_sql("INSERT INTO threshold_settings (plant_id,created_at,updated_at) VALUES (?,?,?)",
                                     (target, date, date))
        with self.assertRaises(IntegrityError), db.engine.begin() as conn:
            conn.exec_driver_sql("UPDATE threshold_settings SET soil_min_pct=49 WHERE plant_id=?", (plant.id,))
            conn.exec_driver_sql("UPDATE threshold_settings SET soil_min_pct=0 WHERE plant_id=?", (plant.id,))
        self.assertEqual(thresholds.get(db, owner.id, plant.id), config)
