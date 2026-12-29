# Migrasi roadmap PlantIQ

Pengguna mengubah urutan pengerjaan karena hardware belum dibeli. Backend dan klien dapat dibangun dari kontrak yang sama menggunakan Virtual ESP32 serta data yang terisolasi. Integrasi perangkat, dataset dan evaluasi model riil dilaksanakan setelah checkpoint software.

| Phase lama (historis) | Domain | Phase resmi |
|---|---|---|
| 00 | Project Foundation | 00 Project Foundation |
| 01 | Hardware preparation | 09 Hardware Preparation |
| 02 | Wiring/testing | 10 Wiring, Calibration & Firmware |
| 03 | Calibration/firmware | 10 Wiring, Calibration & Firmware |
| 04 | API/database | 01 Backend, Database & Authentication |
| 05 | Dataset collection | 11 Real Dataset Collection |
| 06 | Website | 03 Website Development |
| 07 | Threshold management | 04 Threshold & Device Settings |
| 08 | AI development | 05 Prediction Simulator untuk uji software; 12 Random Forest Training & Real AI Integration |
| 09 | Recommendation/notification | 05 Prediction Simulator & Notification Engine |
| 10 | Telegram | 06 Telegram Bot Integration |
| 11 | Android | 07 Native Android Development |
| 12 | Integration | 08 Software Integration & Simulation Acceptance dan 13 Real Device Integration & Deployment |
| 13 | Deployment/final testing | 13 Real Device Integration & Deployment dan 14 Final Testing, Documentation & Presentation |
| 14 | Dokumentasi dan presentasi | 14 Final Testing, Documentation & Presentation |
| — | Virtual ESP32 dan kendali skenario | 02 Virtual ESP32 & Sensor Simulator |

Nomor pada kolom lama hanya berlaku untuk catatan historis. Gunakan pasangan nomor + judul baru saat menulis instruksi atau acceptance. Pertahankan hasil tes historis pada environment dan scope asal. Penambahan dokumen dan bukti regresi revisi tidak mengubah kelulusan phase sebelumnya.

Sebelum revisi, Phase 00 berstatus starter ready dan acceptance formal Windows target belum dilakukan. Sesudah revisi, status formal masih menunggu penerimaan. [PROGRESS.md](../PROGRESS.md) mencatat bukti baru dan hasil paket lama. Phase 01–14 tetap NOT RUN. Mulai 01 hanya setelah gate formal Phase 00 diterima dan pengguna memberi persetujuan.

## Dokumen terdampak

- Root `AGENTS.md`, `README.md`, `PROMPT.md`, `TASKS.md`, `PROGRESS.md`, `CHANGELOG.md`, `SECURITY.md`, dan `.env.example`.
- Dokumen aktif `ROADMAP.md`, `ACCEPTANCE.md`, `FINAL_SPEC.md`, `API_CONTRACT.md`, `DATASET.md`, `AI_PLAN.md`, `UI_UX.md`, `HARDWARE_WIRING.md`, dan `DEPLOYMENT.md`.
- Rencana baru `SIMULATION_PLAN.md`, `TESTING_STRATEGY.md`, dan dokumen migrasi ini.
- README di `apps/backend`, `apps/web`, `apps/mobile`, `firmware`, `ml`, `data/raw`, `data/public`, `data/processed`, `models`, dan `prototypes`.
