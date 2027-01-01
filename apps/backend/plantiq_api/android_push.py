"""Separate Expo delivery worker. Provider receipts are not device observations."""
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe
from time import sleep

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import Mode, Settings
from .database import Database, utc_text
from .decision_models import DeliveryOutbox, DeliveryPreference, NotificationEvent
from .mobile import active_session
from .mobile_models import AndroidDispatch, Installation
from .models import Plant, User


@dataclass(frozen=True)
class Outcome:
    status: str
    ticket: str | None = None
    code: str | None = None
    delay: int = 0


class MockPush:
    kind = "mock"

    def __init__(self):
        self.messages: list[dict] = []
        self.failure: Outcome | None = None

    def send(self, token: str, payload: dict) -> Outcome:
        self.messages.append(payload)
        if self.failure:
            return self.failure
        return Outcome("ACCEPTED", f"fixture-ticket-{len(self.messages)}")

    def receipt(self, ticket: str) -> Outcome:
        return Outcome("PROVIDER_OK")


class ExpoPush:
    kind = "expo"

    def __init__(self, settings: Settings, transport: httpx.BaseTransport | None = None):
        token = settings.android_push_access_token.get_secret_value()
        self.http = httpx.Client(
            base_url="https://exp.host/--/api/v2/push/", follow_redirects=False, trust_env=False, timeout=12,
            headers={"Authorization": "Bearer " + token} if token else {}, transport=transport,
        )

    def close(self):
        self.http.close()

    def request(self, method: str, data: dict, sending: bool) -> tuple[dict, Outcome | None]:
        try:
            response = self.http.post(method, json=data)
        except (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout):
            return {}, Outcome("RETRY", code="CONNECT_FAILED")
        except httpx.HTTPError:
            return {}, Outcome("UNCERTAIN" if sending else "RETRY", code="NETWORK_RESPONSE_UNKNOWN")
        try:
            body = response.json()
        except ValueError:
            body = {}
        body = body if isinstance(body, dict) else {}
        if response.status_code == 429:
            wait = response.headers.get("Retry-After", "")
            return {}, Outcome("RETRY", code="RATE_LIMIT", delay=int(wait) if re_ascii_delay(wait) else 0)
        if response.status_code >= 500:
            return {}, Outcome("RETRY" if body.get("errors") or not sending else "UNCERTAIN", code="SERVER_ERROR")
        if not response.is_success:
            return {}, Outcome("FAILED", code="PROVIDER_REJECTED")
        return body, None

    def send(self, token: str, payload: dict) -> Outcome:
        body, error = self.request("send", {"to": token, **payload}, True)
        if error:
            return error
        ticket = body.get("data")
        if isinstance(ticket, dict) and ticket.get("status") == "ok" and isinstance(ticket.get("id"), str):
            return Outcome("ACCEPTED", ticket=ticket["id"])
        if isinstance(ticket, dict) and ticket.get("status") == "error":
            return provider_error(ticket)
        return Outcome("UNCERTAIN", code="TICKET_RESPONSE_UNKNOWN")

    def receipt(self, ticket: str) -> Outcome:
        body, error = self.request("getReceipts", {"ids": [ticket]}, False)
        if error:
            return error
        results = body.get("data")
        item = results.get(ticket) if isinstance(results, dict) else None
        if isinstance(item, dict) and item.get("status") == "ok":
            return Outcome("PROVIDER_OK")
        if isinstance(item, dict) and item.get("status") == "error":
            result = provider_error(item)
            return Outcome("FAILED", code=result.code)
        return Outcome("RETRY", code="RECEIPT_PENDING")


def re_ascii_delay(value: str) -> bool:
    return value.isascii() and value.isdigit() and len(value) < 8


def provider_error(item: dict) -> Outcome:
    details = item.get("details")
    code = details.get("error") if isinstance(details, dict) else None
    if code == "DeviceNotRegistered":
        return Outcome("FAILED", code="DEVICE_NOT_REGISTERED")
    if code == "MessageRateExceeded":
        return Outcome("RETRY", code="RATE_LIMIT")
    return Outcome("FAILED", code="PROVIDER_REJECTED")


