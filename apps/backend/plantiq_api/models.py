"""SQLAlchemy mappings for the Phase 01 schema."""
from sqlalchemy import Boolean, Float, ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True)
    password_hash: Mapped[str]
    display_name: Mapped[str]
    is_active: Mapped[bool] = mapped_column(Boolean)
    created_at: Mapped[str]
    updated_at: Mapped[str]


class AuthSession(Base):
    __tablename__ = "auth_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    token_hash: Mapped[str] = mapped_column(unique=True)
    created_at: Mapped[str]
    expires_at: Mapped[str]
    revoked_at: Mapped[str | None]


class LoginLimit(Base):
    __tablename__ = "login_limits"

    key: Mapped[str] = mapped_column(primary_key=True)
    attempts: Mapped[int]
    resets_at: Mapped[str]


class Plant(Base):
    __tablename__ = "plants"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    name: Mapped[str]
    species: Mapped[str]
    description: Mapped[str | None]
    is_active: Mapped[bool] = mapped_column(Boolean)
    created_at: Mapped[str]
    updated_at: Mapped[str]


class ThresholdSetting(Base):
    __tablename__ = "threshold_settings"

    id: Mapped[int] = mapped_column(primary_key=True)
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"), unique=True)
    soil_min_pct: Mapped[int]
    temperature_min_c: Mapped[float]
    temperature_max_c: Mapped[float]
    temperature_enabled: Mapped[bool]
    humidity_min_pct: Mapped[float]
    humidity_max_pct: Mapped[float]
    humidity_enabled: Mapped[bool]
    light_min_lux: Mapped[float]
    light_max_lux: Mapped[float]
    light_enabled: Mapped[bool]
    config_version: Mapped[int]
    created_at: Mapped[str]
    updated_at: Mapped[str]


class Device(Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"))
    device_identifier: Mapped[str] = mapped_column(unique=True)
    device_name: Mapped[str]
    credential_hash: Mapped[str | None] = mapped_column(unique=True)
    device_kind: Mapped[str]
    is_active: Mapped[bool] = mapped_column(Boolean)
    last_seen_at: Mapped[str | None]
    created_at: Mapped[str]
    updated_at: Mapped[str]


class Reading(Base):
    __tablename__ = "sensor_readings"

    id: Mapped[int] = mapped_column(primary_key=True)
    sample_id: Mapped[str]
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"))
    device_identifier: Mapped[str]
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"))
    timestamp: Mapped[str]
    received_at: Mapped[str]
    soil_adc: Mapped[int | None] = mapped_column(Integer)
    soil_moisture_pct: Mapped[float | None] = mapped_column(Float)
    temperature_c: Mapped[float | None] = mapped_column(Float)
    humidity_pct: Mapped[float | None] = mapped_column(Float)
    light_lux: Mapped[float | None] = mapped_column(Float)
    quality: Mapped[str]
    source: Mapped[str]
    calibration_version: Mapped[str | None]
    session_id: Mapped[str | None]
    scenario_id: Mapped[str | None]
    payload_hash: Mapped[str]
    created_at: Mapped[str]
