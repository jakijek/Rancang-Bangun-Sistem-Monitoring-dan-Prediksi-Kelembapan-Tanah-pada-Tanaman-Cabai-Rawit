"""Validate process environment and CLI overrides before opening a connection."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from ipaddress import ip_address
from math import isfinite
import os
import re
from urllib.parse import urlsplit

from .scenarios import SCENARIOS

IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}")
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
HOST = re.compile(r"[A-Za-z0-9.-]+")


class ConfigError(ValueError):
    """A safe, actionable error with no untrusted input values."""


def origin_url(value: str, allow_remote: bool) -> str:
    try:
        if any(ch.isspace() or ord(ch) < 32 for ch in value) or any(ch in value for ch in "?#\\"):
            raise ValueError
        parts = urlsplit(value)
        host = parts.hostname
        port = parts.port
        if (parts.scheme not in {"http", "https"} or not host or parts.username is not None
                or parts.password is not None or parts.path not in {"", "/"} or port == 0):
            raise ValueError
        try:
            loopback = ip_address(host).is_loopback and "%" not in host
        except ValueError:
            if not HOST.fullmatch(host):
                raise ValueError from None
            loopback = host == "localhost"
        if not loopback and (parts.scheme != "https" or not allow_remote):
            raise ValueError
        return f"{parts.scheme}://{parts.netloc}"
    except ValueError:
        raise ConfigError("API URL must be a loopback HTTP(S) origin or an explicitly enabled remote HTTPS origin.") from None


def number(value: object, key: str, low: float, high: float) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError, OverflowError):
        parsed = float("nan")
    if not isfinite(parsed) or not low <= parsed <= high:
        raise ConfigError(f"{key} must be a finite number from {low:g} to {high:g}.")
    return parsed


def integer(value: object, key: str, low: int, high: int) -> int:
    try:
        parsed = int(str(value), 10)
    except (ValueError, TypeError, OverflowError):
        raise ConfigError(f"{key} must be an integer from {low} to {high}.") from None
    if not low <= parsed <= high:
        raise ConfigError(f"{key} must be an integer from {low} to {high}.")
    return parsed


@dataclass(frozen=True)
class Config:
    api_base_url: str
    device_id: str
    device_token: str = field(repr=False)
    scenario: str = "normal"
    interval_seconds: float = 300.0
    seed: int = 42
    count: int | None = 1
    duration_seconds: float | None = None
    timeout_seconds: float = 5.0
    max_retries: int = 3
    retry_backoff_seconds: float = 0.5
    max_backoff_seconds: float = 30.0
    offline_seconds: float = 610.0
    delay_seconds: float = 10.0
    noise: float = 0.0
    log_level: str = "INFO"
    dry_run: bool = False
    allow_remote: bool = False

    @classmethod
    def load(cls, overrides: Mapping[str, object] | None = None,
             environ: Mapping[str, str] | None = None) -> Config:
        args = {} if overrides is None else overrides
        env = os.environ if environ is None else environ

        def setting(key: str, default: object = None) -> object:
            override = args.get(key)
            return override if override is not None else env.get(f"SIMULATOR_{key.upper()}", default)

        dry_run = bool(args.get("dry_run"))
        scenario = str(setting("scenario", "normal"))
        if scenario not in SCENARIOS:
            raise ConfigError("Unknown scenario. Use list-scenarios to see the supported names.")
        device_id = str(setting("device_id", ""))
        token = env.get("SIMULATOR_DEVICE_TOKEN", "")
        if not IDENTIFIER.fullmatch(device_id) or (token and token in device_id):
            raise ConfigError("Set a valid SIMULATOR_DEVICE_ID for the virtual device.")
        if not dry_run and not TOKEN.fullmatch(token):
            raise ConfigError("Set SIMULATOR_DEVICE_TOKEN to the credential issued to this virtual device.")
        allow_remote = bool(args.get("allow_remote"))
        url = origin_url(str(setting("api_base_url", "http://127.0.0.1:8000")), allow_remote)
        count_input, duration_input = setting("count"), setting("duration_seconds")
        continuous = bool(args.get("continuous"))
        if continuous and (count_input is not None or duration_input is not None):
            raise ConfigError("--continuous cannot be combined with count or duration, including environment limits.")
        count = integer(count_input, "count", 1, 1_000_000) if count_input is not None else None
        duration = number(duration_input, "duration", 0.001, 2_592_000) if duration_input is not None else None
        if count is None and duration is None and not continuous:
            count = 2 if scenario == "offline-reconnect" else 1
        if scenario == "offline-reconnect" and count == 1:
            raise ConfigError("offline-reconnect requires at least two samples or a duration-based run.")
        backoff = number(setting("retry_backoff_seconds", 0.5), "retry backoff", 0.001, 120)
        cap = number(setting("max_backoff_seconds", 30), "maximum backoff", backoff, 120)
        log = str(setting("log_level", "INFO")).upper()
        if log not in {"DEBUG", "INFO", "WARNING", "ERROR"}:
            raise ConfigError("Log level must be DEBUG, INFO, WARNING, or ERROR.")

        return cls(
            api_base_url=url, device_id=device_id, device_token=token, scenario=scenario,
            interval_seconds=number(setting("interval_seconds", 300), "interval", 0.001, 86400),
            seed=integer(setting("seed", 42), "seed", -(2**63), 2**63 - 1),
            count=count, duration_seconds=duration,
            timeout_seconds=number(setting("timeout_seconds", 5), "timeout", 0.01, 120),
            max_retries=integer(setting("max_retries", 3), "maximum retries", 0, 8),
            retry_backoff_seconds=backoff, max_backoff_seconds=cap,
            offline_seconds=number(setting("offline_seconds", 610), "offline period", 0.001, 86400),
            delay_seconds=number(setting("delay_seconds", 10), "delay", 0.001, 86400),
            noise=number(setting("noise", 0), "noise", 0, 1), log_level=log,
            dry_run=dry_run, allow_remote=allow_remote,
        )
