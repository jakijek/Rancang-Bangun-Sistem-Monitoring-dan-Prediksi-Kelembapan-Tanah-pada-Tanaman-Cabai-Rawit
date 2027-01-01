"""Legacy foundation app and the Phase 01 API factory."""
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
import logging
from pathlib import Path
from typing import TYPE_CHECKING

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

WEB_DIR = Path(__file__).resolve().parents[2] / "web"

if TYPE_CHECKING:
    from .config import Settings

health_routes = APIRouter(tags=["Health"])


@health_routes.get("/health")
def health() -> dict[str, str]:
    return {"project": "PlantIQ", "status": "ok", "phase": "00", "mode": "foundation"}


app = FastAPI(title="PlantIQ API", description="Phase 00 foundation; no live telemetry or AI.", version="0.0.1")
app.include_router(health_routes)


def create_app(settings: Settings | None = None) -> FastAPI:
    # The legacy health entry point can run independently of the domain database.
    from .config import Settings
    from .connectivity import monitor
    from .database import Database
    from .decisions import process_due
    from .errors import RequestGuard, register_errors
    from .routers.v1 import router

    settings = Settings.from_env() if settings is None else settings

    @asynccontextmanager
    async def lifespan(api: FastAPI):
        database = Database(settings)
        stop = asyncio.Event()
        worker = None

        async def process_pending():
            while not stop.is_set():
                try:
                    await asyncio.to_thread(process_due, database, settings)
                    if settings.telegram_ready or settings.android_push_enabled:
                        await asyncio.to_thread(monitor, database, settings)
                except Exception:
                    logging.getLogger("plantiq.prediction_processing").warning("prediction_retry_loop_failed")
                try:
                    await asyncio.wait_for(stop.wait(), timeout=2 if settings.telegram_ready or settings.android_push_enabled else 5)
                except TimeoutError:
                    pass

        try:
            database.require_current()
            api.state.database = database
            api.state.settings = settings
            worker = asyncio.create_task(process_pending())
            yield
        finally:
            if worker is not None:
                stop.set()
                await worker
            database.engine.dispose()

    api = FastAPI(
        title=settings.app_name, version="0.1.0",
        description="Phase 01 authentication, device inventory and sensor telemetry.",
        lifespan=lifespan,
    )
    register_errors(api)
    api.add_middleware(RequestGuard)
    if settings.allowed_origins:
        api.add_middleware(
            CORSMiddleware, allow_origins=list(settings.allowed_origins),
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["Authorization", "Content-Type", "X-Device-Token"],
            expose_headers=["X-Request-ID", "Retry-After"],
        )
    api.include_router(health_routes)
    api.include_router(router)

    @api.get("/app/", include_in_schema=False)
    def website() -> FileResponse:
        return FileResponse(WEB_DIR / "index.html", headers={
            "Cache-Control": "no-store",
            "Content-Security-Policy": (
                "default-src 'self'; object-src 'none'; base-uri 'none'; "
                "frame-ancestors 'none'; form-action 'self'"
            ),
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
        })

    api.mount("/app/assets", StaticFiles(directory=WEB_DIR / "assets", follow_symlink=False), name="web-assets")
    return api
