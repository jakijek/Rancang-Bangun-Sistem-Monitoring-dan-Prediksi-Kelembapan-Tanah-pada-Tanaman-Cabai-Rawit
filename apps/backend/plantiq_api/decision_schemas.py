"""Phase 05 request and allowlisted response models."""
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, BeforeValidator, ConfigDict, Field, StrictBool

from .schemas import InputModel, Source, timestamp_text


class WateringInput(InputModel):
    occurred_at: Annotated[AwareDatetime, BeforeValidator(timestamp_text)] | None = None
    volume_ml: Annotated[float, Field(strict=True, gt=0, le=10000, allow_inf_nan=False)] | None = None
    note: Annotated[str, Field(max_length=200)] | None = None
    idempotency_key: Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{7,127}$")]


class Preferences(InputModel):
    telegram_enabled: StrictBool
    android_push_enabled: StrictBool


class RecordView(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PredictionView(RecordView):
    id: int
    plant_id: int
    device_id: int
    source_reading_id: int
    model_provider: str
    provider_version: str
    forecast_horizon_minutes: Literal[30]
    source_timestamp: str
    target_timestamp: str
    predicted_soil_moisture_pct: float | None
    prediction_status: Literal["AVAILABLE", "UNAVAILABLE"]
    source: Source
    generated_at: str
    unavailable_reason: str | None


class WateringView(RecordView):
    id: int
    plant_id: int
    user_id: int
    occurred_at: str
    recorded_at: str
    volume_ml: float | None
    note: str | None
    verification_status: Literal["PENDING", "VERIFIED_RECOVERED", "VERIFIED_STILL_LOW"]
    verification_after: str
    initial_reading_id: int | None
    verified_reading_id: int | None
    verified_prediction_id: int | None
    verified_at: str | None
    verification_result: str | None
    source: Source
    recorded_via: Literal["WEB", "TELEGRAM", "ANDROID"]


class EpisodeView(RecordView):
    id: int
    plant_id: int
    parameter: str
    severity: str
    opened_at: str
    resolved_at: str | None
    resolution_reason: str | None
    source: Source


class EventView(RecordView):
    id: int
    episode_id: int | None
    plant_id: int
    device_id: int | None
    watering_id: int | None
    parameter: str
    event_type: str
    severity: str
    current_value: float | None
    predicted_value: float | None
    threshold_snapshot: dict
    config_version: int
    reading_id: int | None
    prediction_id: int | None
    message: str
    source: Source
    created_at: str
    resolved_at: str | None
    resolution_reason: str | None


class Recommendation(BaseModel):
    status: Literal["NORMAL", "EARLY_WARNING", "LOW_MOISTURE", "UNKNOWN", "STALE"]
    message: str
    detail: str | None
    reason: str | None
    current: float | None
    reading_id: int | None
    reading_timestamp: str | None
    minimum: int
    config_version: int


class Page[Item](BaseModel):
    items: list[Item]
    limit: int
    offset: int
    has_more: bool


class PredictionsPage(Page[PredictionView]):
    source: Source
    prediction: PredictionView | None
    prediction_status: Literal["AVAILABLE", "UNAVAILABLE"]
    unavailable_reason: str | None
    recommendation: Recommendation


class WateringPage(Page[WateringView]):
    pending: WateringView | None


class NotificationsPage(Page[EventView]):
    active_alerts: list[EpisodeView]
    delivery_preferences: Preferences
    delivery_available: Literal[False] = False
