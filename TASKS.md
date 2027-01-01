# TASKS.md — PlantIQ

`[x]` berarti pekerjaan atau bukti berlabel sudah tersedia dalam scope yang disebutkan. `[ ]` menandai pekerjaan atau penerimaan yang tertunda. Status gate formal mengikuti PROGRESS.md.

## Phase 00 — Project Foundation

- [x] Spesifikasi dan roadmap Phase 00–14 diterbitkan di paket awal.
- [x] Dua prototype pilihan asli dengan manifest SHA-256.
- [x] Struktur monorepo sederhana, aturan Git dan environment example.
- [x] Skeleton FastAPI health endpoint dan preview server.
- [x] Validator foundation dan automated tests.
- [x] Gate formal Phase 00 diterima. Bukti Windows dan regresi tersedia di [PROGRESS.md](PROGRESS.md).
- [x] Pengguna menyetujui dimulainya Phase 01.

## Phase 01–14 — checklist implementasi

- [x] 01 Backend, Database & Authentication — FastAPI, SQLite/migrasi, login, perangkat, ingest, history dan isolasi mode.
- [x] 02 Virtual ESP32 & Sensor Simulator — Registrasi virtual, empat sensor, katalog skenario, interval, retry/reconnect.
- [x] 03 Website Development — Web sesuai prototype, chart, history, CSV, status perangkat dan layout responsif.
- [x] 04 Threshold & Device Settings — Identitas, threshold empat parameter, toggle lingkungan, config version.
- [x] 05 Prediction Simulator & Notification Engine — Provider simulasi, warning, outbox, verifikasi siram dan recovery.
- [ ] 06 Telegram Bot Integration — Implementasi dan acceptance lokal lulus. Acceptance live masih pending.
- [ ] 07 Native Android Development — IN PROGRESS. Lima tab, secure session, API mobile dan transport tersedia. [Laporan Phase 07](docs/reports/PHASE_07_ACCEPTANCE_REPORT.md).
- [ ] 07A Migrasi Dua Sensor & Kelanjutan Android — verifikasi source, artefak, regresi dan acceptance perangkat. [Laporan Phase 07A](docs/reports/PHASE_07A_ACCEPTANCE_REPORT.md).
- [ ] 08 Software Integration & Acceptance — IN PROGRESS. Regresi, audit dependensi dan integrasi lokal tercatat. Gate Android fisik, live dan butir runtime tersisa belum ditutup. [Laporan Phase 08](docs/reports/PHASE_08_ACCEPTANCE_REPORT.md).
- [ ] 08A DHT22 Migration, Performance & Android Readiness — IN PROGRESS. Migrasi rencana sensor, benchmark, APK ARM64 dan acceptance yang tertunda.
- [ ] 09 Hardware Preparation — BOM, modul/pin aktual, divider, alat ukur dan persiapan cabai.
- [ ] 10 Wiring, Calibration & Firmware — Wiring, sensor, dua titik, ADC, NTP, HTTPS dan ingest REAL.
- [ ] 11 Real Dataset Collection — Audit publik, data primer REAL, provenance, log siram dan kualitas.
- [ ] 12 Random Forest Training & Real AI Integration — Target +30, split kronologis, baseline, RF, evaluasi, artefak dan inference.
- [ ] 13 Real Device Integration & Deployment — Hosting/domain/TLS, ESP32, integrasi model, backup/restore dan bukti produksi.
- [ ] 14 Final Testing, Documentation & Presentation — Audit final, laporan, diagram, screenshot, video dan presentasi.

## Gate Phase 01

- [x] Migrasi 0001, validasi mode SIMULATION/REAL, 40 tes dan smoke HTTP runtime lulus.
- [x] [Matriks 164 ID](docs/ACCEPTANCE.md#hasil-acceptance-phase-01) dan bukti regresi dicatat.
- [x] Pengguna menyetujui dimulainya Phase 02.

## Gate Phase 02

- [x] Simulator, autentikasi preflight, 26 skenario dan retry idempotent.
- [x] Uji HTTP CLI, jumlah reading unik, timeout setelah commit, offline/reconnect, Ctrl+C dan restart.
- [x] [Matriks 150 ID](docs/ACCEPTANCE.md#hasil-acceptance-phase-02), 63 tes, validator dan kedua prototype lulus.
- [x] Pengguna meminta implementasi Phase 03.

## Gate Phase 03

- [x] Login, monitor empat parameter, pemilihan tanaman/perangkat, filter, pagination, grafik dan ekspor halaman aktif.
- [x] CLI simulator → Uvicorn → SQLite sementara → Chrome, kegagalan jaringan, akses owner, expiry serta pencabutan sesi.
- [x] Lima pasangan screenshot dan [matriks 187 ID](docs/ACCEPTANCE.md#hasil-acceptance-phase-03).
- [x] Pengguna meminta implementasi Phase 04.

## Gate Phase 04

- [x] Migrasi versi 0002 dengan backfill tanaman lama dan konfigurasi otomatis untuk tanaman baru.
- [x] GET, PUT, reset, otorisasi, konflik, evaluasi latest dan isolasi mode.
- [x] Website menyimpan konfigurasi dan nama, dengan bukti login ulang, dua sesi, restart, dan lima viewport.
- [x] [Matriks 211 ID dan 84 tes](docs/ACCEPTANCE.md#hasil-acceptance-phase-04).
- [x] Pengguna meminta implementasi Phase 05.

## Gate Phase 05

- [x] Migrasi 0003, provider deterministik +30 menit, rekomendasi, episode dan riwayat, serta outbox rencana.
- [x] Log siram idempotent dan verifikasi berbasis sampel baru. Recovery, still-low, pending saat stale/invalid, dan persistensi restart diuji.
- [x] Integrasi website dan bukti lima viewport. [Matriks 232 ID](docs/ACCEPTANCE.md#hasil-acceptance-phase-05)
- [x] Pengguna meminta implementasi Phase 06.

## Gate Phase 06

- [x] Migrasi 0004, pairing, preferensi, command chat pribadi, konfirmasi siram dan cabut binding.
- [x] Outbox Telegram, lease, retry, status UNCERTAIN dan kebijakan backlog dengan transport mock.
- [x] Regresi Phase 00–05, alur Chrome/Uvicorn/simulator dan screenshot responsif.
- [ ] Verifikasi Telegram live pada bot dan chat uji milik pengguna. [Laporan 202 kriteria](docs/reports/PHASE_06_ACCEPTANCE_REPORT.md)

## Revisi dokumentasi software-first

- [x] Roadmap, spesifikasi, kontrak, gate dan jalur simulasi/REAL diselaraskan.
- [x] Catat hasil regresi existing, integritas prototype dan status Git di PROGRESS.
