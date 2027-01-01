"""Telegram commands, authorization and outbox tests. No external Telegram requests."""
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from tempfile import TemporaryDirectory
from threading import Event, Thread
from unittest import TestCase
from unittest.mock import patch

import httpx
from pydantic import ValidationError
from sqlalchemy import select

from phase01_support import ApiCase, V1, reading, temporary_settings
from plantiq_api import decisions, thresholds
from plantiq_api.config import Mode, Settings
from plantiq_api.database import Database, utc_text
from plantiq_api.decision_models import DeliveryOutbox, NotificationEvent, Prediction
from plantiq_api.telegram_accounts import digest
from plantiq_api.telegram_bot import process_update
from plantiq_api.telegram_delivery import claim, dispatch_one
from plantiq_api.telegram_models import Action, Binding, Dispatch, LinkToken
from plantiq_api.telegram_transport import LiveTransport, Message, MockTransport, TransportError
from plantiq_api.telegram_worker import polling_lock, run_loops


TG = V1 + "/telegram/"
TEST_ID = 3_000_000_123


def incoming(update_id, text, actor=TEST_ID, *, private=True, callback=False, username="fixture_user"):
    sender = {"id": actor, "is_bot": False, "username": username}
    chat = {"id": actor if private else -42, "type": "private" if private else "group"}
    event = {"update_id": update_id}
    if callback:
        event["callback_query"] = {"id": str(update_id), "from": sender, "message": {"chat": chat}, "data": text}
    else:
        event["message"] = {"from": sender, "chat": chat, "text": text}
    return event


