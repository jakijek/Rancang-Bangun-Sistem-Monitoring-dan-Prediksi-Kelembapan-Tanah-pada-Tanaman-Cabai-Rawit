"""Phase 01 HTTP entry points."""
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Path, Request, Response, Security
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer
from pydantic import AwareDatetime, BaseModel, BeforeValidator
from sqlalchemy import select, update

from .. import decisions, inventory, mobile, security, telegram_accounts, telemetry, thresholds
from ..database import utc_text
from ..decision_schemas import NotificationsPage, PredictionsPage, Preferences, WateringInput, WateringPage, WateringView
from ..errors import ApiError
from ..models import AuthSession, Device, Plant, User
from ..schemas import (
    DeviceCapabilities, DeviceCreate, DevicePatch, DeviceProvisioned, DeviceView, HistoryView, LatestView, LoginInput,
    MonitoringContext, PlantCreate, PlantPatch, PlantView, ReadingInput, ReadingView, SessionView, StatisticsView,
    UserView, timestamp_text,
)
from ..threshold_schemas import ThresholdReset, ThresholdUpdate, ThresholdView
from ..telegram_schemas import DeliveryPage, DeliveryView, PairingView, PreferencesPatch, StatusView


class ErrorBody(BaseModel):
    code: str
    message: str
    request_id: str
    details: list[dict[str, str]] | None = None


class ErrorView(BaseModel):
    error: ErrorBody


ERRORS = {
    401: {"model": ErrorView, "description": "Authentication required or invalid."},
    403: {"model": ErrorView, "description": "Scope or mode is not permitted."},
    404: {"model": ErrorView, "description": "Resource not available to the caller."},
    409: {"model": ErrorView, "description": "Resource or idempotency conflict."},
    413: {"model": ErrorView, "description": "Request body exceeds the limit."},
    422: {"model": ErrorView, "description": "Request validation failed."},
    429: {"model": ErrorView, "description": "Login throttled."},
    500: {"model": ErrorView, "description": "Request could not be completed."},
}
router = APIRouter(prefix="/api/v1", responses={422: ERRORS[422], 500: ERRORS[500]})
bearer = HTTPBearer(auto_error=False, scheme_name="UserBearer")
device_header = APIKeyHeader(name="X-Device-Token", auto_error=False, scheme_name="DeviceToken")
ResourceID = Annotated[int, Path(ge=1, le=2**63 - 1)]
DeviceFilter = Annotated[int | None, Query(ge=1, le=2**63 - 1, description="Internal device ID for this plant.")]
PageLimit = Annotated[int, Query(ge=1, le=100)]
PageOffset = Annotated[int, Query(ge=0, le=1_000_000)]


TimeFilter = Annotated[AwareDatetime, BeforeValidator(timestamp_text)]


@dataclass(frozen=True)
class UserContext:
    user: User
    session_id: int


def current_user(request: Request, credentials: Annotated[
    HTTPAuthorizationCredentials | None, Security(bearer)
]) -> UserContext:
    if credentials is None or not security.TOKEN_PATTERN.fullmatch(credentials.credentials):
        raise security.unauthenticated()
    db = request.app.state.database
    settings = request.app.state.settings
    key = security.token_hash(settings, credentials.credentials, "user")
    with db.session() as session:
        row = session.execute(select(User, AuthSession.id).join(AuthSession, AuthSession.user_id == User.id).where(
            AuthSession.token_hash == key, AuthSession.revoked_at.is_(None),
            AuthSession.expires_at > utc_text(datetime.now(UTC)), User.is_active.is_(True),
        )).one_or_none()
        if row is None:
            raise security.unauthenticated()
        return UserContext(row[0], row[1])


Caller = Annotated[UserContext, Depends(current_user)]


@router.post("/auth/login", response_model=SessionView, tags=["Auth"], responses={
    code: ERRORS[code] for code in (401, 413, 429)
})
def login(request: Request, payload: LoginInput, response: Response):
    response.headers["Cache-Control"] = "no-store"
    address = request.client.host if request.client is not None else "unavailable"
    return security.login(request.app.state.database, request.app.state.settings, payload, address)


@router.get("/auth/me", response_model=UserView, tags=["Auth"], responses={401: ERRORS[401]})
def me(user: Caller):
    return user.user


