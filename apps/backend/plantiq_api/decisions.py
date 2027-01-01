"""Transactional alert, watering verification, and read-only decision feeds."""
from datetime import UTC, datetime, timedelta
import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import prediction
from .config import Settings
from .database import Database, utc_text
from .decision_models import (
    AlertEpisode, DeliveryOutbox, DeliveryPreference, NotificationEvent, Prediction, PredictionJob, WateringLog,
)
from .decision_schemas import (
    NotificationsPage, PredictionsPage, Preferences, Recommendation, WateringInput, WateringPage, WateringView,
)
from .errors import ApiError
from .inventory import owned_device, owned_plant
from .models import Device, Plant, Reading, ThresholdSetting
from .mobile import stage as stage_android, watering_view
from .mobile_models import MobileWatering
from .telegram_accounts import stage_alert
from .thresholds import configuration, evaluate


log = logging.getLogger("plantiq.prediction_processing")
LABELS = {
    "NORMAL": "Belum perlu penyiraman",
    "EARLY_WARNING": "Bersiap untuk penyiraman",
    "LOW_MOISTURE": "Periksa tanah sekarang",
    "UNKNOWN": "Kondisi belum dapat dinilai",
    "STALE": "Menunggu pembacaan sensor terbaru",
    "WATERING_RECORDED": "Penyiraman manual tercatat",
    "WATERING_VERIFICATION_PENDING": "Menunggu pembacaan sensor terbaru",
    "WATERING_VERIFIED_RECOVERED": "Kelembapan pulih setelah penyiraman",
    "WATERING_VERIFIED_STILL_LOW": "Kelembapan atau prediksi masih rendah",
}
PARAMETER_LABELS = {"soil": "Kelembapan tanah", "temperature": "Suhu udara",
                    "humidity": "Kelembapan udara", "light": "Intensitas cahaya"}
ALERT_EVENTS = {"EARLY_WARNING", "LOW_MOISTURE", "ENVIRONMENT_BELOW_MINIMUM",
                "ENVIRONMENT_ABOVE_MAXIMUM", "RECOVERY"}
TELEGRAM_EVENTS = {"DEVICE_OFFLINE", "DEVICE_ONLINE", "CONFIGURATION_RESOLVED"}


def newest(session: Session, plant_id: int, device_id: int | None = None) -> Reading | None:
    query = select(Reading).join(Device).where(
        Reading.plant_id == plant_id, Device.plant_id == plant_id, Device.is_active.is_(True),
    )
    if device_id is not None:
        query = query.where(Reading.device_id == device_id)
    return session.scalar(query.order_by(Reading.timestamp.desc(), Reading.id.desc()).limit(1))


def current_reason(session: Session, settings: Settings, sample: Reading | None, now: datetime) -> str | None:
    if sample is None:
        return "NO_READING"
    device = session.get(Device, sample.device_id)
    if device is None or not device.is_active or device.plant_id != sample.plant_id or not device.last_seen_at:
        return "DEVICE_UNAVAILABLE"
    cutoff = timedelta(seconds=settings.device_stale_after_seconds)
    if now - datetime.fromisoformat(device.last_seen_at) > cutoff:
        return "OFFLINE"
    if now - datetime.fromisoformat(sample.timestamp) > cutoff:
        return "STALE_READING"
    if sample.quality != "VALID" or sample.source != settings.app_mode.source:
        return "INVALID_READING"
    return None


