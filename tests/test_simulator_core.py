"""Configuration, deterministic generator, clock, and run lifecycle tests."""
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone
from io import StringIO
import json
from math import isfinite
import os
from pathlib import Path
import subprocess
import sys
from unittest import TestCase
from unittest.mock import patch

from simulator_support import DEVICE, TOKEN, FakeClock, settings
from plantiq_api.schemas import ReadingInput
from simulator.cli import main
from simulator.config import Config, ConfigError, origin_url
from simulator.generator import Generator, probe_payload
from simulator.runner import run
from simulator.scenarios import SCENARIOS


class ConfigurationTests(TestCase):
    def test_defaults_and_env_cli_precedence(self):
        default = settings()
        self.assertEqual((default.interval_seconds, default.scenario, default.count), (300, "normal", 1))
        loaded = Config.load({"interval_seconds": "3", "count": "6", "seed": "-123", "noise": ".5"}, {
            "SIMULATOR_DEVICE_ID": DEVICE, "SIMULATOR_DEVICE_TOKEN": TOKEN, "SIMULATOR_INTERVAL_SECONDS": "60",
            "SIMULATOR_DURATION_SECONDS": "2.5", "SIMULATOR_SCENARIO": "drying", "SIMULATOR_TIMEOUT_SECONDS": "3",
            "SIMULATOR_MAX_RETRIES": "4", "SIMULATOR_RETRY_BACKOFF_SECONDS": "1",
        })
        self.assertEqual((loaded.interval_seconds, loaded.count, loaded.duration_seconds, loaded.seed, loaded.noise),
                         (3, 6, 2.5, -123, 0.5))
        self.assertEqual((loaded.scenario, loaded.timeout_seconds, loaded.max_retries, loaded.retry_backoff_seconds),
                         ("drying", 3, 4, 1))
        self.assertNotIn(TOKEN, repr(loaded))
        self.assertEqual(settings(scenario="offline-reconnect").count, 2)

    def test_rejects_invalid_config_before_network(self):
        for changes in (
            {"interval_seconds": 0}, {"interval_seconds": -1}, {"interval_seconds": "Infinity"},
            {"timeout_seconds": "NaN"}, {"timeout_seconds": 121}, {"max_retries": -1}, {"max_retries": 9},
            {"max_retries": "1.2"}, {"seed": "NaN"}, {"count": 0}, {"duration_seconds": 0},
            {"continuous": True, "count": 2}, {"scenario": "unknown"}, {"noise": 2},
            {"device_id": ""}, {"device_id": TOKEN}, {"offline_seconds": 0}, {"delay_seconds": 0},
            {"scenario": "offline-reconnect", "count": 1}, {"retry_backoff_seconds": 10, "max_backoff_seconds": 1},
        ):
            with self.subTest(keys=list(changes)), self.assertRaises(ConfigError) as error:
                settings(**changes)
            self.assertNotIn(TOKEN, str(error.exception))
        for token in ("", "invalid"):
            with self.assertRaises(ConfigError):
                Config.load({}, {"SIMULATOR_DEVICE_ID": DEVICE, "SIMULATOR_DEVICE_TOKEN": token})
        self.assertTrue(Config.load({"dry_run": True}, {"SIMULATOR_DEVICE_ID": DEVICE}).dry_run)

    def test_only_loopback_or_explicit_verified_remote_https_origins(self):
        for url in ("http://127.0.0.1:8000", "http://localhost:8000", "http://[::1]:8000", "https://127.0.0.1/"):
            self.assertTrue(origin_url(url, False).startswith(("http://", "https://")))
        self.assertEqual(origin_url("https://sandbox.example.invalid/", True), "https://sandbox.example.invalid")
        for address, allow_remote in (
            ("http://example.invalid", True), ("https://example.invalid", False),
            ("http://localhost.evil.example", True), ("ftp://127.0.0.1", True),
            ("http://name:password@127.0.0.1", True), ("http://127.0.0.1:abc", False),
            ("http://127.0.0.1:0", False), ("http://127.0.0.1/path", False),
            ("http://127.0.0.1?key=example", False), ("http://[::1%25zone]", False),
            ("http://127.0.0.1\\@example.invalid", True), ("http://127.0.0.1#fragment", False),
        ):
            with self.subTest(address=address), self.assertRaises(ConfigError):
                origin_url(address, allow_remote)

    def test_cli_help_scenario_list_and_safe_errors(self):
        with redirect_stdout(StringIO()) as output, self.assertRaises(SystemExit) as result:
            main(["--help"])
        self.assertEqual(result.exception.code, 0)
        self.assertIn("list-scenarios", output.getvalue())
        with redirect_stdout(StringIO()) as output:
            self.assertEqual(main(["list-scenarios"]), 0)
        listed = {line.split()[0] for line in output.getvalue().splitlines()}
        self.assertEqual(listed, set(SCENARIOS))
        with redirect_stderr(StringIO()) as output, self.assertRaises(SystemExit) as result:
            main(["run", "--device-token", TOKEN])
        self.assertEqual(result.exception.code, 2)
        self.assertNotIn(TOKEN, output.getvalue())
        with patch.dict("os.environ", {"SIMULATOR_DEVICE_ID": DEVICE}, clear=True), redirect_stderr(StringIO()):
            self.assertEqual(main(["run"]), 2)

    def test_cli_dry_run_seed_count_and_no_secret(self):
        def recorded(seed):
            result = subprocess.run(
                [sys.executable, "-B", "-m", "simulator", "run", "--dry-run", "--device-id", DEVICE,
                 "--count", "3", "--interval", ".01", "--noise", "1", "--seed", str(seed)],
                cwd=Path(__file__).resolve().parents[1],
                env={"SIMULATOR_DEVICE_TOKEN": TOKEN, **({"SYSTEMROOT": os.environ["SYSTEMROOT"]}
                                                        if sys.platform == "win32" else {})},
                text=True, capture_output=True, timeout=8,
            )
            self.assertNotIn(TOKEN, result.stdout + result.stderr)
            self.assertEqual(result.returncode, 0)
            records = [json.loads(line) for line in result.stdout.splitlines()]
            self.assertEqual((records[-1]["samples_generated"], records[-1]["http_attempts"]), (3, 0))
            return [(item["payload"]["soil_moisture_pct"], item["payload"]["light_lux"]) for item in records[:-1]]
        self.assertEqual(recorded(63), recorded(63))
        self.assertNotEqual(recorded(63), recorded(64))


