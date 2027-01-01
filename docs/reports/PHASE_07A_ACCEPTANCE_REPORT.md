# PlantIQ Phase 07A — Final Implementation Report

## 1. Overall Status

**IN PROGRESS.** Migrasi dua sensor dan build Android debug tersedia. Gate lintas kanal, acceptance visual menyeluruh dan pengiriman live masih terbuka.

## 2. Previous Checkpoint Audit

HEAD awal dan akhir `e63c666` pada `main`. Staging kosong. Source Expo, native prebuild lokal, bukti Phase 07, dan perubahan working tree dipertahankan. Baseline Chrome Phase 03 dan 06 pernah gagal. Phase 03 lulus setelah tes browser menunggu permintaan yang hendak diperiksa. Phase 06 lulus pada pengulangan mock. [Audit sebelum perubahan](PHASE_07A_CHECKPOINT_AUDIT.md)

## 3. Two-Sensor Migration

ESP32 DevKit V1 30 Pin Type-C CP2102, Capacitive Soil Moisture V1.2 3,3 V dan GY-SHT31-D menjadi konfigurasi fisik yang direncanakan. Tiga parameter aktif ialah indeks tanah, suhu dan RH. Backend menerima payload lama dengan lux untuk kompatibilitas. Simulator, threshold aktif, notifikasi baru, ekspor dan status Telegram menggunakan tiga parameter. Prediction Simulator v2 menggunakan indeks tanah, tren, selisih waktu, suhu dan RH, dengan horizon +30 menit. Prediksi v1 tersimpan tetap dapat dibaca. Dataset dan Random Forest REAL tetap pada Phase 11–12. [Kontrak migrasi](../TWO_SENSOR_MIGRATION.md) · [Dataset](../DATASET.md)

## 4. Database Integrity

Migrasi `0006_two_sensor.sql` diuji pada database baru, snapshot SQLite 0001 yang dibuka read-only, dan fixture 0005 berisi nilai lux 733. Pada snapshot 0001, hitungan sebelum/sesudah adalah `database_identity` 1/1, serta `auth_sessions`, `devices`, `login_limits`, `plants`, `sensor_readings` dan `users` masing-masing 0/0. Fixture 0005 mempertahankan ID pembacaan dan foreign key prediksi serta instalasi Android dari sesi login lama. API tetap menyediakan prediksi v1, menyimpan pembacaan baru tanpa lux sebagai NULL dan menerima retry sebagai replay. Startup migrasi berulang lulus. `foreign_key_check` mengembalikan 0 pelanggaran dan `integrity_check` mengembalikan `ok`. SHA-256 database pengguna tetap `1575e79fc988fdc80fa54525daca649f5814958f8f49ea9225a1012f7f639ef6`. Migrasi dijalankan pada salinan terisolasi.

## 5. Website Changes

Enam file produksi berubah untuk menghapus ketergantungan lux dan menyesuaikan grid. Empat file tes disesuaikan. Lima belas file identik. Dashboard, data, prediksi, penyiraman, Telegram dan pengaturan diperiksa lewat Chrome. Screenshot dashboard tersedia pada 1440×900, 768×1024, dan 390×844. Grid mengikuti tiga metrik, sementara navigasi dan gaya visual dipertahankan. [Daftar 25 file, alasan dan hash sebelum/sesudah](../evidence/phase07a/website-integrity.md)

## 6. Android Implementation

APK React Native + Expo menjalankan login ke backend lokal, Beranda, Data, Prediksi, Bot dan Setelan pada emulator Android 16 API 36 Pixel 5. Beranda menampilkan tiga parameter dan label SIMULASI. Layar Data, ekspor CSV, halaman prediksi, tindakan siram, notifikasi akun, Telegram, dan editor ambang memakai API pada scope akun. Status tiap alur runtime ada di matriks. [Bukti visual](PHASE_07A_VISUAL_REPORT.md)

## 7. APK Build

