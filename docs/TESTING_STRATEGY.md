# Strategi pengujian PlantIQ

Phase 08 menjalankan runner PowerShell dalam mode `Fast`, `Full`, `Native` atau `Security`. Mode Full menjalankan regresi lokal dan browser dengan database dan akun uji. Mode Native memerlukan serial dan path APK eksplisit. Mode Security menerima path pip-audit dari environment terpisah. Acceptance live dijalankan tersendiri dengan otorisasi recipient. [Panduan demo](SOFTWARE_DEMO_GUIDE.md) · [Matriks](reports/PHASE_08_ACCEPTANCE_MATRIX.md)

Phase 07A menambah fixture migrasi SQLite, ingest tanpa lux dan regresi cache lama. Tes historis menjadi baseline sebelum migrasi. Matriks Phase 07A memisahkan API, emulator, mock dan live.

## Android Phase 07

Jalankan `npm test` dan `npm run typecheck` di `apps/mobile`. `tests/test_phase07_mobile.py` menguji migrasi 0004 → 0005, pemasangan token, read receipt per akun, verifikasi dan provenance siram, serta worker dengan mock dan HTTPX fixture. Jalankan regresi Phase 00–06 dan cek SHA-256 website serta prototype setelah pengujian. Bukti build, pemasangan, visual, notifikasi lokal dan remote dicatat terpisah. [Laporan Phase 07](reports/PHASE_07_ACCEPTANCE_REPORT.md)

## Telegram Phase 06

`tests/test_phase06_telegram.py` menguji kode single-use dan rate limit, kepemilikan, 64-bit ID, callback, pengulangan update, verifikasi siram, HTTPX mock, penguncian poller, retry, lease, dan migrasi 0003 → 0004. Browser `apps/web/tests/browser_phase06.py` menjalankan SQLite dan Uvicorn nyata dengan Virtual ESP32, worker serta adapter Telegram mock. Gunakan `PLANTIQ_WEB_EVIDENCE` untuk screenshot; bidang kode pairing dimask. Acceptance live dilakukan terpisah dengan bot dan chat pribadi yang diizinkan. [Setup dan verifikasi live](TELEGRAM_SETUP.md) · [Laporan penerimaan](reports/PHASE_06_ACCEPTANCE_REPORT.md)

## Prediksi dan verifikasi Phase 05

`tests/test_phase05_decisions.py` menggunakan SQLite disposable untuk upgrade 0002, batas soil/range, rollback savepoint, stale, pengiriman ganda, preferensi, concurrency, isolasi mode serta ownership. `apps/web/tests/browser_phase05.py` menjalankan browser dengan Uvicorn dan CLI simulator. Pengujian meliputi forecast, pending, backlog, recovery, still-low, gangguan simpan, reload, restart dan outbox. Variabel `PLANTIQ_WEB_EVIDENCE` opsional menyimpan screenshot. Jalankan bersama semua regresi Phase 00–04.

## Threshold dan device settings Phase 04

`tests/test_phase04_thresholds.py` menaikkan SQLite fixture dari 0001 ke 0002, membandingkan data lama, serta menguji tipe/range, batas inklusif, mode, rollback dan dua penulis yang memakai versi sama. `apps/web/tests/browser_phase04.py` menjalankan dua konteks Chrome, FastAPI loopback, SQLite sementara dan simulator, termasuk konflik, reset, restart, download CSV dan lima ukuran layar. Jalankan juga semua suite Phase 00–03. `PLANTIQ_WEB_EVIDENCE` menyimpan screenshot perbandingan Pengaturan.

## Website Phase 03

Jalankan validator foundation, discovery Python dan Node test runner dari root. `tests/test_phase03_web_api.py` menguji mount aset dan batas akses owner/perangkat. `apps/web/tests/logic.test.js` mencakup pemformatan, null/nol, sumber, kontrak history, CSV, kegagalan jaringan dan pembatalan polling.

Untuk runtime, jalankan `.\.venv\Scripts\python.exe -B apps/web/tests/browser.py` setelah memasang dependency uji pada venv. Tes membuat server Uvicorn loopback dan database baru di direktori sementara, memprovisi akun lewat CLI, mengirim skenario lewat simulator dan membandingkan UI/CSV dengan API. Fixture REAL tersendiri menguji label, RH nol dan expiry. Kegagalan jaringan dibatasi pada request halaman Chrome. Opsi penyimpanan bukti visual dan prasyarat browser dijelaskan di [panduan web](../apps/web/README.md).