@router.post("/auth/logout", status_code=204, tags=["Auth"], responses={401: ERRORS[401]})
def logout(request: Request, user: Caller):
    with request.app.state.database.session(write=True) as session:
        session.execute(update(AuthSession).where(
            AuthSession.id == user.session_id, AuthSession.revoked_at.is_(None)
        ).values(revoked_at=utc_text(datetime.now(UTC))))
    return Response(status_code=204)


@router.get("/plants", response_model=list[PlantView], tags=["Plants"], responses={401: ERRORS[401]})
def list_plants(request: Request, user: Caller):
    with request.app.state.database.session() as session:
        return session.scalars(select(Plant).where(Plant.owner_id == user.user.id).order_by(Plant.id)).all()


@router.post("/plants", response_model=PlantView, status_code=201, tags=["Plants"], responses={
    code: ERRORS[code] for code in (401, 413)
})
def create_plant(request: Request, payload: PlantCreate, user: Caller):
    return inventory.create_plant(request.app.state.database, user.user.id, payload)


@router.get("/plants/{plant_id}", response_model=PlantView, tags=["Plants"], responses={
    code: ERRORS[code] for code in (401, 404)
})
def get_plant(request: Request, plant_id: ResourceID, user: Caller):
    with request.app.state.database.session() as session:
        return inventory.owned_plant(session, user.user.id, plant_id)


@router.patch("/plants/{plant_id}", response_model=PlantView, tags=["Plants"], responses={
    code: ERRORS[code] for code in (401, 404, 409, 413)
})
def patch_plant(request: Request, plant_id: ResourceID, payload: PlantPatch, user: Caller):
    return inventory.edit_plant(request.app.state.database, user.user.id, plant_id, payload)


@router.delete("/plants/{plant_id}", status_code=204, tags=["Plants"], responses={
    code: ERRORS[code] for code in (401, 404)
})
def deactivate_plant(request: Request, plant_id: ResourceID, user: Caller):
    inventory.deactivate_plant(request.app.state.database, user.user.id, plant_id)
    return Response(status_code=204)


@router.get("/devices", response_model=list[DeviceView], tags=["Devices"], responses={401: ERRORS[401]})
def list_devices(request: Request, user: Caller):
    with request.app.state.database.session() as session:
        return session.scalars(select(Device).where(Device.owner_id == user.user.id).order_by(Device.id)).all()


@router.post("/devices", response_model=DeviceProvisioned, status_code=201, tags=["Devices"], responses={
    code: ERRORS[code] for code in (401, 403, 404, 409, 413)
})
def create_device(request: Request, payload: DeviceCreate, user: Caller, response: Response):
    response.headers["Cache-Control"] = "no-store"
    return inventory.create_device(request.app.state.database, request.app.state.settings, user.user.id, payload)


@router.get("/devices/{device_id}", response_model=DeviceView, tags=["Devices"], responses={
    code: ERRORS[code] for code in (401, 404)
})
def get_device(request: Request, device_id: ResourceID, user: Caller):
    with request.app.state.database.session() as session:
        return inventory.owned_device(session, user.user.id, device_id)


@router.patch("/devices/{device_id}", response_model=DeviceView, tags=["Devices"], responses={
    code: ERRORS[code] for code in (401, 404, 409, 413)
})
def patch_device(request: Request, device_id: ResourceID, payload: DevicePatch, user: Caller):
    return inventory.edit_device(request.app.state.database, user.user.id, device_id, payload)


@router.post("/devices/{device_id}/rotate-credential", response_model=DeviceProvisioned, tags=["Devices"], responses={
    code: ERRORS[code] for code in (401, 404, 409)
})
def rotate_device(request: Request, device_id: ResourceID, user: Caller, response: Response):
    response.headers["Cache-Control"] = "no-store"
    return inventory.rotate_device(request.app.state.database, request.app.state.settings, user.user.id, device_id)


@router.delete("/devices/{device_id}", status_code=204, tags=["Devices"], responses={
    code: ERRORS[code] for code in (401, 404)
})
@router.post("/devices/{device_id}/deactivate", status_code=204, tags=["Devices"], responses={
    code: ERRORS[code] for code in (401, 404)
})
def deactivate_device(request: Request, device_id: ResourceID, user: Caller):
    inventory.deactivate_device(request.app.state.database, user.user.id, device_id)
    return Response(status_code=204)


