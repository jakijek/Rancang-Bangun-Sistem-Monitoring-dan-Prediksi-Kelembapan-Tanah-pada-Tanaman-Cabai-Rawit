"""Bounded request bodies and sanitized domain errors."""
from __future__ import annotations

import logging
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

MAX_BODY_BYTES = 16 * 1024
logger = logging.getLogger("plantiq.api")


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, *, headers: dict[str, str] | None = None):
        super().__init__(code)
        self.status = status
        self.code = code
        self.message = message
        self.headers = headers


def error_response(scope: Scope, error: ApiError, details: list[dict[str, str]] | None = None) -> JSONResponse:
    request_id = scope.get("state", {}).get("request_id") or uuid4().hex
    body: dict[str, object] = {"code": error.code, "message": error.message, "request_id": request_id}
    if details:
        body["details"] = details
    return JSONResponse(
        {"error": body}, status_code=error.status,
        headers={"Cache-Control": "no-store", "X-Request-ID": request_id, **(error.headers or {})},
    )


class RequestGuard:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        state = scope.setdefault("state", {})
        state["request_id"] = uuid4().hex
        started = False

        async def guarded_send(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
                headers = list(message.get("headers", []))
                if not any(name == b"x-request-id" for name, _ in headers):
                    headers.append((b"x-request-id", state["request_id"].encode("ascii")))
                message = {**message, "headers": headers}
            await send(message)

        try:
            if scope["method"] in {"POST", "PATCH", "PUT", "DELETE"}:
                receive = await self._bounded_receive(receive)
                if receive is None:
                    return
            await self.app(scope, receive, guarded_send)
        except ApiError as exc:
            await error_response(scope, exc)(scope, receive, send)
        except Exception:
            logger.error("request_failed request_id=%s", state["request_id"])
            if not started:
                error = ApiError(500, "INTERNAL_ERROR", "The request could not be completed.")
                await error_response(scope, error)(scope, receive, send)

    @staticmethod
    async def _bounded_receive(receive: Receive) -> Receive | None:
        body = bytearray()
        while True:
            part = await receive()
            if part["type"] == "http.disconnect":
                return None
            chunk = part.get("body", b"")
            if len(body) + len(chunk) > MAX_BODY_BYTES:
                raise ApiError(413, "BODY_TOO_LARGE", "Request body exceeds 16384 bytes.")
            body.extend(chunk)
            if not part.get("more_body"):
                break
        delivered = False

        async def replay() -> Message:
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        return replay


SAFE_FIELDS = frozenset({
    "username", "password", "name", "species", "description", "plant_id", "device_id",
    "device_identifier", "device_name", "device_kind", "sample_id", "timestamp", "soil_adc",
    "soil_moisture_pct", "temperature_c", "humidity_pct", "light_lux", "quality", "source",
    "calibration_version", "session_id", "scenario_id", "limit", "offset", "start", "end",
    "soil_min_pct", "temperature_min_c", "temperature_max_c", "temperature_enabled",
    "humidity_min_pct", "humidity_max_pct", "humidity_enabled",
    "light_min_lux", "light_max_lux", "light_enabled", "expected_version",
    "volume_ml", "note", "occurred_at", "idempotency_key", "telegram_enabled", "android_push_enabled",
})
SAFE_TYPES = frozenset({
    "missing", "extra_forbidden", "json_invalid", "value_error", "literal_error",
    "string_type", "string_too_short", "string_too_long", "string_pattern_mismatch",
    "float_type", "int_type", "int_parsing", "finite_number", "greater_than",
    "greater_than_equal", "less_than_equal", "datetime_parsing", "datetime_from_date_parsing",
    "timezone_aware", "model_type", "model_attributes_type",
})


def register_errors(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def handle_api_error(request: Request, exc: ApiError) -> JSONResponse:
        return error_response(request.scope, exc)

    @app.exception_handler(RequestValidationError)
    async def handle_validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        details = []
        for issue in exc.errors()[:20]:
            loc = issue["loc"]
            field = next((name for name in loc if isinstance(name, str) and name in SAFE_FIELDS), "request")
            issue_type = issue["type"] if issue["type"] in SAFE_TYPES else "invalid_value"
            details.append({"field": field, "issue": issue_type})
        error = ApiError(422, "VALIDATION_ERROR", "Check the request fields and types.")
        return error_response(request.scope, error, details)

    @app.exception_handler(HTTPException)
    async def handle_http(request: Request, exc: HTTPException) -> JSONResponse:
        known_errors = {
            400: ("BAD_REQUEST", "The request could not be parsed."),
            404: ("NOT_FOUND", "Resource not found."),
            405: ("METHOD_NOT_ALLOWED", "The method is not available for this resource."),
        }
        code, message = known_errors.get(exc.status_code, ("HTTP_ERROR", "The request was rejected."))
        return error_response(request.scope, ApiError(exc.status_code, code, message, headers=exc.headers))
