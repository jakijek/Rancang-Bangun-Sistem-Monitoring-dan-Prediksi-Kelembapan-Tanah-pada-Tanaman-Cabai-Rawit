"""Browser, Uvicorn, SQLite, simulator and Telegram worker with a local mock."""
from datetime import UTC, datetime, timedelta
import os
from pathlib import Path
from threading import Event, Thread
from time import monotonic
import unittest

from browser import ROOT, V1, WebRuntime, expect
from plantiq_api.config import Settings
from plantiq_api.database import Database, utc_text
from plantiq_api.telegram_bot import process_update
from plantiq_api.telegram_delivery import dispatch_one
from plantiq_api.telegram_transport import MockTransport, TransportError
from plantiq_api.telegram_worker import run_loops
from test_phase06_telegram import TG, TEST_ID, incoming


class TelegramRuntime(WebRuntime):
    def capture(self, name, page=None, mask=None):
        directory = os.environ.get("PLANTIQ_WEB_EVIDENCE")
        if directory:
            target = Path(directory) / (name + ".png")
            target.parent.mkdir(parents=True, exist_ok=True)
            (page or self.page).screenshot(path=target, animations="disabled", mask=mask or [])

    def update(self, command, **kwargs):
        self.sequence += 1
        process_update(self.worker_db, self.worker_settings, self.mock, incoming(self.sequence, command, **kwargs))
        return self.mock.sent[-1][1]

    def profile(self, name, count=1):
        self.scenario(self.url, self.device["device_token"], name, count, identifier="esp32-01")

    def alerts(self):
        return self.response(self.client.get(self.path + "/notifications", headers=self.owner,
                                             params={"limit": 100}), 200)

    def wait_for_event(self, kind, *, after_id=0, after_time=""):
        limit = monotonic() + 12
        while monotonic() < limit:
            match = next((event for event in self.alerts()["items"] if event["event_type"] == kind
                          and event["id"] > after_id and event["created_at"] > after_time), None)
            if match:
                return match
            self.page.wait_for_timeout(250)
        self.fail(f"{kind} event did not appear in the runtime notification feed.")

    def deliver_due(self, now=None):
        count = 0
        while count < 40 and dispatch_one(self.worker_db, self.worker_settings, self.mock, now):
            count += 1
        return count

    def link_in_browser(self, *, screenshots=False):
        link = self.q("#tg-link")
        expect(link).to_be_enabled()
        with self.page.expect_response(lambda res: res.url.endswith("/telegram/link/request") and
                                       res.request.method == "POST") as result:
            link.click()
        self.assertEqual(result.value.status, 201)
        expect(self.q("#tg-pair-dialog")).to_be_visible()
        expect(self.q("[data-tg-expiry]")).to_contain_text("Berlaku")
        field = self.q("#tg-code")
        command = field.input_value()
        if screenshots:
            # Dialogs occupy the top layer, above normal screenshot overlays.
            field.evaluate("input => { input.value = 'Kode disembunyikan'; }")
            expect(field).to_have_value("Kode disembunyikan")
            self.capture("pairing-redacted")
            field.evaluate("(input, value) => { input.value = value; }", command)
        self.assertTrue(command.startswith("/start ") and len(command) == 39)
        self.sequence += 1
        self.mock.incoming.put(incoming(self.sequence, command))
        stop = Event()
        worker = Thread(target=run_loops, args=(self.worker_db, self.worker_settings, self.mock, stop))
        worker.start()
        try:
            expect(self.q("[data-tg-state]")).to_have_text("Terhubung")
            expect(self.q("#tg-pair-dialog")).to_be_hidden()
        finally:
            stop.set()
            worker.join(timeout=5)
            self.assertFalse(worker.is_alive())

    def compare(self):
        ref = self.context.new_page()
        ref.goto((ROOT / "prototypes/PlantIQ_Obsidian_Champagne(2).html").as_uri())
        ref.locator('#nav [data-page="telegram"]').click()
        for width, height in ((1440, 900), (768, 1024), (390, 844), (360, 800)):
            for label, page in (("website", self.page), ("prototype", ref)):
                page.set_viewport_size({"width": width, "height": height})
                page.evaluate("window.scrollTo(0,0)")
                self.capture(f"{label}-{width}", page)
            self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width)
            self.assertEqual(self.q(".masthead").evaluate("n=>getComputedStyle(n).backgroundColor"),
                             ref.locator(".masthead").evaluate("n=>getComputedStyle(n).backgroundColor"))
        ref.close()
        self.page.set_viewport_size({"width": 1440, "height": 900})

    def test_phase06_mock_integration(self):
        self.env.update(TELEGRAM_ENABLED="true", TELEGRAM_TRANSPORT="mock", TELEGRAM_POLLING_ENABLED="true",
                        TELEGRAM_DELIVERY_ENABLED="true", TELEGRAM_ALLOW_SIMULATION_DELIVERY="true")
        self.start(stale_seconds=7)
        self.worker_settings = Settings.from_env(self.env)
        self.worker_db = Database(self.worker_settings)
        self.addCleanup(self.worker_db.engine.dispose)
        self.mock = MockTransport()
        self.sequence = 20
        self.sign_in()
        self.profile("early-warning-profile")
        self.go("telegram")
        expect(self.q("[data-tg-state]")).to_have_text("Belum terhubung")
        self.capture("unlinked")
        self.q("#tg-link").click()
        expect(self.q("#tg-pair-dialog")).to_be_visible()
        self.q("#tg-close-pair").click()
        self.q("#tg-cancel").click()
        expect(self.q("[data-tg-state]")).to_have_text("Belum terhubung")
        self.link_in_browser(screenshots=True)
        self.q("#tg-simulation").check()
        expect(self.q("#tg-test")).to_be_enabled()
        self.q("#tg-enabled").check()
        expect(self.q("[data-tg-delivery]")).to_contain_text("Notifikasi aktif")
        delivered = self.response(self.client.get(TG + "deliveries", headers=self.owner), 200)["items"]
        self.assertFalse(any(row["kind"] == "EARLY_WARNING" for row in delivered),
                         "pre-link Phase 05 outbox must remain inert")
        self.compare()
        self.page.reload()
        self.sign_in()
        expect(self.q("[data-tg-state]")).to_have_text("Terhubung")
        expect(self.q("#tg-enabled")).to_be_checked()
        self.q("#tg-test").click()
        expect(self.q("[data-tg-delivery]")).to_contain_text("Menunggu")
        self.mock.failures.put(TransportError("TELEGRAM_CHAT_FORBIDDEN", "FAILED"))
        self.deliver_due()
        expect(self.q("[data-tg-delivery]")).to_contain_text("Pengiriman gagal")
        with self.worker_db.engine.begin() as connection:
            # Only the isolated browser fixture advances the rate-limit record.
            connection.exec_driver_sql("UPDATE telegram_dispatches SET created_at = ? WHERE outbox_id IS NULL",
                                       (utc_text(datetime.now(UTC) - timedelta(seconds=61)),))
        self.q("#tg-test").click()
        expect(self.q("[data-tg-delivery]")).to_contain_text("Menunggu")
        self.deliver_due()
        expect(self.q("[data-tg-delivery]")).to_contain_text("Uji mock berhasil")
        self.capture("mock-delivered")

        self.profile("normal")
        self.assertIn("Belum perlu penyiraman", self.update("/status").text)
        self.assertIn("Prediksi +30 menit", self.update("/prediksi").text)
        self.assertFalse(self.alerts()["active_alerts"])
        self.deliver_due()
        self.profile("drying", 4)
        self.assertEqual(self.alerts()["active_alerts"][0]["severity"], "EARLY_WARNING")
        self.mock.failures.put(TransportError("TELEGRAM_CONNECT", "RETRY"))
        self.assertTrue(dispatch_one(self.worker_db, self.worker_settings, self.mock))
        rows = self.response(self.client.get(TG + "deliveries", headers=self.owner), 200)["items"]
        self.assertTrue(any(row["status"] == "RETRY" for row in rows))
        self.profile("early-warning-profile")
        current = self.api("latest")["latest_valid"]
        self.assertEqual(current["soil_moisture_pct"], 35)
        self.deliver_due(datetime.now(UTC) + timedelta(seconds=4))
        self.profile("low-moisture")
        self.assertEqual(self.alerts()["active_alerts"][0]["severity"], "LOW_MOISTURE")
        self.deliver_due()
        self.assertTrue(any("Periksa tanah sekarang" in msg.text for _, msg in self.mock.sent))

        choice = self.update("/siram").buttons[0][0]["callback_data"]
        self.update(choice, callback=True)
        self.go("watering")
        expect(self.q("[data-watering-history]")).to_contain_text("TELEGRAM")
        expect(self.q("[data-verification]")).to_contain_text("Menunggu")
        self.capture("watering-from-telegram")
        self.profile("watering-recovery")
        expect(self.q("[data-verification]")).to_contain_text("pulih")
        self.deliver_due()
        self.profile("low-moisture")
        self.update(self.update("/siram").buttons[0][0]["callback_data"], callback=True)
        self.profile("watering-still-low")
        expect(self.q("[data-verification]")).to_contain_text("masih rendah")
        self.assertTrue(self.alerts()["active_alerts"])
        final_sample = self.api("latest")["latest_valid"]
        offline = self.wait_for_event("DEVICE_OFFLINE", after_time=final_sample["received_at"])
        self.assertIn("Offline", self.update("/status").text)
        self.profile("normal")
        self.wait_for_event("DEVICE_ONLINE", after_id=offline["id"])
        self.deliver_due()
        self.assertTrue(any("kembali terhubung" in msg.text for _, msg in self.mock.sent))
        self.go("settings")
        self.q("#soil-limit").fill("42")
        self.q('#threshold-settings [type="submit"]').click()
        expect(self.q("#threshold-settings [data-feedback]")).to_have_text("Pengaturan tersimpan.")
        self.assertIn("minimum 42%", self.update("/threshold").text)

        # A failed status refresh must not claim connection success.
        self.go("telegram")
        expect(self.q("[data-tg-state]")).to_have_text("Terhubung")
        self.page.route("**/telegram/status", lambda route: route.abort())
        expect(self.q("[data-tg-state]")).to_have_text("Status tidak dapat dimuat")
        self.capture("status-error")
        self.page.unroute("**/telegram/status")
        self.q("#tg-refresh").click()
        expect(self.q("[data-tg-state]")).to_have_text("Terhubung")
        self.q("#tg-enabled").uncheck()
        expect(self.q("[data-tg-delivery]")).to_contain_text("Notifikasi dinonaktifkan")
        self.profile("low-moisture")
        self.assertTrue(self.alerts()["active_alerts"])
        other = self.login(self.client, "runtime-other")
        other_plant = self.response(self.client.post(V1 + "/plants", headers=other, json={"name": "Cabai akun kedua"}), 201)
        self.response(self.client.post(V1 + "/devices", headers=other, json={"plant_id": other_plant["id"],
            "device_identifier": "esp32-02", "device_name": "Sensor kedua", "device_kind": "VIRTUAL"}), 201)
        other_pair = self.response(self.client.post(TG + "link/request", headers=other), 201)["code"]
        self.assertIn("terhubung", self.update("/start " + other_pair, actor=TEST_ID + 1).text)
        self.assertIn("tidak tersedia", self.update(f"/status {self.plant['id']}", actor=TEST_ID + 1).text)
        self.assertEqual(self.response(self.client.get(TG + "deliveries", headers=other), 200)["items"], [])
        self.q("#tg-unlink").click()
        expect(self.q("#tg-unlink-dialog")).to_be_visible()
        self.capture("unlink-confirm")
        self.q("#tg-unlink-dialog").get_by_role("button", name="Putuskan akun").click()
        expect(self.q("[data-tg-state]")).to_have_text("Belum terhubung")
        self.assertIn("Hubungkan akun", self.update("/status").text)
        self.link_in_browser()
        self.assertFalse(self.q("#tg-enabled").is_checked())
        self.assertFalse(self.page.evaluate("localStorage.length || sessionStorage.length"))
        self.assertFalse(self.errors or self.asset_errors)
        self.assertFalse(any("Uncaught" in message for message in self.console_errors))
        self.q("#logout").click()
        expect(self.q("#login-message")).to_have_text("Anda telah keluar.")
        self.sign_in()
        expect(self.q("[data-tg-state]")).to_have_text("Terhubung")

        self.q("#tg-simulation").check()
        expect(self.q("#tg-test")).to_be_enabled()
        self.q("#tg-enabled").check()
        expect(self.q("[data-tg-delivery]")).to_contain_text("Notifikasi aktif")
        self.profile("normal")
        before = self.response(self.client.get(TG + "deliveries", headers=self.owner), 200)["items"]
        self.assertTrue(any(row["status"] == "PENDING" for row in before))
        self.page.close()
        self.worker_db.engine.dispose()
        self.server_stack.close()
        with self.server() as (client, _):
            self.assertTrue(self.response(client.get(TG + "status", headers=self.owner), 200)["linked"])
            self.assertEqual(self.response(client.get(TG + "deliveries", headers=self.owner), 200)["items"], before)
            self.assertGreater(self.deliver_due(), 0)
            self.assertEqual(self.deliver_due(), 0)
        sanitized = {row["status"] for row in before}
        print(f"Telegram runtime transport=mock deliveries={len(before)} statuses={sorted(sanitized)}", flush=True)


def load_tests(loader, discovered, pattern):
    return unittest.TestSuite([TelegramRuntime("test_phase06_mock_integration")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
