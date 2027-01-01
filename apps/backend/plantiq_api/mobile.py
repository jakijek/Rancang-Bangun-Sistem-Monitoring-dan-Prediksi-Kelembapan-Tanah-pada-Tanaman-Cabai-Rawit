"""Android API service. Session ownership applies to every installation and event."""
from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, Field, StrictBool
from sqlalchemy import func, literal, select
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from .config import Mode, Settings
from .database import Database, utc_text
from .decision_models import AlertEpisode, DeliveryOutbox, NotificationEvent, WateringLog
from .decision_schemas import EventView, Page, WateringInput, WateringView
from .errors import ApiError
from .mobile_models import AndroidDispatch, Installation, MobileWatering, ReadReceipt
from .models import AuthSession, Plant
from .schemas import InputModel


class RegisterInstallation(InputModel):
    installation_id: UUID
    push_token: Annotated[str, Field(pattern=r"^(ExpoPushToken|ExponentPushToken)\[[A-Za-z0-9_-]{12,120}\]$")]
    enabled: StrictBool
    simulation_opt_in: StrictBool


class InstallationPreferences(InputModel):
    enabled: StrictBool
    simulation_opt_in: StrictBool


class InstallationView(BaseModel):
    registered: bool
    enabled: bool
    session_current: bool
    simulation_opt_in: bool
    mode: Mode
    delivery_enabled: bool
    simulation_delivery_allowed: bool
    transport: Literal["mock", "expo"]


class NoticeView(EventView):
    read: bool
    active: bool


class InboxView(Page[NoticeView]):
    unread: int


def active_session(session: Session, session_id: int, owner: int, stamp: str) -> bool:
    auth = session.get(AuthSession, session_id)
    return bool(auth and auth.user_id == owner and auth.revoked_at is None and auth.expires_at > stamp)


def owner_install(session: Session, owner: int, installation_id: UUID) -> Installation | None:
    return session.scalar(select(Installation).where(Installation.owner_id == owner,
        Installation.installation_id == str(installation_id), Installation.revoked_at.is_(None)))


def view(item: Installation | None, settings: Settings, session_id: int) -> dict:
    return {
        "registered": item is not None, "enabled": bool(item and item.enabled),
        "session_current": bool(item and item.session_id == session_id),
        "simulation_opt_in": bool(item and item.simulation_opt_in), "mode": settings.app_mode.value,
        "delivery_enabled": settings.android_push_enabled, "transport": settings.android_push_transport,
        "simulation_delivery_allowed": settings.android_push_allow_simulation,
    }


def settings_policy(settings: Settings, opt_in: bool) -> None:
    if settings.app_mode is Mode.REAL and opt_in:
        raise ApiError(422, "MODE_CONFLICT", "Simulation opt-in only applies in SIMULATION.")


def register(db: Database, settings: Settings, owner: int, session_id: int, payload: RegisterInstallation) -> dict:
    settings_policy(settings, payload.simulation_opt_in)
    stamp = utc_text(datetime.now(UTC))
    with db.session(write=True) as session:
        if not active_session(session, session_id, owner, stamp):
            raise ApiError(401, "AUTH_REQUIRED", "Valid user authentication is required.")
        key = str(payload.installation_id)
        item = session.scalar(select(Installation).where(Installation.owner_id == owner, Installation.installation_id == key))
        token_owner = session.scalar(select(Installation).where(Installation.push_token == payload.push_token,
                                                                 Installation.revoked_at.is_(None)))
        if token_owner is not None and token_owner is not item:
            if token_owner.owner_id != owner and active_session(session, token_owner.session_id, token_owner.owner_id, stamp):
                raise ApiError(409, "INSTALLATION_CONFLICT", "Push registration is already active.")
            token_owner.revoked_at = stamp
            session.flush()
        if item is None:
            if session.scalar(select(func.count()).select_from(Installation).where(Installation.owner_id == owner,
                                                                                   Installation.revoked_at.is_(None))) >= 8:
                raise ApiError(409, "INSTALLATION_LIMIT", "Revoke an unused installation before adding another.")
            item = Installation(owner_id=owner, installation_id=key, mode=settings.app_mode.value, activation_at=stamp)
            session.add(item)
        elif (item.revoked_at is not None or item.push_token != payload.push_token or item.session_id != session_id or
                item.enabled != payload.enabled or item.simulation_opt_in != payload.simulation_opt_in):
            item.activation_at = stamp
        item.push_token, item.session_id = payload.push_token, session_id
        item.enabled, item.simulation_opt_in = payload.enabled, payload.simulation_opt_in
        item.revoked_at, item.updated_at = None, stamp
        return view(item, settings, session_id)


