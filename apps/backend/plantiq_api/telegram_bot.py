"""Commands and private-chat callbacks over the existing PlantIQ domain services."""
from datetime import UTC, datetime, timedelta
import re
from secrets import token_urlsafe
from unicodedata import category
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import decisions, telemetry, thresholds
from .config import Settings
from .database import Database, utc_text
from .decision_schemas import WateringInput
from .errors import ApiError
from .inventory import owned_plant
from .models import Plant
from .telegram_accounts import by_identity, digest, redeem, revoke_binding, set_preferences, transport_opt_in
from .telegram_models import Action, UpdateReceipt
from .telegram_transport import Message, Transport, TransportError


COMMANDS = {
    "start": "Buka menu atau hubungkan akun", "help": "Daftar perintah",
    "status": "Baca sensor dan koneksi", "prediksi": "Lihat estimasi +30 menit",
    "rekomendasi": "Lihat rekomendasi dan verifikasi", "threshold": "Lihat ambang aktif",
    "siram": "Catat penyiraman yang sudah dilakukan", "riwayat": "Lihat lima log penyiraman terbaru",
    "dashboard": "Buka website", "notifikasi": "Atur preferensi Telegram", "unlink": "Putuskan akun",
}
DATA_COMMANDS = {"status", "prediksi", "rekomendasi", "threshold", "siram", "riwayat"}
VERIFICATION = {"PENDING": "Menunggu pembacaan sensor terbaru", "VERIFIED_RECOVERED": "Kelembapan pulih",
                "VERIFIED_STILL_LOW": "Kelembapan atau prediksi masih rendah"}
CONNECTION = {"ONLINE": "Online", "OFFLINE": "Offline", "NEVER_SEEN": "Belum mengirim", "INACTIVE": "Nonaktif"}
ACTION_LABELS = {"WATER": "Catat penyiraman yang sudah dilakukan", "UNLINK": "Putuskan akun PlantIQ",
                 "ENABLE": "Aktifkan notifikasi Telegram", "DISABLE": "Nonaktifkan notifikasi Telegram",
                 "OPT_IN": "Izinkan pengiriman data SIMULASI", "OPT_OUT": "Cabut izin data SIMULASI"}
JAKARTA = ZoneInfo("Asia/Jakarta")


def wib(value: str | None) -> str:
    return datetime.fromisoformat(value).astimezone(JAKARTA).strftime("%d/%m/%Y %H:%M:%S WIB") if value else "—"


def number(value: float | int | None, unit: str) -> str:
    return f"{value:g} {unit}" if value is not None else "—"


def single_line(value: str) -> str:
    return " ".join("".join(" " if category(char)[0] == "C" else char for char in value).split())


def button(label: str, data: str) -> dict[str, str]:
    return {"text": label, "callback_data": data}


def main_menu() -> list[list[dict[str, str]]]:
    return [[button(label, "cmd:" + cmd) for label, cmd in row] for row in (
        (("Status Tanaman", "status"), ("Prediksi", "prediksi")),
        (("Rekomendasi", "rekomendasi"), ("Threshold", "threshold")),
        (("Catat Penyiraman", "siram"),),
        (("Riwayat", "riwayat"), ("Notifikasi", "notifikasi")),
        (("Buka Dashboard", "dashboard"),),
    )]


def choose_plant(session: Session, owner: int, argument: str) -> Plant:
    if argument:
        if not re.fullmatch(r"[1-9][0-9]{0,17}", argument):
            raise ApiError(422, "INVALID_PLANT", "Masukkan ID tanaman yang valid.")
        return owned_plant(session, owner, int(argument), active=True)
    plant = session.scalar(select(Plant).where(Plant.owner_id == owner, Plant.is_active.is_(True)).order_by(Plant.id))
    if plant is None:
        raise ApiError(404, "NOT_FOUND", "Belum ada tanaman aktif pada akun ini.")
    return plant


