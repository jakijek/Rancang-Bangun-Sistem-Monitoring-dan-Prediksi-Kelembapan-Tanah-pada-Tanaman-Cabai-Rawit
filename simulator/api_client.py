"""Device-authenticated REST client with bounded, byte-for-byte replay."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
import json
from random import Random

import httpx

from .clock import Clock
from .config import Config, origin_url

CAPABILITIES_PATH = "/api/v1/telemetry/capabilities"
READINGS_PATH = "/api/v1/readings"
ECHO_FIELDS = (
    "sample_id", "device_id", "timestamp", "soil_adc", "soil_moisture_pct", "temperature_c",
    "humidity_pct", "light_lux", "quality", "source", "calibration_version", "session_id", "scenario_id",
)


class DeliveryError(Exception):
    """Safe client failure category. Response bodies and exceptions stay private."""


@dataclass(frozen=True)
class Receipt:
    status: int
    reading_id: int | None = None
    error_code: str | None = None


def object_json(response: httpx.Response) -> dict:
    try:
        data = response.json()
    except (ValueError, UnicodeError):
        raise DeliveryError("invalid_response") from None
    if not isinstance(data, dict):
        raise DeliveryError("invalid_response")
    return data


def retry_after(value: str | None, now: datetime) -> float | None:
    if value is None:
        return None
    if value.isascii() and value.isdecimal():
        # Preserve the server's lower bound without converting unbounded integers.
        digits = value.lstrip("0") or "0"
        return float(digits) if len(digits) <= 12 else float("inf")
    try:
        timestamp = parsedate_to_datetime(value)
        if timestamp.utcoffset() is not None:
            return max(0.0, (timestamp.astimezone(UTC) - now).total_seconds())
    except (TypeError, ValueError, OverflowError):
        pass
    return None


def result_code(status: int) -> str:
    return {
        400: "invalid_request", 401: "device_authentication_failed", 403: "device_forbidden",
        409: "sample_conflict", 422: "invalid_payload", 429: "rate_limited",
    }.get(status, "transient_server_error" if 500 <= status < 600 else "unexpected_http_status")


class ApiClient:
    def __init__(self, config: Config, clock: Clock, transport: httpx.BaseTransport | None = None):
        self.config = config
        self.clock = clock
        self.jitter = Random(config.seed)
        self.verified = False
        self.http = httpx.Client(
            base_url=origin_url(config.api_base_url, config.allow_remote),
            timeout=config.timeout_seconds, trust_env=False,
            verify=True, follow_redirects=False, transport=transport,
            headers={"X-Device-Token": config.device_token, "Accept": "application/json"},
        )

    def __enter__(self) -> ApiClient:
        self.http.__enter__()
        return self

    def __exit__(self, *exc_info) -> None:
        self.http.__exit__(*exc_info)

    def _timeout(self, deadline: float | None) -> float:
        if deadline is None:
            return self.config.timeout_seconds
        remaining = deadline - self.clock.monotonic()
        if remaining <= 0:
            raise DeliveryError("duration_elapsed")
        return min(self.config.timeout_seconds, remaining)

    def verify_target(self, deadline: float | None = None) -> None:
        self.verified = False
        try:
            response = self.http.get(CAPABILITIES_PATH, timeout=self._timeout(deadline))
        except httpx.TimeoutException:
            raise DeliveryError("preflight_timeout") from None
        except httpx.TransportError:
            raise DeliveryError("preflight_connection_failure") from None
        if response.status_code != 200:
            if response.status_code in {401, 403}:
                raise DeliveryError(result_code(response.status_code))
            raise DeliveryError("capabilities_unavailable")
        data = object_json(response)
        if data.get("mode") == "REAL":
            raise DeliveryError("real_target_refused")
        if data.get("mode") != "SIMULATION" or data.get("source") != "SIMULASI":
            raise DeliveryError("unknown_target_mode")
        if data.get("device_kind") != "VIRTUAL" or data.get("device_identifier") != self.config.device_id:
            raise DeliveryError("virtual_device_mismatch")
        self.verified = True

    def send(self, body: bytes, on_attempt: Callable[[int], None],
             deadline: float | None = None) -> Receipt:
        if not self.verified:
            raise DeliveryError("preflight_required")
        expected = json.loads(body)
        for attempt in range(1, self.config.max_retries + 2):
            timeout = self._timeout(deadline)
            on_attempt(attempt)
            advised_delay = None
            try:
                response = self.http.post(
                    READINGS_PATH, content=body, headers={"Content-Type": "application/json"}, timeout=timeout,
                )
            except httpx.TimeoutException:
                failure = "request_timeout"
            except httpx.TransportError:
                failure = "connection_failure"
            else:
                status = response.status_code
                if status in {200, 201}:
                    return self._validate_receipt(response, expected)
                if status != 429 and not 500 <= status < 600:
                    return self._rejection(response)
                failure = result_code(status)
                if status == 429:
                    advised_delay = retry_after(response.headers.get("Retry-After"), self.clock.now())

            if attempt > self.config.max_retries:
                raise DeliveryError(failure + "_retries_exhausted")
            delay = min(self.config.max_backoff_seconds,
                        self.config.retry_backoff_seconds * 2 ** (attempt - 1) * self.jitter.uniform(1, 1.25))
            if advised_delay is not None:
                if advised_delay > self.config.max_backoff_seconds:
                    raise DeliveryError("retry_after_exceeds_limit")
                delay = max(delay, advised_delay)
            if deadline is not None and self.clock.monotonic() + delay >= deadline:
                raise DeliveryError("retry_would_exceed_duration")
            self.clock.sleep(delay)
        raise AssertionError("Bounded retry loop must return or raise.")

    @staticmethod
    def _validate_receipt(response: httpx.Response, expected: dict) -> Receipt:
        data = object_json(response)
        reading_id, plant_id = data.get("id"), data.get("plant_id")
        if type(reading_id) is not int or reading_id < 1 or type(plant_id) is not int or plant_id < 1:
            raise DeliveryError("invalid_acknowledgement")
        if data.get("source") != "SIMULASI" or any(
            key not in data or isinstance(data[key], bool) or data[key] != expected.get(key) for key in ECHO_FIELDS
        ):
            raise DeliveryError("invalid_acknowledgement")
        return Receipt(response.status_code, reading_id=reading_id)

    @staticmethod
    def _rejection(response: httpx.Response) -> Receipt:
        status = response.status_code
        if status in {400, 401, 403, 409, 422}:
            try:
                error = object_json(response).get("error")
            except DeliveryError:
                error = None
            return Receipt(status, error_code=error.get("code") if isinstance(error, dict) else None)
        raise DeliveryError(result_code(status))
