"""Owner-bound pairing, opt-in and delivery scheduling. No network access."""
from datetime import UTC, datetime, timedelta
from hashlib import sha256
import re
from secrets import token_urlsafe

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from .config import Mode, Settings
from .database import Database, utc_text
from .decision_models import DeliveryOutbox, NotificationEvent
from .errors import ApiError
from .models import User
from .telegram_models import Binding, Dispatch, LinkToken


PAIRING_PATTERN = re.compile(r"[A-Za-z0-9_-]{32}")


def digest(value: str) -> str:
    return sha256(value.encode()).hexdigest()


def active_binding(session: Session, owner: int) -> Binding | None:
    return session.scalar(select(Binding).where(Binding.user_id == owner, Binding.revoked_at.is_(None)))


def configured_binding(binding: Binding | None, settings: Settings) -> bool:
    return bool(binding and binding.revoked_at is None and binding.bot_key == settings.telegram_bot_key
                and binding.mode == settings.app_mode.value)


def transport_opt_in(binding: Binding, settings: Settings) -> bool:
    return settings.app_mode is Mode.REAL or (settings.telegram_allow_simulation_delivery and binding.simulation_opt_in)


def revoke_requests(session: Session, owner: int, stamp: str) -> None:
    session.execute(update(LinkToken).where(LinkToken.user_id == owner, LinkToken.consumed_at.is_(None),
                                           LinkToken.revoked_at.is_(None)).values(revoked_at=stamp))


def cancel_pairing(db: Database, owner: int) -> None:
    with db.session(write=True) as session:
        revoke_requests(session, owner, utc_text(datetime.now(UTC)))


def request_pairing(db: Database, settings: Settings, owner: int) -> dict:
    if not settings.telegram_ready or not settings.telegram_polling_enabled:
        raise ApiError(409, "TELEGRAM_UNAVAILABLE", "Telegram pairing is not configured.")
    with db.session(write=True) as session:
        now = datetime.now(UTC)
        stamp = utc_text(now)
        if active_binding(session, owner):
            raise ApiError(409, "TELEGRAM_ALREADY_LINKED", "Unlink the current account before pairing again.")
        attempts = session.scalar(select(func.count()).select_from(LinkToken).where(
            LinkToken.user_id == owner, LinkToken.created_at > utc_text(now - timedelta(minutes=1))))
        if attempts >= 5:
            raise ApiError(429, "TELEGRAM_RATE_LIMIT", "Wait before creating another pairing code.", headers={"Retry-After": "60"})
        revoke_requests(session, owner, stamp)
        token = token_urlsafe(24)
        expiry = utc_text(now + timedelta(seconds=settings.telegram_link_ttl_seconds))
        session.add(LinkToken(user_id=owner, token_hash=digest(token), bot_key=settings.telegram_bot_key,
                             mode=settings.app_mode.value, created_at=stamp, expires_at=expiry))
        deep_link = None
        if settings.telegram_transport == "live" and settings.telegram_bot_username:
            deep_link = f"https://t.me/{settings.telegram_bot_username}?start={token}"
        return {"code": token, "expires_at": expiry, "deep_link": deep_link}


def redeem(session: Session, settings: Settings, token: str, user_id: int, chat_id: int,
           username: str | None, stamp: str) -> Binding | None:
    if not PAIRING_PATTERN.fullmatch(token):
        return None
    request = session.scalar(select(LinkToken).where(
        LinkToken.token_hash == digest(token), LinkToken.bot_key == settings.telegram_bot_key,
        LinkToken.mode == settings.app_mode.value, LinkToken.expires_at > stamp,
        LinkToken.consumed_at.is_(None), LinkToken.revoked_at.is_(None),
    ))
    if request is None or active_binding(session, request.user_id):
        return None
    duplicate = session.scalar(select(Binding.id).where(Binding.telegram_user_id == user_id, Binding.revoked_at.is_(None)))
    if duplicate is not None:
        return None
    owner = session.get(User, request.user_id)
    if owner is None or not owner.is_active:
        return None
    request.consumed_at = stamp
    binding = Binding(user_id=owner.id, bot_key=settings.telegram_bot_key, mode=settings.app_mode.value,
                      telegram_user_id=user_id, telegram_chat_id=chat_id, telegram_username=username,
                      linked_at=stamp, last_activity_at=stamp, notifications_enabled=False, simulation_opt_in=False)
    session.add(binding)
    session.flush()
    return binding