def ask(session: Session, binding_id: int, action: str, now: datetime, plant: Plant | None = None) -> Message:
    key = token_urlsafe(16)
    session.add(Action(action_key=digest(key), binding_id=binding_id, plant_id=plant.id if plant else None,
                       action_type=action, expires_at=utc_text(now + timedelta(minutes=2))))
    subject = f" · {single_line(plant.name)}" if plant else ""
    return Message(ACTION_LABELS[action] + subject + "?",
                   [[button("Konfirmasi", "yes:" + key), button("Batal", "no:" + key)]])


def confirm(session: Session, settings: Settings, binding, data: str, now: datetime) -> Message:
    action = session.get(Action, digest(data[4:] if data.startswith("yes:") else data[3:]))
    stamp = utc_text(now)
    if action is None or action.binding_id != binding.id or action.expires_at <= stamp or action.completed_at:
        return Message("Konfirmasi tidak berlaku. Jalankan perintah kembali.")
    action.completed_at = stamp
    if data.startswith("no:"):
        return Message("Dibatalkan.")
    if action.action_type == "UNLINK":
        revoke_binding(session, binding, stamp)
        return Message("Akun Telegram telah diputuskan.")
    if action.action_type == "WATER":
        payload = WateringInput(idempotency_key="tg-" + action.action_key)
        row, _ = decisions.record_watering_in_session(session, settings, binding.user_id, action.plant_id,
                                                      payload, recorded_via="TELEGRAM")
        return Message(f"Penyiraman tercatat · {row.source}. {VERIFICATION[row.verification_status]}.")
    enabled = {"ENABLE": True, "DISABLE": False}.get(action.action_type)
    sim = {"OPT_IN": True, "OPT_OUT": False}.get(action.action_type)
    set_preferences(session, settings, binding, stamp, enabled=enabled, simulation_opt_in=sim)
    return preference_message(binding, settings)


def preference_message(binding, settings: Settings) -> Message:
    status = "aktif" if binding.notifications_enabled else "nonaktif"
    sim = "diizinkan" if binding.simulation_opt_in else "belum diizinkan"
    rows = [[button("Nonaktifkan" if binding.notifications_enabled else "Aktifkan",
                    "ask:DISABLE" if binding.notifications_enabled else "ask:ENABLE")]]
    text = f"Notifikasi Telegram {status}."
    if settings.app_mode.value == "SIMULATION":
        text += f" Data SIMULASI {sim}."
        if not settings.telegram_allow_simulation_delivery:
            text += " Pengiriman SIMULASI belum diizinkan pada konfigurasi server."
        rows.append([button("Cabut izin SIMULASI" if binding.simulation_opt_in else "Izinkan SIMULASI",
                            "ask:OPT_OUT" if binding.simulation_opt_in else "ask:OPT_IN")])
    return Message(text, rows)


