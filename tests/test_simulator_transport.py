"""Controlled HTTP failures, retry budgets, and authenticated preflight."""
from datetime import timedelta
from email.utils import format_datetime
import json
from unittest import TestCase

import httpx

from simulator_support import CAPABILITIES, DEVICE, TOKEN, FakeClock, settings
from simulator.api_client import ApiClient, DeliveryError, retry_after
from simulator.generator import Generator
from simulator.runner import run


def acknowledge(request, status=201, **overrides):
    payload = json.loads(request.content)
    return httpx.Response(status, json={**payload, "id": 5, "plant_id": 2, **overrides})


def rejected(status, code):
    return httpx.Response(status, json={"error": {"code": code}})


class RecordingTransport(httpx.MockTransport):
    def __init__(self, handler):
        super().__init__(handler)
        self.closed = False

    def close(self):
        self.closed = True
        super().close()


class TransportTests(TestCase):
    def test_device_preflight_identity_mode_and_required_before_write(self):
        cases = (
            (httpx.Response(401), "device_authentication_failed"),
            (httpx.Response(403), "device_forbidden"),
            (httpx.Response(404), "capabilities_unavailable"),
            (httpx.Response(302, headers={"Location": "https://other.example.invalid"}), "capabilities_unavailable"),
            (httpx.Response(200, json={**CAPABILITIES, "mode": "REAL"}), "real_target_refused"),
            (httpx.Response(200, json={"mode": "FOUNDATION"}), "unknown_target_mode"),
            (httpx.Response(200, json={**CAPABILITIES, "source": "REAL"}), "unknown_target_mode"),
            (httpx.Response(200, json={**CAPABILITIES, "device_kind": "PHYSICAL"}), "virtual_device_mismatch"),
            (httpx.Response(200, json={**CAPABILITIES, "device_identifier": "other-fixture"}), "virtual_device_mismatch"),
            (httpx.Response(200, content=b"not json"), "invalid_response"),
        )
        for response, expected in cases:
            with self.subTest(expected=expected):
                observed = []
                def handle(request):
                    observed.append((request.method, request.url.path))
                    self.assertEqual(request.headers.get("X-Device-Token"), TOKEN)
                    return response
                clock = FakeClock()
                transport = RecordingTransport(handle)
                with ApiClient(settings(), clock, transport) as client:
                    body = Generator(settings()).sample(1, clock.now()).body
                    with self.assertRaisesRegex(DeliveryError, "preflight_required"):
                        client.send(body, lambda _: None)
                    with self.assertRaisesRegex(DeliveryError, expected):
                        client.verify_target()
                self.assertTrue(transport.closed)
                self.assertEqual(observed, [("GET", "/api/v1/telemetry/capabilities")])

    def test_connection_timeout_and_transient_retry_keep_same_bytes(self):
        clock = FakeClock()
        bodies = []
        scenario = settings(timeout_seconds="1.25", max_retries=3, retry_backoff_seconds=.1)
        def handle(request):
            if request.method == "GET":
                self.assertEqual(request.url.path, "/api/v1/telemetry/capabilities")
                return httpx.Response(200, json=CAPABILITIES)
            self.assertEqual(request.url.path, "/api/v1/readings")
            self.assertEqual(request.headers.get("X-Device-Token"), TOKEN)
            self.assertEqual(request.headers.get("Content-Type"), "application/json")
            self.assertEqual(request.extensions["timeout"]["read"], 1.25)
            bodies.append(request.content)
            if len(bodies) == 1:
                raise httpx.ConnectError("controlled connection refused", request=request)
            if len(bodies) == 2:
                raise httpx.ReadTimeout("controlled response timeout", request=request)
            if len(bodies) == 3:
                return httpx.Response(503)
            return acknowledge(request)

        transport = RecordingTransport(handle)
        result = run(scenario, clock=clock, client_factory=lambda c, t: ApiClient(c, t, transport))
        self.assertEqual(len(set(bodies)), 1)
        message = json.loads(bodies[0])
        self.assertEqual(message["timestamp"], clock.wall.isoformat(timespec="microseconds").replace("+00:00", "Z"))
        self.assertEqual(message["device_id"], DEVICE)
        self.assertEqual((result.samples_generated, result.samples_accepted, result.http_attempts), (1, 1, 4))
        self.assertEqual((result.samples_retried, result.retry_attempts, result.exit_code), (1, 3, 0))
        self.assertTrue(transport.closed)
        self.assertTrue(all(a < b for a, b in zip(clock.sleeps, clock.sleeps[1:])))

    def test_retry_exhaustion_stops_and_does_not_claim_a_saved_sample(self):
        transport = RecordingTransport(lambda request: (
            httpx.Response(200, json=CAPABILITIES) if request.method == "GET" else httpx.Response(503)
        ))
        summary = run(settings(count=5, max_retries=2), clock=FakeClock(),
                      client_factory=lambda c, t: ApiClient(c, t, transport))
        self.assertEqual((summary.samples_generated, summary.http_attempts, summary.samples_failed), (1, 3, 1))
        self.assertEqual((summary.samples_accepted, summary.exit_code), (0, 1))
        self.assertIsNone(summary.last_successful_send)
        self.assertEqual(summary.error, "transient_server_error_retries_exhausted")
        self.assertTrue(transport.closed)

    def test_rate_limit_respects_retry_after_and_bounds(self):
        for header, attempts, expected_wait in (("2", 2, 2), ("120", 1, None), ("0", 2, None)):
            with self.subTest(header=header):
                clock = FakeClock()
                posts = []
                def handle(request):
                    if request.method == "GET":
                        return httpx.Response(200, json=CAPABILITIES)
                    posts.append(request.content)
                    if len(posts) == 1:
                        return httpx.Response(429, headers={"Retry-After": header})
                    return acknowledge(request)
                config = settings(max_retries=1, max_backoff_seconds=5)
                transport = RecordingTransport(handle)
                summary = run(config, clock=clock, client_factory=lambda c, t: ApiClient(c, t, transport))
                self.assertEqual(summary.http_attempts, attempts)
                self.assertEqual(len(set(posts)), 1)
                if expected_wait is not None:
                    self.assertEqual(clock.sleeps, [expected_wait])
                if attempts == 1:
                    self.assertEqual(summary.error, "retry_after_exceeds_limit")
                    self.assertEqual(clock.sleeps, [])
        now = FakeClock().now()
        self.assertEqual(retry_after(format_datetime(now + timedelta(seconds=3), usegmt=True), now), 3)
        self.assertEqual(retry_after("00000000000015", now), 15)
        self.assertIsNone(retry_after("-3", clock.now()))
        self.assertIsNone(retry_after("not a date", clock.now()))

    def test_duration_limits_retry_sleep(self):
        clock = FakeClock()
        transport = RecordingTransport(lambda request: (
            httpx.Response(200, json=CAPABILITIES) if request.method == "GET" else httpx.Response(503)
        ))
        summary = run(settings(duration_seconds=.25, retry_backoff_seconds=.5), clock=clock,
                      client_factory=lambda c, t: ApiClient(c, t, transport))
        self.assertEqual((summary.http_attempts, summary.retry_attempts, clock.sleeps), (1, 0, []))
        self.assertEqual(summary.error, "retry_would_exceed_duration")

    def test_auth_validation_conflict_never_retries_and_error_body_is_not_logged(self):
        for status, code in ((401, "device_authentication_failed"), (403, "device_forbidden"),
                             (422, "invalid_payload"), (409, "sample_conflict"), (400, "invalid_request")):
            with self.subTest(status=status):
                transport = RecordingTransport(lambda request: (
                    httpx.Response(200, json=CAPABILITIES) if request.method == "GET" else rejected(status, TOKEN)
                ))
                with self.assertLogs("simulator", level="DEBUG") as logs:
                    summary = run(settings(count=5), clock=FakeClock(),
                                  client_factory=lambda c, t: ApiClient(c, t, transport))
                self.assertNotIn(TOKEN, "\n".join(logs.output))
                self.assertEqual((summary.samples_generated, summary.samples_rejected, summary.http_attempts), (1, 1, 1))
                self.assertEqual((summary.retry_attempts, summary.exit_code, summary.error), (0, 1, code))

    def test_invalid_success_response_cannot_count_as_accepted(self):
        for values in ({"source": "REAL"}, {"sample_id": "other"}, {"id": True}, {"soil_moisture_pct": 1}):
            with self.subTest(fields=list(values)):
                transport = RecordingTransport(lambda request: (
                    httpx.Response(200, json=CAPABILITIES) if request.method == "GET" else acknowledge(request, **values)
                ))
                summary = run(settings(), clock=FakeClock(),
                              client_factory=lambda c, t: ApiClient(c, t, transport))
                self.assertEqual((summary.samples_accepted, summary.samples_failed, summary.error),
                                 (0, 1, "invalid_acknowledgement"))

    def test_idempotent_and_conflict_counters_are_distinct(self):
        for profile, statuses in (("duplicate", [201, 200]), ("conflicting-duplicate", [201, 409])):
            with self.subTest(profile=profile):
                posts = []
                def handle(request):
                    if request.method == "GET":
                        return httpx.Response(200, json=CAPABILITIES)
                    status = statuses[len(posts)]
                    posts.append(request.content)
                    return rejected(status, "SAMPLE_CONFLICT") if status == 409 else acknowledge(request, status)
                transport = RecordingTransport(handle)
                summary = run(settings(scenario=profile), clock=FakeClock(),
                              client_factory=lambda c, t: ApiClient(c, t, transport))
                self.assertEqual(summary.exit_code, 0)
                self.assertEqual((summary.samples_generated, summary.samples_accepted, summary.http_attempts), (1, 1, 2))
                self.assertEqual(summary.idempotent_responses, int(statuses[1] == 200))
                self.assertEqual(summary.rejected_responses, int(statuses[1] == 409))
                self.assertEqual(posts[0] == posts[1], statuses[1] == 200)

    def test_interrupt_during_post_closes_transport_and_reports_pending(self):
        def interrupt(request):
            if request.method == "GET":
                return httpx.Response(200, json=CAPABILITIES)
            raise KeyboardInterrupt
        transport = RecordingTransport(interrupt)
        summary = run(settings(), clock=FakeClock(), client_factory=lambda c, t: ApiClient(c, t, transport))
        self.assertTrue(transport.closed)
        self.assertEqual((summary.http_attempts, summary.samples_failed, summary.samples_accepted, summary.exit_code),
                         (1, 1, 0, 130))