class TelegramTests(ApiCase):
    settings_overrides = {
        "telegram_enabled": True, "telegram_polling_enabled": True, "telegram_delivery_enabled": True,
        "telegram_allow_simulation_delivery": True, "plantiq_dashboard_url": "http://127.0.0.1:8000/app/",
    }

    def setUp(self):
        super().setUp()
        self.auth = self.owner()
        self.plant = self.create_plant(self.auth, "<Cabai> & uji")
        self.device_data = self.device(self.auth, self.plant)
        self.plant_url = V1 + f"/plants/{self.plant['id']}/"
        self.mock = MockTransport()
        self.sequence = 0

    def update(self, text, actor=TEST_ID, **kwargs):
        self.sequence += 1
        event = incoming(self.sequence, text, actor, **kwargs)
        process_update(self.db, self.settings, self.mock, event)
        return self.mock.sent[-1][1] if self.mock.sent else None

    def pair(self, auth=None):
        return self.expect(self.client.post(TG + "link/request", headers=auth or self.auth), 201)["code"]

    def link(self, auth=None, actor=TEST_ID):
        self.update("/start " + self.pair(auth), actor)
        self.assertTrue(self.expect(self.client.get(TG + "status", headers=auth or self.auth), 200)["linked"])

    def prefs(self, **fields):
        return self.expect(self.client.patch(TG + "preferences", headers=self.auth, json=fields), 200)

    def consent(self):
        self.link()
        self.prefs(notifications_enabled=True, simulation_opt_in=True)

    def get(self, resource):
        return self.expect(self.client.get(self.plant_url + resource, headers=self.auth), 200)

    def history(self):
        return self.expect(self.client.get(TG + "deliveries", headers=self.auth), 200)["items"]

    def ingest(self, sample_id, soil=35, scenario="early-warning-profile", **changes):
        return self.expect(self.send(self.device_data, reading(sample_id=sample_id, **(
            {"soil_moisture_pct": soil, "scenario_id": scenario} | changes))), 201)

    def test_pairing_ownership_cancellation_expiry_and_concurrent_redeem(self):
        self.expect(self.client.post(TG + "link/request"), 401)
        self.assertIn("Hubungkan akun", self.update("/start").text)
        token = self.pair()
        self.expect(self.client.delete(TG + "link/request", headers=self.auth), 204)
        self.assertIn("tidak berlaku", self.update("/start " + token).text)
        token = self.pair()
        with self.db.session(write=True) as session:
            row = session.scalar(select(LinkToken).where(LinkToken.token_hash == digest(token)))
            self.assertNotEqual(row.token_hash, token)
            self.assertEqual(row.mode, "SIMULATION")
            row.expires_at = utc_text(datetime.now(UTC) - timedelta(seconds=1))
        self.assertIn("tidak berlaku", self.update("/start " + token).text)
        token = self.pair()
        sent = len(self.mock.sent)
        self.update("/start " + token, private=False)
        self.assertEqual(len(self.mock.sent), sent)
        def redeem_at(index):
            process_update(self.db, self.settings, self.mock, incoming(100 + index, "/start " + token, TEST_ID + index))
        with ThreadPoolExecutor(2) as workers:
            list(workers.map(redeem_at, (0, 1)))
        with self.db.session() as session:
            bindings = list(session.scalars(select(Binding)))
            self.assertEqual(len(bindings), 1)
            winner = bindings[0].telegram_user_id
        self.assertIn("tidak berlaku", self.update("/start " + token, TEST_ID + 5).text)
        stranger = self.owner("outsider")
        self.assertIn("tidak berlaku", self.update("/start " + self.pair(stranger), winner).text)
        self.assertIn("Pantau tanaman", self.update("/start", winner, username="changed_fixture").text)
        state = self.expect(self.client.get(TG + "status", headers=self.auth), 200)
        self.assertEqual(state["account"]["username"], "changed_fixture")
        self.assertNotIn("telegram_chat_id", state["account"])

    def test_commands_use_actual_data_and_group_callbacks_are_not_authorized(self):
        self.link()
        self.assertIn("Belum ada pembacaan valid", self.update("/status").text)
        self.assertIn("Prediksi belum tersedia", self.update("/prediksi").text)
        self.assertIn("/dashboard", self.update("/help").text)
        sample = self.ingest("early")
        status = self.update("/status").text
        for value in ("<Cabai> & uji", "35 %", "31.2 °C", "65 % RH", "WIB", "SIMULASI"):
            self.assertIn(value, status)
        self.assertIn("Prediksi +30 menit: 28 %", self.update("/prediksi").text)
        self.assertIn(self.get("predictions")["recommendation"]["message"], self.update("/rekomendasi").text)
        self.assertNotIn("Cahaya", status)
        self.assertNotIn("Cahaya", self.update("/threshold").text)
        self.assertIn("http://127.0.0.1:8000/app/", self.update("/dashboard").text)
        self.assertIn("Perintah tidak dikenali", self.update("/nope").text)
        self.assertEqual(self.get("latest")["latest_valid"], sample)
        sent = len(self.mock.sent)
        self.update("cmd:status", private=False, callback=True)
        self.assertEqual(len(self.mock.sent), sent)
        self.assertIn("Gunakan chat pribadi", self.mock.callbacks[-1][1])
        menu = self.update("/start").buttons
        for row in menu:
            for item in row:
                self.assertNotEqual(self.update(item["callback_data"], callback=True).text, "[MOCK] Tombol tidak berlaku.")
        expire = self.update("/siram").buttons[0][0]["callback_data"]
        with self.db.session(write=True) as session:
            action = session.get(Action, digest(expire[4:]))
            action.expires_at = utc_text(datetime.now(UTC) - timedelta(seconds=1))
        self.assertIn("tidak berlaku", self.update(expire, callback=True).text)
        self.assertEqual(self.get("watering")["items"], [])

    def test_watering_actions_pending_recovery_still_low_and_unlink(self):
        self.consent()
        original = self.ingest("early")
        buttons = self.update("/siram").buttons[0]
        self.update(buttons[1]["callback_data"], callback=True)
        self.assertEqual(self.get("watering")["items"], [])
        data = self.update("/siram").buttons[0][0]["callback_data"]
        self.update(data, TEST_ID + 1, callback=True)
        self.assertEqual(self.get("watering")["items"], [])
        self.assertIn("Menunggu", self.update(data, callback=True).text)
        process_update(self.db, self.settings, self.mock, incoming(self.sequence, data, callback=True))
        self.update(data, callback=True)
        watering = self.get("watering")
        self.assertEqual((len(watering["items"]), watering["pending"]["recorded_via"], watering["pending"]["source"]),
                         (1, "TELEGRAM", "SIMULASI"))
        self.assertEqual(self.get("latest")["latest_valid"], original)
        self.assertEqual(len(self.get("notifications")["active_alerts"]), 1)
        second_account = self.owner("second")
        second_plant = self.create_plant(second_account, "Cabai kedua")
        second_device = self.device(second_account, second_plant, "other-sim")
        self.expect(self.send(second_device, reading(device_id="other-sim", soil_moisture_pct=95)), 201)
        self.assertEqual(self.get("watering")["pending"]["id"], watering["pending"]["id"])
        self.ingest("backlog", soil=60, timestamp=utc_text(datetime.now(UTC) - timedelta(minutes=5)))
        self.ingest("invalid", soil=None, quality="INVALID")
        self.assertIsNotNone(self.get("watering")["pending"])
        self.ingest("still", soil=25, scenario="watering-still-low")
        self.assertIn("masih rendah", self.update("/riwayat").text)
        self.assertEqual(self.get("watering")["items"][0]["verification_status"], "VERIFIED_STILL_LOW")
        self.assertTrue(self.get("notifications")["active_alerts"])
        self.update(self.update("/siram").buttons[0][0]["callback_data"], callback=True)
        recovered = self.ingest("recovery", soil=46, scenario="watering-recovery")
        self.assertEqual(self.get("watering")["items"][0]["verified_reading_id"], recovered["id"])
        self.assertEqual(self.get("notifications")["active_alerts"], [])
        self.assertEqual(sum(event["event_type"] == "RECOVERY" for event in self.get("notifications")["items"]), 1)
        self.expect(self.client.post(self.plant_url + "watering", json={"idempotency_key": "from-web"}, headers=self.auth), 201)
        self.assertIn("WEB", self.update("/riwayat").text)
        old = self.update("/siram").buttons[0][0]["callback_data"]
        self.update(self.update("/unlink").buttons[0][0]["callback_data"], callback=True)
        self.assertIn("Hubungkan", self.update("/status").text)
        self.link()
        self.assertIn("tidak berlaku", self.update(old, callback=True).text)
        self.assertEqual(len(self.get("watering")["items"]), 3)

    def test_outbox_cutoff_retry_lease_permanent_and_uncertain_outcomes(self):
        self.ingest("historic")
        self.consent()
        self.assertEqual(self.history(), [])
        self.ingest("escalate", soil=25)
        base = datetime.now(UTC)
        self.mock.failures.put(TransportError("TELEGRAM_RATE_LIMIT", "RETRY", 13))
        self.assertTrue(dispatch_one(self.db, self.settings, self.mock, base))
        row = self.history()[0]
        self.assertEqual((row["status"], row["attempts"]), ("RETRY", 1))
        self.assertFalse(dispatch_one(self.db, self.settings, self.mock, base + timedelta(seconds=12)))
        self.assertTrue(dispatch_one(self.db, self.settings, self.mock, base + timedelta(seconds=13)))
        self.assertEqual(self.history()[0]["status"], "DELIVERED")
        self.assertIn("SIMULASI", self.mock.sent[-1][1].text)
        self.assertIn("Periksa tanah sekarang", self.mock.sent[-1][1].text)
        self.ingest("recover", soil=62, scenario="normal")
        self.mock.failures.put(TransportError("TELEGRAM_NETWORK", "UNCERTAIN"))
        self.assertTrue(dispatch_one(self.db, self.settings, self.mock, base + timedelta(seconds=14)))
        self.assertEqual(self.history()[0]["status"], "UNCERTAIN")
        self.assertFalse(dispatch_one(self.db, self.settings, self.mock, base + timedelta(minutes=3)))
        self.ingest("new-episode")
        with ThreadPoolExecutor(2) as workers:
            claims = list(workers.map(lambda _: claim(self.db, self.settings, base + timedelta(seconds=15)), range(2)))
        self.assertEqual(sum(ticket is not None for ticket in claims), 1)
        self.assertFalse(dispatch_one(self.db, self.settings, self.mock, base + timedelta(minutes=3)))
        self.assertEqual((self.history()[0]["status"], self.history()[0]["last_error"]), ("UNCERTAIN", "LEASE_EXPIRED"))
        self.ingest("new-low", soil=25)
        self.mock.failures.put(TransportError("TELEGRAM_CHAT_FORBIDDEN", "FAILED"))
        self.assertTrue(dispatch_one(self.db, self.settings, self.mock, base + timedelta(minutes=4)))
        self.assertEqual(self.history()[0]["status"], "FAILED")
        self.assertFalse(dispatch_one(self.db, self.settings, self.mock, base + timedelta(minutes=5)))

    def test_preferences_disabling_cancellation_and_test_message_limits(self):
        self.consent()
        for path, method in (("status", "GET"), ("deliveries", "GET"), ("test-message", "POST")):
            self.expect(self.client.request(method, TG + path), 401)
        self.expect(self.client.post(TG + "test-message", headers=self.auth, json={"chat_id": TEST_ID + 1}), 422)
        queued = self.expect(self.client.post(TG + "test-message", headers=self.auth), 202)
        self.expect(self.client.post(TG + "test-message", headers=self.auth), 429)
        self.assertEqual(queued["transport"], "mock")
        dispatch_one(self.db, self.settings, self.mock)
        self.assertEqual(self.history()[0]["status"], "DELIVERED")
        self.ingest("early")
        toggle = self.update("ask:DISABLE", callback=True).buttons[0][0]["callback_data"]
        self.update(toggle, callback=True)
        self.assertEqual(self.history()[0]["status"], "DISABLED")
        self.assertTrue(self.get("notifications")["active_alerts"])
        self.ingest("low", soil=25)
        self.assertEqual(len(self.history()), 2)
        other = self.owner("other")
        self.assertEqual(self.expect(self.client.get(TG + "deliveries", headers=other), 200)["items"], [])
        self.expect(self.client.delete(TG + "binding", headers=self.auth), 204)
        self.assertIn("Hubungkan", self.update("/status").text)

    def test_environment_alert_config_resolution_and_exact_fixture(self):
        self.consent()
        self.ingest("normal", soil=62, scenario="normal")
        self.assertFalse(self.get("notifications")["active_alerts"])
        from plantiq_api import prediction
        with patch.object(prediction.SimulationProvider, "forecast", return_value=prediction.Estimate(26)):
            self.ingest("exact", soil=34)
        state = self.get("predictions")
        self.assertEqual((state["recommendation"]["current"], state["prediction"]["predicted_soil_moisture_pct"],
                          state["recommendation"]["minimum"], state["recommendation"]["status"]), (34, 26, 30, "EARLY_WARNING"))
        config = dict(thresholds.DEFAULTS.model_dump(), light_enabled=True, light_min_lux=10, expected_version=1)
        self.expect(self.client.put(self.plant_url + "thresholds", headers=self.auth, json=config), 200)
        for idx, values in enumerate((
            {"temperature_c": 40, "humidity_pct": 90, "light_lux": 50000},
            {"temperature_c": 15, "humidity_pct": 40, "light_lux": 0},
        )):
            self.ingest(f"range-{idx}", soil=25, **values)
        self.expect(self.client.put(self.plant_url + "thresholds", headers=self.auth,
            json=config | {"expected_version": 1, "temperature_enabled": False}), 200)
        kinds = {(e["parameter"], e["event_type"], e["resolution_reason"]) for e in self.get("notifications")["items"]}
        for param in ("temperature", "humidity"):
            self.assertIn((param, "ENVIRONMENT_ABOVE_MAXIMUM", None), kinds)
            self.assertIn((param, "ENVIRONMENT_BELOW_MINIMUM", None), kinds)
        self.assertIn(("temperature", "CONFIGURATION_RESOLVED", "CONFIGURATION_DISABLED"), kinds)
        self.assertFalse(any(param == "light" for param, _, _ in kinds))
        while dispatch_one(self.db, self.settings, self.mock):
            pass
        self.assertTrue(any("peringatan ditutup karena perubahan pengaturan" in msg.text for _, msg in self.mock.sent))

    def test_rate_limit_invalid_updates_and_simulation_delivery_gate(self):
        self.assertFalse(process_update(self.db, self.settings, self.mock, {"update_id": "bad"}))
        self.assertTrue(process_update(self.db, self.settings, self.mock, {"update_id": 1, "message": "bad"}))
        self.assertFalse(self.mock.sent)
        self.sequence = 1
        code = None
        for _ in range(5):
            code = self.pair()
        self.expect(self.client.post(TG + "link/request", headers=self.auth), 429)
        other = self.owner("other")
        self.link(other, TEST_ID + 1)
        self.assertEqual(self.expect(self.client.get(TG + "deliveries", headers=other), 200)["items"], [])
        real_settings = temporary_settings(self.directory, Mode.REAL, telegram_enabled=True, telegram_polling_enabled=True)
        real_db = Database(real_settings)
        self.addCleanup(real_db.engine.dispose)
        real_db.migrate()
        mock = MockTransport()
        process_update(real_db, real_settings, mock, incoming(1, "/start " + code))
        self.assertIn("tidak berlaku", mock.sent[-1][1].text)
        with real_db.session() as session:
            self.assertEqual(list(session.scalars(select(Binding))), [])

    def test_live_simulation_requires_server_and_owner_opt_in_without_network(self):
        from secrets import token_urlsafe
        token = "1234567:" + token_urlsafe(24)
        live = self.settings.model_copy(update={"telegram_transport": "live", "telegram_bot_token": Settings(
            telegram_bot_token=token).telegram_bot_token, "telegram_test_chat_id": str(TEST_ID)})
        from plantiq_api.telegram_accounts import request_pairing, redeem, preferences, test_delivery
        from plantiq_api.errors import ApiError
        from plantiq_api.models import User
        with self.db.session() as session:
            owner = session.scalar(select(User.id).where(User.username == "owner"))
        code = request_pairing(self.db, live, owner)["code"]
        with self.db.session(write=True) as session:
            self.assertIsNotNone(redeem(session, live, code, TEST_ID, TEST_ID, None, utc_text(datetime.now(UTC))))
        with self.assertRaisesRegex(ApiError, "TELEGRAM_DELIVERY_UNAVAILABLE"):
            test_delivery(self.db, live, owner)
        preferences(self.db, live, owner, True, True)
        disabled = live.model_copy(update={"telegram_allow_simulation_delivery": False})
        with self.assertRaisesRegex(ApiError, "TELEGRAM_DELIVERY_UNAVAILABLE"):
            test_delivery(self.db, disabled, owner)
        queued = test_delivery(self.db, live, owner)
        requests = []
        def recipient(request):
            requests.append(request)
            return httpx.Response(200, json={"ok": True, "result": {"message_id": 42}})
        adapter = LiveTransport(live, httpx.MockTransport(recipient))
        self.addCleanup(adapter.close)
        self.assertTrue(dispatch_one(self.db, live, adapter))
        self.assertEqual(len(requests), 1)
        self.assertIn(b"SIMULASI", requests[0].content)
        with self.db.session() as session:
            self.assertEqual(session.get(Dispatch, queued["id"]).remote_message_id, 42)


