"""Minimal Telegram Bot API adapters, with no secret-bearing exceptions."""
from dataclasses import dataclass, field
from queue import Queue
from typing import Protocol
import logging

import httpx

from .config import Settings


@dataclass
class Message:
    text: str
    buttons: list[list[dict[str, str]]] = field(default_factory=list)


class TransportError(Exception):
    def __init__(self, code: str, disposition: str, retry_after: int = 0):
        super().__init__(code)
        self.code, self.disposition, self.retry_after = code, disposition, retry_after


class Transport(Protocol):
    kind: str

    def send(self, chat_id: int, message: Message) -> int: ...
    def updates(self, offset: int | None) -> list[dict]: ...
    def acknowledge(self, callback_id: str, text: str) -> None: ...


class LiveTransport:
    kind = "live"

    def __init__(self, settings: Settings, transport: httpx.BaseTransport | None = None):
        if not settings.telegram_ready or settings.telegram_transport != self.kind:
            raise ValueError("Live Telegram requires an enabled feature and a locally configured valid token.")
        # HTTPX's INFO request log contains the complete URL, including the Bot API token.
        logging.getLogger("httpx").disabled = True
        logging.getLogger("httpcore").setLevel(logging.CRITICAL + 1)
        self._timeout = settings.telegram_request_timeout_seconds
        self._http = httpx.Client(
            base_url="https://api.telegram.org/bot" + settings.telegram_bot_token.get_secret_value() + "/",
            timeout=self._timeout, follow_redirects=False, trust_env=False, transport=transport,
        )

    def close(self) -> None:
        self._http.close()

    def _call(self, method: str, payload: dict, *, may_send: bool = False, timeout: float | None = None):
        try:
            response = self._http.post(method, json=payload, timeout=timeout or self._timeout)
        except (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout):
            raise TransportError("TELEGRAM_CONNECT", "RETRY") from None
        except httpx.HTTPError:
            raise TransportError("TELEGRAM_NETWORK", "UNCERTAIN" if may_send else "RETRY") from None
        try:
            body = response.json()
        except ValueError:
            body = {}
        body = body if isinstance(body, dict) else {}
        if response.is_success and body.get("ok") is True and "result" in body:
            return body["result"]
        code = body.get("error_code") if body.get("ok") is False else response.status_code
        if not isinstance(code, int):
            code = response.status_code
        if code == 429:
            parameters = body.get("parameters")
            delay = parameters.get("retry_after") if isinstance(parameters, dict) else None
            if type(delay) is not int or delay < 0:
                header = response.headers.get("Retry-After", "")
                delay = int(header) if header.isascii() and header.isdigit() and len(header) <= 9 else 0
            raise TransportError("TELEGRAM_RATE_LIMIT", "RETRY", delay)
        if code in (401, 404):
            raise TransportError("TELEGRAM_AUTH_OR_ENDPOINT", "FAILED")
        if code == 403:
            raise TransportError("TELEGRAM_CHAT_FORBIDDEN", "FAILED")
        if code == 409:
            raise TransportError("TELEGRAM_CONFLICT", "FAILED")
        if code >= 500 and (not may_send or body.get("ok") is False):
            raise TransportError("TELEGRAM_SERVER", "RETRY")
        if 400 <= code < 500:
            raise TransportError("TELEGRAM_REQUEST_REJECTED", "FAILED")
        raise TransportError("TELEGRAM_RESPONSE_UNKNOWN", "UNCERTAIN" if may_send else "RETRY")

    def identify(self, *, polling: bool, username: str) -> str:
        bot = self._call("getMe", {})
        actual = bot.get("username") if isinstance(bot, dict) and bot.get("is_bot") is True else None
        if not isinstance(actual, str) or (username and actual.lower() != username.lower()):
            raise TransportError("TELEGRAM_IDENTITY_MISMATCH", "FAILED")
        if polling:
            webhook = self._call("getWebhookInfo", {})
            if not isinstance(webhook, dict) or webhook.get("url"):
                raise TransportError("TELEGRAM_WEBHOOK_CONFLICT", "FAILED")
        return actual

    def send(self, chat_id: int, message: Message) -> int:
        payload = {"chat_id": chat_id, "text": message.text[:3500], "link_preview_options": {"is_disabled": True}}
        if message.buttons:
            payload["reply_markup"] = {"inline_keyboard": message.buttons}
        outcome = self._call("sendMessage", payload, may_send=True)
        remote_id = outcome.get("message_id") if isinstance(outcome, dict) else None
        if type(remote_id) is not int or not 0 <= remote_id < 2**63:
            raise TransportError("TELEGRAM_RESPONSE_UNKNOWN", "UNCERTAIN")
        return remote_id

    def updates(self, offset: int | None) -> list[dict]:
        data = {"timeout": 10, "allowed_updates": ["message", "callback_query"], "limit": 20}
        if offset is not None:
            data["offset"] = offset
        result = self._call("getUpdates", data, timeout=self._timeout + 11)
        if not isinstance(result, list):
            raise TransportError("TELEGRAM_RESPONSE_UNKNOWN", "RETRY")
        return result[:20]

    def acknowledge(self, callback_id: str, text: str) -> None:
        self._call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text[:160]})


class MockTransport:
    kind = "mock"

    def __init__(self):
        self.sent: list[tuple[int, Message]] = []
        self.callbacks: list[tuple[str, str]] = []
        self.incoming: Queue = Queue()
        self.failures: Queue = Queue()

    def send(self, chat_id: int, message: Message) -> int:
        if not self.failures.empty():
            raise self.failures.get_nowait()
        self.sent.append((chat_id, Message("[MOCK] " + message.text, message.buttons)))
        return len(self.sent)

    def updates(self, offset: int | None) -> list[dict]:
        result = []
        while not self.incoming.empty() and len(result) < 20:
            update = self.incoming.get_nowait()
            if offset is None or update.get("update_id", 0) >= offset:
                result.append(update)
        return result

    def acknowledge(self, callback_id: str, text: str) -> None:
        self.callbacks.append((callback_id, text))
