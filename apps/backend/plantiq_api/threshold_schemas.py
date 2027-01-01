"""Versioned threshold configuration and current-reading response types."""
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, ValidationInfo, field_serializer, field_validator


Version = Annotated[int, Field(strict=True, ge=1, le=2**53 - 1)]
Soil = Annotated[int, Field(strict=True, ge=1, le=99)]
TemperatureLimit = Annotated[float, Field(strict=True, ge=-20, le=80, allow_inf_nan=False)]
HumidityLimit = Annotated[float, Field(strict=True, ge=0, le=100, allow_inf_nan=False)]
LuxLimit = Annotated[float, Field(strict=True, ge=0, le=65535, allow_inf_nan=False)]


class ThresholdValues(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    soil_min_pct: Soil
    temperature_min_c: TemperatureLimit
    temperature_max_c: TemperatureLimit
    temperature_enabled: StrictBool
    humidity_min_pct: HumidityLimit
    humidity_max_pct: HumidityLimit
    humidity_enabled: StrictBool
    light_min_lux: LuxLimit | None = Field(default=None, deprecated=True)
    light_max_lux: LuxLimit | None = Field(default=None, deprecated=True)
    light_enabled: StrictBool | None = Field(default=None, deprecated=True)

    @field_validator("temperature_min_c", "temperature_max_c", "humidity_min_pct", "humidity_max_pct",
                     "light_min_lux", "light_max_lux")
    @classmethod
    def precision_and_order(cls, value: float | None, info: ValidationInfo) -> float | None:
        if value is None:
            return None
        field = info.field_name
        scaled = Decimal(str(value)) * (1 if field.startswith("light_") else 10)
        if scaled != scaled.to_integral_value():
            raise ValueError("Use whole lux or one decimal place for temperature and RH.")
        if "_max_" in field:
            minimum = info.data.get(field.replace("_max_", "_min_"))
            if minimum is not None and value <= minimum:
                raise ValueError("Maximum must be greater than minimum.")
        return value


class ThresholdReset(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    expected_version: Version


class ThresholdUpdate(ThresholdValues, ThresholdReset):
    pass


class ThresholdView(ThresholdValues):
    model_config = ConfigDict(from_attributes=True)
    plant_id: int
    config_version: Version
    created_at: str
    updated_at: str

    @field_serializer("light_enabled")
    def retired_light_flag(self, _historical_value: bool | None) -> bool:
        return False


class SoilStatus(BaseModel):
    value: float | None
    minimum: int
    status: Literal["ABOVE_THRESHOLD", "AT_OR_BELOW_THRESHOLD", "UNKNOWN"]


class EnvironmentalStatus(BaseModel):
    value: float | None
    minimum: float
    maximum: float
    enabled: bool
    status: Literal["BELOW_MINIMUM", "WITHIN_RANGE", "ABOVE_MAXIMUM", "DISABLED", "UNKNOWN"]


class SensorThresholds(BaseModel):
    soil: SoilStatus
    temperature: EnvironmentalStatus
    humidity: EnvironmentalStatus
    light: EnvironmentalStatus
