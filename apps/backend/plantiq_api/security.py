"""User passwords, expiring bearer sessions and device credential primitives."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from functools import lru_cache
import hashlib
import hmac
import re
import secrets

from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError
from sqlalchemy import delete, select, update

from .config import Settings
from .database import Database, utc_text
from .errors import ApiError
from .models import AuthSession, LoginLimit, User
from .schemas import LoginInput, ProvisionUser

PASSWORD_HASHER = PasswordHasher(type=Type.ID)
TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_-]{43}$")
LOGIN_WINDOW_SECONDS = 60
LOGIN_ATTEMPTS_PER_USERNAME = 5
LOGIN_ATTEMPTS_PER_ADDRESS = 25


def issue_token() -> str:
    return secrets.token_urlsafe(32)


def token_hash(settings: Settings, token: str, kind: str) -> str:
    key = settings.app_secret.get_secret_value().encode()
    value = f"PlantIQ:{settings.app_mode.value}:{kind}:{token}".encode()
    return hmac.digest(key, value, "sha256").hex() if key else hashlib.sha256(value).hexdigest()


@lru_cache(maxsize=1)
def dummy_password_hash() -> str:
    return PASSWORD_HASHER.hash(issue_token())


def provision_user(db: Database, payload: ProvisionUser) -> User:
    password_hash = PASSWORD_HASHER.hash(payload.password)
    timestamp = utc_text(datetime.now(UTC))
    with db.session(write=True) as session:
        if session.scalar(select(User.id).where(User.username == payload.username)) is not None:
            raise ApiError(409, "USERNAME_EXISTS", "That username already exists.")
        user = User(
            username=payload.username, password_hash=password_hash, display_name=payload.display_name,
            is_active=True, created_at=timestamp, updated_at=timestamp,
        )
        session.add(user)
        session.flush()
        return user


def disable_user(db: Database, username: str) -> None:
    timestamp = utc_text(datetime.now(UTC))
    with db.session(write=True) as session:
        user = session.scalar(select(User).where(User.username == username))
        if user is None:
            raise ApiError(404, "NOT_FOUND", "User not found.")
        user.is_active = False
        user.updated_at = timestamp
        session.execute(update(AuthSession).where(
            AuthSession.user_id == user.id, AuthSession.revoked_at.is_(None)
        ).values(revoked_at=timestamp))


def unauthenticated() -> ApiError:
    return ApiError(401, "AUTH_REQUIRED", "Valid user authentication is required.",
                    headers={"WWW-Authenticate": "Bearer"})


def reserve_login_attempt(db: Database, settings: Settings, username: str, address: str, now: datetime) -> None:
    timestamp = utc_text(now)
    until = utc_text(now + timedelta(seconds=LOGIN_WINDOW_SECONDS))
    keys = {
        token_hash(settings, username, "login-name"): LOGIN_ATTEMPTS_PER_USERNAME,
        token_hash(settings, address, "login-address"): LOGIN_ATTEMPTS_PER_ADDRESS,
    }
    with db.session(write=True) as session:
        session.execute(delete(LoginLimit).where(LoginLimit.resets_at <= timestamp))
        for key, maximum in keys.items():
            attempt = session.get(LoginLimit, key)
            if attempt is None:
                session.add(LoginLimit(key=key, attempts=1, resets_at=until))
            elif attempt.attempts >= maximum:
                retry_after = max(1, int((datetime.fromisoformat(attempt.resets_at) - now).total_seconds()) + 1)
                raise ApiError(429, "LOGIN_RATE_LIMIT", "Try again after the login cooldown.",
                               headers={"Retry-After": str(retry_after)})
            else:
                attempt.attempts += 1


def login(db: Database, settings: Settings, payload: LoginInput, address: str) -> dict[str, str]:
    reserve_login_attempt(db, settings, payload.username, address, datetime.now(UTC))
    with db.session() as session:
        user = session.scalar(select(User).where(User.username == payload.username))
        active_id = user.id if user is not None and user.is_active else None
        password_hash = user.password_hash if active_id is not None else dummy_password_hash()
    try:
        matches = PASSWORD_HASHER.verify(password_hash, payload.password)
    except (VerificationError, InvalidHashError):
        matches = False
    if active_id is None or not matches:
        raise ApiError(401, "INVALID_LOGIN", "Invalid username or password.", headers={"WWW-Authenticate": "Bearer"})

    token = issue_token()
    now = datetime.now(UTC)
    expires = utc_text(now + timedelta(seconds=settings.token_expiry))
    with db.session(write=True) as session:
        user = session.get(User, active_id)
        if user is None or not user.is_active or user.password_hash != password_hash:
            raise ApiError(401, "INVALID_LOGIN", "Invalid username or password.",
                           headers={"WWW-Authenticate": "Bearer"})
        session.add(AuthSession(
            user_id=user.id, token_hash=token_hash(settings, token, "user"),
            created_at=utc_text(now), expires_at=expires,
        ))
    return {"access_token": token, "expires_at": expires}
