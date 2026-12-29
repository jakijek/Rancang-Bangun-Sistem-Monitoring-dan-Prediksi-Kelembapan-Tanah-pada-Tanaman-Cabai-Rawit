"""Local Virtual ESP32 command line."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import asdict
import json
import logging
import signal
import sys

from .config import Config, ConfigError
from .runner import run
from .scenarios import SCENARIOS


class SafeParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(2, "Invalid CLI options. Use --help and supply the device token through the environment.\n")


def parser() -> argparse.ArgumentParser:
    cli = SafeParser(description="Publish Virtual ESP32 telemetry to the PlantIQ simulation API.")
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("list-scenarios", help="Show sensor profiles and explicit fault fixtures.")
    execute = commands.add_parser("run", help="Run a scenario against a provisioned virtual device.")
    execute.add_argument("--api-base-url", help="API origin. Default http://127.0.0.1:8000.")
    execute.add_argument("--device-id", help="Registered virtual device identifier.")
    execute.add_argument("--scenario", help="Scenario name. Default normal.")
    execute.add_argument("--interval", dest="interval_seconds", help="Seconds between sample starts. Default 300.")
    execute.add_argument("--count", help="Maximum logical samples. Default one except offline-reconnect.")
    execute.add_argument("--duration", dest="duration_seconds", help="Run limit in seconds.")
    execute.add_argument("--continuous", action="store_true", help="Keep sending until stopped.")
    execute.add_argument("--seed", help="Deterministic generator and retry jitter seed.")
    execute.add_argument("--noise", help="Noise factor between 0 and 1. Default 0.")
    execute.add_argument("--timeout", dest="timeout_seconds", help="Maximum HTTP timeout in seconds.")
    execute.add_argument("--max-retries", help="Retry attempts after the initial request.")
    execute.add_argument("--retry-backoff", dest="retry_backoff_seconds", help="Initial retry wait in seconds.")
    execute.add_argument("--max-backoff", dest="max_backoff_seconds", help="Maximum retry wait in seconds.")
    execute.add_argument("--offline-seconds", help="Silence after the first offline-reconnect sample.")
    execute.add_argument("--delay-seconds", help="Silence before the waiting-for-next-sample profile.")
    execute.add_argument("--log-level", help="DEBUG, INFO, WARNING, or ERROR.")
    execute.add_argument("--allow-remote", action="store_true", help="Allow a previously approved remote HTTPS test origin.")
    execute.add_argument("--dry-run", action="store_true", help="Print generated payloads without sending requests.")
    return cli


@contextmanager
def handle_windows_break():
    if not hasattr(signal, "SIGBREAK"):
        yield
        return

    def interrupt(_signum, _frame):
        raise KeyboardInterrupt

    previous = signal.signal(signal.SIGBREAK, interrupt)
    try:
        yield
    finally:
        signal.signal(signal.SIGBREAK, previous)


def write_json(data: dict) -> None:
    print(json.dumps(data, allow_nan=False), flush=True)


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "list-scenarios":
        for name, scenario in SCENARIOS.items():
            print(f"{name:<27} {scenario.description}")
        return 0
    try:
        config = Config.load(vars(args))
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2

    logging.basicConfig(level=config.log_level, format="%(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.CRITICAL)
    logging.getLogger("httpcore").setLevel(logging.CRITICAL)
    with handle_windows_break():
        summary = run(config, emit=write_json)
        write_json({"type": "summary", **asdict(summary)})
    return summary.exit_code
