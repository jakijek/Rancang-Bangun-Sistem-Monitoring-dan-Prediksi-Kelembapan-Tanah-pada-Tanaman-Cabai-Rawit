"""Additive device notification transitions using the telemetry freshness rule."""
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from .config import Settings
from .database import Database, utc_text
from .decisions import emit
from .models import Device, Plant
from .telegram_models import DeviceNoticeState
from .thresholds import configuration


def monitor(db: Database, settings: Settings) -> None:
    from .telemetry import device_state

    if not (settings.telegram_ready or settings.android_push_enabled):
        return
    now = datetime.now(UTC)
    stamp = utc_text(now)
    cutoff = utc_text(now - timedelta(seconds=settings.device_stale_after_seconds))
    query = select(Device, Plant, DeviceNoticeState).select_from(Device).join(Plant, Plant.id == Device.plant_id).outerjoin(
        DeviceNoticeState, DeviceNoticeState.device_id == Device.id,
    ).where(Device.is_active.is_(True), Plant.is_active.is_(True), Device.last_seen_at.is_not(None)).where(
        (DeviceNoticeState.device_id.is_(None)) | (DeviceNoticeState.plant_id != Device.plant_id) |
        ((DeviceNoticeState.state == "ONLINE") & (Device.last_seen_at < cutoff)) |
        ((DeviceNoticeState.state == "OFFLINE") & (Device.last_seen_at >= cutoff))
    ).order_by(Device.id).limit(100)
    with db.session() as session:
        if session.execute(query).first() is None:
            return
    with db.session(write=True) as session:
        for device, plant, saved in session.execute(query):
            state = device_state(device, now, settings.device_stale_after_seconds, None).status
            if saved is None:
                session.add(DeviceNoticeState(device_id=device.id, plant_id=plant.id, state=state, transition_count=0))
                continue
            if saved.plant_id != plant.id:
                saved.plant_id, saved.state = plant.id, state
                continue
            if saved.state == state:
                continue
            saved.state = state
            saved.transition_count += 1
            emit(session, plant, configuration(session, plant.id), stamp, settings.app_mode.source,
                 f"device:{device.id}:{saved.transition_count}", "DEVICE_" + state, state,
                 parameter="device", device=device)
