"""Mappings for prediction, verification, and notification persistence."""
from sqlalchemy import Boolean, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column

from .models import Base


class Prediction(Base):
    __tablename__ = "predictions"
    id: Mapped[int] = mapped_column(primary_key=True)
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"))
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"))
    source_reading_id: Mapped[int] = mapped_column(ForeignKey("sensor_readings.id"))
    model_provider: Mapped[str]
    provider_version: Mapped[str]
    forecast_horizon_minutes: Mapped[int]
    source_timestamp: Mapped[str]
    target_timestamp: Mapped[str]
    predicted_soil_moisture_pct: Mapped[float | None]
    prediction_status: Mapped[str]
    source: Mapped[str]
    generated_at: Mapped[str]
    unavailable_reason: Mapped[str | None]


class PredictionJob(Base):
    __tablename__ = "prediction_jobs"
    reading_id: Mapped[int] = mapped_column(ForeignKey("sensor_readings.id"), primary_key=True, autoincrement=False)
    attempts: Mapped[int]
    next_attempt_at: Mapped[str]
    last_error: Mapped[str | None]


class AlertEpisode(Base):
    __tablename__ = "alert_episodes"
    id: Mapped[int] = mapped_column(primary_key=True)
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"))
    parameter: Mapped[str]
    severity: Mapped[str]
    opened_at: Mapped[str]
    resolved_at: Mapped[str | None]
    resolution_reason: Mapped[str | None]
    source: Mapped[str]


class WateringLog(Base):
    __tablename__ = "watering_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    occurred_at: Mapped[str]
    recorded_at: Mapped[str]
    volume_ml: Mapped[float | None]
    note: Mapped[str | None]
    idempotency_key: Mapped[str]
    verification_status: Mapped[str]
    verification_after: Mapped[str]
    initial_reading_id: Mapped[int | None] = mapped_column(ForeignKey("sensor_readings.id"))
    verified_reading_id: Mapped[int | None] = mapped_column(ForeignKey("sensor_readings.id"))
    verified_prediction_id: Mapped[int | None] = mapped_column(ForeignKey("predictions.id"))
    verified_at: Mapped[str | None]
    verification_result: Mapped[str | None]
    source: Mapped[str]
    recorded_via: Mapped[str]
    created_at: Mapped[str]
    updated_at: Mapped[str]


class NotificationEvent(Base):
    __tablename__ = "notification_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    event_key: Mapped[str]
    episode_id: Mapped[int | None] = mapped_column(ForeignKey("alert_episodes.id"))
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"))
    device_id: Mapped[int | None] = mapped_column(ForeignKey("devices.id"))
    watering_id: Mapped[int | None] = mapped_column(ForeignKey("watering_logs.id"))
    parameter: Mapped[str]
    event_type: Mapped[str]
    severity: Mapped[str]
    current_value: Mapped[float | None]
    predicted_value: Mapped[float | None]
    threshold_snapshot: Mapped[dict] = mapped_column(JSON)
    config_version: Mapped[int]
    reading_id: Mapped[int | None] = mapped_column(ForeignKey("sensor_readings.id"))
    prediction_id: Mapped[int | None] = mapped_column(ForeignKey("predictions.id"))
    message: Mapped[str]
    source: Mapped[str]
    created_at: Mapped[str]
    resolved_at: Mapped[str | None]
    resolution_reason: Mapped[str | None]


class DeliveryPreference(Base):
    __tablename__ = "delivery_preferences"
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"), primary_key=True, autoincrement=False)
    telegram_enabled: Mapped[bool] = mapped_column(Boolean)
    android_push_enabled: Mapped[bool] = mapped_column(Boolean)


class DeliveryOutbox(Base):
    __tablename__ = "delivery_outbox"
    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("notification_events.id"))
    channel: Mapped[str]
    recipient_reference: Mapped[int] = mapped_column(ForeignKey("users.id"))
    delivery_status: Mapped[str]
    delivery_scope: Mapped[str]
    attempts: Mapped[int]
    next_attempt_at: Mapped[str | None]
    last_error: Mapped[str | None]
    external_message_id: Mapped[str | None]
    created_at: Mapped[str]
    updated_at: Mapped[str]
    delivered_at: Mapped[str | None]