class TelegramMigrationTests(TestCase):
    def test_upgrade_0003_preserves_waterings_predictions_and_historical_outbox(self):
        from phase01_support import PASSWORD
        from plantiq_api.inventory import create_device, create_plant
        from plantiq_api.schemas import DeviceCreate, PlantCreate, ProvisionUser
        from plantiq_api.security import provision_user

        directory = self.enterContext(TemporaryDirectory())
        db = Database(temporary_settings(directory))
        self.addCleanup(db.engine.dispose)
        current = db._migration_sources()
        with patch.object(db, "_migration_sources", return_value=current[:3]):
            self.assertEqual(db.migrate(), 3)
        user = provision_user(db, ProvisionUser(username="legacy", password=PASSWORD, display_name="Legacy"))
        plant = create_plant(db, user.id, PlantCreate(name="Cabai lama"))
        device = create_device(db, temporary_settings(directory), user.id, DeviceCreate(plant_id=plant.id,
            device_identifier="sim-old", device_name="Legacy", device_kind="VIRTUAL"))
        now = utc_text(datetime.now(UTC))
        with db.engine.begin() as conn:
            conn.exec_driver_sql("""INSERT INTO sensor_readings
                (id,sample_id,device_id,device_identifier,plant_id,timestamp,received_at,soil_moisture_pct,
                 temperature_c,humidity_pct,light_lux,quality,source,payload_hash,created_at)
                VALUES (1,'old',?,'sim-old',?,?,?,35,30,65,200,'VALID','SIMULASI','fixture',?)""",
                (device.id, plant.id, now, now, now))
            conn.exec_driver_sql("""INSERT INTO predictions
                (id,plant_id,device_id,source_reading_id,model_provider,provider_version,forecast_horizon_minutes,
                 source_timestamp,target_timestamp,predicted_soil_moisture_pct,prediction_status,source,generated_at)
                VALUES (1,?,?,1,'SIMULATION','1',30,?,?,28,'AVAILABLE','SIMULASI',?)""",
                (plant.id, device.id, now, utc_text(datetime.now(UTC)+timedelta(minutes=30)), now))
            conn.exec_driver_sql("""INSERT INTO watering_logs
                (plant_id,user_id,occurred_at,recorded_at,idempotency_key,verification_status,verification_after,
                 initial_reading_id,source,created_at,updated_at) VALUES (?,?,?,?,'old-key','PENDING',?,1,'SIMULASI',?,?)""",
                (plant.id, user.id, now, now, now, now, now))
            conn.exec_driver_sql("""INSERT INTO notification_events
                (id,event_key,plant_id,parameter,event_type,severity,threshold_snapshot,config_version,message,source,created_at)
                VALUES (1,'old-event',?,'soil','EARLY_WARNING','EARLY_WARNING','{}',1,'fixture','SIMULASI',?)""",
                (plant.id, now))
            conn.exec_driver_sql("""INSERT INTO delivery_outbox
                (event_id,channel,recipient_reference,delivery_status,delivery_scope,created_at,updated_at)
                VALUES (1,'TELEGRAM',?,'PENDING','SIMULATION_ONLY',?,?)""", (user.id, now, now))
        tables = ("users", "plants", "devices", "sensor_readings", "threshold_settings",
                  "predictions", "notification_events", "delivery_outbox")
        def retained():
            with db.engine.connect() as conn:
                return {name: conn.exec_driver_sql("SELECT * FROM " + name).all() for name in tables}
        before = retained()
        self.assertEqual(db.migrate(), 6)
        self.assertEqual(db.migrate(), 6)
        self.assertEqual(retained(), before)
        with db.engine.connect() as conn:
            self.assertEqual(conn.exec_driver_sql("SELECT recorded_via FROM watering_logs").scalar_one(), "WEB")
            self.assertEqual(conn.exec_driver_sql("SELECT count(*) FROM telegram_dispatches").scalar_one(), 0)
            self.assertEqual(conn.exec_driver_sql("PRAGMA foreign_key_check").all(), [])

    def test_worker_mock_lifecycle_stops_and_mode_binding_filter(self):
        directory = self.enterContext(TemporaryDirectory())
        settings = temporary_settings(directory, Mode.REAL, telegram_enabled=True, telegram_polling_enabled=True)
        db = Database(settings)
        self.addCleanup(db.engine.dispose)
        db.migrate()
        stop = Event()
        transport = MockTransport()
        transport.incoming.put(incoming(1, "/help"))
        worker = Thread(target=run_loops, args=(db, settings, transport, stop))
        worker.start()
        from time import monotonic, sleep
        deadline = monotonic() + 3
        try:
            while not transport.sent and monotonic() < deadline:
                sleep(.02)
            self.assertIn("/help", transport.sent[0][1].text)
        finally:
            stop.set()
            worker.join(4)
        self.assertFalse(worker.is_alive())