def data_message(db: Database, settings: Settings, owner: int, plant: Plant, command: str) -> Message:
    if command == "threshold":
        config = thresholds.get(db, owner, plant.id)
        lines = [f"{single_line(plant.name)} · {settings.app_mode.source}", f"Kelembapan tanah minimum {config.soil_min_pct}%"]
        for label, lower, upper, unit, enabled in [
            ("Suhu", config.temperature_min_c, config.temperature_max_c, "°C", config.temperature_enabled),
            ("RH", config.humidity_min_pct, config.humidity_max_pct, "% RH", config.humidity_enabled),
        ]:
            lines.append(f"{label}: {lower:g}–{upper:g} {unit} ({'aktif' if enabled else 'nonaktif'})")
        if settings.plantiq_dashboard_url:
            lines.append(settings.plantiq_dashboard_url.rstrip("/") + "/#settings")
        return Message("\n".join(lines))
    if command == "riwayat":
        logs = decisions.watering(db, owner, plant.id, 5, 0)
        return Message(f"Riwayat penyiraman · {single_line(plant.name)} · {settings.app_mode.source}\n" +
                       ("\n".join(f"{wib(row.occurred_at)} · {row.recorded_via} · "
                                 f"{VERIFICATION[row.verification_status]}" for row in logs.items)
                        if logs.items else "Belum ada catatan."))
    feed = decisions.predictions(db, settings, owner, plant.id, 1, 0, None)
    rec = feed.recommendation
    watering = decisions.watering(db, owner, plant.id, 1, 0)
    pending = watering.pending
    lines = [f"{single_line(plant.name)} · {feed.source}"]
    if command == "status":
        latest = telemetry.latest(db, settings, owner, plant.id)
        valid = latest.latest_valid
        lines.extend(f"{device.device_id}: {CONNECTION[device.status]}" for device in latest.devices[:5])
        if not latest.devices:
            lines.append("Belum ada perangkat.")
        if valid:
            lines.extend([
                "Kelembapan tanah: " + number(valid.soil_moisture_pct, "%"),
                "Suhu: " + number(valid.temperature_c, "°C"),
                "RH: " + number(valid.humidity_pct, "% RH"),
                "Pembacaan valid terakhir: " + wib(valid.timestamp),
            ])
            if latest.latest_valid_state.freshness == "STALE":
                lines.append("Data lama (stale).")
        else:
            lines.append("Belum ada pembacaan valid.")
        if latest.latest_received_state.quality == "INVALID":
            lines.append("Pembacaan yang terakhir diterima tidak valid.")
            received = latest.latest_received
            if received is not None:
                missing = [name for value, name in (
                    (received.soil_moisture_pct, "kelembapan tanah"),
                    (received.temperature_c, "suhu"),
                    (received.humidity_pct, "RH"),
                ) if value is None]
                if missing:
                    lines.append("Pengukuran tidak tersedia: " + ", ".join(missing) + ".")
    if command == "prediksi":
        lines.append("Saat ini: " + number(rec.current, "%"))
        lines.append(f"Ambang {rec.minimum}%")
        if feed.prediction_status == "AVAILABLE" and feed.prediction:
            p = feed.prediction
            lines.extend([
                "Prediksi +30 menit: " + number(p.predicted_soil_moisture_pct, "%"),
                f"Pengukuran: {wib(p.source_timestamp)} · Target: {wib(p.target_timestamp)}",
                f"Dibuat {wib(p.generated_at)} · {p.model_provider} v{p.provider_version} · {p.source}",
            ])
        else:
            lines.append("Prediksi belum tersedia.")
    lines.append(rec.message)
    if rec.detail:
        lines.append(rec.detail)
    if pending:
        lines.append(VERIFICATION["PENDING"])
    elif watering.items:
        lines.append("Verifikasi terakhir: " + VERIFICATION[watering.items[0].verification_status])
    return Message("\n".join(lines))


def route(db: Database, session: Session, settings: Settings, binding, command: str,
          argument: str, now: datetime, identity: tuple[int, int, str | None]) -> Message:
    if command == "start" and argument:
        linked = redeem(session, settings, argument, *identity, utc_text(now))
        return Message("Akun PlantIQ terhubung. Notifikasi belum aktif.", main_menu()) if linked else Message(
            "Kode penghubungan tidak berlaku atau akun sudah terhubung.")
    if command == "help":
        return Message("Perintah PlantIQ\n" + "\n".join(f"/{key} · {value}" for key, value in COMMANDS.items()) +
                       "\nSertakan ID tanaman pada perintah sensor/siram untuk memilih tanaman lain.")
    if command == "dashboard":
        return Message(settings.plantiq_dashboard_url or "URL dashboard belum dikonfigurasi.")
    if binding is None:
        reply = "Hubungkan akun melalui menu Telegram Bot pada website PlantIQ."
        if settings.plantiq_dashboard_url:
            reply += "\n" + settings.plantiq_dashboard_url
        return Message(reply)
    if command == "start":
        return Message("Pantau tanaman PlantIQ.", main_menu())
    if command == "notifikasi":
        return preference_message(binding, settings)
    if command == "unlink":
        return ask(session, binding.id, "UNLINK", now)
    if command not in DATA_COMMANDS:
        return Message("Perintah tidak dikenali. Gunakan /help.")
    if settings.telegram_transport == "live" and not transport_opt_in(binding, settings):
        return Message("Data SIMULASI belum diizinkan. Periksa /notifikasi dan konfigurasi server.")
    plant = choose_plant(session, binding.user_id, argument)
    if command == "siram":
        return ask(session, binding.id, "WATER", now, plant)
    return data_message(db, settings, binding.user_id, plant, command)


