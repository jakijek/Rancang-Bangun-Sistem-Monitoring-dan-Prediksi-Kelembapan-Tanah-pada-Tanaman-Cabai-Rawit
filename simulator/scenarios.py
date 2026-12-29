"""Sensor profiles and deliberately isolated protocol fixtures."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Sensors:
    soil_moisture_pct: float = 62
    temperature_c: float = 27.4
    humidity_pct: float = 74
    light_lux: float = 9800


@dataclass(frozen=True)
class Probe:
    """Optional payload change and the outcome this fixture expects."""

    field: str | None = None
    value: object = None
    status: int | None = None
    code: str | None = None
    omit_field: bool = False


@dataclass(frozen=True)
class Scenario:
    description: str
    points: tuple[Sensors, ...] = (Sensors(),)
    pause: str | None = None
    probes: tuple[Probe, ...] = (Probe(),)
    invalid_quality: bool = False

    def values_at(self, sequence: int) -> Sensors:
        if sequence < 1:
            raise ValueError("Sample sequence must start at one.")
        return self.points[min(sequence - 1, len(self.points) - 1)]


def soil_curve(*values: float) -> tuple[Sensors, ...]:
    return tuple(replace(Sensors(), soil_moisture_pct=value) for value in values)


def reject(field: str, value: object, *, status: int = 422, code: str = "VALIDATION_ERROR",
           omit_field: bool = False) -> Scenario:
    return Scenario(f"Inject {field} fault and expect HTTP {status}.",
                    probes=(Probe(field, value, status, code, omit_field),))


SCENARIOS = {
    "normal": Scenario("Four valid baseline measurements."),
    "drying": Scenario("Gradual drying profile.", soil_curve(45, 42, 38, 35, 32, 29)),
    "early-warning-profile": Scenario("Soil trend fixture for later warning tests.", soil_curve(35, 33, 31, 28)),
    "low-moisture": Scenario("Low relative soil moisture.", (Sensors(24, 33.5, 54, 21000),)),
    "wet-soil": Scenario("Wet soil profile.", (Sensors(82, 25.8, 82, 3400),)),
    "high-temperature": Scenario("Air temperature around 40 C.", (Sensors(temperature_c=40),)),
    "low-temperature": Scenario("Air temperature around 15 C.", (Sensors(temperature_c=15),)),
    "low-humidity": Scenario("Air humidity around 35% RH.", (Sensors(humidity_pct=35),)),
    "high-humidity": Scenario("Air humidity around 95% RH.", (Sensors(humidity_pct=95),)),
    "low-light": Scenario("Light near darkness, including zero.", (Sensors(light_lux=0), Sensors(light_lux=5))),
    "high-light": Scenario("Light around 50000 lux.", (Sensors(light_lux=50000),)),
    "offline-reconnect": Scenario("Pause after the first accepted sample, then resume.", pause="after-first"),
    "before-watering": Scenario("Soil baseline for a downstream watering test.", soil_curve(35)),
    "waiting-for-next-sample": Scenario("Delay before publishing the first sample.", soil_curve(35), pause="before-first"),
    "watering-recovery": Scenario("Rising soil values for later verification tests.", soil_curve(35, 39, 46, 52, 55)),
    "watering-still-low": Scenario("Soil stays low after a modeled change.", soil_curve(24, 25, 26, 27)),
    "structured-invalid": Scenario("Admissible INVALID reading with a missing soil value.", invalid_quality=True),
    "duplicate": Scenario("Publish, then replay identical sample bytes.", probes=(Probe(), Probe(status=200))),
    "conflicting-duplicate": Scenario("Publish, then change soil while retaining the same sample ID.",
                                      probes=(Probe(), Probe("soil_moisture_pct", 10, 409, "SAMPLE_CONFLICT"))),
    "invalid-soil": reject("soil_moisture_pct", 101),
    "invalid-rh": reject("humidity_pct", 101),
    "negative-lux": reject("light_lux", -1),
    "missing-field": reject("temperature_c", None, omit_field=True),
    "invalid-timestamp": reject("timestamp", "not-a-timestamp"),
    "wrong-device": reject("device_id", None, status=403, code="DEVICE_ID_MISMATCH"),
    "source-spoofing": reject("source", "REAL", status=403, code="SOURCE_MISMATCH"),
}
