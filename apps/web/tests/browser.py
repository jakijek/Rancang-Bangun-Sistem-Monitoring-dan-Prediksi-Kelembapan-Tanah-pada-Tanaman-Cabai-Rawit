"""Exercise the shipped web app using Chrome, Uvicorn, SQLite and the simulator CLI."""
import csv
from contextlib import ExitStack
from datetime import datetime, timedelta
from io import StringIO
import os
from pathlib import Path
import sys
import unittest
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from phase01_support import Mode, V1, reading, temporary_settings
from playwright.sync_api import expect, sync_playwright
from simulator_runtime_support import RuntimeHarness

WIDTHS = [(1440, 900), (1280, 800), (768, 1024), (390, 844), (360, 800)]
KEYS = ["soil_moisture_pct", "temperature_c", "humidity_pct"]
CSV = ["timestamp", "device_id", "soil_adc", *KEYS, "quality", "source"]


class WebRuntime(RuntimeHarness, unittest.TestCase):
    def start(self, real=False, stale_seconds=5):
        if real:
            settings = temporary_settings(self.settings.database_path.parent, Mode.REAL)
            self.env.update(APP_MODE="REAL", DATABASE_URL=settings.database_url,
                            APP_SECRET=settings.app_secret.get_secret_value(), TOKEN_EXPIRY="15")
        self.env.update(WEB_POLL_INTERVAL_SECONDS="1", DEVICE_STALE_AFTER_SECONDS=str(stale_seconds))
        self.setup_database("REAL" if real else "SIMULATION")
        self.server_stack = self.enterContext(ExitStack())
        self.client, _ = self.server_stack.enter_context(self.server())
        self.url = str(self.client.base_url)
        self.owner = self.login(self.client, "runtime-owner")
        self.plant = self.make("/plants", name="Cabai Rawit 01")
        self.path = V1 + "/plants/" + str(self.plant["id"])
        self.device = self.make("/devices", plant_id=self.plant["id"], device_name="Sensor utama",
                                device_identifier="esp32-01", device_kind="PHYSICAL" if real else "VIRTUAL")
        pw = self.enterContext(sync_playwright())
        browser = pw.chromium.launch(channel=os.environ.get("PLANTIQ_BROWSER_CHANNEL", "chrome"))
        self.addCleanup(browser.close)
        self.context = browser.new_context(viewport={"width": 1440, "height": 900}, locale="id-ID")
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.errors, self.asset_errors, self.console_errors, self.reads = [], [], [], []
        self.page.on("pageerror", lambda error: self.errors.append(type(error).__name__))
        self.page.on("response", lambda res: self.asset_errors.append(res.status)
                     if "/app/assets/" in res.url and res.status >= 400 else None)
        self.page.on("console", lambda msg: self.console_errors.append(msg.text) if msg.type == "error" else None)
        self.page.on("request", lambda req: self.reads.append(req.url)
                     if req.url.startswith(self.path, len(self.url)) else None)
        self.page.goto(self.url + "/app/#dashboard")
        self.q = self.page.locator
        expect(self.q("#username")).to_be_visible()
        expect(self.q("#view")).to_be_empty()
        print("Chrome", browser.version, flush=True)

    def make(self, path, **payload):
        return self.response(self.client.post(V1 + path, headers=self.owner, json=payload), 201)

    def sign_in(self, valid=True):
        self.q("#username").fill("runtime-owner")
        self.q("#password").fill(self.password if valid else "invalid-fixture")
        with self.page.expect_response(lambda res: res.url.endswith("/auth/login")) as result:
            self.q("#login-submit").click()
        if not valid:
            expect(self.q("#login-message")).to_contain_text("salah")
            return
        self.web_auth = {"Authorization": "Bearer " + result.value.json()["access_token"]}
        expect(self.q("#shell")).to_be_visible()
        expect(self.q("#mode")).to_contain_text("Data ")

    def go(self, name):
        link = self.q(f'#nav a[data-page="{name}"]')
        link.click()
        expect(link).to_have_attribute("aria-current", "page")

    def api(self, leaf, **params):
        return self.response(self.client.get(self.path + "/" + leaf, params=params, headers=self.owner), 200)

    def sample(self, name, count=1):
        summary = self.scenario(self.url, self.device["device_token"], name, count, identifier="esp32-01")
        row = self.api("latest")["latest_received"]
        expect(self.q(".table-slot tr[data-reading-id]").first).to_have_attribute("data-reading-id", str(row["id"]))
        return row, summary

    def check_cards(self, row):
        numbers = self.page.evaluate("(xs) => xs.map(x=>new Intl.NumberFormat('id-ID',{maximumFractionDigits:2}).format(x === 0 ? 0 : x))",
                                     [row[k] for k in KEYS])
        expect(self.q(".metric .value > span")).to_have_text(numbers)
        expect(self.q(".metric .value small")).to_have_text(["%", "°C", "% RH"])
        expect(self.q('[data-text="timestamp"]')).to_contain_text("WIB")
        return numbers

    def compare_layouts(self):
        reference = self.context.new_page()
        reference.goto((ROOT / "prototypes/PlantIQ_Obsidian_Champagne(2).html").as_uri())
        folder = os.environ.get("PLANTIQ_WEB_EVIDENCE")
        if folder:
            Path(folder).mkdir(exist_ok=True, parents=True)
        try:
            for width, height in WIDTHS:
                for label, page in (("prototype", reference), ("website", self.page)):
                    page.set_viewport_size({"width": width, "height": height})
                    page.evaluate("window.scrollTo(0,0)")
                    page.evaluate("() => new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                    if folder:
                        page.screenshot(path=Path(folder) / f"{label}-{width}.png", animations="disabled")
                dims = self.page.evaluate("""() => {
                    const c = document.querySelector('canvas').getBoundingClientRect();
                    const parent = document.querySelector('.chart-area').getBoundingClientRect();
                    return [document.documentElement.scrollWidth, innerWidth, c.width, parent.width];
                }""")
                self.assertLessEqual(dims[0], dims[1], f"overflow at {width}px")
                self.assertTrue(0 < dims[2] <= dims[3] + 1, dims)
                for selector, prop in (("h1", "fontFamily"), (".masthead", "backgroundColor"),
                                       (".metric", "borderRadius")):
                    get = "(node, prop) => getComputedStyle(node)[prop]"
                    self.assertEqual(self.q(selector + ":visible").first.evaluate(get, prop),
                                     reference.locator(selector + ":visible").first.evaluate(get, prop))
            self.go("history")
            table = self.q(".tablewrap")
            self.assertTrue(table.evaluate("n => { n.scrollLeft = 1000; return n.scrollWidth <= n.clientWidth || n.scrollLeft > 0 }"))
            for name in ("prediction", "watering", "telegram", "settings", "dashboard"):
                self.go(name)
                self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name)
        finally:
            reference.close()
            self.page.set_viewport_size({"width": 1440, "height": 900})

    def test_monitoring_simulator_and_visuals(self):
        self.start()
        other = self.make("/plants", name="<b>Cabai</b>", description="<i>Catatan & uji</i>")
        spare = self.make("/devices", plant_id=self.plant["id"], device_name="Cadangan",
                          device_identifier="esp32-02", device_kind="VIRTUAL")
        self.sign_in(False)
        self.sign_in()
        self.q("#plant-choice").select_option(str(self.plant["id"]))
        expect(self.q(".metric .value > span")).to_have_text(["—"] * 3)
        expect(self.q('[data-chart="empty"]')).to_contain_text("Belum ada")
        self.assertEqual(self.api("readings")["items"], [])
        for name, size in (("normal", 10), ("drying", 6), ("low-moisture", 1),
                           ("wet-soil", 1), ("high-temperature", 1)):
            row, _ = self.sample(name, size)
            values = self.check_cards(row)
            print(name, values, flush=True)
            if name == "drying":
                series = [r["soil_moisture_pct"] for r in self.api("readings", limit=30)["items"] if r["scenario_id"] == name]
                self.assertEqual(series[::-1], [45, 42, 38, 35, 32, 29])
                self.compare_layouts()
        self.q("#device-choice").select_option(str(spare["id"]))
        expect(self.q(".metric .value > span")).to_have_text(["—"] * 3)
        self.q("#plant-choice").select_option(str(other["id"]))
        expect(self.q(".feed-message")).to_contain_text("Belum ada perangkat")
        expect(self.q('#view h1')).to_have_text("<b>Cabai</b>")
        self.assertFalse(self.q("#view h1 b").count())
        self.go("settings")
        expect(self.q('[data-text="notes"]')).to_have_text("<i>Catatan & uji</i>")
        self.assertFalse(self.q('[data-text="notes"] i').count())
        self.go("dashboard")
        # Hold the original response until the next plant is already displayed.
        held = []
        pattern = f"**/plants/{self.plant['id']}/latest*"
        self.page.route(pattern, lambda route: held.append(route))
        with self.page.expect_request(lambda request: "/latest" in request.url):
            self.q("#plant-choice").select_option(str(self.plant["id"]))
        expect(self.q(".feed-message")).to_contain_text("Memuat")
        expect(self.q("#plant-choice")).to_have_value(str(self.plant["id"]))
        self.q("#plant-choice").select_option(str(other["id"]))
        expect(self.q(".feed-message")).to_contain_text("Belum ada perangkat")
        self.assertTrue(held)
        for route in held:
            route.continue_()
        self.page.unroute(pattern)
        expect(self.q(".metric .value > span")).to_have_text(["—"] * 3)
        expect(self.q("#view h1")).to_have_text(other["name"])
        self.q("#plant-choice").select_option(str(self.plant["id"]))
        self.q("#device-choice").select_option(str(self.device["id"]))
        before = self.api("readings", limit=100)["items"]
        row, summary = self.sample("duplicate")
        self.assertEqual(summary["idempotent_responses"], 1)
        self.assertEqual(len(self.api("readings", limit=100)["items"]), len(before) + 1)
        invalid, _ = self.sample("structured-invalid")
        self.assertIsNone(invalid["soil_moisture_pct"])
        self.check_cards(row)
        expect(self.q(".metric .delta").first).to_contain_text("tidak valid")
        row, _ = self.sample("normal")
        expect(self.q("#side-state")).to_have_text("Offline", timeout=12000)
        expect(self.q(".metric .delta").first).to_contain_text("stale")
        self.sample("normal")
        expect(self.q("#side-state")).to_have_text("Online")
        pattern = "**/api/v1/plants/*/latest*"
        self.page.route(pattern, lambda route: route.abort())
        expect(self.q(".feed-message")).to_contain_text("data terakhir", timeout=10000)
        self.check_cards(row)
        self.page.unroute(pattern)
        self.q("#retry-monitoring").click()
        expect(self.q(".feed-message")).to_be_hidden()
        self.check_history()
        self.check_session()
        self.assertEqual(self.asset_errors, [])
        self.assertEqual(self.errors, [])
        self.assertFalse(any("Content Security Policy" in m or "Uncaught" in m for m in self.console_errors))

    def check_history(self):
        self.go("history")
        rows = self.api("readings", limit=100)["items"]
        expect(self.q("tbody tr[data-reading-id]")).to_have_count(15)
        for key in KEYS:
            self.q("#metric-select").select_option(key)
            points = self.page.evaluate("Chart.getChart(document.querySelector('canvas')).data.datasets[0].data")
            timed = [p["x"] for p in points]
            self.assertEqual(timed, sorted(timed))
            self.assertEqual([p["y"] for p in points if p["y"] is not None],
                             [r[key] for r in reversed(rows) if r["quality"] == "VALID"])
            callbacks = self.page.evaluate("""() => {
                const chart = Chart.getChart(document.querySelector('canvas'));
                const parsed = chart.data.datasets[0].data.at(-1);
                const cb = chart.options.plugins.tooltip.callbacks;
                return [cb.title([{parsed}]), cb.label({parsed})]
            }""")
            self.assertIn("WIB", callbacks[0])
            label = self.q("#metric-select option:checked").inner_text()
            value = self.page.evaluate("x=>new Intl.NumberFormat('id-ID').format(x)", rows[0][key])
            unit = dict(zip(KEYS, ["%", "°C", "% RH"]))[key]
            self.assertEqual(callbacks[1], f"{label}: {value} {unit}")
            self.assertEqual(callbacks[0], self.q("tbody tr").first.locator("td").first.inner_text())
        with self.page.expect_request(lambda req: "/readings?" in req.url and "start=" in req.url) as observed:
            self.q('[data-hours="6"]').click()
        params = parse_qs(urlsplit(observed.value.url).query)
        self.assertEqual(datetime.fromisoformat(params["end"][0]) - datetime.fromisoformat(params["start"][0]),
                         timedelta(hours=6))
        expect(self.q('[data-hours="6"]')).to_have_attribute("aria-pressed", "true")
        self.q("#next").click()
        expect(self.q("#page-label")).to_have_text("Halaman 2")
        ids = [int(v) for v in self.q("tbody tr").evaluate_all("nodes => nodes.map(n=>n.dataset.readingId)")]
        self.assertEqual(ids, [r["id"] for r in rows[15:30]])
        with self.page.expect_download() as result:
            self.q("#export").click()
        blob = result.value.path().read_bytes()
        self.assertTrue(blob.startswith(b"\xef\xbb\xbf"))
        parsed = list(csv.reader(StringIO(blob.decode("utf-8-sig"))))
        self.assertEqual(parsed[0], CSV)
        for entry, record in zip(parsed[1:], rows[15:30], strict=True):
            for value, key in zip(entry, CSV, strict=True):
                expected = record[key]
                if isinstance(expected, (int, float)):
                    self.assertEqual(float(value), expected)
                else:
                    self.assertEqual(value, expected or "")
        self.page.route("**/api/v1/plants/*/readings*", lambda r: r.abort())
        self.q("#export").click()
        expect(self.q("#history-feedback")).to_contain_text("Ekspor gagal")
        self.page.unroute("**/api/v1/plants/*/readings*")
        for key, value in (("start", "2001-01-03T00:00"), ("end", "2001-01-01T00:00")):
            self.q("#history-" + key).fill(value)
        self.q("#history-filter [type=submit]").click()
        expect(self.q("#history-feedback")).to_contain_text("Waktu mulai")
        self.q("#history-start").fill("2000-12-31T00:00")
        self.q("#history-filter [type=submit]").click()
        expect(self.q("tbody")).to_contain_text("Belum ada")
        expect(self.q('[data-chart="empty"]')).to_contain_text("Belum ada")
        self.q("#clear-filter").click()
        expect(self.q("#page-label")).to_have_text("Halaman 1")
        expect(self.q("tbody tr[data-reading-id]")).to_have_count(15)

    def check_session(self):
        # The history checks can outlast the intentionally short offline threshold.
        self.scenario(self.url, self.device["device_token"], "normal", 1, identifier="esp32-01")
        self.go("prediction")
        expect(self.q("[data-prediction-model]")).to_contain_text("SIMULASI")
        self.go("watering")
        self.assertEqual(self.page.evaluate("Object.keys(Chart.instances).length"), 0)
        self.q("[data-open-watering]").click()
        expect(self.q("#watering-dialog")).to_be_visible()
        self.page.keyboard.press("Escape")
        expect(self.q("#watering-dialog")).to_be_hidden()
        self.go("telegram")
        expect(self.q(".telegram-flag")).to_have_text("Belum dikonfigurasi")
        self.go("settings")
        expect(self.q("#soil-limit")).to_be_enabled()
        expect(self.q('.settings-fields [type="checkbox"]').last).to_be_disabled()
        self.page.go_back()
        expect(self.q('#nav a[aria-current="page"]')).to_have_attribute("data-page", "telegram")
        self.q("#nav a").first.focus()
        self.page.keyboard.press("Tab")
        self.assertTrue(self.q("#nav a").nth(1).evaluate("n=>n.matches(':focus-visible') && getComputedStyle(n).outlineStyle !== 'none'"))
        self.assertEqual(self.page.evaluate("localStorage.length + sessionStorage.length"), 0)
        self.q("#logout").click()
        expect(self.q("#login-message")).to_have_text("Anda telah keluar.")
        self.assertEqual(self.client.get(V1 + "/auth/me", headers=self.web_auth).status_code, 401)
        self.page.go_back()
        expect(self.q("#login-view")).to_be_visible()
        expect(self.q("#view")).to_be_empty()
        self.page.reload()
        expect(self.q("#login-view")).to_be_visible()
        self.assertFalse(self.q("#password").input_value())
        before = len(self.reads)
        self.page.wait_for_timeout(1250)
        self.assertEqual(len(self.reads), before)
        self.sign_in()
        self.go("history")
        self.q("#plant-choice").select_option(str(self.plant["id"]))
        expect(self.q("#export")).to_be_enabled()
        # Revoke at the backend immediately before export. The cached page cannot authorize a download.
        downloads = []
        self.page.on("download", lambda item: downloads.append(item.suggested_filename))
        self.assertEqual(self.client.post(V1 + "/auth/logout", headers=self.web_auth).status_code, 204)
        self.q("#export").evaluate("button => button.click()")
        expect(self.q("#login-message")).to_contain_text("Sesi berakhir")
        self.assertEqual(downloads, [])
        expect(self.q("#view")).to_be_empty()

    def test_isolated_real_source_zero_and_expiry(self):
        self.start(real=True)
        sample = self.response(self.client.post(V1 + "/readings", headers={"X-Device-Token": self.device["device_token"]},
                                                json=reading(device_id="esp32-01", humidity_pct=0, source="REAL")), 201)
        self.sign_in()
        expect(self.q("#mode")).to_have_text("Data REAL")
        self.check_cards(sample)
        expect(self.q('[data-metric="humidity_pct"] .value > span')).to_have_text("0")
        self.go("history")
        expect(self.q("tbody")).to_contain_text("REAL")
        expect(self.q("#login-message")).to_contain_text("Sesi berakhir", timeout=18000)
        expect(self.q("#view")).to_be_empty()
        self.assertEqual(self.client.get(self.path + "/readings", headers=self.web_auth).status_code, 401)
        self.assertFalse(self.errors or self.asset_errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