@router.get("/telemetry/capabilities", response_model=DeviceCapabilities, tags=["Readings"], responses={
    code: ERRORS[code] for code in (401, 403)
})
def telemetry_capabilities(request: Request, response: Response,
                           token: Annotated[str | None, Security(device_header)]):
    response.headers["Cache-Control"] = "no-store"
    return telemetry.capabilities(request.app.state.database, request.app.state.settings, token)


@router.post("/readings", status_code=201, response_model=ReadingView, tags=["Readings"], responses={
    200: {"model": ReadingView, "description": "The identical sample already exists."},
    **{code: ERRORS[code] for code in (401, 403, 409, 413)},
})
def ingest(request: Request, payload: ReadingInput, response: Response,
           token: Annotated[str | None, Security(device_header)]):
    reading, created = telemetry.ingest(request.app.state.database, request.app.state.settings, token, payload)
    response.status_code = 201 if created else 200
    return reading


@router.get("/plants/{plant_id}/latest", response_model=LatestView, tags=["Readings"], responses={
    code: ERRORS[code] for code in (401, 404)
})
def latest(request: Request, plant_id: ResourceID, user: Caller, device_id: DeviceFilter = None):
    return telemetry.latest(request.app.state.database, request.app.state.settings, user.user.id, plant_id, device_id)


@router.get("/plants/{plant_id}/thresholds", response_model=ThresholdView, tags=["Thresholds"],
            responses={code: ERRORS[code] for code in (401, 404)})
def get_thresholds(request: Request, plant_id: ResourceID, user: Caller, response: Response):
    response.headers["Cache-Control"] = "no-store"
    return thresholds.get(request.app.state.database, user.user.id, plant_id)


@router.put("/plants/{plant_id}/thresholds", response_model=ThresholdView, tags=["Thresholds"],
            responses={code: ERRORS[code] for code in (401, 404, 409, 413)})
def update_thresholds(request: Request, plant_id: ResourceID, payload: ThresholdUpdate, user: Caller):
    return thresholds.save(request.app.state.database, user.user.id, plant_id, payload.expected_version, payload,
                           request.app.state.settings)


@router.post("/plants/{plant_id}/thresholds/reset", response_model=ThresholdView, tags=["Thresholds"],
             responses={code: ERRORS[code] for code in (401, 404, 409, 413)})
def reset_thresholds(request: Request, plant_id: ResourceID, payload: ThresholdReset, user: Caller):
    return thresholds.save(request.app.state.database, user.user.id, plant_id, payload.expected_version, thresholds.DEFAULTS,
                           request.app.state.settings)


OWNED = {code: ERRORS[code] for code in (401, 404)}


@router.get("/plants/{plant_id}/predictions", response_model=PredictionsPage, tags=["Predictions"], responses=OWNED)
def predictions(request: Request, plant_id: ResourceID, user: Caller, response: Response,
                limit: PageLimit = 20, offset: PageOffset = 0, device_id: DeviceFilter = None):
    response.headers["Cache-Control"] = "no-store"
    return decisions.predictions(request.app.state.database, request.app.state.settings,
                                user.user.id, plant_id, limit, offset, device_id)


@router.get("/plants/{plant_id}/watering", response_model=WateringPage, tags=["Watering"], responses=OWNED)
def watering(request: Request, plant_id: ResourceID, user: Caller, response: Response,
             limit: PageLimit = 20, offset: PageOffset = 0):
    response.headers["Cache-Control"] = "no-store"
    return decisions.watering(request.app.state.database, user.user.id, plant_id, limit, offset)


@router.post("/plants/{plant_id}/watering", status_code=201, response_model=WateringView, tags=["Watering"],
             responses={**OWNED, 200: {"model": WateringView}, 409: ERRORS[409], 413: ERRORS[413]})
def record_watering(request: Request, plant_id: ResourceID, payload: WateringInput, user: Caller, response: Response):
    row, created = decisions.record_watering(request.app.state.database, request.app.state.settings,
                                           user.user.id, plant_id, payload)
    response.status_code = 201 if created else 200
    response.headers["Cache-Control"] = "no-store"
    return row


