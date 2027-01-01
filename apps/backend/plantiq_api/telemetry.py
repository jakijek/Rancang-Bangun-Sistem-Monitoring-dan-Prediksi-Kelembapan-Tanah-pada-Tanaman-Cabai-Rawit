"""Idempotent ingest and owner-scoped queries for sensor readings."""
from datetime import UTC, datetime, timedelta
import hashlib
import json

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .config import Mode, Settings
from .decisions import process_new_sample
from .database import Database, utc_text
from .errors import ApiError
from .inventory import owned_device, owned_plant
from .models import Device, Plant, Reading, User
from .schemas import (
    DeviceCapabilities, DeviceState, HistoryView, LatestView, MetricStatistics, ReadingInput, ReadingState,
    ReadingView, StatisticsView,
)
from .security import TOKEN_PATTERN, token_hash
from .thresholds import configuration, evaluate

MAX_FUTURE_SKEW_SECONDS = 120


def authenticated_device(session: Session, settings: Settings, token: str | None) -> Device:
    unauthorized = ApiError(401, "DEVICE_AUTH_REQUIRED", "Valid device authentication is required.")
    if token is None or not TOKEN_PATTERN.fullmatch(token):
        raise unauthorized
    device = session.scalar(select(Device).join(Plant, Plant.id == Device.plant_id)
                            .join(User, User.id == Device.owner_id).where(
        Device.credential_hash == token_hash(settings, token, "device"),
        Device.is_active.is_(True), Plant.is_active.is_(True), User.is_active.is_(True),
    ))
    if device is None:
        raise unauthorized
    return device


def capabilities(db: Database, settings: Settings, token: str | None) -> DeviceCapabilities:
    with db.session() as session:
        device = authenticated_device(session, settings, token)
        if device.device_kind != settings.app_mode.device_kind:
            raise ApiError(403, "SOURCE_MISMATCH", "Telemetry source does not match this instance.")
        return DeviceCapabilities(
            mode=settings.app_mode.value, source=settings.app_mode.source,
            device_identifier=device.device_identifier, device_kind=device.device_kind,
        )


def ingest(db: Database, settings: Settings, token: str | None, payload: ReadingInput) -> tuple[ReadingView, bool]:
    with db.session(write=True) as session:
        device = authenticated_device(session, settings, token)
        if device.device_identifier != payload.device_id:
            raise ApiError(403, "DEVICE_ID_MISMATCH", "Device identity does not match its credential.")
        source = settings.app_mode.source
        if (device.device_kind != settings.app_mode.device_kind
                or (payload.source is not None and payload.source != source)):
            raise ApiError(403, "SOURCE_MISMATCH", "Telemetry source does not match this instance.")
        if settings.app_mode is Mode.REAL:
            if payload.session_id is not None or payload.scenario_id is not None:
                raise ApiError(422, "REAL_SCENARIO_FIELDS", "Scenario metadata is only available in simulation.")
            if payload.quality == "VALID" and (payload.soil_adc is None or payload.calibration_version is None):
                raise ApiError(422, "CALIBRATION_REQUIRED", "Valid physical readings require ADC and calibration version.")

        now = datetime.now(UTC)
        if payload.timestamp > now + timedelta(seconds=MAX_FUTURE_SKEW_SECONDS):
            raise ApiError(422, "TIMESTAMP_IN_FUTURE", "Measurement time exceeds the allowed future skew.")
        received = utc_text(now)
        values = payload.model_dump(exclude={"device_id", "source", "timestamp"})
        values["timestamp"] = utc_text(payload.timestamp)
        # Normalize signed numeric zero without replacing null.
        values = {key: (0.0 if isinstance(value, float) and value == 0 else value) for key, value in values.items()}
        fingerprint = hashlib.sha256(json.dumps(values, sort_keys=True, allow_nan=False).encode()).hexdigest()
        reading = session.scalar(select(Reading).where(
            Reading.device_id == device.id, Reading.sample_id == payload.sample_id,
        ))
        created = reading is None
        if reading is None:
            reading = Reading(
                **values, device_id=device.id, device_identifier=device.device_identifier, plant_id=device.plant_id,
                received_at=received, source=source, payload_hash=fingerprint, created_at=received,
            )
            session.add(reading)
            session.flush()
        elif reading.payload_hash != fingerprint:
            raise ApiError(409, "SAMPLE_CONFLICT", "This device has already used the sample ID for different telemetry.")
        device.last_seen_at = max(received, device.last_seen_at or received)
        if created and reading.quality == "VALID":
            process_new_sample(session, settings, reading, now)
        return reading_view(reading), created


def reading_view(reading: Reading) -> ReadingView:
    return ReadingView(
        id=reading.id, sample_id=reading.sample_id, device_id=reading.device_identifier, plant_id=reading.plant_id,
        timestamp=reading.timestamp, received_at=reading.received_at, soil_adc=reading.soil_adc,
        soil_moisture_pct=reading.soil_moisture_pct, temperature_c=reading.temperature_c,
        humidity_pct=reading.humidity_pct, light_lux=reading.light_lux, quality=reading.quality,
        source=reading.source, calibration_version=reading.calibration_version, session_id=reading.session_id,
        scenario_id=reading.scenario_id, created_at=reading.created_at,
    )


def age_of(timestamp: str, now: datetime) -> float:
    return max(0.0, (now - datetime.fromisoformat(timestamp)).total_seconds())


