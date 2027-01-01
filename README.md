# PlantIQ — Software-first

Phase 08A menetapkan DHT22/AM2302 modul tiga pin sebagai sensor suhu dan RH. Sensor tanah tetap Capacitive V1.2. Pengujian software memakai Virtual ESP32. [Laporan Phase 08A](docs/reports/PHASE_08A_ACCEPTANCE_REPORT.md)

**Rancang Bangun Sistem Monitoring dan Prediksi Kelembapan Tanah pada Tanaman Cabai Rawit Berbasis Internet of Things**

PlantIQ dirancang untuk memantau tiga parameter dari dua sensor, memprediksi kelembapan tanah 30 menit ke depan dan menyajikan rekomendasi penyiraman manual melalui web, APK Android native dan Telegram. Stack produksi memakai ESP32, FastAPI, SQLite, Chart.js, React Native + Expo, Telegram Bot API, Expo/FCM, dan Random Forest Regression dengan scikit-learn.

**Status saat ini** — Phase 00–05 lulus. Phase 06 lulus pengujian lokal dengan mock dan menunggu acceptance live. Phase 08 menguji integrasi atas checkpoint dua sensor Phase 07A. Phase 09–14 berstatus NOT RUN. [Laporan Phase 08](docs/reports/PHASE_08_ACCEPTANCE_REPORT.md) · [Panduan demo](docs/SOFTWARE_DEMO_GUIDE.md)

## Menjalankan API Phase 01 di Windows

Jalankan dari root proyek. Gunakan interpreter Python yang kompatibel dengan dependency yang dideklarasikan. Python 3.13.7 telah diuji di Windows.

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

CLI meminta password lewat prompt tersembunyi. Di terminal kedua, jalankan `Invoke-RestMethod http://127.0.0.1:8000/health`. Akses `http://127.0.0.1:8000/docs` untuk Swagger dan `/openapi.json` untuk kontrak. Hentikan server dengan Ctrl+C. Mode REAL perlu URL database terpisah dan APP_SECRET privat. [Panduan backend](apps/backend/README.md)

```powershell
.\.venv\Scripts\python.exe scripts/check_foundation.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/serve_prototypes.py --port 8080
```

Buka `http://127.0.0.1:8080` untuk memilih salah satu prototype HTML. Preview menampilkan data demo bawaan.

## Mengakses website

