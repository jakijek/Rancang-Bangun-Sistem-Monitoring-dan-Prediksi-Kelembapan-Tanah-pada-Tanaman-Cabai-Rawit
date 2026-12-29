"""Persistent Telegram identities, action receipts and delivery leases."""
from sqlalchemy import Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .models import Base


class Binding(Base):
    __tablename__ = "telegram_bindings"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    bot_key: Mapped[str]
    mode: Mapped[str]
    telegram_user_id: Mapped[int]
    telegram_chat_id: Mapped[int]
    telegram_username: Mapped[str | None]
    linked_at: Mapped[str]
    revoked_at: Mapped[str | None]
    last_activity_at: Mapped[str]
    notifications_enabled: Mapped[bool] = mapped_column(Boolean)
    simulation_opt_in: Mapped[bool] = mapped_column(Boolean)
    activated_at: Mapped[str | None]


class LinkToken(Base):
    __tablename__ = "telegram_link_tokens"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    bot_key: Mapped[str]
    mode: Mapped[str]
    token_hash: Mapped[str]
    created_at: Mapped[str]
    expires_at: Mapped[str]
    consumed_at: Mapped[str | None]
    revoked_at: Mapped[str | None]


class UpdateReceipt(Base):
    __tablename__ = "telegram_update_receipts"
    bot_key: Mapped[str] = mapped_column(primary_key=True)
    update_id: Mapped[int] = mapped_column(primary_key=True)
    processed_at: Mapped[str]


class Action(Base):
    __tablename__ = "telegram_actions"
    action_key: Mapped[str] = mapped_column(primary_key=True)
    binding_id: Mapped[int] = mapped_column(ForeignKey("telegram_bindings.id"))
    plant_id: Mapped[int | None] = mapped_column(ForeignKey("plants.id"))
    action_type: Mapped[str]
    expires_at: Mapped[str]
    completed_at: Mapped[str | None]


class Dispatch(Base):
    __tablename__ = "telegram_dispatches"
    id: Mapped[int] = mapped_column(primary_key=True)
    outbox_id: Mapped[int | None] = mapped_column(ForeignKey("delivery_outbox.id"))
    binding_id: Mapped[int] = mapped_column(ForeignKey("telegram_bindings.id"))
    transport: Mapped[str]
    state: Mapped[str]
    attempts: Mapped[int]
    next_attempt_at: Mapped[str | None]
    lease_until: Mapped[str | None]
    claim_key: Mapped[str | None]
    error_code: Mapped[str | None]
    remote_message_id: Mapped[int | None]
    created_at: Mapped[str]
    updated_at: Mapped[str]
    delivered_at: Mapped[str | None]


class DeviceNoticeState(Base):
    __tablename__ = "device_notification_state"
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), primary_key=True, autoincrement=False)
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"))
    state: Mapped[str]
    transition_count: Mapped[int]
