"""Local worker for long polling and independent Telegram delivery."""
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
import logging
import os
import tempfile
from threading import Event, Thread

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from .config import Settings
from .database import Database, utc_text
from .telegram_bot import process_update
from .telegram_delivery import dispatch_one
from .telegram_models import UpdateReceipt
from .telegram_transport import LiveTransport, MockTransport, Transport, TransportError


log = logging.getLogger("plantiq.telegram")


@contextmanager
def polling_lock(identity: str):
    lock = Path(tempfile.gettempdir()) / ("plantiq-telegram-" + identity + ".lock")
    with lock.open("a+b") as stream:
        stream.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise ValueError("Another local worker already polls this bot.") from None
        # Closing the file releases the kernel lock. Keep the path stable for all workers.
        yield


def cursor(db: Database, settings: Settings) -> int | None:
    # Telegram can choose a new update ID sequence after a week without updates.
    since = utc_text(datetime.now(UTC) - timedelta(days=6))
    with db.session() as session:
        last = session.scalar(select(func.max(UpdateReceipt.update_id)).where(
            UpdateReceipt.bot_key == settings.telegram_bot_key, UpdateReceipt.processed_at >= since))
    return last + 1 if last is not None else None


def run_loops(db: Database, settings: Settings, transport: Transport, stop: Event) -> bool:
    failed = Event()

    def poll() -> None:
        failures = 0
        while not stop.is_set():
            try:
                updates = transport.updates(cursor(db, settings))
                for update in updates:
                    if stop.is_set():
                        break
                    process_update(db, settings, transport, update)
                failures = 0
                if not updates:
                    stop.wait(.3)
            except TransportError as error:
                if error.disposition == "FAILED":
                    log.error("telegram_poll_stopped code=%s", error.code)
                    failed.set()
                    stop.set()
                    return
                failures = min(failures + 1, 6)
                stop.wait(max(2 ** failures, error.retry_after))
            except SQLAlchemyError:
                log.warning("telegram_poll_database_retry")
                stop.wait(2)

    def delivery() -> None:
        while not stop.is_set():
            try:
                if not dispatch_one(db, settings, transport):
                    stop.wait(.75)
            except SQLAlchemyError:
                log.warning("telegram_dispatch_database_retry")
                stop.wait(2)

    threads = []
    for enabled, target in ((settings.telegram_polling_enabled, poll), (settings.telegram_delivery_enabled, delivery)):
        if enabled:
            thread = Thread(target=target)
            thread.start()
            threads.append(thread)
    try:
        while any(t.is_alive() for t in threads) and not stop.wait(.5):
            pass
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        for thread in threads:
            thread.join()
    return not failed.is_set()


def run(db: Database, settings: Settings) -> int:
    if not settings.telegram_ready:
        raise ValueError("Telegram is disabled or missing a valid local token.")
    if not (settings.telegram_polling_enabled or settings.telegram_delivery_enabled):
        raise ValueError("Enable Telegram polling or delivery in the local environment.")
    transport = MockTransport() if settings.telegram_transport == "mock" else LiveTransport(settings)
    try:
        if isinstance(transport, LiveTransport):
            transport.identify(polling=settings.telegram_polling_enabled, username=settings.telegram_bot_username)
        print(f"PlantIQ Telegram worker ({transport.kind}, {settings.app_mode.value}). Ctrl+C to stop.", flush=True)
        if settings.telegram_polling_enabled:
            identity = db.path.name + "-" + settings.app_mode.value if transport.kind == "mock" else settings.telegram_bot_key
            from .telegram_accounts import digest
            with polling_lock(digest(identity)):
                return 0 if run_loops(db, settings, transport, Event()) else 1
        return 0 if run_loops(db, settings, transport, Event()) else 1
    except TransportError as error:
        log.error("telegram_transport_startup_failed code=%s", error.code)
        return 1
    finally:
        if isinstance(transport, LiveTransport):
            transport.close()
