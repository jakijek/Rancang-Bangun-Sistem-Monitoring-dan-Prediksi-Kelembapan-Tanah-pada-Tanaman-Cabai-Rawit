"""Incomplete readings are auditable without becoming current observations."""
import json

from phase01_support import ApiCase, V1, reading
from plantiq_api.telegram_bot import process_update
from plantiq_api.telegram_transport import MockTransport
from test_phase06_telegram import incoming


class SensorQualityTests(ApiCase):
    settings_overrides = {"telegram_enabled": True, "telegram_polling_enabled": True}

    def test_missing_sensor_fields_reject_valid_and_never_verify_watering(self):
        owner = self.owner()
        plant = self.create_plant(owner)
        device = self.device(owner, plant)
        url = V1 + f"/plants/{plant['id']}"
        original = self.expect(self.send(device, reading(soil_moisture_pct=25)), 201)
        self.expect(self.client.post(url + "/watering", headers=owner,
                    json={"idempotency_key": "phase08a-failed-sensor"}), 201)
        for index, missing in enumerate((("temperature_c",), ("humidity_pct",),
                                        ("temperature_c", "humidity_pct"), ("soil_moisture_pct",))):
            sample = reading(sample_id=f"broken-sensor-{index}", soil_moisture_pct=70)
            del sample["light_lux"]
            sample.update(dict.fromkeys(missing))
            self.expect(self.send(device, sample), 422)
            sample["quality"] = "INVALID"
            saved = self.expect(self.send(device, sample), 201)
            self.assertTrue(all(saved[field] is None for field in missing))
            latest = self.expect(self.client.get(url + "/latest", headers=owner), 200)
            self.assertEqual(latest["latest_received"]["id"], saved["id"])
            self.assertEqual(latest["latest_valid"]["id"], original["id"])
            result = self.expect(self.client.get(url + "/predictions", headers=owner), 200)
            self.assertEqual(result["prediction_status"], "UNAVAILABLE")
            pending = self.expect(self.client.get(url + "/watering", headers=owner), 200)["pending"]
            self.assertEqual(pending["verification_status"], "PENDING")
            active = self.expect(self.client.get(url + "/notifications", headers=owner), 200)["active_alerts"]
            self.assertTrue(any(alert["severity"] == "LOW_MOISTURE" for alert in active))

    def test_non_finite_or_non_numeric_temperature_humidity_are_rejected(self):
        owner = self.owner()
        plant = self.create_plant(owner)
        device = self.device(owner, plant)
        headers = {"X-Device-Token": device["device_token"], "Content-Type": "application/json"}
        for field, value in (("temperature_c", float("nan")), ("humidity_pct", float("inf")),
                             ("temperature_c", "invalid")):
            with self.subTest(field=field, value=value):
                payload = json.dumps(reading(**{field: value}))
                self.expect(self.client.post(V1 + "/readings", headers=headers, content=payload), 422)

    def test_status_names_missing_air_measurements(self):
        owner = self.owner()
        plant = self.create_plant(owner)
        device = self.device(owner, plant)
        mock = MockTransport()
        pair = self.expect(self.client.post(V1 + "/telegram/link/request", headers=owner), 201)
        process_update(self.db, self.settings, mock, incoming(1, "/start " + pair["code"]))
        self.expect(self.send(device, reading()), 201)
        self.expect(self.send(device, reading(sample_id="air-sensor-failed",
                    temperature_c=None, humidity_pct=None, quality="INVALID")), 201)
        process_update(self.db, self.settings, mock, incoming(2, "/status"))
        self.assertIn("Pembacaan valid terakhir", mock.sent[-1][1].text)
        self.assertIn("Pengukuran tidak tersedia: suhu, RH.", mock.sent[-1][1].text)
