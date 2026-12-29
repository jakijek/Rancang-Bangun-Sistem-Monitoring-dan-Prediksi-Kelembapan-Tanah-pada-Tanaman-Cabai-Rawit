"""Run settings acceptance using two independent Chrome browser contexts."""
import os
from pathlib import Path
import unittest

from browser import ROOT, V1, WIDTHS, WebRuntime, expect


class SettingsRuntime(WebRuntime):
    def login_page(self, page):
        page.locator("#username").fill("runtime-owner")
        page.locator("#password").fill(self.password)
        page.locator("#login-submit").click()
        expect(page.locator("#shell")).to_be_visible()

    def threshold(self, client=None):
        client = self.client if client is None else client
        return self.response(client.get(self.path + "/thresholds", headers=self.owner), 200)

    def save_settings(self):
        with self.page.expect_response(lambda r: r.request.method == "PUT" and r.url.endswith("/thresholds")) as result:
            self.q('#threshold-settings [type="submit"]').click()
        self.assertEqual(result.value.status, 200)
        expect(self.q("#threshold-settings [data-feedback]")).to_have_text("Pengaturan tersimpan.")
        return result.value.json()

    def visuals(self):
        target = os.environ.get("PLANTIQ_WEB_EVIDENCE")
        reference = self.context.new_page()
        reference.goto((ROOT / "prototypes/PlantIQ_Obsidian_Champagne(2).html").as_uri())
        reference.locator('#nav [data-page="settings"]').click()
        for width, height in WIDTHS:
            for label, page in (("website", self.page), ("prototype", reference)):
                page.set_viewport_size({"width": width, "height": height})
                page.evaluate("window.scrollTo(0,0)")
                if target:
                    path = Path(target) / f"{label}-settings-{width}.png"
                    path.parent.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=path, full_page=True, animations="disabled")
            self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width)
            for selector, prop in ((".masthead", "backgroundColor"), ("main h1", "fontFamily")):
                if reference.locator(selector + ":visible").count():
                    computed = "(node, prop) => getComputedStyle(node)[prop]"
                    actual = self.q(selector + ":visible").first.evaluate(computed, prop)
                    self.assertEqual(actual, reference.locator(selector + ":visible").first.evaluate(computed, prop))
        self.q("#soil-limit").focus()
        self.page.keyboard.press("Tab")
        self.assertTrue(self.page.evaluate("document.activeElement.matches(':focus-visible')"))
        self.page.set_viewport_size({"width": 1440, "height": 900})
        reference.close()

    def test_phase04_settings_and_restart(self):
        self.start(stale_seconds=45)
        self.sign_in()
        held = []
        pattern = "**/api/v1/plants/*/thresholds"
        self.page.route(pattern, lambda route: held.append(route))
        self.go("settings")
        soil = self.q("#soil-limit")
        submit = self.q('#threshold-settings [type="submit"]')
        feedback = self.q("#threshold-settings [data-feedback]")
        expect(feedback).to_have_text("Memuat pengaturan…")
        expect(soil).to_be_disabled()
        self.assertEqual(len(held), 1)
        held[0].continue_()
        self.page.unroute(pattern)
        expect(soil).to_have_value("30")
        expect(self.q('[name="light_enabled"]')).not_to_be_checked()
        expect(self.q('[data-text="settings-device-id"]')).to_have_text(self.device["device_identifier"])
        expect(self.q("#device-name")).to_have_value(self.device["device_name"])
        initial = self.threshold()
        self.go("dashboard")
        self.sample("normal", 10)
        last, _ = self.sample("drying", 6)
        self.assertEqual(last["soil_moisture_pct"], 29)
        self.check_scenario("before-watering", "soil", "ABOVE_THRESHOLD")
        latest_before = self.api("latest")["latest_valid"]
        history_before = self.api("readings", limit=100)
        self.go("settings")
        expect(soil).to_have_value("30")
        self.visuals()
        soil.fill("0")
        expect(self.q("#soil_min_pct-error")).to_contain_text("1–99")
        expect(submit).to_be_disabled()
        soil.fill("40")
        self.q("#temperature_max_c").fill("20")
        expect(self.q("#temperature_max_c-error")).to_contain_text("lebih besar")
        expect(submit).to_be_disabled()
        self.q("#temperature_max_c").fill("34")
        self.assertEqual(self.threshold(), initial)
        failed = []
        def fail_put(route):
            if route.request.method == "PUT":
                failed.append(route)
            else:
                route.continue_()
        self.page.route(pattern, fail_put)
        submit.click()
        expect(feedback).to_have_text("Menyimpan…")
        expect(submit).to_be_disabled()
        self.q('#threshold-settings').evaluate("f=>f.requestSubmit()")
        self.assertEqual(len(failed), 1)
        failed[0].abort()
        self.page.unroute(pattern)
        expect(feedback).to_contain_text("Gagal menyimpan")
        expect(soil).to_have_value("40")
        self.assertEqual(self.threshold(), initial)

        other_context = self.context.browser.new_context()
        self.addCleanup(other_context.close)
        second = other_context.new_page()
        second.goto(self.url + "/app/#settings")
        self.login_page(second)
        expect(second.locator("#soil-limit")).to_have_value("30")
        second.locator("#soil-limit").fill("55")
        saved = self.save_settings()
        self.assertEqual((saved["soil_min_pct"], saved["config_version"]), (40, 2))
        self.assertEqual(self.threshold(), saved)
        self.assertEqual(self.api("latest")["latest_valid"], latest_before)
        self.assertEqual(self.api("readings", limit=100), history_before)
        expect(second.locator("#soil-limit")).to_have_value("55")
        with second.expect_response(lambda r: r.request.method == "PUT" and r.url.endswith("/thresholds")) as result:
            second.locator('#threshold-settings [type="submit"]').click()
        self.assertEqual(result.value.status, 409)
        expect(second.locator("#threshold-settings [data-feedback]")).to_contain_text("sesi lain")
        expect(second.locator("#soil-limit")).to_have_value("55")
        second.once("dialog", lambda d: d.accept())
        second.locator("#reload-thresholds").click()
        expect(second.locator("#soil-limit")).to_have_value("40")
        self.assertEqual(self.threshold(), saved)

        self.go("dashboard")
        expect(self.q('[data-metric="soil_moisture_pct"] .metric-limit')).to_contain_text("40 % · Mencapai atau di bawah ambang")
        expect(self.q('[data-metric="soil_moisture_pct"] .value > span')).to_have_text("35")
        for name, field, expected in [
            ("low-moisture", "soil", "AT_OR_BELOW_THRESHOLD"), ("wet-soil", "soil", "ABOVE_THRESHOLD"),
            ("high-temperature", "temperature", "ABOVE_MAXIMUM"), ("low-temperature", "temperature", "BELOW_MINIMUM"),
            ("high-humidity", "humidity", "ABOVE_MAXIMUM"), ("low-humidity", "humidity", "BELOW_MINIMUM"),
            ("low-light", "light", "DISABLED"),
        ]:
            self.check_scenario(name, field, expected)
        self.go("settings")
        expect(soil).to_have_value("40")
        self.q('[name="temperature_enabled"]').uncheck()
        self.q('[name="humidity_enabled"]').uncheck()
        self.q('[name="light_enabled"]').check()
        self.q("#humidity_min_pct").fill("45")
        self.q("#humidity_max_pct").fill("80")
        self.q("#light_min_lux").fill("10")
        self.q("#light_max_lux").fill("25000")
        prior = self.api("latest")["latest_valid"]
        toggled = self.save_settings()
        self.assertEqual(self.api("latest")["latest_valid"], prior)
        self.assertEqual(self.api("latest")["threshold_status"]["light"]["status"], "BELOW_MINIMUM")
        expect(second.locator("#light_min_lux")).to_have_value("10")
        self.q("#plant-name").fill("  <b>Cabai uji</b>  ")
        self.q('#plant-settings [type="submit"]').click()
        expect(self.q("#plant-settings [data-feedback]")).to_have_text("Pengaturan tersimpan.")
        self.q("#device-name").fill("Sensor kebun uji")
        self.q('#device-settings [type="submit"]').click()
        expect(self.q("#device-settings [data-feedback]")).to_have_text("Pengaturan tersimpan.")
        expect(self.q('[data-text="settings-device-seen"]')).to_contain_text("WIB")
        expect(self.q('[data-text="settings-device-valid"]')).to_contain_text("WIB")

        soil.fill("42")
        self.page.once("dialog", lambda d: d.dismiss())
        self.q('#nav a[data-page="dashboard"]').click()
        expect(self.q("#soil-limit")).to_have_value("42")
        self.page.once("dialog", lambda d: d.accept())
        self.go("dashboard")
        expect(self.q("#view h1")).to_have_text("<b>Cabai uji</b>")
        self.assertFalse(self.q("#view h1 b").count())
        self.check_scenario("high-temperature", "temperature", "DISABLED")
        self.check_scenario("high-light", "light", "ABOVE_MAXIMUM")
        self.check_scenario("low-light", "light", "BELOW_MINIMUM")
        before_duplicate = self.api("readings", limit=100)["items"]
        self.check_scenario("duplicate", "soil", "ABOVE_THRESHOLD")
        self.assertEqual(len(self.api("readings", limit=100)["items"]), len(before_duplicate) + 1)
        self.check_scenario("structured-invalid", "soil", "UNKNOWN")
        self.assertEqual(self.threshold(), toggled)
        self.go("settings")
        self.page.reload()
        self.login_page(self.page)
        expect(soil).to_have_value("40")
        expect(self.q("#device-name")).to_have_value("Sensor kebun uji")
        self.q("#logout").click()
        expect(self.q("#login-message")).to_have_text("Anda telah keluar.")
        self.login_page(self.page)
        expect(soil).to_have_value("40")

        self.q("#reset-thresholds").click()
        dialog = self.q("#threshold-reset-dialog")
        expect(dialog).to_be_visible()
        target = os.environ.get("PLANTIQ_WEB_EVIDENCE")
        if target:
            self.page.screenshot(path=Path(target) / "website-reset-dialog.png")
        dialog.get_by_role("button", name="Batal").click()
        self.assertEqual(self.threshold(), toggled)
        self.q("#reset-thresholds").click()
        with self.page.expect_response(lambda r: r.url.endswith("/thresholds/reset")) as result:
            dialog.get_by_role("button", name="Reset threshold").click()
        self.assertEqual(result.value.status, 200)
        expect(soil).to_have_value("30")
        reset_config = self.threshold()
        self.assertEqual(reset_config["config_version"], toggled["config_version"] + 1)
        history = self.api("readings", limit=100)
        self.assertGreater(len(history["items"]), 15)
        self.go("history")
        expect(self.q("tbody tr[data-reading-id]")).to_have_count(15)
        self.assertTrue(self.page.evaluate("!!Chart.getChart(document.querySelector('canvas'))"))
        with self.page.expect_download() as csv:
            self.q("#export").click()
        self.assertIn(b"SIMULASI", csv.value.path().read_bytes())
        self.assertEqual(self.page.evaluate("localStorage.length + sessionStorage.length"), 0)
        self.assertEqual(self.errors + self.asset_errors, [])
        second.close()
        self.page.close()
        self.server_stack.close()
        with self.server() as (client, _):
            self.assertEqual(self.threshold(client), reset_config)
            self.assertEqual(self.response(client.get(self.path + "/readings", params={"limit": 100}, headers=self.owner), 200), history)
            self.scenario(str(client.base_url), self.device["device_token"], "normal", identifier="esp32-01")
            self.assertEqual(self.threshold(client), reset_config)
            latest = self.response(client.get(self.path + "/latest", headers=self.owner), 200)
            self.assertEqual(latest["threshold_status"]["soil"]["status"], "ABOVE_THRESHOLD")
            self.assertEqual(latest["latest_valid"]["soil_moisture_pct"], 62)

    def check_scenario(self, name, field, expected):
        row, _ = self.sample(name)
        actual = self.api("latest")["threshold_status"][field]
        self.assertEqual(actual["status"], expected)
        label = {"AT_OR_BELOW_THRESHOLD": "di bawah ambang", "ABOVE_THRESHOLD": "Di atas ambang",
                 "ABOVE_MAXIMUM": "Di atas maksimum", "BELOW_MINIMUM": "Di bawah minimum",
                 "DISABLED": "Batas nonaktif", "UNKNOWN": "Status belum diketahui"}[expected]
        metric = {"soil": "soil_moisture_pct", "temperature": "temperature_c", "humidity": "humidity_pct", "light": "light_lux"}[field]
        expect(self.q(f'[data-metric="{metric}"] .metric-limit')).to_contain_text(label)
        print(name, actual, "sample", row["id"], flush=True)


def load_tests(loader, discovered, pattern):
    return unittest.TestSuite([SettingsRuntime("test_phase04_settings_and_restart")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