def recommend(config: ThresholdSetting, sample: Reading | None, forecast: Prediction | None,
              reason: str | None) -> Recommendation:
    current = sample.soil_moisture_pct if sample is not None and sample.quality == "VALID" else None
    estimate = forecast.predicted_soil_moisture_pct if forecast is not None else None
    status = "UNKNOWN"
    if reason in {"OFFLINE", "STALE_READING"}:
        status = "STALE"
    elif reason is None and current is not None:
        if current <= config.soil_min_pct:
            status = "LOW_MOISTURE"
        elif estimate is None:
            reason = forecast.unavailable_reason if forecast else "PREDICTION_UNAVAILABLE"
        else:
            status = "EARLY_WARNING" if estimate <= config.soil_min_pct else "NORMAL"
    message = LABELS[status]
    if status == "NORMAL" and sample is not None and sample.source == "SIMULASI" and sample.scenario_id == "wet-soil":
        message = "Tunda penyiraman pada skenario tanah basah"
    detail = "Periksa kondisi tanah dan siram secara manual jika diperlukan." if status == "LOW_MOISTURE" else None
    return Recommendation(status=status, message=message, detail=detail, reason=reason, current=current,
        reading_id=sample.id if sample else None, reading_timestamp=sample.timestamp if sample else None,
        minimum=config.soil_min_pct, config_version=config.config_version)


def preferences(session: Session, plant_id: int) -> Preferences:
    row = session.get(DeliveryPreference, plant_id)
    return Preferences(telegram_enabled=row.telegram_enabled if row else True,
                       android_push_enabled=row.android_push_enabled if row else True)


def save_preferences(db: Database, owner: int, plant_id: int, payload: Preferences) -> Preferences:
    with db.session(write=True) as session:
        owned_plant(session, owner, plant_id, active=True)
        session.merge(DeliveryPreference(plant_id=plant_id, **payload.model_dump()))
        # Turning off a channel also suppresses already queued, undelivered planning rows.
        for channel, enabled in (("TELEGRAM", payload.telegram_enabled), ("ANDROID_PUSH", payload.android_push_enabled)):
            if not enabled:
                jobs = session.scalars(select(DeliveryOutbox).join(NotificationEvent).where(
                    NotificationEvent.plant_id == plant_id, DeliveryOutbox.channel == channel,
                    DeliveryOutbox.delivery_status.in_(["PENDING", "RETRY"]),
                ))
                for job in jobs:
                    job.delivery_status, job.next_attempt_at, job.updated_at = "DISABLED", None, utc_text(datetime.now(UTC))
        return payload


def emit(session: Session, plant: Plant, config: ThresholdSetting, stamp: str, source: str,
         key: str, event_type: str, severity: str, *, parameter: str = "soil",
         sample: Reading | None = None, forecast: Prediction | None = None,
         episode: AlertEpisode | None = None, watering: WateringLog | None = None,
         device: Device | None = None) -> None:
    states = evaluate(config, sample)
    snapshot = {"status": severity} if parameter == "device" else getattr(states, parameter).model_dump()
    message = LABELS.get(event_type) if device is None else (
        "Perangkat " + device.device_name + (" tidak terhubung" if event_type == "DEVICE_OFFLINE" else " kembali terhubung"))
    if message is None:
        detail = {
            "ENVIRONMENT_BELOW_MINIMUM": "di bawah minimum",
            "ENVIRONMENT_ABOVE_MAXIMUM": "di atas maksimum",
            "RECOVERY": "kembali dalam batas",
            "CONFIGURATION_RESOLVED": "peringatan ditutup karena perubahan pengaturan",
        }[event_type]
        message = f"{PARAMETER_LABELS[parameter]} · {detail}"
    event = NotificationEvent(
        event_key=key, episode_id=episode.id if episode else None, plant_id=plant.id,
        device_id=sample.device_id if sample else device.id if device else None, watering_id=watering.id if watering else None,
        parameter=parameter, event_type=event_type, severity=severity, current_value=snapshot.pop("value", None),
        predicted_value=forecast.predicted_soil_moisture_pct if forecast and parameter == "soil" else None,
        threshold_snapshot=snapshot, config_version=config.config_version, reading_id=sample.id if sample else None,
        prediction_id=forecast.id if forecast and parameter == "soil" else None, message=message,
        source=source, created_at=stamp, resolved_at=episode.resolved_at if episode else None,
        resolution_reason=episode.resolution_reason if episode else None,
    )
    session.add(event)
    if event_type not in ALERT_EVENTS | TELEGRAM_EVENTS:
        return
    session.flush()
    prefs = preferences(session, plant.id)
    for channel, enabled in (("TELEGRAM", prefs.telegram_enabled), ("ANDROID_PUSH", prefs.android_push_enabled)):
        if channel == "ANDROID_PUSH" and event_type in TELEGRAM_EVENTS and not (
                parameter == "device" and session.info["settings"].android_push_enabled):
            continue
        outbox = DeliveryOutbox(
            event_id=event.id, channel=channel, recipient_reference=plant.owner_id,
            delivery_status="PENDING" if enabled else "DISABLED", attempts=0, next_attempt_at=None,
            delivery_scope="SIMULATION_ONLY" if source == "SIMULASI" else "UNBOUND_REAL",
            created_at=stamp, updated_at=stamp,
        )
        session.add(outbox)
        if enabled and channel == "TELEGRAM":
            stage_alert(session, event, outbox)
        if enabled and channel == "ANDROID_PUSH":
            stage_android(session, session.info["settings"], event, outbox)