def positive_id(value: object) -> bool:
    return type(value) is int and 0 < value < 2**52


def object_at(value: object, key: str) -> dict:
    field = value.get(key) if isinstance(value, dict) else None
    return field if isinstance(field, dict) else {}


def process_update(db: Database, settings: Settings, transport: Transport, update: object,
                   now: datetime | None = None) -> bool:
    if not settings.telegram_ready or not settings.telegram_polling_enabled or transport.kind != settings.telegram_transport:
        return False
    update_id = update.get("update_id") if isinstance(update, dict) else None
    if not positive_id(update_id):
        return False
    now = now or datetime.now(UTC)
    stamp = utc_text(now)
    callback = object_at(update, "callback_query")
    message = object_at(callback, "message") if callback else object_at(update, "message")
    sender = object_at(callback if callback else message, "from")
    chat = object_at(message, "chat")
    actor_id, chat_id = sender.get("id"), chat.get("id")
    callback_id = callback.get("id")
    callback_id = callback_id if isinstance(callback_id, str) and 0 < len(callback_id) <= 128 else None
    private = (chat.get("type") == "private" and positive_id(actor_id) and positive_id(chat_id)
               and actor_id == chat_id and sender.get("is_bot") is False)
    reply = None
    with db.session(write=True) as session:
        if session.get(UpdateReceipt, (settings.telegram_bot_key, update_id)):
            return False
        session.add(UpdateReceipt(bot_key=settings.telegram_bot_key, update_id=update_id, processed_at=stamp))
        if private:
            username = sender.get("username")
            username = username if isinstance(username, str) and re.fullmatch(r"[A-Za-z0-9_]{1,32}", username) else None
            try:
                with session.begin_nested():
                    binding = by_identity(session, settings, actor_id, chat_id)
                    if binding:
                        binding.last_activity_at = stamp
                        binding.telegram_username = username
                    if callback:
                        data = callback.get("data")
                        reply = Message("Tombol tidak berlaku.")
                        if binding and isinstance(data, str) and len(data) <= 64:
                            if re.fullmatch(r"(?:yes|no):[A-Za-z0-9_-]{22}", data):
                                reply = confirm(session, settings, binding, data, now)
                            elif data in {"ask:ENABLE", "ask:DISABLE", "ask:OPT_IN", "ask:OPT_OUT"}:
                                reply = ask(session, binding.id, data[4:], now)
                            elif data.startswith("cmd:") and data[4:] in COMMANDS:
                                reply = route(db, session, settings, binding, data[4:], "", now, (actor_id, chat_id, username))
                    else:
                        text = message.get("text")
                        if isinstance(text, str) and text.startswith("/") and len(text) <= 160:
                            head, _, argument = text.partition(" ")
                            command = head[1:].partition("@")[0].lower()
                            reply = route(db, session, settings, binding, command, argument.strip(), now,
                                          (actor_id, chat_id, username))
            except ApiError as error:
                reply = Message({
                    "WATERING_PENDING": "Penyiraman sebelumnya masih menunggu verifikasi.",
                    "TELEGRAM_MODE_CONFLICT": "Izin SIMULASI tidak berlaku pada mode REAL.",
                }.get(error.code, "Tindakan tidak tersedia. Periksa akun dan tanaman Anda."))
    if callback_id:
        try:
            transport.acknowledge(callback_id, "Diterima." if private else "Gunakan chat pribadi.")
        except TransportError:
            pass
    if reply and private:
        try:
            transport.send(chat_id, reply)
        except TransportError:
            # A committed update is not replayed for an uncertain reply.
            pass
    return True