def eligible(session: Session, settings: Settings, row: AndroidDispatch, stamp: str):
    install = session.get(Installation, row.installation_id)
    outbox = session.get(DeliveryOutbox, row.outbox_id)
    event = session.get(NotificationEvent, outbox.event_id)
    plant = session.get(Plant, event.plant_id)
    owner = session.get(User, install.owner_id)
    prefs = session.get(DeliveryPreference, plant.id)
    if (outbox.channel != "ANDROID_PUSH" or outbox.delivery_status == "DISABLED" or not install.enabled
            or install.revoked_at or install.activation_at != row.activation_at or not plant.is_active
            or not owner.is_active or install.owner_id != plant.owner_id or outbox.recipient_reference != owner.id
            or not active_session(session, install.session_id, owner.id, stamp)
            or install.mode != settings.app_mode.value or event.source != settings.app_mode.source
            or (event.parameter == "light" and not row.ticket_id)
            or (prefs and not prefs.android_push_enabled) or (settings.app_mode is Mode.SIMULATION and
                not (settings.android_push_allow_simulation and install.simulation_opt_in))):
        return None, None
    return install, event


def work(db: Database, settings: Settings, transport: MockPush | ExpoPush, when: datetime | None = None) -> bool:
    if not settings.android_push_enabled or transport.kind != settings.android_push_transport:
        return False
    now = when or datetime.now(UTC)
    stamp = utc_text(now)
    key = token_urlsafe(16)
    with db.session(write=True) as session:
        for expired in session.scalars(select(AndroidDispatch).where(AndroidDispatch.state.in_(["CLAIMED", "RECEIPT_CHECK"]),
                                                                     AndroidDispatch.lease_until <= stamp).limit(32)):
            expired.state = "ACCEPTED" if expired.state == "RECEIPT_CHECK" else "UNCERTAIN"
            expired.error_code, expired.updated_at = "LEASE_EXPIRED", stamp
            expired.lease_until = expired.claim_key = None
        row = session.scalar(select(AndroidDispatch).where(AndroidDispatch.transport == transport.kind,
            AndroidDispatch.state.in_(["PENDING", "RETRY", "ACCEPTED"]), AndroidDispatch.due_at <= stamp)
            .order_by(AndroidDispatch.due_at, AndroidDispatch.id).limit(1))
        if row is None:
            return False
        ticket = row.ticket_id
        row_id = row.id
        row.state = "RECEIPT_CHECK" if ticket else "CLAIMED"
        row.claim_key = key
        row.lease_until = utc_text(now + timedelta(minutes=2))
        if ticket:
            row.receipt_checks += 1
        else:
            row.attempts += 1
    with db.session(write=True) as session:
        row = session.get(AndroidDispatch, row_id)
        if row.claim_key != key:
            return True
        installation, event = eligible(session, settings, row, stamp)
        if installation is None:
            row.state, row.error_code, row.updated_at = "DISABLED", "NOT_ELIGIBLE", stamp
            row.claim_key = row.lease_until = row.due_at = None
            return True
        token = installation.push_token
        payload = {
            "title": f"PlantIQ · {event.source}", "body": "Ada pembaruan pemantauan. Buka PlantIQ untuk melihat detail.",
            "channelId": "plantiq", "data": {"eventId": event.id, "source": event.source},
        }
    outcome = transport.receipt(ticket) if ticket else transport.send(token, payload)
    now = when or datetime.now(UTC)
    with db.session(write=True) as session:
        row = session.get(AndroidDispatch, row_id)
        if row.claim_key != key:
            return True
        row.claim_key = row.lease_until = row.due_at = None
        row.updated_at = utc_text(now)
        row.state, row.error_code = outcome.status, outcome.code
        if outcome.status == "ACCEPTED":
            row.ticket_id = outcome.ticket
            row.due_at = utc_text(now + timedelta(minutes=15))
        elif outcome.status == "RETRY":
            count = row.receipt_checks if ticket else row.attempts
            if count >= (8 if ticket else 4) or outcome.delay > 86400:
                row.state = "UNCERTAIN" if ticket else "FAILED"
            else:
                row.state = "ACCEPTED" if ticket else "RETRY"
                delay = max(outcome.delay, min(7200, (60 if ticket else 1) * 2**count))
                row.due_at = utc_text(now + timedelta(seconds=delay))
        if outcome.code == "DEVICE_NOT_REGISTERED":
            install = session.get(Installation, row.installation_id)
            if install.push_token == token and install.activation_at == row.activation_at:
                install.revoked_at = row.updated_at
    return True


def run(db: Database, settings: Settings) -> int:
    if not settings.android_push_enabled:
        raise ValueError("Android push is disabled.")
    adapter = ExpoPush(settings) if settings.android_push_transport == "expo" else MockPush()
    print(f"PlantIQ Android worker ({adapter.kind}, {settings.app_mode.value}). Ctrl+C to stop.", flush=True)
    try:
        while True:
            if not work(db, settings, adapter):
                sleep(1)
    except KeyboardInterrupt:
        return 0
    finally:
        if isinstance(adapter, ExpoPush):
            adapter.close()
