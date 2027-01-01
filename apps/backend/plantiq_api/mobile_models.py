"""Additive persistence for the native Android channel."""
from sqlalchemy import Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .models import Base


class Installation(Base):
    __tablename__ = "mobile_installations"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    session_id: Mapped[int] = mapped_column(ForeignKey("auth_sessions.id"))
    installation_id: Mapped[str]
    push_token: Mapped[str]
    mode: Mapped[str]
    enabled: Mapped[bool] = mapped_column(Boolean)
    simulation_opt_in: Mapped[bool] = mapped_column(Boolean)
    activation_at: Mapped[str]
    updated_at: Mapped[str]
    revoked_at: Mapped[str | None]


class MobileWatering(Base):
    __tablename__ = "mobile_watering"
    watering_id: Mapped[int] = mapped_column(ForeignKey("watering_logs.id"), primary_key=True, autoincrement=False)


class ReadReceipt(Base):
    __tablename__ = "mobile_notification_read"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("notification_events.id"), primary_key=True)
    read_at: Mapped[str]


class AndroidDispatch(Base):
    __tablename__ = "android_dispatches"
    id: Mapped[int] = mapped_column(primary_key=True)
    outbox_id: Mapped[int] = mapped_column(ForeignKey("delivery_outbox.id"))
    installation_id: Mapped[int] = mapped_column(ForeignKey("mobile_installations.id"))
    activation_at: Mapped[str]
    transport: Mapped[str]
    state: Mapped[str]
    attempts: Mapped[int] = mapped_column(default=0)
    receipt_checks: Mapped[int] = mapped_column(default=0)
    due_at: Mapped[str | None]
    lease_until: Mapped[str | None]
    claim_key: Mapped[str | None]
    ticket_id: Mapped[str | None]
    error_code: Mapped[str | None]
    updated_at: Mapped[str]
