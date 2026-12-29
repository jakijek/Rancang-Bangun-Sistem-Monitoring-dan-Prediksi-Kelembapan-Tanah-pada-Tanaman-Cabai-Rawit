"""Test-only clock and process configuration for the simulator."""
from datetime import UTC, datetime, timedelta

from phase01_support import V1
from plantiq_api.security import issue_token
from simulator.config import Config

DEVICE = "virtual-fixture"
TOKEN = issue_token()
CAPABILITIES = {"mode": "SIMULATION", "source": "SIMULASI", "device_kind": "VIRTUAL", "device_identifier": DEVICE}


class FakeClock:
    def __init__(self):
        self.wall = datetime(2026, 12, 29, 10, tzinfo=UTC)
        self.elapsed = 0.0
        self.sleeps = []

    def now(self):
        return self.wall + timedelta(seconds=self.elapsed)

    def monotonic(self):
        return self.elapsed

    def sleep(self, seconds):
        if seconds < 0:
            raise AssertionError("negative sleep")
        self.sleeps.append(seconds)
        self.elapsed += seconds


def settings(**overrides):
    return Config.load(overrides, {"SIMULATOR_DEVICE_ID": DEVICE, "SIMULATOR_DEVICE_TOKEN": TOKEN})