class GeneratorTests(TestCase):
    def test_scenario_values_sequences_and_units(self):
        expected = {
            "normal": ("soil_moisture_pct", [62, 62]),
            "drying": ("soil_moisture_pct", [45, 42, 38, 35, 32, 29, 29]),
            "early-warning-profile": ("soil_moisture_pct", [35, 33, 31, 28]),
            "low-moisture": ("soil_moisture_pct", [24]),
            "wet-soil": ("soil_moisture_pct", [82]),
            "high-temperature": ("temperature_c", [40]),
            "low-temperature": ("temperature_c", [15]),
            "low-humidity": ("humidity_pct", [35]),
            "high-humidity": ("humidity_pct", [95]),
            "low-light": ("light_lux", [0, 5, 5]),
            "high-light": ("light_lux", [50000]),
            "before-watering": ("soil_moisture_pct", [35]),
            "waiting-for-next-sample": ("soil_moisture_pct", [35]),
            "watering-recovery": ("soil_moisture_pct", [35, 39, 46, 52, 55]),
            "watering-still-low": ("soil_moisture_pct", [24, 25, 26, 27]),
        }
        now = FakeClock().now()
        for name, (field, values) in expected.items():
            with self.subTest(scenario=name):
                generator = Generator(settings(scenario=name))
                actual = [json.loads(generator.sample(i, now).body) for i in range(1, len(values) + 1)]
                self.assertEqual([reading[field] for reading in actual], values)
                for reading in actual:
                    ReadingInput.model_validate(reading)
                    self.assertEqual((reading["source"], reading["calibration_version"]), ("SIMULASI", "sim-v1"))

    def test_all_profiles_stay_within_schema_and_seed_is_repeatable(self):
        now = FakeClock().now()
        for name in SCENARIOS:
            generator = Generator(settings(scenario=name, noise=1))
            for index in range(1, 20):
                with self.subTest(scenario=name, seq=index):
                    expected = json.loads(generator.sample(index, now).body)
                    validated = ReadingInput.model_validate(expected)
                    self.assertTrue(-40 <= validated.temperature_c <= 125)
                    self.assertTrue(0 <= validated.humidity_pct <= 100)
                    self.assertTrue(isfinite(validated.light_lux) and validated.light_lux >= 0)
                    if name == "structured-invalid":
                        self.assertEqual(validated.quality, "INVALID")
                        self.assertIsNone(validated.soil_moisture_pct)
                    else:
                        self.assertTrue(0 <= validated.soil_moisture_pct <= 100)
                        self.assertTrue(isinstance(validated.soil_adc, int) and 0 <= validated.soil_adc <= 4095)

        def sequence(seed):
            generator = Generator(settings(noise=1, seed=seed), "repeat-fixture")
            return [generator.sample(i, now).body for i in range(1, 8)]

        self.assertEqual(sequence(417), sequence(417))
        self.assertNotEqual(sequence(417), sequence(418))

    def test_distinct_sessions_utc_and_immutable_fault_payload(self):
        local = datetime(2026, 12, 30, 8, tzinfo=timezone(timedelta(hours=7)))
        generator = Generator(settings(scenario="conflicting-duplicate"))
        first = generator.sample(1, local)
        second = generator.sample(2, local)
        restarted = Generator(generator.config).sample(1, local)
        self.assertEqual(len({first.sample_id, second.sample_id, restarted.sample_id}), 3)
        self.assertEqual(first.timestamp, "2026-12-30T01:00:00.000000Z")
        original = first.body
        fault = json.loads(probe_payload(first, generator.scenario.probes[1]))
        self.assertEqual(fault["sample_id"], first.sample_id)
        self.assertEqual(fault["timestamp"], first.timestamp)
        self.assertNotEqual(fault["soil_moisture_pct"], json.loads(first.body)["soil_moisture_pct"])
        self.assertEqual(first.body, original)
        with self.assertRaises(ValueError):
            generator.sample(3, datetime(2026, 12, 30, 8))


