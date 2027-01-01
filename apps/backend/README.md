# PlantIQ backend

Phase 01 menyediakan API FastAPI v1, autentikasi pengguna dan perangkat, data tanaman, inventaris perangkat, ingest dan riwayat. Kontrak aktif beserta contoh request/response ada di [API_CONTRACT.md](../../docs/API_CONTRACT.md).

## Setup Windows

Jalankan dari root proyek. Python 3.13.7 digunakan pada acceptance Phase 01.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r apps/backend/requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check

$env:PYTHONPATH = 'apps/backend'
$env:APP_MODE = 'SIMULATION'
$env:DATABASE_URL = 'sqlite:///data/plantiq_simulation.sqlite3'
.\.venv\Scripts\python.exe -m plantiq_api.manage migrate
.\.venv\Scripts\python.exe -m plantiq_api.manage create-user --username operator --display-name 'Operator PlantIQ'
.\.venv\Scripts\python.exe -m plantiq_api.manage serve
```

Masukkan password 12–256 karakter dua kali pada prompt tersembunyi di terminal. Akun hanya diprovisi melalui CLI lokal. Subperintah `disable-user --username operator` menonaktifkan akun dan mencabut seluruh sesi di mode aktif. Server lokal default di `http://127.0.0.1:8000`. Buka `/docs`, `/openapi.json` dan `/health`. Hentikan server dengan Ctrl+C.

Untuk menjalankan API v1 lewat Uvicorn langsung, jalankan migrasi dulu dan gunakan `python -m uvicorn plantiq_api.main:create_app --factory --app-dir apps/backend --host 127.0.0.1 --port 8000 --no-access-log` dari venv. `plantiq_api.main:app` adalah entry point legacy health Phase 00. Kedua entry point mempertahankan payload health yang sama. CLI `serve` memakai APP_HOST, APP_PORT dan LOG_LEVEL serta menonaktifkan access log dan proxy headers.

## Konfigurasi dan penyimpanan

Set variabel di environment proses menurut `.env.example`. File contoh tidak dimuat otomatis. `SIMULATION` menghasilkan provenance `SIMULASI`. `REAL` wajib memakai URL SQLite eksplisit ke DB berbeda dan APP_SECRET yang kuat. Nama default adalah `data/plantiq_simulation.sqlite3` dan `data/plantiq_real.sqlite3`. Konfigurasi relatif dihitung dari root proyek. Proses API gagal startup bila DB belum dimigrasi, mode salah atau riwayat versi tidak cocok. `DISPLAY_TIMEZONE` divalidasi sebagai zona IANA untuk kebutuhan tampilan. Timestamp API tetap UTC.

`migrations/0001_initial.sql` mendefinisikan `users`, `auth_sessions`, `login_limits`, `plants`, `devices` dan `sensor_readings`. Runner mencatat `database_identity` dan `schema_migrations`, termasuk versi dan checksum. Migrasi eksplisit, transaksional, hanya maju, dan aman dijalankan ulang. SQLite mengaktifkan foreign keys per koneksi dan membatasi duplikasi ke `UNIQUE(device_id, sample_id)`. Penghapusan tanaman maupun perangkat menerapkan deaktivasi dan mempertahankan riwayat.

Migrasi `0002_threshold_settings.sql` mengisi konfigurasi default untuk tanaman yang sudah ada dan memasang trigger pada INSERT tanaman. Foreign key, UNIQUE, batas nilai dan versi dilindungi SQLite. Jalankan `.\.venv\Scripts\python.exe -m plantiq_api.manage migrate` dengan environment mode dan URL database yang dipilih sebelum menjalankan server. Operasi ini mempertahankan data lama.

Service `thresholds.py` membaca dan menyimpan threshold per tanaman serta mengevaluasi pembacaan saat ini untuk `latest`. GET/PUT `/plants/{id}/thresholds` dan POST `/plants/{id}/thresholds/reset` memakai bearer owner. PUT memvalidasi semua batas dan toggle, lalu membandingkan `expected_version` dalam transaksi SQLite. Perubahan menaikkan versi. Versi lama mendapat 409, dan input invalid mendapat 422. Default, format respons dan aturan freshness tersedia di [kontrak API](../../docs/API_CONTRACT.md).

## Alur API

Pada Phase 05, migrasi `0003_prediction_and_alerts.sql` mempertahankan record lama dan menambahkan prediksi, job pemrosesan, episode, event, riwayat siram, preferensi dan outbox. Jalankan perintah `migrate` sebelum `serve`.

`prediction.py` memilih provider berdasarkan mode dan `PREDICTION_PROVIDER`. `decisions.py` mengolah pembacaan fresh, konfigurasi threshold dan verifikasi siram. Ingest menyimpan job bersama reading lalu mencoba memprosesnya dalam savepoint. Kegagalan menyisakan job untuk dicoba ulang pada startup dan secara periodik. Event, episode, hasil verifikasi dan outbox berada dalam transaksi yang sama. Outbox Phase 05 mencatat pekerjaan berlabel scope; transport belum diaktifkan.

GET `predictions`, GET/POST `watering`, GET `notifications` dan PUT `notifications/preferences` berada di bawah `/api/v1/plants/{plant_id}` dan memerlukan bearer pemilik. [Kontrak API](../../docs/API_CONTRACT.md)

1. POST `/api/v1/auth/login` menghasilkan token Bearer berumur terbatas. GET `/api/v1/auth/me` memeriksa sesi. POST `/api/v1/auth/logout` mencabut token sesi tersebut.
2. Buat tanaman dengan token pengguna. Daftarkan `VIRTUAL` untuk SIMULATION atau `PHYSICAL` untuk REAL. Token perangkat hanya muncul ketika dibuat atau dirotasi. Simpan secara aman di sisi pengirim.
3. Kirim telemetry ke POST `/api/v1/readings` menggunakan header `X-Device-Token`. Backend menentukan plant dan provenance. Retry payload identik memakai sample ID yang sama. History mempertahankan plant association dari sampel pertama diterima.
4. Gunakan `latest` dan history sebagai pemilik tanaman. Status komunikasi perangkat dan freshness pengukuran disajikan terpisah.

## Struktur dan verifikasi

Phase 06 menambah `0004_telegram.sql`. `plantiq_api.manage telegram` menjalankan polling dan outbox delivery terpisah dari Uvicorn. Konfigurasi default tidak menghubungi Telegram. [Setup Telegram](../../docs/TELEGRAM_SETUP.md)

Phase 07 menambah `0005_mobile.sql`, API instalasi dan notifikasi Android, serta provenance penyiraman Android. CLI `plantiq_api.manage android-push` memproses antrean Android secara terpisah. Expo/FCM memerlukan konfigurasi proyek resmi dan izin instalasi. [Setup push Android](../../docs/PUSH_NOTIFICATION_SETUP.md)

`config.py` memuat konfigurasi, `database.py` dan `models.py` mengelola persistence, `schemas.py` memvalidasi payload, `security.py` mengelola identitas, `inventory.py` dan `telemetry.py` memuat logika domain, `routers/v1.py` mengekspos HTTP dan `manage.py` menjalankan CLI lokal.

```powershell
.\.venv\Scripts\python.exe scripts/check_foundation.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_phase01_runtime.py -v
```

Suite memakai SQLite sementara. Uji runtime menjalankan Uvicorn loopback dan restart. Fixture REAL hanya menguji isolasi mode pada DB sementara. Lihat [Security](../../SECURITY.md) dan [Acceptance](../../docs/ACCEPTANCE.md#hasil-acceptance-phase-01).
