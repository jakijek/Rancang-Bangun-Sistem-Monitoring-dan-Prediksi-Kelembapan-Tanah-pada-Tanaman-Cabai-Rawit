"""Numerical provider interface. Thresholds and alert state are evaluated separately."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import Mode, Settings
from .database import utc_text
from .decision_models import Prediction
from .models import Reading


HORIZON = 30


@dataclass(frozen=True)
class Estimate:
    value: float | None
    reason: str | None = None


class PredictionProvider(Protocol):
    name: str
    version: str

    def forecast(self, sample: Reading, previous: list[Reading]) -> Estimate: ...


class SimulationProvider:
    name = "SIMULATION"
    version = "2"

    def forecast(self, sample: Reading, previous: list[Reading]) -> Estimate:
        current = sample.soil_moisture_pct
        if current is None or sample.quality != "VALID":
            return Estimate(None, "INVALID_READING")
        correction = -2.0
        if sample.scenario_id == "early-warning-profile":
            correction = -7.0
        elif sample.scenario_id == "drying":
            correction = -6.0
        elif sample.scenario_id in {"wet-soil", "watering-recovery"}:
            correction = -1.0
        elif previous:
            first = previous[-1]
            seconds = (datetime.fromisoformat(sample.timestamp) - datetime.fromisoformat(first.timestamp)).total_seconds()
            if seconds >= 60 and first.soil_moisture_pct is not None:
                correction = max(-12.0, min(8.0, (current - first.soil_moisture_pct) * HORIZON * 60 / seconds))
        # Bounded simulation inputs. These coefficients are not calibrated on real data.
        temperature = sample.temperature_c
        humidity = sample.humidity_pct
        heat = min(2.0, max(0.0, (temperature - 32.0) * 0.2)) if temperature is not None else 0.0
        dryness = min(2.0, max(0.0, (55.0 - humidity) * 0.1)) if humidity is not None else 0.0
        return Estimate(round(max(0.0, min(100.0, current + correction - heat - dryness)), 2))


class UnavailableModel:
    name = "REAL_MODEL"
    version = "unavailable-1"

    def forecast(self, sample: Reading, previous: list[Reading]) -> Estimate:
        return Estimate(None, "REAL_MODEL_UNAVAILABLE")


def provider(settings: Settings) -> PredictionProvider:
    if settings.app_mode is Mode.SIMULATION and settings.prediction_provider != "REAL_MODEL":
        return SimulationProvider()
    return UnavailableModel()


def related(session: Session, settings: Settings, sample: Reading | None) -> Prediction | None:
    if sample is None:
        return None
    engine = provider(settings)
    versions = (engine.version, "1") if isinstance(engine, SimulationProvider) else (engine.version,)
    return session.scalar(select(Prediction).where(Prediction.source_reading_id == sample.id,
        Prediction.model_provider == engine.name, Prediction.provider_version.in_(versions),
        Prediction.forecast_horizon_minutes == HORIZON)
        .order_by((Prediction.provider_version == engine.version).desc()).limit(1))


def generate(session: Session, settings: Settings, sample: Reading, now: datetime) -> Prediction:
    existing = related(session, settings, sample)
    if existing is not None:
        return existing
    engine = provider(settings)
    previous = []
    if engine.name == "SIMULATION":
        previous = list(session.scalars(select(Reading).where(Reading.plant_id == sample.plant_id,
            Reading.device_id == sample.device_id, Reading.source == sample.source,
            Reading.session_id == sample.session_id, Reading.quality == "VALID",
            Reading.timestamp < sample.timestamp,
        ).order_by(Reading.timestamp.desc(), Reading.id.desc()).limit(3)))
    result = engine.forecast(sample, previous)
    if result.value is not None and not 0 <= result.value <= 100:
        raise ValueError("Provider returned an out-of-range estimate")
    record = Prediction(
        plant_id=sample.plant_id, device_id=sample.device_id, source_reading_id=sample.id,
        model_provider=engine.name, provider_version=engine.version, forecast_horizon_minutes=HORIZON,
        source_timestamp=sample.timestamp,
        target_timestamp=utc_text(datetime.fromisoformat(sample.timestamp) + timedelta(minutes=HORIZON)),
        predicted_soil_moisture_pct=result.value, prediction_status="AVAILABLE" if result.value is not None else "UNAVAILABLE",
        source=sample.source, generated_at=utc_text(now), unavailable_reason=result.reason,
    )
    session.add(record)
    session.flush()
    return record
