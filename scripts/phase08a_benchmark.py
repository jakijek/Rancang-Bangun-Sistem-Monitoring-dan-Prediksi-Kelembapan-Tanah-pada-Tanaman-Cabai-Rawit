"""Measure real loopback HTTP ingest with isolated SQLite fixtures."""
import argparse
from datetime import UTC, datetime, timedelta
import json
from math import ceil
from pathlib import Path
import sqlite3
import sys
from time import perf_counter

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "tests")]
from phase01_support import V1, reading
from simulator_runtime_support import RuntimeHarness
from unittest import TestCase


def latency(measurements):
    ordered = sorted(measurements)
    return {label: round(ordered[ceil(p * len(ordered)) - 1], 2)
            for label, p in (("p50", .50), ("p95", .95), ("p99", .99), ("max", 1))}


class Workload(RuntimeHarness, TestCase):
    def measure(self, count):
        self.env["DEVICE_STALE_AFTER_SECONDS"] = "90"
        self.setup_database()
        with self.server() as (client, _):
            auth = self.login(client, "runtime-owner")
            plant = self.response(client.post(V1 + "/plants", headers=auth, json={"name": "Benchmark"}), 201)
            device = self.response(client.post(V1 + "/devices", headers=auth, json={
                "plant_id": plant["id"], "device_identifier": "bench-08a",
                "device_name": "Virtual ESP32", "device_kind": "VIRTUAL",
            }), 201)
            headers = {"X-Device-Token": device["device_token"]}
            now = datetime.now(UTC)
            readings_ms = []
            for index in range(-12, count):
                payload = reading(device_id="bench-08a", sample_id=f"benchmark-{index}",
                    timestamp=(now - timedelta(minutes=5 * (count - 1 - index))).isoformat(),
                    soil_moisture_pct=50 + index % 5, temperature_c=27, humidity_pct=70,
                    scenario_id="normal", session_id="benchmark")
                del payload["light_lux"]
                started = perf_counter()
                response = client.post(V1 + "/readings", json=payload, headers=headers)
                elapsed = (perf_counter() - started) * 1000
                self.response(response, 201)
                if index >= 0:
                    readings_ms.append(elapsed)
            self.response(client.post(V1 + "/readings", json=payload, headers=headers), 200)
            endpoint = f"{V1}/plants/{plant['id']}/latest"
            latest_ms = []
            for _ in range(40):
                started = perf_counter()
                r = client.get(endpoint, headers=auth)
                latest_ms.append((perf_counter() - started) * 1000)
                self.response(r, 200)
            with sqlite3.connect(self.settings.database_path.as_uri() + "?mode=ro", uri=True) as db:
                saved, unique = db.execute("SELECT count(*), count(DISTINCT sample_id) FROM sensor_readings").fetchone()
                predictions = db.execute("SELECT count(*) FROM predictions").fetchone()[0]
                self.assertEqual((saved, unique, predictions), (count + 12,) * 3)
        return {"requests": count, "warmup": 12, "failed": 0, "replays": 1, "duplicate_rows": saved - unique,
                "predictions_including_warmup": predictions, "database_bytes": self.settings.database_path.stat().st_size,
                "ingest_ms": latency(readings_ms), "latest_ms": latency(latest_ms), "concurrent_clients": 1}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, choices=(288, 2016, 8640), default=288)
    parser.add_argument("--runs", type=int, choices=range(1, 4), default=1)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    results = []
    for run in range(args.runs):
        harness = Workload()
        try:
            harness.setUp()
            result = harness.measure(args.size)
            results.append(result)
            print(json.dumps(result), flush=True)
        finally:
            harness.doCleanups()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