def by_identity(session: Session, settings: Settings, user_id: int, chat_id: int) -> Binding | None:
    return session.scalar(select(Binding).join(User).where(
        Binding.telegram_user_id == user_id, Binding.telegram_chat_id == chat_id,
        Binding.bot_key == settings.telegram_bot_key, Binding.mode == settings.app_mode.value,
        Binding.revoked_at.is_(None), User.is_active.is_(True),
    ))


def disable_waiting(session: Session, binding: Binding, stamp: str, reason: str, *, include_tests: bool) -> None:
    query = select(Dispatch).where(Dispatch.binding_id == binding.id, Dispatch.state.in_(["PENDING", "RETRY"]))
    if not include_tests:
        query = query.where(Dispatch.outbox_id.is_not(None))
    for row in session.scalars(query):
        row.state, row.updated_at, row.next_attempt_at, row.error_code = "DISABLED", stamp, None, reason
        if row.outbox_id is not None:
            outbox = session.get(DeliveryOutbox, row.outbox_id)
            outbox.delivery_status, outbox.next_attempt_at, outbox.updated_at = "DISABLED", None, stamp


def revoke_binding(session: Session, binding: Binding, stamp: str) -> None:
    binding.revoked_at = stamp
    binding.activated_at = None
    binding.notifications_enabled = False
    binding.simulation_opt_in = False
    revoke_requests(session, binding.user_id, stamp)
    disable_waiting(session, binding, stamp, "BINDING_REVOKED", include_tests=True)


def unlink(db: Database, owner: int) -> None:
    with db.session(write=True) as session:
        stamp = utc_text(datetime.now(UTC))
        binding = active_binding(session, owner)
        if binding:
            revoke_binding(session, binding, stamp)
        else:
            revoke_requests(session, owner, stamp)


def set_preferences(session: Session, settings: Settings, binding: Binding, stamp: str, *,
                    enabled: bool | None, simulation_opt_in: bool | None) -> None:
    before = (binding.notifications_enabled, binding.simulation_opt_in)
    if simulation_opt_in is not None:
        if simulation_opt_in and settings.app_mode is Mode.REAL:
            raise ApiError(422, "TELEGRAM_MODE_CONFLICT", "Simulation permission only applies in SIMULATION mode.")
        binding.simulation_opt_in = simulation_opt_in
    if enabled is not None:
        binding.notifications_enabled = enabled
    if before != (binding.notifications_enabled, binding.simulation_opt_in):
        binding.activated_at = stamp if binding.notifications_enabled and transport_opt_in(binding, settings) else None
        if binding.activated_at is None:
            disable_waiting(session, binding, stamp, "PREFERENCE_DISABLED", include_tests=False)


def preferences(db: Database, settings: Settings, owner: int, enabled: bool | None, sim: bool | None) -> None:
    with db.session(write=True) as session:
        binding = active_binding(session, owner)
        if binding is None or not configured_binding(binding, settings):
            raise ApiError(409, "TELEGRAM_LINK_REQUIRED", "Link your Telegram account first.")
        set_preferences(session, settings, binding, utc_text(datetime.now(UTC)), enabled=enabled, simulation_opt_in=sim)


def stage_alert(session: Session, event: NotificationEvent, outbox: DeliveryOutbox) -> None:
    binding = active_binding(session, outbox.recipient_reference)
    if (binding is None or not binding.notifications_enabled or binding.activated_at is None
            or event.created_at <= binding.activated_at):
        return
    if event.source == "SIMULASI" and (binding.mode != "SIMULATION" or not binding.simulation_opt_in):
        return
    if event.source == "REAL" and binding.mode != "REAL":
        return
    session.flush()
    session.add(Dispatch(outbox_id=outbox.id, binding_id=binding.id, transport="mock" if binding.bot_key == "mock" else "live",
                         state="PENDING", attempts=0, next_attempt_at=event.created_at,
                         created_at=event.created_at, updated_at=event.created_at))