| Item | Hasil |
| --- | --- |
| Format | APK debug development client, x86_64 |
| Application ID | `com.plantiq.app` |
| Versi | `0.7.0` (7), min SDK 24, target SDK 36 |
| File | `apps/mobile/android/app/build/outputs/apk/debug/app-debug.apk` |
| Ukuran | 65.622.226 byte |
| SHA-256 | `4c1baf598cea9cf9046fb536ab4604cfebf51269d664516af59ba73a5efbbeb3` |
| Gradle | `:app:assembleDebug -PreactNativeArchitectures=x86_64 -Pandroid.builder.sdkDownload=false`, dengan init script toolchain workstation di panduan |
| Instalasi | `adb install -r` berhasil pada Pixel 5 API 36 |
| Startup | Dev client tersambung Metro, membuka aplikasi PlantIQ, login dan memuat data dari API |
| Metro | Diperlukan untuk menjalankan JavaScript Phase 07A. APK native memiliki SHA yang sama dengan build Phase 07 karena source JavaScript dilayani Metro. |

[Panduan build dan konfigurasi JDK/NDK](../ANDROID_SETUP.md) · [Bukti SHA-256](../evidence/phase07a/android-debug.sha256)

## 8. External Integration

Telegram mock berjalan dengan binding, perintah, outbox, kegagalan transport dan retry melalui Chrome/backend/simulator. Pengulangan terakhir mencatat 11 entri pengiriman dengan status DELIVERED, FAILED dan PENDING sesuai fixture. Android mock memverifikasi instalasi terautentikasi, worker, retry, receipt provider, revokasi dan isolasi akun. Notifikasi lokal muncul di notification shade sebagai PlantIQ · UJI LOKAL. Telegram live, push Expo/FCM dan penerimaan pada perangkat fisik berstatus BLOCKED.

## 9. Acceptance Test Summary

Matriks rinci memuat 321 kriteria A–R. Hasil 279 PASS, 0 FAIL, 16 BLOCKED dan 26 NOT RUN. Regresi Python 106 PASS, unit web Node 9 PASS, unit Android 7 PASS, Chrome Phase 03–06 5 PASS, serta typecheck, lint, Expo export, Gradle, instalasi dan pemeriksaan hash prototype PASS. [Matriks Phase 07A](PHASE_07A_ACCEPTANCE_MATRIX.md)

## 10. Full E2E Results

| Skenario | Bukti aktual / batas |
| --- | --- |
| 01 Startup | Uvicorn, database terisolasi, Virtual ESP32, Chrome dan APK debug berjalan. |
| 02 Normal | Simulator dan Chrome menampilkan normal. API memverifikasi fixture normal 42→38 dan 45→40. Kombinasi 45→40 lintas klien belum dijalankan. |
| 03 Early warning | Chrome dan mock memberi satu episode. API memverifikasi 34→26. APK memuat prediksi 26% dengan pembacaan 33% dari fixture runtime yang berbeda. |
| 04 Eskalasi | Chrome dan Telegram mock menguji eskalasi tanpa duplikat. API memverifikasi 25→22. Satu jejak tersinkron untuk nilai itu pada ketiga klien belum direkam. |
| 05 Siram dari APK | Batalkan dari dialog, lalu konfirmasi untuk menyimpan satu log ANDROID. Status PENDING terlihat pada emulator dan backend. Pembacaan baru Virtual ESP32 menghasilkan VERIFIED_RECOVERED dan hasilnya muncul di APK dan Chrome. APK juga menampilkan log PENDING yang dibuat melalui website. |
| 06 Masih rendah | API, Chrome dan Telegram mock menyimpan hasil still-low tanpa recovery. |
| 07 Sinkronisasi threshold | Website menyimpan 32%, APK membaca 32% dan menyimpan 33%, website membaca 33%. Chrome Phase 04 menguji penolakan konflik versi. |
| 08 Suhu dan RH | Chrome/Uvicorn memverifikasi skenario tinggi/rendah untuk tiap parameter, tanpa episode lux. |
| 09 Offline/reconnect | Simulator HTTP dan Chrome memverifikasi mode perangkat, data lama, pemulihan dan retry. |
| 10 Legacy | Fixture SQLite berisi lux tetap terbaca. Payload baru tanpa lux diterima dan prediksi lama tetap dapat diakses. |
| 11 Kegagalan kanal | Telegram dan Android mock memverifikasi retry, status kegagalan serta pemisahan kanal. |
| 12 Isolasi akun | Uji API memverifikasi pemilik tanaman/perangkat, notifikasi, Telegram dan instalasi. |
| 13 Restart | Uji backend dan browser memverifikasi data persisten dan tidak ada spam alert. |
| 14 Visual/integritas | Tiga viewport browser dan tiga viewport Android direkam. Kedua prototype dan manifest identik. |

## 11. Native Visual Evidence

