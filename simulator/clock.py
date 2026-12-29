"""Separate timestamp acquisition from monotonic scheduling."""
from datetime import UTC, datetime
from time import monotonic, sleep
from typing import Protocol


class Clock(Protocol):
    def now(self) -> datetime: ...
    def monotonic(self) -> float: ...
    def sleep(self, seconds: float) -> None: ...


class SystemClock:
    monotonic = staticmethod(monotonic)
    sleep = staticmethod(sleep)

    @staticmethod
    def now() -> datetime:
        return datetime.now(UTC)


def utc_stamp(value: datetime) -> str:
    if value.utcoffset() is None:
        raise ValueError("Sample time must include a timezone.")
    return value.astimezone(UTC).isoformat(timespec="microseconds").replace("+00:00", "Z")