Website berada di [PlantIQ lokal](http://127.0.0.1:8000/app/) pada server API yang sama. Masuk memakai akun yang diprovisi melalui CLI di atas. Jalankan `migrate` sebelum memulai backend agar skema terbaru tersedia. Di **Pengaturan**, pilih tanaman, ubah batas tanah, suhu, RH atau nama tanaman/perangkat, lalu simpan pada formulir terkait. Reset threshold meminta konfirmasi. [Panduan website dan tes browser](apps/web/README.md)

## Mengakses aplikasi Android

Aplikasi native Expo memakai akun, tanaman, telemetry, prediksi dan threshold backend yang sama. Lima tab memuat Beranda, Data, Prediksi, Bot dan Setelan. Gunakan panduan untuk menyiapkan origin API, menjalankan build, memasang APK dan memverifikasi notifikasi. [Panduan Android](docs/ANDROID_SETUP.md) · [Panduan push](docs/PUSH_NOTIFICATION_SETUP.md)

## Mencoba prediksi dan verifikasi siram

Provider simulasi aktif otomatis pada backend SIMULATION. Dengan ambang tanah 30%, jalankan `early-warning-profile` satu sampel menggunakan credential perangkat virtual dari setup di bawah. Skenario default menghasilkan 35% dan prediksi simulasi 28%. Pilih **Catat penyiraman manual**, lalu simpan untuk memulai verifikasi. Kirim profil recovery atau still-low setelah log dibuat. Catat penyiraman baru setelah verifikasi sebelumnya selesai bila ingin mencoba hasil lain.

```powershell
.\.venv\Scripts\python.exe -m simulator run --scenario early-warning-profile --interval 3 --count 1
.\.venv\Scripts\python.exe -m simulator run --scenario watering-recovery --interval 3 --count 5
.\.venv\Scripts\python.exe -m simulator run --scenario watering-still-low --interval 3 --count 4
```

Website menampilkan status aktif, riwayat notifikasi, dan hasil verifikasi. Outbox menyimpan rencana pengiriman untuk pengembangan transport selanjutnya. [Skenario simulasi](docs/SIMULATION_PLAN.md) · [Kontrak API](docs/API_CONTRACT.md)

## Menjalankan Virtual ESP32

Jalankan API di mode `SIMULATION`. Dari Swagger `/docs`, login lalu gunakan token Bearer untuk membuat plant dan mendaftarkan perangkat `VIRTUAL`. Isikan `plant_id`, `device_identifier`, dan `device_name` ketika POST ke `/api/v1/devices`. Pakai token perangkat yang ditampilkan pada saat provisioning atau rotasi.

```powershell
$env:SIMULATOR_DEVICE_ID = 'PLANTIQ-SIM-001'
$env:SIMULATOR_DEVICE_TOKEN = ([PSCredential]::new('virtual-device', (Read-Host 'Device token' -AsSecureString))).GetNetworkCredential().Password
.\.venv\Scripts\python.exe -m simulator list-scenarios
.\.venv\Scripts\python.exe -m simulator run --scenario normal --interval 3 --count 10
.\.venv\Scripts\python.exe -m simulator run --scenario drying --interval 3 --count 6
Remove-Item Env:SIMULATOR_DEVICE_TOKEN
```

Gunakan identifier perangkat yang benar-benar terdaftar dan Ctrl+C untuk menghentikan run. Default origin adalah `http://127.0.0.1:8000`. Pilihan CLI, dry-run, dan profil fault terdokumentasi di [panduan simulator](simulator/README.md).

## Roadmap ringkas

| Phase | Fokus |
|---|---|
| 00 | Foundation |
| 01–02 | Backend, SQLite dan autentikasi; Virtual ESP32 dan simulasi sensor |
| 03–05 | Web, threshold, Prediction Simulator dan notification engine |
| 06–08 | Telegram, Android native dan checkpoint software |
| 09–10 | BOM dan perangkat fisik, wiring, kalibrasi dan Arduino C++ |
| 11–12 | Dataset riil dan Random Forest +30 menit |
| 13–14 | Integrasi perangkat, deployment, pengujian akhir dan presentasi |

SIMULASI mengikuti Virtual ESP32 → Sensor Simulator → FastAPI → SQLite simulasi → Prediction Simulator → engine peringatan → web, APK, Telegram. REAL mengikuti ESP32 fisik → firmware → FastAPI → SQLite riil → Random Forest → engine dan kanal yang sama. Backend menetapkan mode, mengisolasi storage dan credential, serta menyajikan satu kontrak data ke seluruh kanal.

## Desain dan direktori

- Website memakai [PlantIQ_Obsidian_Champagne(2).html](prototypes/PlantIQ_Obsidian_Champagne%282%29.html) sebagai referensi frozen. Implementasi Phase 03 ada di `apps/web`.
- Android memakai [PlantIQ_APK_Prototype(2).html](prototypes/PlantIQ_APK_Prototype%282%29.html) sebagai referensi frozen. Implementasi native Phase 07 ada di `apps/mobile`.
- API dan migrasi ada di `apps/backend`. Virtual ESP32 ada di `simulator`. Rencana lanjutan dan placeholder ada di `firmware`, `data`, `ml`, dan `models`. Foundation checks tersedia di `scripts` dan `tests`.

## Dokumen utama

- [Spesifikasi final](docs/FINAL_SPEC.md), [roadmap 00–14](docs/ROADMAP.md) dan [pemetaan phase](docs/PHASE_MIGRATION.md).
- [API](docs/API_CONTRACT.md), [simulasi](docs/SIMULATION_PLAN.md), [UI/UX](docs/UI_UX.md) dan [security](SECURITY.md).
- [Wiring](docs/HARDWARE_WIRING.md), [dataset](docs/DATASET.md), [AI](docs/AI_PLAN.md), [deployment](docs/DEPLOYMENT.md) dan [referensi](docs/REFERENCES.md).
- [Acceptance](docs/ACCEPTANCE.md), [strategi tes](docs/TESTING_STRATEGY.md), [checklist](TASKS.md), [progress](PROGRESS.md) dan [changelog](CHANGELOG.md).

## Telegram

Phase 06 menyediakan pairing akun, perintah bot, dan notifikasi melalui worker lokal. Telegram dinonaktifkan secara default. Jalankan migrasi 0004, lalu gunakan `.\.venv\Scripts\python.exe -m plantiq_api.manage telegram` setelah environment worker dikonfigurasi. Tes mock menjalankan browser, backend dan simulator lokal dengan inbox Telegram sintetis. Live membutuhkan token BotFather lokal, chat uji pribadi yang diizinkan, dan opt-in eksplisit untuk data SIMULASI. [Setup Windows dan troubleshooting](docs/TELEGRAM_SETUP.md) · [Arsitektur](docs/TELEGRAM_ARCHITECTURE.md)
