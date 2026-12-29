"""Run the real decision flow with Uvicorn, SQLite, simulator CLI and Chrome."""
from contextlib import closing
from datetime import UTC, datetime, timedelta
import os
from pathlib import Path
import sqlite3
import unittest

from browser import ROOT, V1, WIDTHS, WebRuntime, expect
from phase01_support import reading


class DecisionBrowser(WebRuntime):
    def run_profile(self, name, count=1, extra=()):
        return self.scenario(self.url, self.device["device_token"], name, count,
                             identifier="esp32-01", additional=extra)

    def feed(self, resource, client=None, **query):
        client = self.client if client is None else client
        return self.response(client.get(self.path + "/" + resource, headers=self.owner, params=query), 200)

    def capture(self, name, page=None):
        folder = os.environ.get("PLANTIQ_WEB_EVIDENCE")
        if folder:
            path = Path(folder) / (name + ".png")
            path.parent.mkdir(parents=True, exist_ok=True)
            (page or self.page).screenshot(path=path, full_page=False, animations="disabled")

    def compare(self):
        reference = self.context.new_page()
        reference.goto((ROOT / "prototypes/PlantIQ_Obsidian_Champagne(2).html").as_uri())
        for width, height in WIDTHS:
            for name, page in [("prototype", reference), ("website", self.page)]:
                page.set_viewport_size({"width": width, "height": height})
                page.evaluate("window.scrollTo(0, 0)")
                self.capture(f"{name}-{width}", page)
            self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width)
            self.assertEqual(self.q(".masthead").evaluate("n=>getComputedStyle(n).backgroundColor"),
                             reference.locator(".masthead").evaluate("n=>getComputedStyle(n).backgroundColor"))
        reference.close()
        self.page.set_viewport_size({"width": 1440, "height": 900})

    def water_from_browser(self, *, fail_once=False):
        self.go("watering")
        self.q("[data-open-watering]").click()
        dialog = self.q("#watering-dialog")
        expect(dialog).to_be_visible()
        if fail_once:
            self.q("#volume").fill("10001")
            dialog.get_by_role("button", name="Simpan catatan").click()
            self.assertTrue(self.q("#volume").evaluate("n => n.validity.rangeOverflow && !!n.validationMessage"))
            self.assertEqual(self.feed("watering")["items"], [])
            for width in (390, 360):
                self.page.set_viewport_size({"width": width, "height": 800})
                size = dialog.bounding_box()
                self.assertTrue(size and size["x"] >= 0 and size["x"] + size["width"] <= width + 1)
                self.capture(f"watering-dialog-{width}")
            self.page.set_viewport_size({"width": 1440, "height": 900})
        self.q("#volume").fill("100")
        self.q("#note").fill("<b>Catatan uji</b>")
        self.capture("watering-dialog")
        pattern = "**/plants/*/watering*"
        if fail_once:
            self.page.route(pattern, lambda route: route.abort() if route.request.method == "POST" else route.continue_())
            dialog.get_by_role("button", name="Simpan catatan").click()
            expect(self.q("#watering-feedback")).to_contain_text("gagal")
            expect(self.q("#note")).to_have_value("<b>Catatan uji</b>")
            self.page.unroute(pattern)
        with self.page.expect_response(lambda res: res.url.endswith("/watering") and res.request.method == "POST") as result:
            dialog.get_by_role("button", name="Simpan catatan").click()
        self.assertEqual(result.value.status, 201)
        expect(dialog).to_be_hidden()
        expect(self.q("[data-verification]")).to_contain_text("Penyiraman tercatat.")
        expect(self.q("[data-watering-history]")).to_contain_text("<b>Catatan uji</b>")
        self.assertFalse(self.q("[data-watering-history] b").count())
        return result.value.json()

    def assert_pending(self, record):
        self.assertEqual(self.feed("watering")["pending"]["id"], record["id"])
        expect(self.q("[data-verification]")).to_contain_text("Menunggu pembacaan sensor terbaru")

    def test_phase05_chrome_watering_alerts_and_restart(self):
        self.start(stale_seconds=8)
        self.sign_in()
        expect(self.q("[data-prediction-model]")).to_have_text("Prediksi belum tersedia")
        self.run_profile("normal", 4)
        expect(self.q("[data-recommendation]")).to_have_text("Belum perlu penyiraman")
        self.run_profile("drying", 6)
        self.run_profile("wet-soil")
        expect(self.q("[data-recommendation]")).to_contain_text("skenario tanah basah")
        self.run_profile("early-warning-profile")
        expect(self.q(".pred-big")).to_have_text("28%")
        expect(self.q("[data-recommendation]")).to_have_text("Bersiap untuk penyiraman")
        expect(self.q("[data-active-alerts]")).to_contain_text("Peringatan aktif")
        early = self.feed("predictions")
        self.assertEqual((early["recommendation"]["current"], early["recommendation"]["minimum"],
                          early["prediction"]["predicted_soil_moisture_pct"]), (35, 30, 28))
        self.compare()
        early_count = sum(item["event_type"] == "EARLY_WARNING" for item in self.feed("notifications")["items"])
        self.run_profile("early-warning-profile")
        self.assertEqual(sum(item["event_type"] == "EARLY_WARNING" for item in self.feed("notifications")["items"]),
                         early_count)
        self.go("prediction")
        expect(self.q("[data-prediction-model]")).to_contain_text("SIMULASI")
        self.assertEqual(self.page.evaluate("Chart.getChart(document.querySelector('canvas')).data.datasets[1].data[0].y"), 28)
        self.capture("prediction")
        old_row = self.feed("latest")["latest_valid"]
        record = self.water_from_browser(fail_once=True)
        self.assertEqual(self.feed("latest")["latest_valid"], old_row)
        self.assert_pending(record)
        self.go("dashboard")
        expect(self.q("[data-active-alerts]")).to_contain_text("Peringatan aktif")
        self.capture("pending")
        self.go("watering")
        self.page.reload()
        self.sign_in()
        self.assert_pending(record)
        delayed = utc_text(datetime.now(UTC) - timedelta(minutes=3))
        self.response(self.client.post(V1 + "/readings", headers={"X-Device-Token": self.device["device_token"]},
            json=reading(device_id="esp32-01", sample_id="delayed-water", timestamp=delayed, soil_moisture_pct=90)), 201)
        self.assert_pending(record)
        self.go("settings")
        expect(self.q("#soil-limit")).to_have_value("30")
        self.q("#soil-limit").fill("32")
        self.q('#threshold-settings [type="submit"]').click()
        expect(self.q("#threshold-settings [data-feedback]")).to_have_text("Pengaturan tersimpan.")
        self.go("watering")
        self.assert_pending(record)
        self.run_profile("waiting-for-next-sample", extra=("--delay-seconds", ".2"))
        expect(self.q("[data-verification]")).to_contain_text("pulih")
        # The dedicated rising profile also resolves a newly recorded verification.
        self.run_profile("early-warning-profile")
        recovered_log = self.water_from_browser()
        self.run_profile("watering-recovery", 5)
        expect(self.q("[data-verification]")).to_contain_text("pulih")
        recovered = self.feed("watering")["items"][0]
        self.assertEqual((recovered["id"], recovered["verification_status"]), (recovered_log["id"], "VERIFIED_RECOVERED"))
        self.assertIsNotNone(recovered["verified_prediction_id"])
        self.assertFalse(self.feed("notifications")["active_alerts"])
        recoveries = sum(item["event_type"] == "RECOVERY" for item in self.feed("notifications", limit=100)["items"])
        self.run_profile("normal", 2)
        self.assertEqual(sum(item["event_type"] == "RECOVERY" for item in self.feed("notifications", limit=100)["items"]),
                         recoveries)
        self.capture("recovered")

        self.run_profile("low-moisture")
        self.go("dashboard")
        expect(self.q("[data-recommendation]")).to_have_text("Periksa tanah sekarang")
        self.water_from_browser()
        self.run_profile("watering-still-low", 4)
        expect(self.q("[data-verification]")).to_contain_text("masih rendah")
        self.assertEqual(self.feed("watering")["items"][0]["verification_status"], "VERIFIED_STILL_LOW")
        self.assertEqual(self.feed("notifications")["active_alerts"][0]["parameter"], "soil")
        self.capture("still-low")
        waiting = self.water_from_browser()
        self.go("dashboard")
        expect(self.q("#side-state")).to_have_text("Offline", timeout=14000)
        expect(self.q("[data-active-alerts]")).to_contain_text("Peringatan aktif")
        self.assert_pending(waiting)
        self.run_profile("structured-invalid")
        self.assert_pending(waiting)
        self.run_profile("watering-recovery")
        expect(self.q("[data-verification]")).to_contain_text("pulih")

        for name, param, violation in [
            ("high-temperature", "temperature", "ABOVE_MAXIMUM"), ("low-temperature", "temperature", "BELOW_MINIMUM"),
            ("high-humidity", "humidity", "ABOVE_MAXIMUM"), ("low-humidity", "humidity", "BELOW_MINIMUM"),
            ("high-light", "light", None), ("low-light", "light", None),
        ]:
            self.run_profile(name)
            observed = {item["parameter"]: item["severity"] for item in self.feed("notifications")["active_alerts"]}
            self.assertEqual(observed.get(param), violation)
            print(name, observed, flush=True)
        self.run_profile("offline-reconnect", 2, extra=("--offline-seconds", ".2"))
        self.assertFalse(self.feed("notifications")["active_alerts"])
        forecast_before = self.feed("predictions", limit=100)
        self.run_profile("duplicate")
        self.assertEqual(len(self.feed("predictions", limit=100)["items"]), len(forecast_before["items"]) + 1)
        self.go("history")
        expect(self.q("tbody tr[data-reading-id]")).to_have_count(15)
        with self.page.expect_download() as file:
            self.q("#export").click()
        self.assertIn(b"SIMULASI", file.value.path().read_bytes())
        self.go("prediction")
        expect(self.q("[data-notification-history] li").first).to_be_visible()
        last_pending = self.water_from_browser()
        notification_rows = self.feed("notifications", limit=100)
        watering_rows = self.feed("watering", limit=100)
        forecast_rows = self.feed("predictions", limit=100)["items"]
        self.assertEqual(watering_rows["pending"]["id"], last_pending["id"])
        other = self.login(self.client, "runtime-other")
        for path in ("predictions", "notifications", "watering"):
            self.response(self.client.get(self.path + "/" + path, headers=other), 404)
        self.q("#logout").click()
        expect(self.q("#login-message")).to_have_text("Anda telah keluar.")
        self.assertFalse(self.errors or self.asset_errors)
        self.assertEqual(self.page.evaluate("localStorage.length + sessionStorage.length"), 0)
        self.page.close()
        self.server_stack.close()
        def outbox():
            with closing(sqlite3.connect(self.settings.database_path)) as db:
                return db.execute("SELECT event_id,channel,delivery_status,delivery_scope,attempts FROM delivery_outbox ORDER BY id").fetchall()
        planned = outbox()
        self.assertTrue(planned and all(row[2:] == ("PENDING", "SIMULATION_ONLY", 0) for row in planned))
        with self.server() as (client, _):
            self.assertEqual(self.feed("watering", client, limit=100), watering_rows)
            self.assertEqual(self.feed("notifications", client, limit=100), notification_rows)
            self.assertEqual(self.feed("predictions", client, limit=100)["items"], forecast_rows)
            self.assertEqual(outbox(), planned)
        print("Runtime prediction", early["prediction"]["predicted_soil_moisture_pct"],
              "recovered", recovered["verified_reading_id"], "outbox", len(planned), flush=True)


def utc_text(value):
    return value.isoformat(timespec="microseconds").replace("+00:00", "Z")


def load_tests(loader, discovered, pattern):
    return unittest.TestSuite([DecisionBrowser("test_phase05_chrome_watering_alerts_and_restart")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
