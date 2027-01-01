"""Android contract, shared watering, event ownership and isolated push workers."""
from datetime import UTC, datetime, timedelta
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from uuid import uuid4

import httpx
from sqlalchemy import select

from phase01_support import ApiCase, V1, reading, temporary_settings
from plantiq_api.android_push import ExpoPush, MockPush, Outcome, work
from plantiq_api.database import Database
from plantiq_api.decision_schemas import WateringInput
from plantiq_api.decisions import record_watering
from plantiq_api.inventory import create_device, create_plant
from plantiq_api.mobile_models import AndroidDispatch, Installation
from plantiq_api.schemas import DeviceCreate, PlantCreate, ProvisionUser, ReadingInput
from plantiq_api.security import issue_token, provision_user
from plantiq_api.telegram_accounts import request_pairing
from plantiq_api.telegram_bot import process_update
from plantiq_api.telegram_delivery import dispatch_one
from plantiq_api.telegram_transport import MockTransport, TransportError
from plantiq_api.telemetry import ingest
from test_phase06_telegram import TG, incoming

MOBILE = V1 + "/mobile"


class AndroidApiTests(ApiCase):
    settings_overrides = {"android_push_enabled": True, "android_push_allow_simulation": True,
                          "telegram_enabled": True, "telegram_polling_enabled": True,
                          "telegram_delivery_enabled": True, "telegram_allow_simulation_delivery": True}

    def setUp(self):
        super().setUp()
        self.auth = self.owner()
        self.plant = self.create_plant(self.auth)
        self.device_data = self.device(self.auth, self.plant)
        self.url = f"{V1}/plants/{self.plant['id']}"
        self.install = str(uuid4())
        self.install_url = f"{MOBILE}/installations/{self.install}"
        self.token = f"ExpoPushToken[{issue_token()}]"

    def ingest(self, count, value=35, scenario="early-warning-profile"):
        payload = reading(sample_id=f"mobile-{count}", soil_moisture_pct=value, scenario_id=scenario)
        return self.expect(self.send(self.device_data, payload), 201)

    def register(self, *, enable=True, opt_in=True, auth=None, fixture=None, install=None, status=200):
        token = fixture or self.token
        response = self.client.post(MOBILE + "/installations/register", headers=auth or self.auth,
            json={"installation_id": install or self.install, "push_token": token, "enabled": enable, "simulation_opt_in": opt_in})
        self.assertNotIn(token, response.text)
        return self.expect(response, status)

    def states(self):
        with self.db.session() as session:
            return list(session.scalars(select(AndroidDispatch.state).order_by(AndroidDispatch.id)))

    def test_registration_ownership_mode_opt_in_rotation_and_logout(self):
        self.expect(self.client.get(self.install_url), 401)
        self.assertFalse(self.expect(self.client.get(self.install_url, headers=self.auth), 200)["registered"])
        first = self.register(opt_in=False)
        self.assertTrue(first["registered"])
        self.assertTrue(first["session_current"])
        resumed_session = self.login("owner")
        same_installation = self.expect(self.client.get(self.install_url, headers=resumed_session), 200)
        self.assertTrue(same_installation["registered"])
        self.assertFalse(same_installation["session_current"])
        self.ingest(1)
        self.assertEqual(self.states(), [])
        other = self.owner("other")
        self.assertFalse(self.expect(self.client.get(self.install_url, headers=other), 200)["registered"])
        self.expect(self.client.patch(self.install_url, headers=other, json={"enabled": True, "simulation_opt_in": True}), 404)
        self.register(auth=other, status=409)
        self.assertTrue(self.expect(self.client.patch(self.install_url, headers=self.auth,
            json={"enabled": True, "simulation_opt_in": True}), 200)["simulation_opt_in"])
        self.ingest(2, 15, "low-moisture")
        self.assertEqual(self.states(), ["PENDING"])
        second = f"ExpoPushToken[{issue_token()}]"
        self.register(fixture=second)
        mock = MockPush()
        self.assertTrue(work(self.db, self.settings, mock))
        self.assertEqual(self.states(), ["DISABLED"])
        self.assertEqual(mock.messages, [])
        self.expect(self.client.post(V1 + "/auth/logout", headers=self.auth), 204)
        self.expect(self.client.get(self.install_url, headers=self.auth), 401)
        self.assertTrue(self.register(auth=other, fixture=second)["registered"])
        self.expect(self.client.delete(self.install_url, headers=other), 204)
        self.assertFalse(self.expect(self.client.get(self.install_url, headers=other), 200)["registered"])

    def test_event_ownership_unread_read_all_and_active_lifecycle(self):
        self.ingest(1)
        events = MOBILE + "/notifications"
        collection = self.expect(self.client.get(events, headers=self.auth), 200)
        self.assertGreater(collection["unread"], 0)
        early = next(row for row in collection["items"] if row["event_type"] == "EARLY_WARNING")
        route = f"{events}/{early['id']}"
        other = self.owner("other")
        self.expect(self.client.get(route, headers=other), 404)
        self.expect(self.client.patch(route + "/read", headers=other), 404)
        self.expect(self.client.post(events + "/read-all", headers=other), 204)
        self.assertFalse(self.expect(self.client.get(route, headers=self.auth), 200)["read"])
        marked = self.expect(self.client.patch(route + "/read", headers=self.auth), 200)
        self.assertTrue(marked["read"])
        self.assertTrue(marked["active"])
        self.expect(self.client.post(events + "/read-all", headers=self.auth), 204)
        self.assertEqual(self.expect(self.client.get(events, headers=self.auth), 200)["unread"], 0)
        self.ingest(2, 48, "watering-recovery")
        old_event = self.expect(self.client.get(route, headers=self.auth), 200)
        self.assertTrue(old_event["read"])
        self.assertFalse(old_event["active"])
        self.assertGreater(self.expect(self.client.get(events, headers=self.auth), 200)["unread"], 0)

    def test_android_watering_provenance_replay_and_backend_recovery(self):
        self.ingest(1)
        route = f"{MOBILE}/plants/{self.plant['id']}/watering"
        draft = {"idempotency_key": "android-fixture-01", "volume_ml": 80}
        self.expect(self.client.post(route, headers=self.owner("other"), json=draft), 404)
        initial = self.expect(self.client.post(route, headers=self.auth, json=draft), 201)
        self.assertEqual((initial["recorded_via"], initial["source"], initial["verification_status"]),
                         ("ANDROID", "SIMULASI", "PENDING"))
        self.assertEqual(self.expect(self.client.post(route, headers=self.auth, json=draft), 200), initial)
        self.expect(self.client.post(route, headers=self.auth, json=draft | {"volume_ml": 81}), 409)
        self.expect(self.client.post(self.url + "/watering", headers=self.auth, json=draft), 409)
        self.assertEqual(self.expect(self.client.get(self.url + "/watering", headers=self.auth), 200)["pending"], initial)
        sample = self.ingest(2, 48, "watering-recovery")
        log = self.expect(self.client.get(self.url + "/watering", headers=self.auth), 200)["items"][0]
        self.assertEqual((log["id"], log["verification_status"], log["verified_reading_id"], log["recorded_via"]),
                         (initial["id"], "VERIFIED_RECOVERED", sample["id"], "ANDROID"))
        self.assertIsNotNone(log["verified_prediction_id"])
        bot = MockTransport()
        pair = self.expect(self.client.post(TG + "link/request", headers=self.auth), 201)
        process_update(self.db, self.settings, bot, incoming(1, "/start " + pair["code"]))
        process_update(self.db, self.settings, bot, incoming(2, "/riwayat"))
        self.assertIn("ANDROID", bot.sent[-1][1].text)

    def test_worker_tracks_mock_acceptance_and_receipt_and_never_resends(self):
        self.register()
        self.ingest(1)
        mock = MockPush()
        now = datetime.now(UTC)
        self.assertTrue(work(self.db, self.settings, mock, now))
        self.assertEqual(self.states(), ["ACCEPTED"])
        self.assertEqual(len(mock.messages), 1)
        self.assertEqual(set(mock.messages[0]["data"]), {"eventId", "source"})
        self.assertEqual(mock.messages[0]["data"]["source"], "SIMULASI")
        self.assertNotIn(self.token, str(mock.messages))
        self.assertFalse(work(self.db, self.settings, mock, now))
        self.assertTrue(work(self.db, self.settings, mock, now + timedelta(minutes=16)))
        self.assertEqual(self.states(), ["PROVIDER_OK"])
        self.assertEqual(len(mock.messages), 1)

    def test_retry_and_token_revocation_preserve_telemetry(self):
        self.register()
        self.ingest(1)
        mock = MockPush()
        mock.failure = Outcome("RETRY", code="RATE_LIMIT", delay=30)
        now = datetime.now(UTC)
        self.assertTrue(work(self.db, self.settings, mock, now))
        self.assertFalse(work(self.db, self.settings, mock, now + timedelta(seconds=29)))
        mock.failure = Outcome("FAILED", code="DEVICE_NOT_REGISTERED")
        self.assertTrue(work(self.db, self.settings, mock, now + timedelta(seconds=31)))
        self.assertEqual(self.states(), ["FAILED"])
        with self.db.session() as session:
            self.assertIsNotNone(session.scalar(select(Installation)).revoked_at)
        self.ingest(2, 9, "low-moisture")
        self.assertEqual(self.states(), ["FAILED"])
        self.assertEqual(self.expect(self.client.get(self.url + "/latest", headers=self.auth), 200)["latest_valid"]["soil_moisture_pct"], 9)

    def test_android_and_telegram_mock_dispatches_are_independent(self):
        self.ingest(1)
        self.register()
        self.assertEqual(self.states(), [])
        bot = MockTransport()
        pair = self.expect(self.client.post(TG + "link/request", headers=self.auth), 201)
        process_update(self.db, self.settings, bot, incoming(1, "/start " + pair["code"]))
        self.expect(self.client.patch(TG + "preferences", headers=self.auth,
            json={"notifications_enabled": True, "simulation_opt_in": True}), 200)
        self.ingest(2, 16, "low-moisture")
        bot.failures.put(TransportError("TELEGRAM_CHAT_FORBIDDEN", "FAILED"))
        self.assertTrue(dispatch_one(self.db, self.settings, bot))
        mock = MockPush()
        self.assertTrue(work(self.db, self.settings, mock))
        self.assertEqual(self.states(), ["ACCEPTED"])
        self.ingest(3, 48, "watering-recovery")
        mock.failure = Outcome("FAILED", code="PROVIDER_REJECTED")
        self.assertTrue(work(self.db, self.settings, mock))
        self.assertTrue(dispatch_one(self.db, self.settings, bot))
        self.assertEqual(self.states(), ["ACCEPTED", "FAILED"])
        history = self.expect(self.client.get(TG + "deliveries", headers=self.auth), 200)["items"]
        self.assertTrue(any(row["kind"] == "RECOVERY" and row["delivered_at"] for row in history))