def reading_state(reading: Reading | None, now: datetime, cutoff: int) -> ReadingState:
    if reading is None:
        return ReadingState(quality=None, age_seconds=None, freshness="NO_DATA")
    age = age_of(reading.timestamp, now)
    return ReadingState(quality=reading.quality, age_seconds=age, freshness="STALE" if age > cutoff else "FRESH")


def device_state(device: Device, now: datetime, cutoff: int, last_valid_at: str | None) -> DeviceState:
    if not device.is_active:
        status = "INACTIVE"
    elif device.last_seen_at is None:
        status = "NEVER_SEEN"
    elif age_of(device.last_seen_at, now) > cutoff:
        status = "OFFLINE"
    else:
        status = "ONLINE"
    return DeviceState(device_id=device.device_identifier, last_seen_at=device.last_seen_at,
                       last_valid_at=last_valid_at, status=status)


def monitoring_scope(session: Session, owner_id: int, plant_id: int, device_id: int | None):
    owned_plant(session, owner_id, plant_id)
    if device_id is not None and owned_device(session, owner_id, device_id).plant_id != plant_id:
        raise ApiError(404, "NOT_FOUND", "Device not found for this plant.")
    readings = select(Reading).where(Reading.plant_id == plant_id)
    return readings if device_id is None else readings.where(Reading.device_id == device_id)


def latest(db: Database, settings: Settings, owner_id: int, plant_id: int,
           device_id: int | None = None) -> LatestView:
    with db.session() as session:
        session.connection().exec_driver_sql("BEGIN")
        query = monitoring_scope(session, owner_id, plant_id, device_id)
        received = session.scalar(query.order_by(Reading.received_at.desc(), Reading.id.desc()).limit(1))
        valid = session.scalar(query.where(Reading.quality == "VALID")
                               .order_by(Reading.timestamp.desc(), Reading.id.desc()).limit(1))
        last_valid_at = select(Reading.timestamp).where(
            Reading.device_id == Device.id, Reading.plant_id == plant_id, Reading.quality == "VALID",
        ).order_by(Reading.timestamp.desc(), Reading.id.desc()).limit(1).correlate(Device).scalar_subquery()
        devices_query = select(Device, last_valid_at).where(Device.plant_id == plant_id)
        if device_id is not None:
            devices_query = devices_query.where(Device.id == device_id)
        now = datetime.now(UTC)
        cutoff = settings.device_stale_after_seconds
        devices = [device_state(device, now, cutoff, measured) for device, measured in
                   session.execute(devices_query.order_by(Device.id))]
        received_state = reading_state(received, now, cutoff)
        valid_state = reading_state(valid, now, cutoff)
        config = configuration(session, plant_id)
        current = valid if valid is not None and received is valid and valid_state.freshness == "FRESH" and any(
            device.device_id == valid.device_identifier and device.status == "ONLINE" for device in devices
        ) else None
        return LatestView(
            latest_received=reading_view(received) if received is not None else None,
            latest_valid=reading_view(valid) if valid is not None else None,
            latest_received_state=received_state,
            latest_valid_state=valid_state,
            devices=devices,
            stale_after_seconds=cutoff,
            threshold_config_version=config.config_version,
            threshold_status=evaluate(config, current),
        )


def reading_range(query, start: datetime | None, end: datetime | None):
    try:
        lower = utc_text(start) if start is not None else None
        upper = utc_text(end) if end is not None else None
    except (ValueError, OverflowError):
        raise ApiError(422, "INVALID_RANGE", "Filter timestamps must convert to UTC.") from None
    if lower is not None and upper is not None and lower > upper:
        raise ApiError(422, "INVALID_RANGE", "start must be no later than end.")
    if lower is not None:
        query = query.where(Reading.timestamp >= lower)
    if upper is not None:
        query = query.where(Reading.timestamp <= upper)
    return query


def history(db: Database, owner_id: int, plant_id: int, limit: int, offset: int,
            start: datetime | None = None, end: datetime | None = None,
            device_id: int | None = None) -> HistoryView:
    with db.session() as session:
        query = reading_range(monitoring_scope(session, owner_id, plant_id, device_id), start, end)
        rows = session.scalars(query.order_by(Reading.timestamp.desc(), Reading.id.desc())
                               .offset(offset).limit(limit + 1)).all()
        return HistoryView(items=[reading_view(row) for row in rows[:limit]], limit=limit, offset=offset,
                           has_more=len(rows) > limit)


def statistics(db: Database, mode: Mode, owner_id: int, plant_id: int,
               start: datetime | None, end: datetime | None, device_id: int | None) -> StatisticsView:
    with db.session() as session:
        scope = reading_range(monitoring_scope(session, owner_id, plant_id, device_id), start, end)
        scope = scope.where(Reading.quality == "VALID", Reading.source == mode.source)
        columns = (Reading.soil_moisture_pct, Reading.temperature_c, Reading.humidity_pct)
        aggregates = [aggregate(column) for column in columns for aggregate in (func.min, func.max, func.avg)]
        valid_count, *values = session.execute(scope.with_only_columns(func.count(Reading.id), *aggregates)).one()
        metrics = {
            column.key: MetricStatistics(minimum=values[index], maximum=values[index + 1], average=values[index + 2])
            for index, column in zip(range(0, len(values), 3), columns, strict=True)
        }
        return StatisticsView(source=mode.source, valid_count=valid_count, **metrics)