| Lapisan | Phase | Metode dan bukti |
|---|---|---|
| Foundation | 00 | Validator, unittest, Uvicorn loopback dan preview HTTP; cocokkan status/payload dan SHA-256. Review visual kedua prototype bersifat opsional. |
| Unit | 01–05, 12 | Fungsi/payload, zero/null/invalid, threshold equality dan angka non-finite, provider, state machine, split temporal. Simpan kasus dan output test runner. |
| API contract | 01–08, 12–13 | Jalankan API nyata lokal untuk ingest, versioning, pagination/filters, UTC, idempotency, error dan respons unavailable. Cocokkan request/response yang sudah diredaksi. |
| Database migration | 01, 08, 13 | Migrasi DB kosong dan DB fixture versi sebelumnya jika ada, rerun, cek indeks/constraint, integritas dan restart. Untuk produksi, backup konsisten dan restore pada instance terpisah. |
| Auth dan otorisasi | 01, 08, 13 | Gunakan akun berbeda dan credential uji per mode; uji login/logout, sesi expired, akses objek silang, device unauthorized dan revocation. Redaksi credential dari evidence. |
| Simulator dan integrasi | 02, 05, 08 | Phase 02 menguji generator seeded dan clock injeksi, plus CLI pada backend loopback nyata. Demo memakai waktu pengambilan aktual. Uji timeout sebelum/sesudah commit, duplicate, offline/stale/invalid dan korelasi sample ID melalui history. Outbox diuji mulai Phase 05. |
| Browser visual dan interaksi | 03–05, 08 | Bandingkan terhadap HTML frozen pada desktop dan mobile, simpan viewport/browser/screenshot. Uji login, keyboard, fokus, empty/loading/error/offline, grafik, filter, CSV, setelan dan alur siram. |
| Engine dan outbox | 05, 08 | Tabel transisi normal, early, low, pending, unknown/stale, hasil gagal dan recovered. Uji crossing threshold, reading setelah siram, forecast terkait, restart, dedup serta kanal disabled. Simpan state sebelum/sesudah serta event ID. |
| Telegram transport | 06, 08, 13 | Mock pairing, seluruh command, konfirmasi siram, authorization, retry/failure dan dedup. Dengan izin, gunakan bot/chat uji atau kanal produksi yang disetujui. Catat penerimaan aktual, timestamp dan ID event/masked chat. |
| Android runtime dan push | 07–08, 13 | Build APK, catat versi build dan OS/model HP, pasang dan jalankan pada Android nyata. Periksa navigasi/input, secure storage, sync, notification center dan offline. Jika dikonfigurasi, verifikasi izin serta push foreground/background dengan bukti penerimaan HP. Emulator dapat dipakai untuk iterasi. |
| Hardware dan firmware | 09–10, 13–14 | Audit BOM, foto pin/wiring, multimeter tanpa daya saat continuity, tegangan rail/sinyal saat uji, scan I2C, ADC1, sensor terpisah/gabungan, kalibrasi, Wi-Fi, TLS, NTP, reconnect dalam konfigurasi aktual. |
| Dataset integrity | 11–12 | Audit izin/lisensi, hash dan versi raw, sumber, unit, missing/duplicate/invalid, UTC, interval, kalibrasi, log siram, pasangan t+30 dan penolakan SIMULASI. |
| Evaluasi AI | 12, 14 | Reproduksi preprocessing dan split dengan gap, holdout final, baseline persistence, MAE/RMSE/R² aktual, schema order dan metadata; uji fallback forecast null dan kompatibilitas provider. |
| E2E simulasi dan produksi | 08, 13–14 | Satu skenario dari ingest sampai semua klien, sinkron threshold, alert, pending, hasil gagal dan recovery. Ulangi restart, offline/reconnect, dan isolasi mode. Bukti produksi memakai ESP32, model layak dan hosting yang disetujui. |
| Regresi | Setiap phase | Jalankan kembali suite foundation dan suite terdampak, verifikasi manifest dan dua hash, bandingkan kontrak/evidence sebelumnya. |

Simpan ID acceptance, waktu/zone, environment, versi, perintah, data atau seed uji, ekspektasi, hasil aktual dan lokasi artefak di PROGRESS atau laporan terkait. Laporkan jumlah PASS, FAIL, errors dan skip secara akurat. Gunakan data uji bertanda, DB disposable dan kanal terotorisasi. Catat setup yang hilang untuk setiap BLOCKED, perbaiki kegagalan dalam scope, lalu ulangi test yang relevan. NOT RUN menandai pemeriksaan yang belum dieksekusi. Simpan bukti yang terpisah untuk mock dan live, build dan pemasangan, fetch HTTP dan render visual, serta simulasi dan perangkat fisik. Aturan kelulusan dan ID rinci ada di [ACCEPTANCE.md](ACCEPTANCE.md).

## Menjalankan tes simulator Phase 02

```powershell
.\.venv\Scripts\python.exe scripts/check_foundation.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p 'test_simulator_*.py' -v
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tes unit memakai clock/sleep injeksi dan httpx MockTransport untuk status sementara, connection refused, timeout, rate limit, serta redaksi. Tes runtime menjalankan Uvicorn dan CLI sebagai proses, memprovisi perangkat melalui API owner, serta membaca riwayat untuk menghitung baris unik. Proxy loopback fixture menahan respons setelah backend menerima POST untuk menguji retry idempotent. Backend uji SIMULATION dan REAL masing-masing memakai SQLite sementara. Stop pengiriman untuk mengamati perubahan status melalui API, lalu ulangi sampai ONLINE. Visual browser dan hardware mengikuti gate phase berikutnya.
