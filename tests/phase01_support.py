"""Test fixtures that allocate only temporary PlantIQ databases."""
from contextlib import ExitStack
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from unittest import TestCase

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "backend"))

from plantiq_api.config import Mode, Settings
from plantiq_api.database import Database, utc_text
from plantiq_api.main import create_app
from plantiq_api.schemas import ProvisionUser
from plantiq_api.security import issue_token, provision_user

V1 = "/api/v1"
PASSWORD = issue_token()


def temporary_settings(directory: str | Path, mode: Mode = Mode.SIMULATION, **kwargs) -> Settings:
    path = Path(directory) / f"{mode.value.lower()}.sqlite3"
    if mode is Mode.REAL:
        kwargs.setdefault("app_secret", issue_token())
    return Settings(app_env="test", app_mode=mode, database_url=f"sqlite:///{path.as_posix()}", **kwargs)


def reading(device_id="sim-001", sample_id="sample-001", **kwargs) -> dict:
    return {
        "device_id": device_id, "sample_id": sample_id, "timestamp": utc_text(datetime.now(UTC)),
        "soil_adc": 1500, "soil_moisture_pct": 35, "temperature_c": 31.2,
        "humidity_pct": 65, "light_lux": 16500, "quality": "valid", "calibration_version": "fixture-v1",
        **kwargs,
    }


class ApiCase(TestCase):
    settings_overrides: dict = {}

    def setUp(self):
        self.stack = self.enterContext(ExitStack())
        self.directory = self.stack.enter_context(TemporaryDirectory(prefix="plantiq-test-"))
        self.settings = temporary_settings(self.directory, **self.settings_overrides)
        self.db = Database(self.settings)
        self.stack.callback(self.db.engine.dispose)
        self.db.migrate()
        self.client = self.stack.enter_context(TestClient(create_app(self.settings)))

    def expect(self, response, expected):
        self.assertEqual(response.status_code, expected)
        return response.json() if expected != 204 else None

    def provision(self, username):
        return provision_user(self.db, ProvisionUser(username=username, password=PASSWORD, display_name=username))

    def login(self, username):
        response = self.client.post(V1 + "/auth/login", json={"username": username, "password": PASSWORD})
        data = self.expect(response, 200)
        return {"Authorization": f"Bearer {data['access_token']}"}

    def owner(self, username="owner"):
        self.provision(username)
        return self.login(username)

    def create_plant(self, owner, name="Cabai"):
        return self.expect(self.client.post(V1 + "/plants", headers=owner, json={"name": name}), 201)

    def device(self, owner, plant, name="sim-001", kind="VIRTUAL"):
        return self.expect(self.client.post(V1 + "/devices", headers=owner, json={
            "plant_id": plant["id"], "device_identifier": name, "device_name": name, "device_kind": kind,
        }), 201)

    def send(self, device, payload):
        return self.client.post(V1 + "/readings", json=payload, headers={"X-Device-Token": device["device_token"]})