class TelegramTransportTests(TestCase):
    def test_documented_http_api_success_errors_and_no_network(self):
        # Generated fixture value constructed in memory. No live endpoint is contacted.
        from secrets import token_urlsafe
        token = "1234567:" + token_urlsafe(24)
        settings = Settings(telegram_enabled=True, telegram_transport="live", telegram_bot_token=token)
        cases = [
            (200, {"ok": True, "result": {"message_id": 17}}, None),
            (401, {"ok": False, "error_code": 401}, ("TELEGRAM_AUTH_OR_ENDPOINT", "FAILED", 0)),
            (403, {"ok": False, "error_code": 403}, ("TELEGRAM_CHAT_FORBIDDEN", "FAILED", 0)),
            (429, {"ok": False, "error_code": 429, "parameters": {"retry_after": 19}}, ("TELEGRAM_RATE_LIMIT", "RETRY", 19)),
            (503, {"ok": False, "error_code": 503}, ("TELEGRAM_SERVER", "RETRY", 0)),
        ]
        for status, data, expected in cases:
            adapter = LiveTransport(settings, httpx.MockTransport(lambda req: httpx.Response(status, json=data)))
            self.addCleanup(adapter.close)
            if expected is None:
                self.assertEqual(adapter.send(TEST_ID, Message("fixture")), 17)
                continue
            with self.assertRaises(TransportError) as ctx:
                adapter.send(TEST_ID, Message("fixture"))
            exc = ctx.exception
            self.assertEqual((exc.code, exc.disposition, exc.retry_after), expected)
            self.assertNotIn(token, str(exc))
        for fault, category in ((httpx.ConnectError, "RETRY"), (httpx.ReadTimeout, "UNCERTAIN")):
            def fail(request):
                raise fault(str(request.url))
            adapter = LiveTransport(settings, httpx.MockTransport(fail))
            self.addCleanup(adapter.close)
            with self.assertRaises(TransportError) as ctx:
                adapter.send(TEST_ID, Message("fixture"))
            self.assertEqual(ctx.exception.disposition, category)
            self.assertNotIn(token, str(ctx.exception))

    def test_configuration_validation_and_single_local_poller(self):
        self.assertFalse(Settings(telegram_enabled=True, telegram_transport="live").telegram_ready)
        for url in ("javascript:alert(1)", "http://example.invalid/", "https://a:b@example.invalid/", "https://example.invalid/?secret=x"):
            with self.assertRaises(ValidationError):
                Settings(plantiq_dashboard_url=url)
        identity = digest("plantiq-lock-telegram-fixture")
        with polling_lock(identity):
            with self.assertRaisesRegex(ValueError, "already polls"), polling_lock(identity):
                self.fail("duplicate consumer started")