def pending_log(session: Session, plant_id: int) -> WateringLog | None:
    return session.scalar(select(WateringLog).where(WateringLog.plant_id == plant_id,
        WateringLog.verification_status == "PENDING"))


def transition(session: Session, settings: Settings, plant: Plant, config: ThresholdSetting,
               sample: Reading | None, forecast: Prediction | None, now: datetime, *, changed: bool = False) -> None:
    stamp = utc_text(now)
    source = settings.app_mode.source
    reason = current_reason(session, settings, sample, now)
    current = sample if reason is None else None
    decision = recommend(config, sample, forecast, reason)
    pending = pending_log(session, plant.id)
    verified = None
    if (not changed and pending is not None and current is not None and forecast is not None
            and forecast.source_reading_id == current.id and forecast.prediction_status == "AVAILABLE"
            and current.timestamp > pending.verification_after and current.received_at > pending.recorded_at):
        verified = pending
        verified.verification_status = "VERIFIED_RECOVERED" if decision.status == "NORMAL" else "VERIFIED_STILL_LOW"
        verified.verification_result = decision.status
        verified.verified_reading_id, verified.verified_prediction_id = current.id, forecast.id
        verified.verified_at = verified.updated_at = stamp
        pending = None

    active = {episode.parameter: episode for episode in session.scalars(select(AlertEpisode).where(
        AlertEpisode.plant_id == plant.id, AlertEpisode.resolved_at.is_(None),
    ))}
    statuses = evaluate(config, current)
    desired = {"soil": decision.status, "temperature": statuses.temperature.status,
               "humidity": statuses.humidity.status}
    for parameter, status in desired.items():
        episode = active.get(parameter)
        event_type = None
        if status in {"LOW_MOISTURE", "EARLY_WARNING", "BELOW_MINIMUM", "ABOVE_MAXIMUM"}:
            severity = status
            if episode is None:
                episode = AlertEpisode(plant_id=plant.id, parameter=parameter, severity=severity,
                                       opened_at=stamp, source=source)
                session.add(episode)
                session.flush()
                active[parameter] = episode
            elif episode.severity == severity or (parameter == "soil" and episode.severity == "LOW_MOISTURE"):
                continue
            else:
                episode.severity = severity
            event_type = severity if parameter == "soil" else f"ENVIRONMENT_{severity}"
        elif episode is not None:
            resolution = None
            if parameter == "soil" and status == "NORMAL" and not changed and pending is None:
                resolution = "WATERING_VERIFIED" if verified else "FRESH_READING_AND_PREDICTION"
            elif parameter != "soil":
                if status == "DISABLED":
                    resolution = "CONFIGURATION_DISABLED"
                elif status == "WITHIN_RANGE":
                    resolution = "CONFIGURATION_CHANGED" if changed else "FRESH_READING_IN_RANGE"
            if resolution:
                episode.resolved_at, episode.resolution_reason = stamp, resolution
                event_type = "CONFIGURATION_RESOLVED" if resolution.startswith("CONFIGURATION_") else "RECOVERY"
        if event_type and episode:
            key = f"episode:{episode.id}:{event_type}:{current.id if current else 0}:{config.config_version}"
            emit(session, plant, config, stamp, source, key, event_type, episode.severity,
                 parameter=parameter, sample=current, forecast=forecast, episode=episode, watering=verified)
    if verified:
        emit(session, plant, config, stamp, source, f"watering:{verified.id}:verified",
             "WATERING_" + verified.verification_status, decision.status, sample=current,
             forecast=forecast, watering=verified, episode=active.get("soil"))


