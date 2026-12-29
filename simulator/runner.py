"""Monotonic run lifecycle, per-sample delivery and counters."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import json
import logging

from .api_client import ApiClient, DeliveryError, result_code
from .clock import Clock, SystemClock, utc_stamp
from .config import Config
from .generator import Generator, Sample, probe_payload

LOG = logging.getLogger("simulator")


@dataclass
class Summary:
    scenario: str
    device_id: str
    session_id: str
    mode: str = "SIMULATION"
    source: str = "SIMULASI"
    runtime_seconds: float = 0.0
    samples_generated: int = 0
    samples_accepted: int = 0
    samples_rejected: int = 0
    samples_retried: int = 0
    samples_failed: int = 0
    http_attempts: int = 0
    preflight_attempts: int = 0
    retry_attempts: int = 0
    created_responses: int = 0
    idempotent_responses: int = 0
    rejected_responses: int = 0
    last_successful_send: str | None = None
    status: str = "completed"
    error: str | None = None
    exit_code: int = 0


def pause_until(clock: Clock, target: float, deadline: float | None) -> bool:
    wake = min(target, deadline) if deadline is not None else target
    remaining = wake - clock.monotonic()
    if remaining > 0:
        clock.sleep(remaining)
    return deadline is None or clock.monotonic() < deadline


def deliver(sample: Sample, generator: Generator, client: ApiClient, clock: Clock,
            summary: Summary, deadline: float | None) -> None:
    accepted_id = None
    retried = False

    def record_attempt(attempt: int) -> None:
        nonlocal retried
        summary.http_attempts += 1
        if attempt > 1:
            summary.retry_attempts += 1
            if not retried:
                summary.samples_retried += 1
                retried = True
        LOG.debug("send sample=%s attempt=%s", sample.sample_id, attempt)

    for probe in generator.scenario.probes:
        receipt = client.send(probe_payload(sample, probe), record_attempt, deadline)
        LOG.info("result sample=%s status=%s", sample.sample_id, receipt.status)
        if receipt.status in {200, 201}:
            if receipt.status == 201:
                summary.created_responses += 1
            else:
                summary.idempotent_responses += 1
            if probe.status is not None and probe.status != receipt.status:
                raise DeliveryError("unexpected_fault_result")
            if accepted_id is not None and accepted_id != receipt.reading_id:
                raise DeliveryError("duplicate_identity_mismatch")
            if accepted_id is None:
                accepted_id = receipt.reading_id
                summary.samples_accepted += 1
            summary.last_successful_send = utc_stamp(clock.now())
        else:
            summary.rejected_responses += 1
            if accepted_id is None:
                summary.samples_rejected += 1
            if (probe.status, probe.code) != (receipt.status, receipt.error_code):
                raise DeliveryError(result_code(receipt.status))


def run_sequence(config: Config, generator: Generator, client: ApiClient | None, clock: Clock,
                 summary: Summary, deadline: float | None, emit: Callable[[dict], None]) -> None:
    if client is not None:
        summary.preflight_attempts = 1
        client.verify_target(deadline)
    scheduled = clock.monotonic()
    if generator.scenario.pause == "before-first":
        scheduled += config.delay_seconds
        LOG.info("delayed first sample for %ss", config.delay_seconds)

    while config.count is None or summary.samples_generated < config.count:
        if not pause_until(clock, scheduled, deadline):
            return
        started = clock.monotonic()
        sample = generator.sample(summary.samples_generated + 1, clock.now())
        summary.samples_generated += 1
        LOG.info("sample=%s sequence=%s timestamp=%s", sample.sample_id, sample.sequence, sample.timestamp)
        try:
            if client is None:
                for probe in generator.scenario.probes:
                    emit({"type": "payload", "payload": json.loads(probe_payload(sample, probe))})
            else:
                deliver(sample, generator, client, clock, summary, deadline)
        except (DeliveryError, KeyboardInterrupt):
            summary.samples_failed += 1
            raise

        scheduled = max(started + config.interval_seconds, clock.monotonic())
        if generator.scenario.pause == "after-first" and sample.sequence == 1:
            scheduled = max(scheduled, clock.monotonic() + config.offline_seconds)
            LOG.info("offline simulation pause for %ss", config.offline_seconds)


def run(config: Config, *, clock: Clock | None = None, emit: Callable[[dict], None] = lambda _: None,
        client_factory: Callable[[Config, Clock], ApiClient] = ApiClient) -> Summary:
    clock = SystemClock() if clock is None else clock
    generator = Generator(config)
    start = clock.monotonic()
    deadline = None if config.duration_seconds is None else start + config.duration_seconds
    summary = Summary(scenario=config.scenario, device_id=config.device_id, session_id=generator.session_id)
    LOG.info("start mode=%s device=%s scenario=%s session=%s dry_run=%s",
             summary.mode, summary.device_id, summary.scenario, summary.session_id, config.dry_run)
    try:
        if config.dry_run:
            run_sequence(config, generator, None, clock, summary, deadline, emit)
        else:
            with client_factory(config, clock) as client:
                run_sequence(config, generator, client, clock, summary, deadline, emit)
    except DeliveryError as exc:
        summary.status, summary.error, summary.exit_code = "failed", str(exc), 1
    except KeyboardInterrupt:
        summary.status, summary.error, summary.exit_code = "interrupted", "shutdown_signal", 130
    finally:
        summary.runtime_seconds = round(clock.monotonic() - start, 3)
        LOG.info("stop session=%s status=%s error=%s retries=%s",
                 summary.session_id, summary.status, summary.error, summary.retry_attempts)
    return summary
