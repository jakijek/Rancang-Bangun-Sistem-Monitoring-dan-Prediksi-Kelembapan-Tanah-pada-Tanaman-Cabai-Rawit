"""Lease and delivery state for Telegram work linked to the Phase 05 outbox."""
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe

from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import Settings
from .database import Database, utc_text
from .decision_models import DeliveryOutbox, DeliveryPreference, NotificationEvent
from .models import Plant, User
from .telegram_accounts import configured_binding, transport_opt_in
from .telegram_bot import single_line, wib
from .telegram_models import Binding, Dispatch
from .telegram_transport import Message, Transport, TransportError


@dataclass(frozen=True)
class Claim:
    dispatch_id: int
    key: str


def reflect(session: Session, row: Dispatch) -> None:
    if row.outbox_id is None:
        return
    outbox = session.get(DeliveryOutbox, row.outbox_id)
    outbox.delivery_status = {"CLAIMED": "PENDING", "UNCERTAIN": "FAILED"}.get(row.state, row.state)
    outbox.attempts, outbox.next_attempt_at = row.attempts, row.next_attempt_at
    outbox.last_error, outbox.updated_at = row.error_code, row.updated_at
    outbox.delivered_at = row.delivered_at
    outbox.external_message_id = str(row.remote_message_id) if row.remote_message_id is not None and row.transport == "live" else None


def eligible(session: Session, settings: Settings, row: Dispatch) -> tuple[Binding, NotificationEvent | None] | None:
    binding = session.get(Binding, row.binding_id)
    if not settings.telegram_ready or not settings.telegram_delivery_enabled or not configured_binding(binding, settings):
        return None
    if row.transport != settings.telegram_transport or not transport_opt_in(binding, settings):
        return None
    user = session.get(User, binding.user_id)
    if user is None or not user.is_active:
        return None
    if row.outbox_id is None:
        if row.transport == "live" and settings.telegram_test_chat_id != str(binding.telegram_chat_id):
            return None
        return binding, None
    outbox = session.get(DeliveryOutbox, row.outbox_id)
    event = session.get(NotificationEvent, outbox.event_id)
    plant = session.get(Plant, event.plant_id)
    pref = session.get(DeliveryPreference, plant.id)
    if (outbox.channel != "TELEGRAM" or outbox.recipient_reference != binding.user_id or plant.owner_id != binding.user_id
            or not plant.is_active or event.parameter == "light" or event.source != settings.app_mode.source
            or outbox.delivery_status == "DISABLED"
            or not binding.notifications_enabled or not binding.activated_at or event.created_at <= binding.activated_at
            or (pref is not None and not pref.telegram_enabled)):
        return None
    return binding, event


def claim(db: Database, settings: Settings, now: datetime) -> Claim | None:
    if not settings.telegram_ready or not settings.telegram_delivery_enabled:
        return None
    stamp = utc_text(now)
    with db.session(write=True) as session:
        expired = session.scalars(select(Dispatch).where(Dispatch.state == "CLAIMED", Dispatch.lease_until <= stamp).limit(50))
        for row in expired:
            row.state, row.error_code, row.updated_at = "UNCERTAIN", "LEASE_EXPIRED", stamp
            row.claim_key = row.lease_until = row.next_attempt_at = None
            reflect(session, row)
        due = session.scalars(select(Dispatch).join(Binding).where(
            Dispatch.state.in_(["PENDING", "RETRY"]), Dispatch.transport == settings.telegram_transport,
            Binding.bot_key == settings.telegram_bot_key, Binding.mode == settings.app_mode.value,
            Dispatch.next_attempt_at <= stamp,
        ).order_by(Dispatch.next_attempt_at, Dispatch.id).limit(32))
        for row in due:
            if eligible(session, settings, row) is None:
                row.state, row.error_code, row.updated_at = "DISABLED", "RECIPIENT_NOT_ELIGIBLE", stamp
                row.next_attempt_at = None
                reflect(session, row)
                continue
            row.state, row.updated_at, row.claim_key = "CLAIMED", stamp, token_urlsafe(18)
            row.attempts += 1
            row.lease_until = utc_text(now + timedelta(seconds=settings.telegram_request_timeout_seconds * 4 + 15))
            reflect(session, row)
            return Claim(row.id, row.claim_key)
    return None


def body(session: Session, event: NotificationEvent | None, source: str) -> Message:
    if event is None:
        return Message(f"PlantIQ · {source}\nNotifikasi uji Telegram.")
    plant = session.get(Plant, event.plant_id)
    lines = [f"PlantIQ · {event.source}", single_line(plant.name), single_line(event.message)]
    unit = {"soil": "%", "temperature": "°C", "humidity": "% RH"}.get(event.parameter)
    if event.current_value is not None and unit:
        lines.append(f"Saat ini {event.current_value:g} {unit}")
    if event.predicted_value is not None:
        lines.append(f"Prediksi +30 menit {event.predicted_value:g}%")
    minimum = event.threshold_snapshot.get("minimum")
    maximum = event.threshold_snapshot.get("maximum")
    if minimum is not None and unit:
        limit = f"{minimum:g}" if maximum is None else f"{minimum:g}–{maximum:g}"
        lines.append(f"Ambang {limit} {unit}")
    lines.append(wib(event.created_at))
    return Message("\n".join(lines))


def dispatch_one(db: Database, settings: Settings, transport: Transport, now: datetime | None = None) -> bool:
    clock = (lambda: now) if now is not None else (lambda: datetime.now(UTC))
    if transport.kind != settings.telegram_transport:
        return False
    ticket = claim(db, settings, clock())
    if ticket is None:
        return False
    # Recheck immediately before network I/O, outside the transaction holding the lease.
    with db.session(write=True) as session:
        row = session.get(Dispatch, ticket.dispatch_id)
        if row.claim_key != ticket.key or row.state != "CLAIMED":
            return True
        recipient = eligible(session, settings, row)
        if recipient is None:
            row.state, row.error_code, row.updated_at = "DISABLED", "RECIPIENT_NOT_ELIGIBLE", utc_text(clock())
            row.claim_key = row.lease_until = row.next_attempt_at = None
            reflect(session, row)
            return True
        binding, event = recipient
        chat_id, message = binding.telegram_chat_id, body(session, event, settings.app_mode.source)
    remote_id = None
    error = None
    try:
        remote_id = transport.send(chat_id, message)
    except TransportError as exc:
        error = exc
    with db.session(write=True) as session:
        row = session.get(Dispatch, ticket.dispatch_id)
        if row.claim_key != ticket.key or row.state != "CLAIMED":
            return True
        stamp = utc_text(clock())
        row.updated_at = stamp
        row.claim_key = row.lease_until = row.next_attempt_at = None
        if error is None:
            row.state, row.remote_message_id, row.delivered_at, row.error_code = "DELIVERED", remote_id, stamp, None
        else:
            row.error_code = error.code
            if error.disposition == "RETRY" and row.attempts <= settings.telegram_max_retries and error.retry_after <= 86400:
                delay = max(2 ** row.attempts, error.retry_after)
                row.state, row.next_attempt_at = "RETRY", utc_text(clock() + timedelta(seconds=delay))
            else:
                row.state = "UNCERTAIN" if error.disposition == "UNCERTAIN" else "FAILED"
        reflect(session, row)
    return True