def process_sample(session: Session, settings: Settings, reading: Reading, now: datetime) -> None:
    forecast = prediction.generate(session, settings, reading, now)
    plant = session.get(Plant, reading.plant_id)
    if plant is not None and plant.is_active and newest(session, plant.id) is reading:
        transition(session, settings, plant, configuration(session, plant.id), reading, forecast, now)


def process_job(session: Session, settings: Settings, job: PredictionJob, now: datetime) -> None:
    try:
        with session.begin_nested():
            process_sample(session, settings, session.get(Reading, job.reading_id), now)
            session.delete(job)
    except Exception:
        schedule_retry(job, now)


def process_new_sample(session: Session, settings: Settings, reading: Reading, now: datetime) -> None:
    reading_id = reading.id
    try:
        with session.begin_nested():
            process_sample(session, settings, reading, now)
    except Exception:
        # The reading and either its results or its retry job commit together.
        job = PredictionJob(reading_id=reading_id, attempts=0)
        schedule_retry(job, now)
        session.add(job)


def schedule_retry(job: PredictionJob, now: datetime) -> None:
    job.attempts += 1
    job.last_error = "PREDICTION_PROCESSING_FAILED"
    job.next_attempt_at = utc_text(now + timedelta(seconds=2 ** min(job.attempts, 8)))
    log.warning("prediction_processing_failed reading_id=%s attempts=%s", job.reading_id, job.attempts)


def process_due(db: Database, settings: Settings) -> None:
    now = datetime.now(UTC)
    due = select(PredictionJob).where(PredictionJob.next_attempt_at <= utc_text(now)).order_by(
        PredictionJob.next_attempt_at, PredictionJob.reading_id,
    ).limit(16)
    with db.session() as session:
        available = session.scalar(due) is not None
    if available:
        with db.session(write=True) as session:
            for job in list(session.scalars(due)):
                process_job(session, settings, job, now)


def settings_changed(session: Session, settings: Settings, plant: Plant, config: ThresholdSetting) -> None:
    reading = newest(session, plant.id)
    transition(session, settings, plant, config, reading, prediction.related(session, settings, reading),
               datetime.now(UTC), changed=True)


def record_watering(db: Database, settings: Settings, owner: int, plant_id: int,
                    payload: WateringInput) -> tuple[WateringView, bool]:
    with db.session(write=True) as session:
        row, created = record_watering_in_session(session, settings, owner, plant_id, payload, recorded_via="WEB")
        if not created and session.get(MobileWatering, row.id) is not None:
            raise ApiError(409, "WATERING_KEY_CONFLICT", "This key belongs to a different recording channel.")
        return row, created


def record_watering_in_session(session: Session, settings: Settings, owner: int, plant_id: int,
                               payload: WateringInput, *, recorded_via: str) -> tuple[WateringView, bool]:
    plant = owned_plant(session, owner, plant_id, active=True)
    existing = session.scalar(select(WateringLog).where(WateringLog.plant_id == plant_id,
        WateringLog.idempotency_key == payload.idempotency_key))
    now = datetime.now(UTC)
    stamp = utc_text(now)
    try:
        occurred = utc_text(payload.occurred_at) if payload.occurred_at is not None else None
    except (OverflowError, ValueError):
        raise ApiError(422, "INVALID_WATERING_TIME", "Watering timestamp must convert to UTC.") from None
    note = (payload.note or "").strip() or None
    if existing is not None:
        if (occurred or existing.recorded_at, payload.volume_ml, note, recorded_via) != (
                existing.occurred_at, existing.volume_ml, existing.note, existing.recorded_via):
            raise ApiError(409, "WATERING_KEY_CONFLICT", "This watering key already refers to different data.")
        return WateringView.model_validate(existing), False
    if occurred and occurred > stamp:
        raise ApiError(422, "INVALID_WATERING_TIME", "Watering time must not be in the future.")
    if pending_log(session, plant_id) is not None:
        raise ApiError(409, "WATERING_PENDING", "This plant already has a pending watering verification.")
    initial = newest(session, plant_id)
    row = WateringLog(
        plant_id=plant_id, user_id=owner, occurred_at=occurred or stamp, recorded_at=stamp,
        volume_ml=payload.volume_ml, note=note, idempotency_key=payload.idempotency_key,
        verification_status="PENDING", verification_after=stamp, initial_reading_id=initial.id if initial else None,
        source=settings.app_mode.source, recorded_via=recorded_via, created_at=stamp, updated_at=stamp,
    )
    session.add(row)
    session.flush()
    config = configuration(session, plant_id)
    for event_type in ("WATERING_RECORDED", "WATERING_VERIFICATION_PENDING"):
        emit(session, plant, config, stamp, row.source, f"watering:{row.id}:{event_type}", event_type,
             "PENDING", watering=row)
    return WateringView.model_validate(row), True