def delivery_summary(row: Dispatch, event: NotificationEvent | None = None) -> dict:
    return {"id": row.id, "status": row.state, "attempts": row.attempts, "transport": row.transport,
            "kind": event.event_type if event else "TEST" if row.outbox_id is None else "ALERT", "created_at": row.created_at,
            "delivered_at": row.delivered_at, "last_error": row.error_code}


def test_delivery(db: Database, settings: Settings, owner: int) -> dict:
    with db.session(write=True) as session:
        binding = active_binding(session, owner)
        if binding is None or not configured_binding(binding, settings):
            raise ApiError(409, "TELEGRAM_LINK_REQUIRED", "Link your Telegram account first.")
        if not settings.telegram_ready or not settings.telegram_delivery_enabled or not transport_opt_in(binding, settings):
            raise ApiError(409, "TELEGRAM_DELIVERY_UNAVAILABLE", "Telegram delivery is not configured or permitted.")
        if settings.telegram_transport == "live" and settings.telegram_test_chat_id != str(binding.telegram_chat_id):
            raise ApiError(409, "TELEGRAM_TEST_CHAT_REQUIRED", "The linked chat must match the locally authorized test chat.")
        now = datetime.now(UTC)
        stamp = utc_text(now)
        last = session.scalar(select(Dispatch.id).join(Binding).where(
            Binding.user_id == owner, Dispatch.outbox_id.is_(None),
            Dispatch.created_at > utc_text(now - timedelta(seconds=60))).limit(1))
        if last:
            raise ApiError(429, "TELEGRAM_RATE_LIMIT", "Wait before sending another test.", headers={"Retry-After": "60"})
        row = Dispatch(binding_id=binding.id, transport=settings.telegram_transport, state="PENDING", attempts=0,
                       created_at=stamp, updated_at=stamp, next_attempt_at=stamp)
        session.add(row)
        session.flush()
        return delivery_summary(row)


def history(db: Database, owner: int, limit: int, offset: int) -> dict:
    with db.session() as session:
        rows = session.execute(select(Dispatch, NotificationEvent).join(Binding).outerjoin(DeliveryOutbox).outerjoin(
            NotificationEvent, NotificationEvent.id == DeliveryOutbox.event_id,
        ).where(Binding.user_id == owner).order_by(Dispatch.id.desc()).limit(limit + 1).offset(offset)).all()
        return {"items": [delivery_summary(row, event) for row, event in rows[:limit]], "has_more": len(rows) > limit,
                "limit": limit, "offset": offset}


def status(db: Database, settings: Settings, owner: int) -> dict:
    with db.session() as session:
        binding = active_binding(session, owner)
        connected = configured_binding(binding, settings)
        expiry = session.scalar(select(LinkToken.expires_at).where(
            LinkToken.user_id == owner, LinkToken.bot_key == settings.telegram_bot_key, LinkToken.consumed_at.is_(None),
            LinkToken.revoked_at.is_(None), LinkToken.expires_at > utc_text(datetime.now(UTC)),
        ).order_by(LinkToken.id.desc()).limit(1))
        last = session.scalar(select(Dispatch).where(Dispatch.binding_id == binding.id).order_by(Dispatch.id.desc()).limit(1)) if binding else None
        successful = session.scalar(select(Dispatch).where(
            Dispatch.binding_id == binding.id, Dispatch.state == "DELIVERED",
        ).order_by(Dispatch.delivered_at.desc()).limit(1)) if binding else None
        return {
            "configured": settings.telegram_ready, "polling_enabled": settings.telegram_polling_enabled,
            "transport": settings.telegram_transport, "mode": settings.app_mode.value,
            "linked": connected, "has_binding": binding is not None, "pending_expires_at": expiry,
            "account": {"username": binding.telegram_username, "linked_at": binding.linked_at} if connected else None,
            "notifications_enabled": bool(connected and binding.notifications_enabled),
            "simulation_opt_in": bool(connected and binding.simulation_opt_in),
            "simulation_delivery_allowed": settings.telegram_allow_simulation_delivery,
            "delivery_enabled": settings.telegram_ready and settings.telegram_delivery_enabled,
            "last_delivery": delivery_summary(last) if last else None,
            "last_success": {"at": successful.delivered_at, "transport": successful.transport} if successful else None,
        }
