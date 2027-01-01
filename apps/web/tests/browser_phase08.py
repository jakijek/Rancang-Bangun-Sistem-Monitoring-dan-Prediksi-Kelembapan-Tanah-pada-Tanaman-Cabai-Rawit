"""Loopback integration, 24-hour fixture, browser rendering and export."""
import csv
from datetime import UTC, datetime, timedelta
import json
import math
import os
from pathlib import Path
from statistics import median
from time import perf_counter
import unittest

from browser import CSV, KEYS, V1, WebRuntime, expect, reading
from plantiq_api.config import Settings
from plantiq_api.database import Database
from plantiq_api.telegram_bot import process_update
from plantiq_api.telegram_delivery import dispatch_one
from plantiq_api.telegram_transport import MockTransport
from test_phase06_telegram import TG, incoming


class IntegrationAcceptance(WebRuntime):
    def test_exact_forecast_states_on_web_api_and_telegram_mock(self):
        self.env.update(TELEGRAM_ENABLED="true", TELEGRAM_TRANSPORT="mock", TELEGRAM_POLLING_ENABLED="true",
                        TELEGRAM_DELIVERY_ENABLED="true", TELEGRAM_ALLOW_SIMULATION_DELIVERY="true")
        self.start(stale_seconds=90)
        self.sign_in()
        settings = Settings.from_env(self.env)
        db = Database(settings)
        self.addCleanup(db.engine.dispose)
        mock = MockTransport()
        sequence = 0

        def command(text):
            nonlocal sequence
            sequence += 1
            process_update(db, settings, mock, incoming(sequence, text))
            return mock.sent[-1][1].text

        pair = self.response(self.client.post(TG + "link/request", headers=self.owner), 201)
        command("/start " + pair["code"])
        self.response(self.client.patch(TG + "preferences", headers=self.owner,
                                      json={"notifications_enabled": True, "simulation_opt_in": True}), 200)
        headers = {"X-Device-Token": self.device["device_token"]}
        cases = (
            (50, 45, 40, "NORMAL", "Belum perlu penyiraman"),
            (42, 34, 26, "EARLY_WARNING", "Bersiap untuk penyiraman"),
            (28, 25, 22, "LOW_MOISTURE", "Periksa tanah sekarang"),
        )
        for index, (previous, current, forecast, condition, advice) in enumerate(cases):
            now = datetime.now(UTC)
            for phase, timestamp, soil in (("past", now - timedelta(minutes=30), previous), ("current", now, current)):
                payload = reading(device_id="esp32-01", sample_id=f"phase08-exact-{index}-{phase}",
                                  timestamp=timestamp.isoformat(), soil_moisture_pct=soil, temperature_c=27,
                                  humidity_pct=70, scenario_id="normal", session_id=f"phase08-states-{index}")
                del payload["light_lux"]
                saved = self.response(self.client.post(V1 + "/readings", headers=headers, json=payload), 201)
            recommendation = self.api("predictions")
            self.assertEqual(recommendation["recommendation"]["status"], condition)
            self.assertEqual(recommendation["recommendation"]["minimum"], 30)
            self.assertEqual(recommendation["prediction"]["predicted_soil_moisture_pct"], forecast)
            self.assertEqual(recommendation["prediction"]["source_reading_id"], saved["id"])
            expect(self.q("[data-recommendation]")).to_contain_text(advice)
            expect(self.q(".pred-big")).to_have_text(f"{forecast}%")
            self.assertRegex(command("/prediksi"), rf"Prediksi \+30 menit: {forecast}\s*%")
            self.assertIn(advice, command("/rekomendasi"))
            self.response(self.client.post(V1 + "/readings", headers=headers, json=payload), 200)
        soil_events = [event["event_type"] for event in self.api("notifications", limit=50)["items"]
                       if event["parameter"] == "soil"]
        self.assertCountEqual(soil_events, ["EARLY_WARNING", "LOW_MOISTURE"])
        sent_before = len(mock.sent)
        while dispatch_one(db, settings, mock):
            pass
        delivered = [message.text for _, message in mock.sent[sent_before:]]
        self.assertEqual(len(delivered), 2)
        self.assertTrue(any("Bersiap untuk penyiraman" in message for message in delivered))
        self.assertTrue(any("Periksa tanah sekarang" in message for message in delivered))

    def test_history_288_and_browser_consistency(self):
        self.start(stale_seconds=90)
        self.sign_in()
        headers = {"X-Device-Token": self.device["device_token"]}
        now = datetime.now(UTC)
        durations = []
        for index in range(288):
            timestamp = now - timedelta(minutes=5 * (287 - index))
            payload = reading(device_id="esp32-01", sample_id=f"phase08-day-{index}",
                              timestamp=timestamp.isoformat(), soil_moisture_pct=50 + index % 5,
                              temperature_c=27, humidity_pct=70, scenario_id="normal", session_id="phase08-day")
            del payload["light_lux"]
            started = perf_counter()
            saved = self.response(self.client.post(V1 + "/readings", headers=headers, json=payload), 201)
            durations.append((perf_counter() - started) * 1000)
        saved_at = perf_counter()
        replay = self.response(self.client.post(V1 + "/readings", headers=headers, json=payload), 200)
        self.assertEqual(replay["id"], saved["id"])
        latest = self.api("latest")["latest_valid"]
        self.assertEqual(latest["id"], saved["id"])
        self.assertEqual(latest["source"], "SIMULASI")
        expect(self.q(".table-slot tr[data-reading-id]").first).to_have_attribute("data-reading-id", str(saved["id"]))
        self.check_cards(latest)
        browser_sync_ms = (perf_counter() - saved_at) * 1000
        self.assertEqual(self.api("predictions")["prediction"]["source_reading_id"], saved["id"])

        stats = self.api("readings/statistics")
        self.assertEqual(stats["valid_count"], 288)
        self.assertEqual(set(stats) - {"source", "valid_count"}, set(KEYS))
        outsider = self.login(self.client, "runtime-other")
        for path in ("latest", "readings", "readings/statistics", "thresholds", "predictions", "notifications", "watering"):
            self.response(self.client.get(f"{self.path}/{path}", headers=outsider), 404)

        self.go("history")
        with self.page.expect_download() as download:
            self.q("#export").click()
        with download.value.path().open(encoding="utf-8-sig") as exported:
            reader = csv.DictReader(exported)
            self.assertEqual(reader.fieldnames, CSV)
            rows = list(reader)
        first_page = self.api("readings", limit=15)["items"]
        self.assertEqual(len(rows), 15)
        for row, reading_row in zip(rows, first_page, strict=True):
            self.assertEqual(row["timestamp"], reading_row["timestamp"])
            self.assertEqual(row["device_id"], reading_row["device_id"])
            self.assertEqual(float(row["soil_moisture_pct"]), reading_row["soil_moisture_pct"])
        self.assertTrue(all(row["source"] == "SIMULASI" for row in rows))
        history = [row for offset in (0, 100, 200) for row in self.api("readings", limit=100, offset=offset)["items"]]
        self.assertEqual(len({row["sample_id"] for row in history}), 288)

        evidence = os.environ.get("PLANTIQ_WEB_EVIDENCE")
        layout_checks = 0
        for route in ("dashboard", "history", "prediction", "watering", "telegram", "settings"):
            self.go(route)
            for width, height in ((1440, 900), (768, 1024), (390, 844)):
                self.page.set_viewport_size({"width": width, "height": height})
                expect(self.q("#view")).to_be_visible()
                self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                self.assertNotRegex(self.q("#view").inner_text(), r"\b(?:NaN|undefined)\b")
                layout_checks += 1
                if evidence:
                    folder = Path(evidence)
                    folder.mkdir(parents=True, exist_ok=True)
                    self.page.screenshot(path=folder / f"{route}-{width}x{height}.png", animations="disabled")
        self.assertEqual((self.errors, self.asset_errors, self.console_errors), ([], [], []))
        result = {
            "historical_samples": len(history), "failed_ingestions": 0, "duplicate_rows": 0,
            "replays": 1, "layout_checks": layout_checks,
            "ingest_p50_ms": round(median(durations), 2),
            "ingest_p95_ms": round(sorted(durations)[math.ceil(len(durations) * .95) - 1], 2),
            "browser_seen_ms": round(browser_sync_ms, 2),
        }
        print("PHASE08_DAY " + json.dumps(result), flush=True)
        if report := os.environ.get("PLANTIQ_PERFORMANCE_RESULT"):
            Path(report).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


def load_tests(loader, standard_tests, pattern):
    return unittest.TestSuite(
        IntegrationAcceptance(test) for test in (
            "test_exact_forecast_states_on_web_api_and_telegram_mock",
            "test_history_288_and_browser_consistency",
        )
    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