def page_rows(session: Session, query, limit: int, offset: int) -> dict:
    rows = list(session.scalars(query.limit(limit + 1).offset(offset)))
    return {"items": rows[:limit], "limit": limit, "offset": offset, "has_more": len(rows) > limit}


def predictions(db: Database, settings: Settings, owner: int, plant_id: int, limit: int, offset: int,
                device_id: int | None) -> PredictionsPage:
    with db.session() as session:
        session.connection().exec_driver_sql("BEGIN")
        owned_plant(session, owner, plant_id)
        query = select(Prediction).where(Prediction.plant_id == plant_id)
        if device_id is not None:
            if owned_device(session, owner, device_id).plant_id != plant_id:
                raise ApiError(404, "NOT_FOUND", "Device not found for this plant.")
            query = query.where(Prediction.device_id == device_id)
        row = newest(session, plant_id, device_id)
        forecast = prediction.related(session, settings, row)
        reason = current_reason(session, settings, row, datetime.now(UTC))
        state = recommend(configuration(session, plant_id), row, forecast, reason)
        available = reason is None and forecast is not None and forecast.prediction_status == "AVAILABLE"
        unavailable = None if available else reason or (forecast.unavailable_reason if forecast else
            ("REAL_MODEL_UNAVAILABLE" if settings.app_mode.source == "REAL" else "PREDICTION_UNAVAILABLE"))
        return PredictionsPage(**page_rows(session, query.order_by(Prediction.source_timestamp.desc(), Prediction.id.desc()), limit, offset),
            source=settings.app_mode.source, prediction=forecast, recommendation=state,
            prediction_status="AVAILABLE" if available else "UNAVAILABLE", unavailable_reason=unavailable)


def watering(db: Database, owner: int, plant_id: int, limit: int, offset: int) -> WateringPage:
    with db.session() as session:
        session.connection().exec_driver_sql("BEGIN")
        owned_plant(session, owner, plant_id)
        query = select(WateringLog).where(WateringLog.plant_id == plant_id).order_by(WateringLog.id.desc())
        page = page_rows(session, query, limit, offset)
        page["items"] = [watering_view(session, row) for row in page["items"]]
        return WateringPage(**page, pending=watering_view(session, pending_log(session, plant_id)))


def notifications(db: Database, owner: int, plant_id: int, limit: int, offset: int) -> NotificationsPage:
    with db.session() as session:
        session.connection().exec_driver_sql("BEGIN")
        owned_plant(session, owner, plant_id)
        query = select(NotificationEvent).where(NotificationEvent.plant_id == plant_id).order_by(NotificationEvent.id.desc())
        active = select(AlertEpisode).where(AlertEpisode.plant_id == plant_id,
                                           AlertEpisode.resolved_at.is_(None)).order_by(AlertEpisode.id.desc())
        return NotificationsPage(**page_rows(session, query, limit, offset),
            active_alerts=list(session.scalars(active)), delivery_preferences=preferences(session, plant_id))