@router.get("/plants/{plant_id}/notifications", response_model=NotificationsPage, tags=["Notifications"], responses=OWNED)
def notifications(request: Request, plant_id: ResourceID, user: Caller, response: Response,
                  limit: PageLimit = 20, offset: PageOffset = 0):
    response.headers["Cache-Control"] = "no-store"
    return decisions.notifications(request.app.state.database, user.user.id, plant_id, limit, offset)


@router.put("/plants/{plant_id}/notifications/preferences", response_model=Preferences, tags=["Notifications"],
            responses={**OWNED, 409: ERRORS[409], 413: ERRORS[413]})
def preferences(request: Request, plant_id: ResourceID, payload: Preferences, user: Caller):
    return decisions.save_preferences(request.app.state.database, user.user.id, plant_id, payload)


@router.get("/plants/{plant_id}/readings", response_model=HistoryView, tags=["Readings"], responses={
    code: ERRORS[code] for code in (401, 404)
})
def history(
    request: Request, plant_id: ResourceID, user: Caller,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0,
    start: Annotated[TimeFilter | None, Query(description="Inclusive ISO 8601 lower bound.")] = None,
    end: Annotated[TimeFilter | None, Query(description="Inclusive ISO 8601 upper bound.")] = None,
    device_id: DeviceFilter = None,
):
    return telemetry.history(request.app.state.database, user.user.id, plant_id, limit, offset, start, end, device_id)


@router.get("/plants/{plant_id}/readings/statistics", response_model=StatisticsView, tags=["Readings"], responses=OWNED)
def statistics(
    request: Request, plant_id: ResourceID, user: Caller,
    start: Annotated[TimeFilter | None, Query(description="Inclusive ISO 8601 lower bound.")] = None,
    end: Annotated[TimeFilter | None, Query(description="Inclusive ISO 8601 upper bound.")] = None,
    device_id: DeviceFilter = None,
):
    return telemetry.statistics(request.app.state.database, request.app.state.settings.app_mode, user.user.id,
                                plant_id, start, end, device_id)


@router.get("/monitoring/context", response_model=MonitoringContext, tags=["Readings"], responses={401: ERRORS[401]})
def monitoring_context(request: Request, response: Response, user: Caller):
    response.headers["Cache-Control"] = "no-store"
    settings = request.app.state.settings
    return MonitoringContext(mode=settings.app_mode.value, source=settings.app_mode.source,
                             poll_interval_seconds=settings.web_poll_interval_seconds)


@router.get("/telegram/status", response_model=StatusView, tags=["Telegram"], responses={401: ERRORS[401]})
def telegram_status(request: Request, response: Response, user: Caller):
    response.headers["Cache-Control"] = "no-store"
    return telegram_accounts.status(request.app.state.database, request.app.state.settings, user.user.id)


@router.post("/telegram/link/request", status_code=201, response_model=PairingView, tags=["Telegram"],
             responses={code: ERRORS[code] for code in (401, 409, 429)})
def telegram_link(request: Request, response: Response, user: Caller):
    response.headers["Cache-Control"] = "no-store"
    return telegram_accounts.request_pairing(request.app.state.database, request.app.state.settings, user.user.id)


@router.delete("/telegram/link/request", status_code=204, tags=["Telegram"], responses={401: ERRORS[401]})
def telegram_cancel_link(request: Request, user: Caller):
    telegram_accounts.cancel_pairing(request.app.state.database, user.user.id)
    return Response(status_code=204)


@router.delete("/telegram/binding", status_code=204, tags=["Telegram"], responses={401: ERRORS[401]})
def telegram_unlink(request: Request, user: Caller):
    telegram_accounts.unlink(request.app.state.database, user.user.id)
    return Response(status_code=204)


@router.patch("/telegram/preferences", response_model=StatusView, tags=["Telegram"],
              responses={code: ERRORS[code] for code in (401, 409, 413)})
def telegram_preferences(request: Request, response: Response, payload: PreferencesPatch, user: Caller):
    db, settings = request.app.state.database, request.app.state.settings
    telegram_accounts.preferences(db, settings, user.user.id, payload.notifications_enabled, payload.simulation_opt_in)
    return telegram_status(request, response, user)


