"""Environment configuration for the domain API and local management CLI."""
from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum
from hashlib import sha256
import os
import re
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError, field_validator, model_validator
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

ROOT = Path(__file__).resolve().parents[3]


class Mode(StrEnum):
    SIMULATION = "SIMULATION"
    REAL = "REAL"

    @property
    def source(self) -> str:
        return "SIMULASI" if self is Mode.SIMULATION else "REAL"

    @property
    def device_kind(self) -> str:
        return "VIRTUAL" if self is Mode.SIMULATION else "PHYSICAL"


def default_db(mode: Mode) -> Path:
    return ROOT / "data" / f"plantiq_{mode.value.lower()}.sqlite3"


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True, hide_input_in_errors=True)

    app_name: str = Field(default="PlantIQ API", min_length=1, max_length=80)
    app_env: str = Field(default="development", pattern=r"^(development|test|production)$")
    app_mode: Mode = Mode.SIMULATION
    app_host: str = Field(default="127.0.0.1", min_length=1)
    app_port: int = Field(default=8000, ge=1, le=65535)
    database_url: str | None = None
    app_secret: SecretStr = SecretStr("")
    token_expiry: int = Field(default=3600, ge=1, le=86400)
    device_stale_after_seconds: int = Field(default=600, ge=1, le=86400)
    web_poll_interval_seconds: int = Field(default=7, ge=1, le=120)
    prediction_provider: Literal["AUTO", "SIMULATION", "REAL_MODEL"] = "AUTO"
    telegram_enabled: bool = False
    telegram_bot_token: SecretStr = SecretStr("")
    telegram_bot_username: str = Field(default="", pattern=r"^(?:[A-Za-z][A-Za-z0-9_]{3,28}[Bb][Oo][Tt])?$")
    telegram_transport: Literal["mock", "live"] = "mock"
    telegram_polling_enabled: bool = False
    telegram_delivery_enabled: bool = False
    telegram_link_ttl_seconds: int = Field(default=300, ge=30, le=900)
    telegram_test_chat_id: str = Field(default="", pattern=r"^(?:[1-9][0-9]{0,15})?$")
    telegram_allow_simulation_delivery: bool = False
    telegram_max_retries: int = Field(default=3, ge=0, le=5)
    telegram_request_timeout_seconds: int = Field(default=10, ge=2, le=25)
    plantiq_dashboard_url: str = ""
    android_push_enabled: bool = False
    android_push_transport: Literal["mock", "expo"] = "mock"
    android_push_allow_simulation: bool = False
    android_push_access_token: SecretStr = SecretStr("")
    allowed_origins: tuple[str, ...] = ()
    log_level: str = Field(default="info", pattern=r"^(critical|error|warning|info|debug)$")
    display_timezone: str = "Asia/Jakarta"

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> Settings:
        environ = os.environ if environ is None else environ
        values = {field: environ[field.upper()] for field in cls.model_fields if field.upper() in environ}
        if "allowed_origins" in values:
            values["allowed_origins"] = tuple(
                part.strip() for part in values["allowed_origins"].split(",") if part.strip()
            )
        try:
            return cls.model_validate(values)
        except ValidationError as exc:
            # Report only controlled field names/messages, never validation inputs.
            issues = "; ".join(
                f"{'.'.join(str(item).upper() for item in error['loc']) or 'SETTINGS'}: {error['msg']}"
                for error in exc.errors(include_input=False, include_context=False, include_url=False)
            )
            raise ValueError(issues) from None

    @field_validator("display_timezone")
    @classmethod
    def timezone_exists(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("use a valid IANA timezone") from None
        return value

    @field_validator("plantiq_dashboard_url")
    @classmethod
    def dashboard_address(cls, value: str) -> str:
        if not value:
            return value
        try:
            url = urlsplit(value)
            valid = (url.scheme in {"http", "https"} and url.hostname and not url.username and not url.password
                     and not url.query and not url.fragment and not any(ch.isspace() or ch == "\\" for ch in value)
                     and (url.scheme == "https" or url.hostname in {"127.0.0.1", "localhost", "::1"}))
            _ = url.port
        except ValueError:
            valid = False
        if not valid:
            raise ValueError("use an HTTPS dashboard URL or local HTTP URL without credentials, query or fragment")
        return value

    @property
    def telegram_ready(self) -> bool:
        token = self.telegram_bot_token.get_secret_value()
        return self.telegram_enabled and (self.telegram_transport == "mock" or
            re.fullmatch(r"[0-9]{5,16}:[A-Za-z0-9_-]{20,128}", token) is not None)

    @property
    def telegram_bot_key(self) -> str:
        if self.telegram_transport == "mock":
            return "mock"
        return sha256(self.telegram_bot_token.get_secret_value().encode()).hexdigest()

    @field_validator("allowed_origins")
    @classmethod
    def exact_http_origins(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        for value in values:
            try:
                origin = urlsplit(value)
                _ = origin.port
                valid = (
                    origin.scheme in {"http", "https"} and origin.hostname and not origin.username
                    and not origin.password and not origin.path and not origin.query and not origin.fragment
                    and "*" not in value and not any(char.isspace() for char in value)
                )
            except ValueError:
                valid = False
            if not valid:
                raise ValueError("use exact HTTP(S) origins without paths or wildcards")
        return values

    @property
    def database_path(self) -> Path:
        if self.database_url is None:
            return default_db(self.app_mode).resolve()
        try:
            url = make_url(self.database_url)
        except ArgumentError:
            raise ValueError("DATABASE_URL must be a local SQLite file URL") from None
        if (
            url.drivername not in {"sqlite", "sqlite+pysqlite"} or not url.database or url.query
            or url.database == ":memory:" or url.database.startswith("file:") or url.host
            or url.username or url.password or url.port
        ):
            raise ValueError("DATABASE_URL must be a local SQLite file URL")
        path = Path(url.database)
        return (path if path.is_absolute() else ROOT / path).resolve()

    @model_validator(mode="after")
    def safe_mode(self) -> Settings:
        if self.app_mode is Mode.REAL and self.prediction_provider == "SIMULATION":
            raise ValueError("REAL mode cannot use the SIMULATION prediction provider")
        other_mode = Mode.REAL if self.app_mode is Mode.SIMULATION else Mode.SIMULATION
        path = self.database_path
        other_path = default_db(other_mode).resolve()
        if path == other_path or (path.exists() and other_path.exists() and path.samefile(other_path)):
            raise ValueError("DATABASE_URL points to the other mode's reserved database")
        secret = self.app_secret.get_secret_value()
        if self.app_mode is Mode.REAL or self.app_env == "production":
            if (
                not self.database_url or len(secret.encode()) < 32 or len(set(secret)) < 12
                or any(marker in secret.casefold() for marker in ("change-me", "changeme", "replace-me", "placeholder"))
            ):
                raise ValueError("REAL/production requires an explicit DATABASE_URL and strong APP_SECRET")
            if any(not value.startswith("https://") for value in self.allowed_origins):
                raise ValueError("REAL/production requires HTTPS browser origins")
        if self.app_env != "production" and self.app_host not in {"127.0.0.1", "::1", "localhost"}:
            raise ValueError("local environments must bind to loopback")
        return self
