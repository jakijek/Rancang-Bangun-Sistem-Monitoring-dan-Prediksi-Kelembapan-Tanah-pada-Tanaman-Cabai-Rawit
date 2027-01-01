# PlantIQ — Roadmap software-first

Software dibangun dan diuji dengan Virtual ESP32 pada Phase 01–08. Phase 09–14 mencakup perangkat fisik, data primer, model terlatih, deployment, dan penutupan. Status mencatat hasil acceptance Phase 05. [Acceptance dan bukti](ACCEPTANCE.md) · [Pemetaan roadmap lama](PHASE_MIGRATION.md)

| Phase | Nama | Scope dan deliverable | ESP32/sensor fisik | Dependensi | Gate | Status |
|---|---|---|---|---|---|---|
| 00 | Project Foundation | Struktur, dokumentasi, environment, integritas prototype, health API, tes foundation | Tidak | Starter dan Python lokal | F00 | PASS |
| 01 | Backend, Database & Authentication | FastAPI, migrasi SQLite, autentikasi akun dan perangkat, CRUD tanaman/perangkat, API v1, ingest, history, isolasi mode, error dan logging | Tidak | Gate 00 dan persetujuan pengguna | P01 | PASS |
| 02 | Virtual ESP32 & Sensor Simulator | Perangkat virtual terdaftar, pengendali skenario, interval, timeout, retry, duplicate/invalid dan status perangkat. Kontrak aktif tiga parameter sejak 07A | Tidak | 01 | P02 | PASS |
| 03 | Website Development | Web sesuai prototype, login, ringkasan, Chart.js, history, pagination, CSV, status, penyiraman dan setelan. Panel prediksi dan penyiraman aktif pada Phase 05 | Tidak | 01 dan 02 | P03 | PASS |
| 04 | Threshold & Device Settings | Konfigurasi tanah dan batas lingkungan independen, identitas tanaman/perangkat, versi pengaturan dan sinkronisasi | Tidak | 01 dan 03 | P04 | PASS |
| 05 | Prediction Simulator & Notification Engine | Provider simulasi +30 menit, rekomendasi, pusat notifikasi, peringatan, pencatatan siram, verifikasi, recovery dan outbox | Tidak | 02–04 | P05 | PASS |
| 06 | Telegram Bot Integration | Pairing, perintah, worker pengiriman warning/recovery, retry, transport mock, pengujian chat jika disetujui | Tidak | 05 dan chat/bot uji untuk live delivery | P06 | IMPLEMENTED — LIVE TELEGRAM ACCEPTANCE PENDING |
| 07 | Native Android Development | React Native + Expo, lima tab, API, SecureStore, verifikasi siram, APK internal, push Expo/FCM jika dikonfigurasi | Tidak. HP Android untuk bukti instalasi dan UX | 03–06, Android nyata untuk gate APK, konfigurasi dan izin untuk push | P07 | IN PROGRESS |
| 07A | Two-Sensor Migration & Native Android Continuation | Migrasi tiga parameter aktif dan regresi integrasi, dengan data historis terjaga | Tidak | Checkpoint Phase 07 | P07A | IN PROGRESS |
| 08 | Software Integration & Acceptance | Uji end-to-end Virtual ESP32 hingga web, APK, dan Telegram, hasil per kanal serta checkpoint software | Tidak. HP Android dan layanan sesuai gate | 01–07A, environment simulasi dan prasyarat live sesuai acceptance | P08 | IN PROGRESS |
| 08A | DHT22 Migration, Performance & Android Readiness | Subphase 08 untuk migrasi rencana sensor, optimasi terukur, persiapan APK ARM64 dan penutupan acceptance tertunda | Sensor belum diuji. HP Android untuk acceptance fisik | Checkpoint Phase 08 | P08A | IN PROGRESS |
| 09 | Hardware Preparation | BOM, biaya, modul dan pin fisik, divider, alat ukur, pot/media, inspeksi sebelum daya | Ya | Checkpoint software 08 dan persetujuan pembelian bila diperlukan | P09 | NOT RUN |
| 10 | Wiring, Calibration & Firmware | Wiring dan pengukuran, kalibrasi dua titik, Arduino C++, NTP, HTTPS, retry, ingest REAL | Ya | 09, kontrak 01 dan backend uji REAL | P10 | NOT RUN |
| 11 | Real Dataset Collection | Audit sumber/lisensi publik, pengukuran cabai rawit primer, log siram, raw immutable, laporan kualitas | Ya untuk koleksi primer | 10 dan ingest stabil. Audit publik dapat dipersiapkan dalam scope 11 | P11 | NOT RUN |
| 12 | Random Forest Training & Real AI Integration | Preprocessing, lag, label +30 menit, split kronologis, baseline, MAE/RMSE/R², artefak trusted dan provider riil | Data fisik dari 11 | 11 dan data riil memadai, interface dari 05 | P12 | NOT RUN |
| 13 | Real Device Integration & Deployment | Perangkat, backend mode REAL, model, web, APK, bot, hosting, domain, DNS, HTTPS, backup/restore dan uji produksi | Ya | 10–12, hosting dan akses/izin yang disetujui | P13 | NOT RUN |
| 14 | Final Testing, Documentation & Presentation | Audit sistem, wiring aktual, evaluasi AI, laporan, diagram, screenshot, video dan slide | Ya | 13 dan bukti sesuai gate | P14 | NOT RUN |

Riwayat gate foundation dan hasil Phase 01–02 tercatat di [PROGRESS.md](../PROGRESS.md).

## Milestone dan timeline indikatif

| Waktu relatif setelah Phase 00 dan otorisasi mulai | Milestone |
|---|---|
| Minggu 1–2 | 01–02. API, SQLite, autentikasi dan simulasi dapat diuji lokal |
| Minggu 3–4 | 03–05. Web, konfigurasi terpusat, prediksi simulasi dan verifikasi |
| Minggu 5–7 | 06–08. Telegram, Android native, regresi dan checkpoint software |
| Minggu 8–9 | 09–10. Persiapan, wiring, kalibrasi dan ingest perangkat nyata |
| Minggu 10–14 | 11. Target koleksi primer 21–30 hari bila memungkinkan. Kualitas menentukan kelanjutan |
| Minggu 15–17 | 12–14. Evaluasi AI, integrasi produksi, dokumentasi dan presentasi |

Estimasi bergantung pada jadwal kuliah, persetujuan, perangkat, layanan, dan kecukupan data. Phase 08 menyimpan laporan hasil software dan status terpisah untuk instalasi APK, live Telegram, serta push. Kesiapan integrasi hardware memerlukan gate software wajib PASS. Klaim kelulusan phase mengikuti aturan gate wajib dan bersyarat di [ACCEPTANCE.md](ACCEPTANCE.md). Setiap phase berhenti di gate sampai pengguna menyetujui kelanjutan.