@router.post("/telegram/test-message", status_code=202, response_model=DeliveryView, tags=["Telegram"],
             responses={code: ERRORS[code] for code in (401, 409, 429)})
def telegram_test_message(request: Request, response: Response, user: Caller, payload: dict | None = None):
    if payload is not None or request.query_params:
        raise ApiError(422, "VALIDATION_ERROR", "Test notification does not accept custom recipients.")
    response.headers["Cache-Control"] = "no-store"
    return telegram_accounts.test_delivery(request.app.state.database, request.app.state.settings, user.user.id)


@router.get("/telegram/deliveries", response_model=DeliveryPage, tags=["Telegram"], responses={401: ERRORS[401]})
def telegram_history(request: Request, response: Response, user: Caller, limit: PageLimit = 20, offset: PageOffset = 0):
    response.headers["Cache-Control"] = "no-store"
    return telegram_accounts.history(request.app.state.database, user.user.id, limit, offset)


@router.post("/mobile/installations/register", response_model=mobile.InstallationView, tags=["Android"], responses={**OWNED, 409: ERRORS[409]})
def mobile_register(request: Request, response: Response, payload: mobile.RegisterInstallation, user: Caller):
    response.headers["Cache-Control"] = "no-store"
    return mobile.register(request.app.state.database, request.app.state.settings, user.user.id, user.session_id, payload)


@router.get("/mobile/installations/{installation_id}", response_model=mobile.InstallationView, tags=["Android"], responses=OWNED)
def mobile_installation(request: Request, response: Response, installation_id: UUID, user: Caller):
    response.headers["Cache-Control"] = "no-store"
    return mobile.installation_preferences(request.app.state.database, request.app.state.settings, user.user.id,
                                           installation_id, user.session_id)


@router.patch("/mobile/installations/{installation_id}", response_model=mobile.InstallationView, tags=["Android"], responses=OWNED)
def mobile_installation_update(request: Request, response: Response, installation_id: UUID, payload: mobile.InstallationPreferences, user: Caller):
    response.headers["Cache-Control"] = "no-store"
    return mobile.installation_preferences(request.app.state.database, request.app.state.settings, user.user.id,
                                           installation_id, user.session_id, payload)


@router.delete("/mobile/installations/{installation_id}", status_code=204, tags=["Android"])
def mobile_revoke(request: Request, installation_id: UUID, user: Caller):
    mobile.revoke(request.app.state.database, user.user.id, installation_id)
    return Response(status_code=204)


@router.get("/mobile/notifications", response_model=mobile.InboxView, tags=["Android"], responses={401: ERRORS[401]})
def mobile_notifications(request: Request, response: Response, user: Caller, limit: PageLimit = 20, offset: PageOffset = 0):
    response.headers["Cache-Control"] = "no-store"
    return mobile.events(request.app.state.database, user.user.id, limit, offset)


@router.get("/mobile/notifications/{event_id}", response_model=mobile.NoticeView, tags=["Android"], responses=OWNED)
def mobile_notification(request: Request, response: Response, event_id: ResourceID, user: Caller):
    response.headers["Cache-Control"] = "no-store"
    return mobile.event_detail(request.app.state.database, user.user.id, event_id)


@router.patch("/mobile/notifications/{event_id}/read", response_model=mobile.NoticeView, tags=["Android"], responses=OWNED)
def mobile_read(request: Request, response: Response, event_id: ResourceID, user: Caller):
    response.headers["Cache-Control"] = "no-store"
    return mobile.event_detail(request.app.state.database, user.user.id, event_id, read=True)


@router.post("/mobile/notifications/read-all", status_code=204, tags=["Android"])
def mobile_read_all(request: Request, user: Caller):
    mobile.read_all(request.app.state.database, user.user.id)
    return Response(status_code=204)


@router.post("/mobile/plants/{plant_id}/watering", status_code=201, response_model=WateringView, tags=["Android"],
             responses={200: {"model": WateringView}, **OWNED, 409: ERRORS[409]})
def mobile_watering(request: Request, plant_id: ResourceID, payload: WateringInput, response: Response, user: Caller):
    row, created = mobile.watering(request.app.state.database, request.app.state.settings, user.user.id, plant_id, payload)
    response.status_code = 201 if created else 200
    response.headers["Cache-Control"] = "no-store"
    return row