class SchedulingTests(TestCase):
    def test_default_and_demo_interval_no_future_acceleration(self):
        for interval in (300, 5):
            clock, payloads = FakeClock(), []
            summary = run(settings(count=3, interval_seconds=interval, dry_run=True), clock=clock, emit=payloads.append)
            timestamps = [datetime.fromisoformat(item["payload"]["timestamp"]) for item in payloads]
            self.assertEqual([int((ts - clock.wall).total_seconds()) for ts in timestamps], [0, interval, interval * 2])
            self.assertEqual(clock.sleeps, [interval, interval])
            self.assertEqual((summary.samples_generated, summary.http_attempts, summary.samples_accepted), (3, 0, 0))
            self.assertIsNone(summary.last_successful_send)

    def test_duration_offline_reconnect_and_delayed_reading(self):
        clock = FakeClock()
        summary = run(settings(interval_seconds=0.1, duration_seconds=0.25, dry_run=True), clock=clock)
        self.assertEqual((summary.samples_generated, summary.runtime_seconds, summary.exit_code), (3, 0.25, 0))
        for scenario, expected, flags in (
            ("offline-reconnect", [0, 3], {"count": 2, "offline_seconds": 3}),
            ("waiting-for-next-sample", [2], {"count": 1, "delay_seconds": 2}),
        ):
            clock, payloads = FakeClock(), []
            run(settings(scenario=scenario, interval_seconds=0.5, dry_run=True, **flags), clock=clock, emit=payloads.append)
            self.assertEqual([int((datetime.fromisoformat(item["payload"]["timestamp"]) - clock.wall).total_seconds())
                              for item in payloads], expected)

    def test_continuous_mode_handles_interrupt(self):
        clock = FakeClock()
        with patch.object(clock, "sleep", side_effect=KeyboardInterrupt):
            summary = run(settings(continuous=True, dry_run=True), clock=clock)
        self.assertEqual((summary.samples_generated, summary.status, summary.exit_code), (1, "interrupted", 130))
