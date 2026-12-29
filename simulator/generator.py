"""Generate a valid Phase 01 wire payload and explicit probe variants."""
from dataclasses import dataclass
from datetime import datetime
import json
from math import isfinite
from random import Random
from uuid import uuid4

from .clock import utc_stamp
from .config import Config
from .scenarios import Probe, SCENARIOS, Sensors

CALIBRATION_VERSION = "sim-v1"


@dataclass(frozen=True)
class Sample:
    sequence: int
    sample_id: str
    timestamp: str
    body: bytes


def encode(payload: dict) -> bytes:
    return json.dumps(payload, separators=(",", ":"), allow_nan=False).encode("utf-8")


def clamp(value: float, lower: float, upper: float, places: int) -> float:
    if not isfinite(value):
        raise ValueError("Generated sensor values must be finite.")
    return round(min(upper, max(lower, value)), places)


class Generator:
    def __init__(self, config: Config, session_id: str | None = None):
        self.config = config
        self.scenario = SCENARIOS[config.scenario]
        self.session_id = session_id if session_id is not None else f"run-{uuid4().hex}"
        self.random = Random(config.seed)

    def _measure(self, values: Sensors) -> dict:
        noise = self.config.noise
        soil = clamp(values.soil_moisture_pct + self.random.uniform(-1, 1) * noise, 0, 100, 2)
        temperature = clamp(values.temperature_c + self.random.uniform(-0.5, 0.5) * noise, -40, 125, 2)
        humidity = clamp(values.humidity_pct + self.random.uniform(-1, 1) * noise, 0, 100, 2)
        lux = clamp(values.light_lux * (1 + self.random.uniform(-0.01, 0.01) * noise), 0, 1_000_000, 1)
        if self.config.scenario == "low-light":
            lux = min(lux, 5.0)
        return {
            "soil_adc": round((100 - soil) * 4095 / 100), "soil_moisture_pct": soil,
            "temperature_c": temperature, "humidity_pct": humidity, "light_lux": lux,
        }

    def sample(self, sequence: int, measured_at: datetime) -> Sample:
        sample_id = f"{self.config.device_id}:{self.session_id}:{sequence:06d}"
        timestamp = utc_stamp(measured_at)
        values = self._measure(self.scenario.values_at(sequence))
        if self.scenario.invalid_quality:
            values.update(soil_moisture_pct=None, soil_adc=None)
        body = encode({
            "sample_id": sample_id, "device_id": self.config.device_id, "timestamp": timestamp, **values,
            "quality": "INVALID" if self.scenario.invalid_quality else "VALID",
            "source": "SIMULASI", "calibration_version": CALIBRATION_VERSION,
            "session_id": self.session_id, "scenario_id": self.config.scenario,
        })
        return Sample(sequence, sample_id, timestamp, body)


def probe_payload(sample: Sample, probe: Probe) -> bytes:
    if probe.field is None:
        return sample.body
    payload = json.loads(sample.body)
    if probe.omit_field:
        del payload[probe.field]
    elif probe.field == "device_id":
        identifier = "unbound-fixture-a"
        payload["device_id"] = identifier if payload["device_id"] != identifier else "unbound-fixture-b"
    else:
        payload[probe.field] = probe.value
    return encode(payload)