class AndroidInfrastructureTests(TestCase):
    def test_provider_ticket_receipt_limits_and_ambiguous_response(self):
        with TemporaryDirectory() as directory:
            settings = temporary_settings(directory)
            responses = iter([
                httpx.Response(200, json={"data": {"status": "ok", "id": "ticket"}}),
                httpx.Response(429, headers={"Retry-After": "60"}),
                httpx.Response(502, text="unknown"),
                httpx.Response(200, json={"data": {"ticket": {"status": "error", "details": {"error": "DeviceNotRegistered"}}}}),
            ])

            def respond(request):
                self.assertEqual(request.url.host, "exp.host")
                self.assertEqual(request.url.scheme, "https")
                return next(responses)

            adapter = ExpoPush(settings, httpx.MockTransport(respond))
            self.addCleanup(adapter.close)
            self.assertEqual(adapter.send("fixture", {}), Outcome("ACCEPTED", ticket="ticket"))
            self.assertEqual(adapter.send("fixture", {}), Outcome("RETRY", code="RATE_LIMIT", delay=60))
            self.assertEqual(adapter.send("fixture", {}), Outcome("UNCERTAIN", code="SERVER_ERROR"))
            self.assertEqual(adapter.receipt("ticket"), Outcome("FAILED", code="DEVICE_NOT_REGISTERED"))

    def test_upgrade_0004_preserves_phase06_user_and_integrity(self):
        with TemporaryDirectory() as directory:
            settings = temporary_settings(directory, telegram_enabled=True, telegram_polling_enabled=True)
            db = Database(settings)
            try:
                with patch.object(db, "_migration_sources", return_value=db._migration_sources()[:4]):
                    self.assertEqual(db.migrate(), 4)
                owner = provision_user(db, ProvisionUser(username="prior", display_name="Prior", password=issue_token()))
                plant = create_plant(db, owner.id, PlantCreate(name="Prior Chili"))
                device = create_device(db, settings, owner.id, DeviceCreate(plant_id=plant.id, device_name="Prior",
                                                                           device_identifier="prior-esp32", device_kind="VIRTUAL"))
                pair = request_pairing(db, settings, owner.id)
                process_update(db, settings, MockTransport(), incoming(1, "/start " + pair["code"]))
                ingest(db, settings, device.device_token, ReadingInput.model_validate(reading(
                    device_id="prior-esp32", scenario_id="early-warning-profile")))
                record_watering(db, settings, owner.id, plant.id, WateringInput(idempotency_key="prior-legacy-water"))
                tables = ("users", "plants", "devices", "sensor_readings", "predictions", "watering_logs",
                          "telegram_bindings", "delivery_outbox")
                with db.engine.connect() as conn:
                    prior = {table: conn.exec_driver_sql(f"SELECT * FROM {table}").fetchall() for table in tables}
                self.assertEqual([table for table, rows in prior.items() if not rows], [])
            finally:
                db.engine.dispose()
            db = Database(settings)
            try:
                self.assertEqual(db.migrate(), 6)
                self.assertEqual(db.migrate(), 6)
                with db.engine.connect() as conn:
                    self.assertEqual(conn.exec_driver_sql("SELECT username FROM users WHERE id=?", (owner.id,)).scalar(), "prior")
                    for table, rows in prior.items():
                        self.assertTrue(conn.exec_driver_sql(f"SELECT * FROM {table}").fetchall() == rows, table)
                    self.assertEqual(conn.exec_driver_sql("PRAGMA foreign_key_check").fetchall(), [])
            finally:
                db.engine.dispose()
