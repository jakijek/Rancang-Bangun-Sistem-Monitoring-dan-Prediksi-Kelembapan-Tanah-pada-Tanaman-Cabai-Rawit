"""Read-only monitoring additions and same-origin static serving."""
from phase01_support import ApiCase, V1, reading


class WebsiteApiTests(ApiCase):
    def test_asset_mount_health_and_repository_boundaries(self):
        page = self.client.get("/app/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("frame-ancestors 'none'", page.headers["Content-Security-Policy"])
        self.assertEqual(page.headers["Cache-Control"], "no-store")
        for asset in ("css/reference.css", "js/app.js", "icons/leaf.svg", "vendor/chart.umd.min.js"):
            self.assertEqual(self.client.get("/app/assets/" + asset).status_code, 200)
        for url in ("/.env", "/README.md", "/app/README.md", "/app/assets/%2e%2e/README.md",
                    "/app/assets/%2e%2e/%2e%2e/%2e%2e/%2e%2e/.env.example",
                    "/data/plantiq_simulation.sqlite3", "/apps/backend/plantiq_api/main.py"):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.get("/health").json()["mode"], "foundation")
        self.assertIn("Swagger UI", self.client.get("/docs").text)

    def test_context_and_device_filter_enforce_owner_and_plant(self):
        self.expect(self.client.get(V1 + "/monitoring/context"), 401)
        owner = self.owner()
        other = self.owner("outside")
        self.assertEqual(self.expect(self.client.get(V1 + "/monitoring/context", headers=owner), 200), {
            "mode": "SIMULATION", "source": "SIMULASI", "poll_interval_seconds": 7,
        })
        plant = self.create_plant(owner)
        device_a = self.device(owner, plant)
        device_b = self.device(owner, plant, "sim-002")
        alien = self.create_plant(other)
        alien_device = self.device(other, alien, "other-plant-device")
        self.expect(self.send(device_a, reading()), 201)
        self.expect(self.send(device_b, reading(device_id="sim-002", soil_moisture_pct=73)), 201)
        url = V1 + f"/plants/{plant['id']}"
        for route in ("latest", "readings"):
            scoped = self.expect(self.client.get(url + "/" + route, headers=owner, params={"device_id": device_a["id"]}), 200)
            self.expect(self.client.get(url + "/" + route, headers=other, params={"device_id": device_a["id"]}), 404)
            self.expect(self.client.get(url + "/" + route, headers=owner, params={"device_id": alien_device["id"]}), 404)
            self.expect(self.client.get(url + "/" + route, headers=owner, params={"device_id": 0}), 422)
            if route == "latest":
                self.assertEqual(scoped["latest_valid"]["device_id"], "sim-001")
                self.assertEqual([row["device_id"] for row in scoped["devices"]], ["sim-001"])
            else:
                self.assertEqual([row["device_id"] for row in scoped["items"]], ["sim-001"])