def installation_preferences(db: Database, settings: Settings, owner: int, installation_id: UUID,
                             session_id: int, payload: InstallationPreferences | None = None) -> dict:
    with db.session(write=payload is not None) as session:
        row = owner_install(session, owner, installation_id)
        if payload:
            if row is None:
                raise ApiError(404, "NOT_FOUND", "Installation not found.")
            settings_policy(settings, payload.simulation_opt_in)
            if (row.enabled, row.simulation_opt_in) != (payload.enabled, payload.simulation_opt_in):
                row.enabled, row.simulation_opt_in = payload.enabled, payload.simulation_opt_in
                row.updated_at = row.activation_at = utc_text(datetime.now(UTC))
        return view(row, settings, session_id)


def revoke(db: Database, owner: int, installation_id: UUID) -> None:
    with db.session(write=True) as session:
        row = owner_install(session, owner, installation_id)
        if row:
            row.revoked_at = utc_text(datetime.now(UTC))


def stage(session: Session, settings: Settings, event: NotificationEvent, outbox: DeliveryOutbox) -> None:
    if not settings.android_push_enabled:
        return
    installs = session.scalars(select(Installation).where(
        Installation.owner_id == outbox.recipient_reference, Installation.mode == settings.app_mode.value,
        Installation.enabled.is_(True), Installation.revoked_at.is_(None),
        Installation.activation_at < event.created_at,
    ))
    session.flush()
    for row in installs:
        if event.source == settings.app_mode.source and (settings.app_mode is Mode.REAL or
                settings.android_push_allow_simulation and row.simulation_opt_in):
            session.add(AndroidDispatch(outbox_id=outbox.id, installation_id=row.id, activation_at=row.activation_at,
                transport=settings.android_push_transport, state="PENDING", due_at=event.created_at, updated_at=event.created_at))


def event_query(owner: int):
    return select(NotificationEvent).join(Plant).where(Plant.owner_id == owner)


def event_payload(session: Session, owner: int, event: NotificationEvent) -> dict:
    episode = session.get(AlertEpisode, event.episode_id) if event.episode_id is not None else None
    return EventView.model_validate(event).model_dump() | {
        "read": session.get(ReadReceipt, (owner, event.id)) is not None,
        "active": bool(episode and episode.resolved_at is None),
    }


def events(db: Database, owner: int, limit: int, offset: int) -> dict:
    with db.session() as session:
        rows = list(session.scalars(event_query(owner).order_by(NotificationEvent.id.desc()).offset(offset).limit(limit + 1)))
        unread = session.scalar(select(func.count()).select_from(event_query(owner).where(
            ~select(ReadReceipt.event_id).where(ReadReceipt.user_id == owner,
                                               ReadReceipt.event_id == NotificationEvent.id).exists()).subquery()))
        return {"items": [event_payload(session, owner, row) for row in rows[:limit]], "has_more": len(rows) > limit,
                "offset": offset, "limit": limit, "unread": unread}


def event_detail(db: Database, owner: int, event_id: int, *, read: bool = False) -> dict:
    with db.session(write=read) as session:
        row = session.scalar(event_query(owner).where(NotificationEvent.id == event_id))
        if row is None:
            raise ApiError(404, "NOT_FOUND", "Notification not found.")
        if read:
            session.execute(sqlite_insert(ReadReceipt).values(user_id=owner, event_id=row.id,
                read_at=utc_text(datetime.now(UTC))).on_conflict_do_nothing())
        return event_payload(session, owner, row)


def read_all(db: Database, owner: int) -> None:
    with db.session(write=True) as session:
        owned = select(literal(owner), NotificationEvent.id, literal(utc_text(datetime.now(UTC)))).join(Plant).where(
            Plant.owner_id == owner)
        session.execute(sqlite_insert(ReadReceipt).from_select(["user_id", "event_id", "read_at"], owned).on_conflict_do_nothing())


def watering(db: Database, settings: Settings, owner: int, plant_id: int, payload: WateringInput) -> tuple[WateringView, bool]:
    from .decisions import record_watering_in_session
    with db.session(write=True) as session:
        row, created = record_watering_in_session(session, settings, owner, plant_id, payload, recorded_via="WEB")
        if created:
            session.add(MobileWatering(watering_id=row.id))
        elif session.get(MobileWatering, row.id) is None:
            raise ApiError(409, "WATERING_KEY_CONFLICT", "This key belongs to a different recording channel.")
        return row.model_copy(update={"recorded_via": "ANDROID"}), created


def watering_view(session: Session, row: WateringLog | None) -> WateringView | None:
    if row is None:
        return None
    value = WateringView.model_validate(row)
    return value.model_copy(update={"recorded_via": "ANDROID"}) if session.get(MobileWatering, row.id) else value
