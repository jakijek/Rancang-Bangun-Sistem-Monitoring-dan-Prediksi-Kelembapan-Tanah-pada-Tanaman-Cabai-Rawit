"""Per-plant thresholds shared by the settings API and current telemetry."""
from datetime import UTC, datetime
from math import isfinite

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from .config import Settings
from .database import Database, utc_text
from .errors import ApiError
from .inventory import owned_plant
from .models import Reading, ThresholdSetting
from .threshold_schemas import EnvironmentalStatus, SensorThresholds, SoilStatus, ThresholdValues, ThresholdView


# Keep in sync with migration 0002. Tests compare backfill, trigger and reset.
DEFAULTS = ThresholdValues(
    soil_min_pct=30, temperature_min_c=20, temperature_max_c=35, temperature_enabled=True,
    humidity_min_pct=50, humidity_max_pct=85, humidity_enabled=True,
    light_min_lux=0, light_max_lux=30000, light_enabled=False,
)


def configuration(session: Session, plant_id: int) -> ThresholdSetting:
    return session.scalars(select(ThresholdSetting).where(ThresholdSetting.plant_id == plant_id)).one()


def get(db: Database, owner_id: int, plant_id: int) -> ThresholdView:
    with db.session() as session:
        owned_plant(session, owner_id, plant_id)
        return ThresholdView.model_validate(configuration(session, plant_id))


def save(db: Database, owner_id: int, plant_id: int,
         expected_version: int, values: ThresholdValues, settings: Settings | None = None) -> ThresholdView:
    with db.session(write=True) as session:
        plant = owned_plant(session, owner_id, plant_id, active=True)
        current = configuration(session, plant_id)
        if current.config_version != expected_version:
            raise ApiError(409, "THRESHOLD_VERSION_CONFLICT", "Threshold settings changed. Load the latest configuration.")
        changes = values.model_dump(include={field for field in ThresholdValues.model_fields if not field.startswith("light_")})
        if any(getattr(current, field) != value for field, value in changes.items()):
            result = session.execute(update(ThresholdSetting).where(
                ThresholdSetting.plant_id == plant_id, ThresholdSetting.config_version == expected_version,
            ).values(**changes, config_version=expected_version + 1, updated_at=utc_text(datetime.now(UTC))))
            if result.rowcount != 1:
                raise ApiError(409, "THRESHOLD_VERSION_CONFLICT", "Threshold settings changed. Load the latest configuration.")
            session.refresh(current)
            if settings is not None:
                from .decisions import settings_changed
                settings_changed(session, settings, plant, current)
        return ThresholdView.model_validate(current)


def evaluate(config: ThresholdSetting, reading: Reading | None) -> SensorThresholds:
    def value(field: str) -> float | None:
        number = getattr(reading, field) if reading and reading.quality == "VALID" else None
        return number if number is not None and isfinite(number) else None

    def environment(field: str, minimum: float, maximum: float, enabled: bool) -> EnvironmentalStatus:
        measured = value(field)
        status = "DISABLED"
        if enabled:
            if measured is None:
                status = "UNKNOWN"
            elif measured < minimum:
                status = "BELOW_MINIMUM"
            elif measured > maximum:
                status = "ABOVE_MAXIMUM"
            else:
                status = "WITHIN_RANGE"
        return EnvironmentalStatus(value=measured, minimum=minimum, maximum=maximum, enabled=enabled, status=status)

    soil = value("soil_moisture_pct")
    soil_status = "UNKNOWN" if soil is None else "AT_OR_BELOW_THRESHOLD" if soil <= config.soil_min_pct else "ABOVE_THRESHOLD"
    return SensorThresholds(
        soil=SoilStatus(value=soil, minimum=config.soil_min_pct, status=soil_status),
        temperature=environment("temperature_c", config.temperature_min_c, config.temperature_max_c, config.temperature_enabled),
        humidity=environment("humidity_pct", config.humidity_min_pct, config.humidity_max_pct, config.humidity_enabled),
        light=EnvironmentalStatus(value=None, minimum=config.light_min_lux, maximum=config.light_max_lux, enabled=False, status="DISABLED"),
    )