[Perbandingan native dan bukti screenshot](PHASE_07A_VISUAL_REPORT.md)

## 12. Security Audit

Akses akun dan perangkat dibatasi oleh otorisasi backend. SecureStore menyimpan sesi Android. Build debug memakai HTTP loopback dan Metro. `npm audit --omit=dev` melaporkan 4 high dan 18 moderate, dengan paket high `css-select`, `domutils`, `image-size` dan `tar`. Temuan belum remediasi. Matriks memisahkan otorisasi mock dari bukti pengiriman live.

## 13. Prototype Integrity

| File | SHA-256 expected = before = after | Hasil |
| --- | --- | --- |
| `PlantIQ_Obsidian_Champagne(2).html` | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` | MATCH |
| `PlantIQ_APK_Prototype(2).html` | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` | MATCH |
| `manifest.json` | `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d` | MATCH |

## 14. Files Changed

- API dan database. `apps/backend/plantiq_api/{android_push,database,decisions,prediction,schemas,telegram_bot,telegram_delivery,telemetry,thresholds,threshold_schemas}.py`, `apps/backend/plantiq_api/routers/v1.py`, `apps/backend/migrations/0006_two_sensor.sql` dan panduan backend.
- Virtual ESP32. `simulator/{api_client,generator,scenarios}.py` dan `simulator/README.md`.
- Website. CSS `reference.css`, JavaScript `api.js`, `chart.js`, `data.js`, `settings.js`, `view.js`, serta `browser.py`, `browser_phase04.py`, `browser_phase05.py`, dan `logic.test.js` pada direktori tes.
- Android. `src/api.ts`, `src/domain.ts`, screen pengaturan dan notifikasi dalam `apps/mobile`, beserta panduan Android.
- Tes Python. `tests/test_phase07a_two_sensor.py`, tes Phase 01/04/05/06 yang terpengaruh, tes core/runtime simulator dan helper proxy timeout.
- Dokumentasi. `AGENTS.md`, `README.md`, `TASKS.md`, `PROGRESS.md`, `CHANGELOG.md`, kontrak aktif di `docs/`, laporan dan bukti Phase 07A. Working tree juga masih memuat perubahan Phase 07 yang sudah ada saat audit.

## 15. How to Run

Jalankan dari root dalam PowerShell. Provision akun, tanaman, perangkat Virtual ESP32 dan token sebelum memakai simulator. Lihat README untuk provisioning.

```powershell
$env:APP_MODE = 'SIMULATION'
$env:APP_ENV = 'development'
$env:PYTHONPATH = 'apps/backend'
$env:DATABASE_URL = 'sqlite:///./data/simulation/phase07a-test.sqlite3'
.\.venv\Scripts\python.exe -m plantiq_api.manage migrate
.\.venv\Scripts\python.exe -m plantiq_api.manage serve
```

Buka `http://127.0.0.1:8000/app/`. Pada terminal simulator, set `SIMULATOR_DEVICE_ID` dan `SIMULATOR_DEVICE_TOKEN` dari provisioning lokal, lalu jalankan skenario uji berikut.

```powershell
.\.venv\Scripts\python.exe -m simulator run --scenario normal --interval 3 --count 5
```

## 16. How to Install APK

Dari root, pasang pada emulator x86_64 yang tampil dalam `adb devices -l`. Arahkan Metro ke backend yang sudah berjalan pada host.

```powershell
$adb = "$env:LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
$serial = 'emulator-5554'
& $adb -s $serial install -r apps/mobile/android/app/build/outputs/apk/debug/app-debug.apk
& $adb -s $serial reverse tcp:8081 tcp:8081
Set-Location apps/mobile
$env:EXPO_PUBLIC_API_BASE_URL = 'http://10.0.2.2:8000'
npm start -- --localhost
```

Buka URL development client `http://127.0.0.1:8081` dari PlantIQ pada emulator.

## 17. Outstanding Blockers

Acceptance live memerlukan bot dan chat yang diotorisasi, proyek Expo/FCM serta perangkat Android uji. Build yang dibuktikan adalah x86_64 debug. Matriks merinci skenario emulator dan lintas klien yang masih membutuhkan bukti.

## 18. Readiness for Phase 08

**NOT READY.** Bukti migrasi, build dan regresi utama tersedia. Gate Phase 07A masih memiliki butir lokal dan eksternal yang terbuka. Phase 08 belum dimulai.

