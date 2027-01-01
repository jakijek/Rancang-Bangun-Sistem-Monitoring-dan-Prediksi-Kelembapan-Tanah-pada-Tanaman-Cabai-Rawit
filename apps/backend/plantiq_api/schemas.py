"""Request validation and allowlisted API response models."""
from __future__ import annotations

from datetime import UTC, datetime
import re
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator

from .threshold_schemas import SensorThresholds

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Identifier = Annotated[str, StringConstraints(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]*$")]
SampleID = Annotated[str, StringConstraints(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]*$")]
Username = Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=3, max_length=64,
                                            pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")]
Description = Annotated[str, StringConstraints(max_length=2000)]
Percent = Annotated[float, Field(strict=True, ge=0, le=100, allow_inf_nan=False)]
Temperature = Annotated[float, Field(strict=True, ge=-40, le=125, allow_inf_nan=False)]
Lux = Annotated[float, Field(strict=True, ge=0, allow_inf_nan=False)]
ADC = Annotated[int, Field(strict=True, ge=0, le=4095)]
DeviceKind = Literal["VIRTUAL", "PHYSICAL"]
Source = Literal["SIMULASI", "REAL"]
Quality = Literal["VALID", "INVALID"]
TIMESTAMP_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})$")


def timestamp_text(value: object) -> str:
    if not isinstance(value, str) or not TIMESTAMP_PATTERN.fullmatch(value):
        raise ValueError("use a timezone-aware ISO 8601 timestamp with seconds")
    return value


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)


class LoginInput(InputModel):
    username: Username
    password: Annotated[str, Field(min_length=1, max_length=256)]


class ProvisionUser(LoginInput):
    password: Annotated[str, Field(min_length=12, max_length=256)]
    display_name: Name


class UserView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    display_name: str
    is_active: bool
    created_at: str
    updated_at: str


class SessionView(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_at: str


class PlantCreate(InputModel):
    name: Name
    species: Name = "Cabai Rawit"
    description: Description | None = None


class PlantPatch(InputModel):
    name: Name | None = None
    species: Name | None = None
    description: Description | None = None

    @model_validator(mode="after")
    def valid_patch(self) -> PlantPatch:
        if not self.model_fields_set or any(
            getattr(self, field) is None for field in self.model_fields_set & {"name", "species"}
        ):
            raise ValueError("provide a non-empty patch with non-null name/species")
        return self


class PlantView(PlantCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int
    is_active: bool
    created_at: str
    updated_at: str


class DeviceCreate(InputModel):
    plant_id: Annotated[int, Field(strict=True, gt=0, le=2**63 - 1)]
    device_identifier: Identifier
    device_name: Name
    device_kind: DeviceKind


class DevicePatch(InputModel):
    plant_id: Annotated[int, Field(strict=True, gt=0, le=2**63 - 1)] | None = None
    device_name: Name | None = None

    @model_validator(mode="after")
    def valid_patch(self) -> DevicePatch:
        if not self.model_fields_set or any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("provide a non-empty patch with non-null fields")
        return self


class DeviceView(DeviceCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int
    is_active: bool
    last_seen_at: str | None
    created_at: str
    updated_at: str


class DeviceProvisioned(DeviceView):
    device_token: str


class DeviceCapabilities(BaseModel):
    mode: Literal["SIMULATION", "REAL"]
    source: Source
    device_identifier: Identifier
    device_kind: DeviceKind


class MonitoringContext(BaseModel):
    mode: Literal["SIMULATION", "REAL"]
    source: Source
    poll_interval_seconds: int


class ReadingInput(InputModel):
    sample_id: SampleID
    device_id: Identifier
    timestamp: AwareDatetime
    soil_adc: ADC | None = None
    soil_moisture_pct: Percent | None
    temperature_c: Temperature | None
    humidity_pct: Percent | None
    light_lux: Lux | None = Field(default=None, deprecated=True, description="Legacy illuminance, archived only.")
    quality: Quality
    source: Source | None = None
    calibration_version: Identifier | None = None
    session_id: Identifier | None = None
    scenario_id: Identifier | None = None

    @field_validator("timestamp", mode="before")
    @classmethod
    def timestamp_is_text(cls, value: object) -> str:
        return timestamp_text(value)

    @field_validator("timestamp")
    @classmethod
    def timestamp_fits_utc(cls, value: datetime) -> datetime:
        try:
            return value.astimezone(UTC)
        except (ValueError, OverflowError):
            raise ValueError("timestamp must convert to UTC") from None

    @field_validator("quality", "source", mode="before")
    @classmethod
    def canonical_label(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value

    @model_validator(mode="after")
    def valid_sample_has_all_measurements(self) -> ReadingInput:
        if self.quality == "VALID" and None in (
            self.soil_moisture_pct, self.temperature_c, self.humidity_pct
        ):
            raise ValueError("VALID readings require all three active measurements")
        return self


class ReadingView(BaseModel):
    id: int
    sample_id: str
    device_id: str
    plant_id: int
    timestamp: str
    received_at: str
    soil_adc: int | None
    soil_moisture_pct: float | None
    temperature_c: float | None
    humidity_pct: float | None
    light_lux: float | None
    quality: Quality
    source: Source
    calibration_version: str | None
    session_id: str | None
    scenario_id: str | None
    created_at: str


class HistoryView(BaseModel):
    items: list[ReadingView]
    limit: int
    offset: int
    has_more: bool


class MetricStatistics(BaseModel):
    minimum: float | None
    maximum: float | None
    average: float | None


class StatisticsView(BaseModel):
    source: Source
    valid_count: int
    soil_moisture_pct: MetricStatistics
    temperature_c: MetricStatistics
    humidity_pct: MetricStatistics


class ReadingState(BaseModel):
    quality: Quality | None
    age_seconds: float | None
    freshness: Literal["NO_DATA", "FRESH", "STALE"]


class DeviceState(BaseModel):
    device_id: str
    last_seen_at: str | None
    last_valid_at: str | None = None
    status: Literal["NEVER_SEEN", "ONLINE", "OFFLINE", "INACTIVE"]


class LatestView(BaseModel):
    latest_received: ReadingView | None
    latest_valid: ReadingView | None
    latest_received_state: ReadingState
    latest_valid_state: ReadingState
    devices: list[DeviceState]
    stale_after_seconds: int
    threshold_config_version: int
    threshold_status: SensorThresholds
