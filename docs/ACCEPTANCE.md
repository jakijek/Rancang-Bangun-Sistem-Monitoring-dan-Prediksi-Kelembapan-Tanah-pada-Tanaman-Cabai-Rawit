# Acceptance gates PlantIQ

Phase 08 mencatat hasil terkini pada laporan dan matriks tersendiri. Gate dan laporan Phase 00–07A dipertahankan sebagai histori. [Laporan Phase 08](reports/PHASE_08_ACCEPTANCE_REPORT.md) · [Laporan Phase 07A](reports/PHASE_07A_ACCEPTANCE_REPORT.md)

Status tiap pemeriksaan memakai **PASS** bila bukti yang disyaratkan berhasil, **FAIL** bila pengujian tidak memenuhi kriteria, **BLOCKED** bila prasyarat tidak tersedia, dan **NOT RUN** bila belum dijalankan. Catat versi, perintah dan lokasi bukti di PROGRESS. Gate **M** wajib, **O** opsional, **C** memerlukan bukti nyata saat layanan masuk scope yang dikonfigurasi/disetujui. Bila prasyarat live belum tersedia, laporkan BLOCKED atau NOT RUN untuk butir tersebut beserta dampaknya. Semua gate M, serta C yang berlaku untuk scope rilis, harus PASS untuk menyatakan phase/rilis lulus. P06.06 dan P07.07 dapat tertunda sambil pekerjaan lokal diteruskan. Instalasi APK pada HP nyata (P07.01 dan P08.07) wajib untuk klaim gate Android/lintas platform PASS.

Bukti unit, integrasi, API, runtime, UI, hardware, dan produksi tercatat menurut jenisnya. Mock Telegram/push hanya menguji transport aplikasi, HTTP HTML hanya menguji penyajian file, simulasi hanya membuktikan alur software, dan build APK hanya membuktikan artefak build. Kualitas model dinilai pada holdout yang sah. Phase 01–08 dapat dikembangkan tanpa ESP32 fisik. Daftar ini mendefinisikan gate, dan hasil aktual berada di [PROGRESS.md](../PROGRESS.md).

## Phase 00 — Project Foundation

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| F00.1 | Audit | M | Periksa root, struktur, dokumen wajib dan file yang ada. Catat perubahan atau keterbatasan Git. |
| F00.2 | Audit | M | Jalankan validator dan cocokkan SHA-256 kedua prototype dengan manifest dan baseline. |
| F00.3 | Runtime | M | Catat interpreter usable, versi dependensi, instalasi di venv terisolasi dan hasil tanpa instalasi global. |
| F00.4 | Unit/integrasi | M | Jalankan seluruh tes existing dan laporkan gagal, error atau skip; tes wajib harus lulus. |
| F00.5 | Runtime/API | M | Jalankan Uvicorn pada loopback. GET /health HTTP 200 dengan project PlantIQ, status ok, phase 00, mode foundation. |
| F00.6 | Runtime | M | Jalankan preview terikat loopback. Kedua HTML memberi HTTP 200 dan hash respons cocok dengan file asli. |
| F00.7 | Audit | M | Perbarui TASKS, PROGRESS, CHANGELOG, catat status/ketiadaan Git serta tindakan terhadap repo. |
| F00.8 | UI | O | Jika browser tersedia, tampilkan kedua prototype dan simpan bukti viewport; catat bila belum diperiksa. |

## Phase 01 — Backend, Database & Authentication

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P01.01 | Runtime/API | M | Startup FastAPI, cek health yang kompatibel dan rute domain v1. |
| P01.02 | Integrasi | M | Migrasi DB kosong dan rerun; verifikasi versi schema, constraint, dan data tetap utuh sesudah restart. |
| P01.03 | Integrasi/API | M | Login valid berhasil, login invalid ditolak, logout/expiry efektif, endpoint protected mewajibkan autentikasi. |
| P01.04 | Integrasi/API | M | CRUD untuk akun pemilik dan uji akses objek akun berbeda untuk tanaman/perangkat. |
| P01.05 | Integrasi/API | M | Credential perangkat valid diterima; credential invalid, revoked atau scope salah ditolak. |
| P01.06 | Unit/API | M | Ingest payload benar dan tolak nilai/format salah; bedakan null dan nol serta simpan UTC. |
| P01.07 | Integrasi/API | M | Retry sample yang sama tetap satu baris; reuse sample ID dengan isi berbeda menghasilkan konflik. |
| P01.08 | Integrasi/API | M | History menggunakan filter waktu, pagination dan urutan yang stabil. |
| P01.09 | Integrasi | M | Jalankan instance SIMULASI dan REAL dengan DB dan token terpisah; uji write/read lintas mode dan inspeksi record. |
| P01.10 | Audit/integrasi | M | Periksa error contract dan log dengan credential uji; redaksi secret dan autentikasi password hash dibuktikan. |
| P01.11 | Unit/integrasi | M | Jalankan semua tes domain dan regresi yang relevan. |

## Phase 02 — Virtual ESP32 & Sensor Simulator

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P02.01 | Runtime/API | M | Daftarkan virtual device, start/stop tanpa hardware, kirim empat parameter melalui ingest nyata, cek record. |
| P02.02 | Unit/integrasi | M | Ulangi skenario normal, mengering/rendah, basah, suhu atas/bawah, RH/lux di luar batas. Bandingkan fixture/seed dengan hasil. |
| P02.03 | Integrasi/API | M | Uji duplicate, konflik dan payload invalid; simpan hanya invalid terstruktur sesuai kontrak, tanpa record duplikat. |
| P02.04 | Integrasi | M | Injeksi timeout, cek retry idempotent, offline, reconnect jaringan dan perangkat kembali online. |
| P02.05 | Runtime | M | Buktikan default 5 menit, interval dapat diubah dengan aman, clock demo terakselerasi dan waktu sampel konsisten. |
| P02.06 | Integrasi | M | Source SIMULASI serta identitas sesi/skenario terjaga dan tidak ada write ke storage REAL. |
| P02.07 | Unit/integrasi | M | Jalankan regresi simulator dan siapkan fixture untuk skenario Phase 05. |

## Phase 03 — Website Development

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P03.01 | UI | M | Bandingkan desktop dan mobile dengan prototype frozen, uji layout, navigasi, aksesibilitas dasar, tanpa overflow, cek hash asli. |
| P03.02 | UI/API | M | Login/logout, akses oleh pemilik serta penolakan akun lain, data aktual API dan kontrol refresh. |
| P03.03 | UI/API | M | Empat parameter dan satuan benar, timestamp WIB dari UTC, label source dan status perangkat terlihat. |
| P03.04 | UI/API | M | Chart.js memakai history simpanan API; uji rentang waktu dan pagination. |
| P03.05 | UI/API | M | Unduh CSV dengan filter, unit dan source sesuai data API. |
| P03.06 | UI | M | Uji empty/loading/error/offline/stale; prediksi, rekomendasi dan penyiraman yang belum aktif punya keadaan unavailable yang jelas. |
| P03.07 | Audit | M | Periksa frontend/config publik dan payload browser untuk secret serta fallback data sensor hardcoded. |

## Phase 04 — Threshold & Device Settings

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P04.01 | UI/API | M | Ubah soil threshold, identitas tanaman/perangkat serta batas dan toggle suhu/RH/lux secara independen. |
| P04.02 | Unit/API | M | Soil integer 1–99; uji batas 1/99 dan tolak 0, 100, pecahan, non-finite serta min >= max. |
| P04.03 | Unit | M | Current tepat pada soil threshold memicu alert; tepat pada min/max lingkungan termasuk rentang; cahaya nonaktif tidak memicu pelanggaran. |
| P04.04 | Integrasi/API | M | Uji kontrol kepemilikan, konflik config_version dan penyimpanan setelah reload serta restart. |
| P04.05 | UI/API | M | Konfigurasi tunggal dari API; uji refresh dan cocokkan nilai UI dengan backend tanpa fallback threshold independen. |
| P04.06 | Unit/integrasi | M | Jalankan dan simpan hasil seluruh boundary tests. |

## Phase 05 — Prediction Simulator & Notification Engine

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P05.01 | Integrasi/API | M | Provider Phase 05 dapat diakses, berlabel SIMULASI, horizon sample +30 menit, hasil forecast independen threshold; periksa klaim/metadata provider. |
| P05.02 | Unit/UI | M | Uji NORMAL, EARLY_WARNING, LOW_MOISTURE, UNKNOWN dengan alasan STALE/invalid, kondisi basah bersyarat, serta warning current rendah walau forecast unavailable. |
| P05.03 | Integrasi/UI | M | Log manual valid membuat WAITING_VERIFICATION tanpa mengubah sensor atau menutup warning; retry tidak menimpa pending. Verifikasi jalur API dan UI tanpa kontrol perangkat. |
| P05.04 | Unit/integrasi | M | Uji reading lama/saat penyiraman, invalid, stale, forecast null/tidak terkait, dan perubahan threshold saja; episode tetap aktif. |
| P05.05 | Unit/integrasi | M | Pembacaan baru valid dengan current dan forecast di atas threshold terbaru menghasilkan RECOVERED; rendah atau early mempertahankan warning dan status verifikasi. |
| P05.06 | Integrasi | M | Outbox satu event recovery per transisi; retry dan restart menjaga konsistensi serta tidak menduplikasi event. |
| P05.07 | UI/integrasi | M | Notification center membedakan aktif dan history, riwayat warning/siram bertahan setelah recovery dan restart. |
| P05.08 | Integrasi | M | Nonaktifkan Telegram; warning lokal tetap aktif. |
| P05.09 | Unit/integrasi | M | Jalankan seluruh tes transisi dan simpan runtutan state beserta reading/config version. |

## Phase 06 — Telegram Bot Integration

Acceptance lokal lulus. Status **IMPLEMENTED — LIVE TELEGRAM ACCEPTANCE PENDING** dengan 183 PASS dan 19 BLOCKED. Bukti live menunggu token bot lokal dan chat uji yang diotorisasi. [Hasil individual 202 kriteria dan bukti](reports/PHASE_06_ACCEPTANCE_REPORT.md)

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P06.01 | Runtime/audit | M | Konfigurasi environment dapat dibaca oleh transport; periksa log, frontend dan repo agar tidak memuat token. |
| P06.02 | Integrasi | M | Pairing chat berizin dengan kode sekali pakai, tolak chat tidak sah dan akses plant yang berbeda. |
| P06.03 | Integrasi | M | Uji /start, /status, /prediksi, /threshold, /rekomendasi, /siram, /dashboard dan /help; sumber data backend dan URL konfigurasi. |
| P06.04 | Integrasi | M | /siram memerlukan konfirmasi dan membuat log manual idempotent melalui API yang sama; warning menunggu verifikasi. |
| P06.05 | Integrasi | M | Mock transport uji warning/recovery, label SIMULASI, dedup per episode, retry/failure tercatat dan disabled tetap mempertahankan warning lokal untuk APK. |
| P06.06 | Runtime | C | Dengan izin dan bot/token/chat uji tersedia, buktikan command dan penerimaan warning/recovery nyata dengan bukti pesan disamarkan. |

## Phase 07 — Native Android Development

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P07.01 | Runtime | M | Jalankan project React Native + Expo dan verifikasi bahwa halaman menggunakan navigasi serta komponen native tanpa WebView. Buktikan build APK, pemasangan dan launch pada Android nyata. |
| P07.02 | UI | M | Bandingkan Beranda, Data, Prediksi, Bot, Setelan dengan prototype; cek safe area, navigasi/input di HP, bell pusat notifikasi dan hash HTML. |
| P07.03 | UI/API | M | Login/logout, koneksi API bersama, secure storage token, detail empat sensor, status perangkat dan freshness. |
| P07.04 | UI/API | M | Grafik/history dan CSV sesuai data backend; setelan APK→web dan web→APK tersinkron dengan config_version. |
| P07.05 | UI/integrasi | M | Warning aktif, Catat siram → pending → masih rendah/recovery; history bertahan. Verifikasi integrasi pairing/status Bot dan warning lokal ketika Telegram dinonaktifkan. |
| P07.06 | UI | M | Uji offline, loading, empty dan error; prediksi serta rekomendasi menampilkan label dan horizon yang benar. |
| P07.07 | Runtime | C | Setelah FCM/Expo dan izin tersedia, uji push foreground/background, status izin, dan penerimaan alert/recovery pada Android. |

[Hasil Phase 07 per ID dan status bukti](reports/PHASE_07_ACCEPTANCE_REPORT.md). Verifikasi emulator dan perangkat fisik dicatat terpisah.

## Phase 08 — Software Integration & Simulation Acceptance

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P08.01 | Integrasi/API | M | Virtual ESP32 → ingest → SQLite SIMULASI → provider → notification engine; cocokkan identitas sampel dan prediksi web, APK dan handler Telegram. |
| P08.02 | UI/integrasi | M | Update threshold dari web dan APK bergantian; cek versi dan hasil di UI, API serta Telegram. |
| P08.03 | Integrasi/UI | M | Uji warning sesuai preferensi, channel disable, dedup, log siram kanal berizin, pending konsisten, failed verification dan recovery. |
| P08.04 | Integrasi | M | Uji offline/reconnect, invalid atau stale, login/akses objek dan data tetap ada setelah restart tanpa duplikasi. |
| P08.05 | Integrasi | M | Uji write/read lintas mode ditolak dan ekspor SIMULASI berlabel serta membawa provenance. |
| P08.06 | Unit/integrasi/UI | M | Jalankan regresi API, unit, integration dan UI. Laporan checkpoint mencatat keterbatasan tanpa klaim perangkat/model riil. |
| P08.07 | Runtime | M | Tunjukkan alur utama lintas platform memakai APK terinstal pada Android nyata. Jika tiada perangkat, catat BLOCKED. |
| P08.08 | Runtime | C | Uji live Telegram/push per kanal jika dikonfigurasi dan disetujui; sertakan hasil atau blocker masing-masing. |

## Phase 09 — Hardware Preparation

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P09.01 | Hardware | M | Foto dan inventaris ESP32 serta tiga modul sesuai spesifikasi. Catat label pin fisik dan bukti kompatibilitas 3.3 V. |
| P09.02 | Hardware | M | Verifikasi divider ADC, komponen pasif, multimeter, breadboard, jumper, satu daya USB dan cabai dalam pot. |
| P09.03 | Audit | M | Simpan BOM dan estimasi/biaya aktual terhadap target Rp500.000. Rekam inspeksi selesai sebelum pemberian daya. |

## Phase 10 — Wiring, Calibration & Firmware

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P10.01 | Hardware | M | Cocokkan wiring dan pin fisik; ukur continuity tanpa daya, rail/output dan batas GPIO; dokumentasikan kondisi alat. |
| P10.02 | Hardware | M | Tunjukkan GPIO34 ADC1 dan jalur data DHT22 di GPIO21. Uji kedua modul secara terpisah, lalu ketiga parameter bersama. |
| P10.03 | Hardware | M | Rekam pengulangan kalibrasi kering/basah, raw ADC terfilter dan indeks relatif dengan versi; klaim satuan sesuai kalibrasi. |
| P10.04 | Hardware/runtime | M | Uji Wi-Fi, NTP UTC, HTTPS dengan verifikasi server, credential perangkat, retry/reconnect serta payload invalid yang ditandai. |
| P10.05 | Integrasi | M | Buktikan sampel perangkat fisik hanya masuk storage REAL; hasil uji dibatasi ke perangkat dan kondisi aktual. |
| P10.06 | Audit | M | Periksa firmware dan log bebas secret, kumpulkan wiring, tegangan, alamat dan hasil tanpa klaim bebas korslet absolut. |

## Phase 11 — Real Dataset Collection

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P11.01 | Audit | M | Verifikasi sumber publik, izin/lisensi, objek, satuan, timestamp, versi, metadata dan SHA-256 berkas raw yang diakses sesuai izin. |
| P11.02 | Integrasi/audit | M | Buktikan data primer dari sensor asli dan storage REAL, kalibrasi berversi, waktu tiap siram tercatat, raw immutable terpisah dari processed. |
| P11.03 | Integrasi/audit | M | Laporan interval, gap, missing, duplicate dan flag invalid, jumlah serta durasi aktual, kecukupan pasangan t+30. |
| P11.04 | Audit | M | Periksa tidak ada data SIMULASI atau sintetis pada kandidat training/evaluasi riil; laporkan keterbatasan target 21–30 hari. |

## Phase 12 — Random Forest Training & Real AI Integration

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P12.01 | Audit | M | Verifikasi dataset riil, provenance, versi, audit lisensi dan nol record SIMULASI. |
| P12.02 | Unit/integrasi | M | Audit feature schema, lag/rolling hanya masa lalu, target measurement aktual +30, missing target tanpa imputasi fiktif, horizon melintasi siram ditangani. |
| P12.03 | Unit/integrasi | M | Split kronologis dan gap >=30 menit; tuning tanpa holdout final. |
| P12.04 | Runtime | M | Jalankan training dan baseline persistence; laporkan MAE, RMSE, R² aktual, periode/sampel dan perbandingan dengan baseline. |
| P12.05 | Audit | M | Catat keputusan kelayakan dari hasil aktual, dan tahan release bila model belum layak. |
| P12.06 | Integrasi/audit | M | Artefak trusted, versi model/dataset/dependency, training timestamp, kalibrasi, horizon dan feature order training/inference sama. |
| P12.07 | Integrasi/API | M | Reading invalid/stale atau model tak tersedia menghasilkan forecast unavailable sesuai kontrak; provider REAL dan SIMULASI tetap terisolasi. |
| P12.08 | Integrasi/UI | M | Verifikasi pergantian provider kompatibel untuk web, APK dan Telegram dengan data REAL dan model layak. |

## Phase 13 — Real Device Integration & Deployment

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P13.01 | Produksi/audit | M | Bukti persetujuan scope/akses deployment, dukungan Python/FastAPI, topologi alternatif disetujui jika hosting PHP-only. |
| P13.02 | Produksi/hardware | M | Verifikasi domain, DNS, TLS, firmware memverifikasi sertifikat dan berhasil terhubung dari lokasi uji. |
| P13.03 | Produksi | M | Data ESP32 masuk DB REAL dan muncul di web/APK/Telegram; provider model terlatih dan threshold tersinkron. |
| P13.04 | Produksi | M | Terima warning dan recovery nyata pada kanal yang dikonfigurasi; buktikan pembacaan valid baru dan forecast terkait. |
| P13.05 | Produksi | M | Uji offline/reconnect, restart API tanpa kehilangan data, kesehatan layanan dan catat bukti pengamatan. |
| P13.06 | Produksi | M | Lakukan backup dan verifikasi restore pada instance terpisah yang aman. |
| P13.07 | Produksi/audit | M | Uji end-to-end production, isolasi mode, dan redaksi secret di log/respons. |

## Phase 14 — Final Testing, Documentation & Presentation

| ID | Jenis | Gate | Kriteria dan bukti |
|---|---|---|---|
| P14.01 | Hardware | M | Bukti dua sensor fisik, tiga parameter dan wiring aktual; audit scope tanpa aktuator atau penyiraman otomatis. |
| P14.02 | Integrasi/audit | M | Verifikasi data primer, referensi dataset/metode, hasil AI aktual terhadap kriteria yang disepakati dan laporan limitations. |
| P14.03 | Produksi/UI | M | Web, APK native dan bot berfungsi; periksa sinkron threshold, rekomendasi, CSV dan offline. |
| P14.04 | Produksi/integrasi | M | Uji warning, pending, failed verification, recovery dan persistensi riwayat notifikasi serta siram. |
| P14.05 | Audit | M | Sediakan laporan, diagram, screenshot, video demo, slide, bukti runtime dan status blocker; selesaikan seluruh blocker wajib sebelum final PASS. |

## Hasil acceptance Phase 01

Status **PASS** pada 30 Desember 2026 WIB. Seluruh 164 ID di bawah memiliki bukti dari audit, tes otomatis atau runtime sesuai jenis pemeriksaannya. Gate P01.01–P01.11 dirinci oleh matriks A–N. Environment, perintah, batas pengujian dan status phase berikutnya ada di [PROGRESS.md](../PROGRESS.md).

### Referensi bukti

Kode pada kolom bukti merujuk ke tes berikut. **SECRETS** merujuk ke pemeriksaan `.env.example`, file yang berubah dan redaksi log pada sesi uji. **HTTP** memakai Uvicorn loopback, bukan TestClient.

| Kode | Tes |
|---|---|
| CFG | [test_phase01_database.py](../tests/test_phase01_database.py) `test_default_simulation_and_loaded_environment` |
| REALCFG | [test_phase01_database.py](../tests/test_phase01_database.py) `test_real_config_requires_isolation_and_secret` |
| CFGSAFE | [test_phase01_database.py](../tests/test_phase01_database.py) `test_invalid_config_errors_hide_input_values` |
| MIG | [test_phase01_database.py](../tests/test_phase01_database.py) `test_fresh_migration_foreign_keys_indexes_and_rerun` |
| FK | [test_phase01_database.py](../tests/test_phase01_database.py) `test_foreign_key_and_unique_rollback` |
| MIGFAIL | [test_phase01_database.py](../tests/test_phase01_database.py) `test_migration_failure_rolls_back_ddl_and_identity` |
| DBSAFE | [test_phase01_database.py](../tests/test_phase01_database.py) `test_wrong_identity_and_foreign_database_are_untouched` dan `test_unmigrated_database_blocks_startup_without_creation` |
| AUTH | [test_phase01_identity.py](../tests/test_phase01_identity.py) `test_provision_login_and_current_identity` |
| DENY | [test_phase01_identity.py](../tests/test_phase01_identity.py) `test_invalid_unknown_inactive_and_missing_credentials` |
| REVOKE | [test_phase01_identity.py](../tests/test_phase01_identity.py) `test_expiry_logout_and_account_revocation` |
| THROTTLE | [test_phase01_identity.py](../tests/test_phase01_identity.py) `test_username_login_throttle_and_window_reset` |
| ADDRESS | [test_phase01_identity.py](../tests/test_phase01_identity.py) `test_address_login_throttle_counts_distinct_names` |
| PLANT | [test_phase01_identity.py](../tests/test_phase01_identity.py) `test_plant_create_read_list_patch_and_field_bounds` |
| OWN | [test_phase01_identity.py](../tests/test_phase01_identity.py) `test_object_ownership_across_users_plants_devices_and_readings` |
| DEVICE | [test_phase01_identity.py](../tests/test_phase01_identity.py) `test_device_one_time_credential_association_and_mode` |
| ROTATE | [test_phase01_identity.py](../tests/test_phase01_identity.py) `test_rotation_deactivation_and_device_vs_user_credentials` |
| SOFTDELETE | [test_phase01_identity.py](../tests/test_phase01_identity.py) `test_deactivate_plant_preserves_history_and_revokes_device` |
| VALID | [test_phase01_telemetry.py](../tests/test_phase01_telemetry.py) `test_valid_telemetry_utc_provenance_adc_and_sensor_ranges` |
| BAD | [test_phase01_telemetry.py](../tests/test_phase01_telemetry.py) `test_invalid_payload_values_types_timestamp_and_missing_fields` |
| FINITE | [test_phase01_telemetry.py](../tests/test_phase01_telemetry.py) `test_non_finite_json_numbers_are_rejected_without_echo` |
| SPOOF | [test_phase01_telemetry.py](../tests/test_phase01_telemetry.py) `test_source_spoofing_id_mismatch_and_missing_auth` |
| RETRY | [test_phase01_telemetry.py](../tests/test_phase01_telemetry.py) `test_idempotent_retry_normalized_timestamp_and_conflict` |
| CONCUR | [test_phase01_telemetry.py](../tests/test_phase01_telemetry.py) `test_concurrent_duplicates_across_two_app_instances` |
| TX | [test_phase01_telemetry.py](../tests/test_phase01_telemetry.py) `test_ingest_transaction_failure_rolls_back_sample_and_device_update` |
| STATE | [test_phase01_telemetry.py](../tests/test_phase01_telemetry.py) `test_empty_invalid_recent_stale_and_offline_are_distinct` |
| HISTORY | [test_phase01_telemetry.py](../tests/test_phase01_telemetry.py) `test_history_bounds_order_filter_and_historical_association` |
| ISOLATE | [test_phase01_telemetry.py](../tests/test_phase01_telemetry.py) `test_both_modes_write_only_to_their_bound_database` |
| OPENAPI | [test_phase01_contract.py](../tests/test_phase01_contract.py) `test_openapi_schemes_response_and_phase_scope` |
| CORS | [test_phase01_contract.py](../tests/test_phase01_contract.py) `test_cors_allowlist` |
| BOUNDS | [test_phase01_contract.py](../tests/test_phase01_contract.py) `test_body_limit_safe_errors_and_bind_parameters` |
| CLI | [test_phase01_contract.py](../tests/test_phase01_contract.py) `test_cli_uses_hidden_prompt_and_does_not_echo_password` |
| IGNORE | [test_phase01_contract.py](../tests/test_phase01_contract.py) `test_gitignore_patterns_cover_local_secrets_environment_and_database` |
| HTTP | [test_phase01_runtime.py](../tests/test_phase01_runtime.py) `test_actual_http_simulation_acceptance_and_restart` |

### A. Foundation regression

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-F01 | Project root valid. | PASS | Audit root dan struktur existing |
| P01-F02 | Roadmap software-first aktif. | PASS | Audit ROADMAP.md dan hasil revisi 34/34 |
| P01-F03 | Prerequisite phase terverifikasi. | PASS | Gate F00.1–F00.7 diverifikasi dan permintaan Phase 01 diterima |
| P01-F04 | Foundation validator PASS. | PASS | Validator foundation |
| P01-F05 | Existing foundation tests PASS. | PASS | FoundationTests, enam tes |
| P01-F06 | Hash prototype website sesuai. | PASS | SHA-256 website sebelum dan sesudah |
| P01-F07 | Hash prototype APK sesuai. | PASS | SHA-256 APK HTML sebelum dan sesudah |

### B. Environment dan konfigurasi

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-C01 | Virtual environment valid. | PASS | Audit interpreter .venv Python 3.13.7 |
| P01-C02 | Dependency terpasang. | PASS | Instalasi requirements-dev dalam .venv |
| P01-C03 | pip check PASS. | PASS | pip check |
| P01-C04 | Configuration dapat dimuat. | PASS | CFG |
| P01-C05 | Mode SIMULATION valid. | PASS | CFG dan database development |
| P01-C06 | Mode REAL valid. | PASS | REALCFG dan ISOLATE |
| P01-C07 | Invalid mode ditolak. | PASS | REALCFG |
| P01-C08 | Unsafe real configuration ditolak. | PASS | REALCFG dan CFGSAFE |
| P01-C09 | Tidak ada secret hardcoded. | PASS | Audit source/config dan SECRETS |

### C. Database dan migrasi

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-DB01 | Fresh database berhasil dibuat. | PASS | MIG |
| P01-DB02 | Migration berjalan. | PASS | MIG dan CLI migrate |
| P01-DB03 | Migration rerun aman. | PASS | MIG dan dua rerun CLI development/runtime |
| P01-DB04 | Users table valid. | PASS | MIG dan AUTH |
| P01-DB05 | Plants table valid. | PASS | MIG dan PLANT |
| P01-DB06 | Devices table valid. | PASS | MIG dan DEVICE |
| P01-DB07 | Sensor readings table valid. | PASS | MIG dan VALID |
| P01-DB08 | Session/token persistence valid. | PASS | AUTH dan HTTP |
| P01-DB09 | Foreign key enforcement aktif. | PASS | MIG dan FK |
| P01-DB10 | Unique constraint bekerja. | PASS | FK dan CONCUR |
| P01-DB11 | Relevant index tersedia. | PASS | MIG |
| P01-DB12 | Transaction rollback bekerja. | PASS | FK, MIGFAIL dan TX |
| P01-DB13 | Restart tidak menghapus data. | PASS | HTTP |
| P01-DB14 | Test database terisolasi. | PASS | ISOLATE dan DBSAFE |
| P01-DB15 | Tidak ada destructive reset. | PASS | DBSAFE, file DB development baru dan nol reset |

### D. Autentikasi pengguna

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-A01 | User provisioning aman. | PASS | CLI dan HTTP, password prompt diuji dengan fixture |
| P01-A02 | Password tersimpan hashed. | PASS | AUTH |
| P01-A03 | Login valid berhasil. | PASS | AUTH dan HTTP |
| P01-A04 | Password salah ditolak. | PASS | DENY |
| P01-A05 | User tidak dikenal ditolak. | PASS | DENY |
| P01-A06 | Inactive user ditolak. | PASS | DENY dan REVOKE |
| P01-A07 | Protected endpoint tanpa token ditolak. | PASS | DENY dan HTTP |
| P01-A08 | Invalid bearer token ditolak. | PASS | DENY |
| P01-A09 | Expired token ditolak. | PASS | REVOKE |
| P01-A10 | Current user endpoint benar. | PASS | AUTH |
| P01-A11 | Logout berhasil me-revoke session/token. | PASS | REVOKE dan HTTP |
| P01-A12 | Token yang direvoke ditolak. | PASS | REVOKE dan HTTP |
| P01-A13 | Login throttling bekerja. | PASS | THROTTLE dan ADDRESS |
| P01-A14 | Password hash tidak terekspos. | PASS | AUTH dan OPENAPI |

### E. Tanaman dan kepemilikan

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-P01 | Create plant berhasil. | PASS | PLANT dan HTTP |
| P01-P02 | Read plant berhasil. | PASS | PLANT dan HTTP |
| P01-P03 | List plant berhasil. | PASS | PLANT dan OWN |
| P01-P04 | Update plant berhasil. | PASS | PLANT |
| P01-P05 | Invalid plant input ditolak. | PASS | PLANT |
| P01-P06 | Cross-user plant read ditolak. | PASS | OWN |
| P01-P07 | Cross-user plant update ditolak. | PASS | OWN |
| P01-P08 | Plant data historis tidak terhapus secara tidak sengaja. | PASS | SOFTDELETE |
| P01-P09 | Plant data persist. | PASS | HTTP, setelah restart |

### F. Perangkat dan autentikasi perangkat

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-D01 | Device dapat dibuat. | PASS | DEVICE dan HTTP |
| P01-D02 | Device identifier unique. | PASS | DEVICE |
| P01-D03 | Device terhubung ke plant valid. | PASS | DEVICE |
| P01-D04 | Invalid plant association ditolak. | PASS | DEVICE dan OWN |
| P01-D05 | Cross-user device access ditolak. | PASS | OWN |
| P01-D06 | Credential dihasilkan secara aman. | PASS | DEVICE dan ROTATE, token server-issued |
| P01-D07 | Credential hash tidak terekspos. | PASS | DEVICE dan OPENAPI |
| P01-D08 | Valid device credential diterima. | PASS | ROTATE dan HTTP |
| P01-D09 | Invalid device credential ditolak. | PASS | ROTATE |
| P01-D10 | User token bukan device credential. | PASS | ROTATE |
| P01-D11 | Device spoofing ditolak. | PASS | ROTATE dan SPOOF |
| P01-D12 | Credential rotation bekerja. | PASS | ROTATE |
| P01-D13 | Credential lama ditolak. | PASS | ROTATE |
| P01-D14 | Device inactive ditolak. | PASS | ROTATE dan SOFTDELETE |
| P01-D15 | Physical/virtual mode mismatch ditolak. | PASS | DEVICE dan ISOLATE |
| P01-D16 | Device ownership tetap berlaku. | PASS | OWN |

### G. Ingest telemetry

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-I01 | Valid telemetry diterima. | PASS | VALID dan HTTP |
| P01-I02 | Empat parameter tersimpan. | PASS | VALID |
| P01-I03 | Raw ADC tersimpan. | PASS | VALID |
| P01-I04 | Calibration version tersimpan. | PASS | VALID |
| P01-I05 | Timestamp UTC disimpan benar. | PASS | VALID |
| P01-I06 | Received timestamp tersedia. | PASS | VALID |
| P01-I07 | Missing required field ditolak. | PASS | BAD |
| P01-I08 | Invalid soil moisture ditolak. | PASS | BAD |
| P01-I09 | Invalid humidity ditolak. | PASS | BAD |
| P01-I10 | Invalid temperature ditolak. | PASS | BAD |
| P01-I11 | Negative lux ditolak. | PASS | BAD |
| P01-I12 | Invalid ADC ditolak. | PASS | BAD |
| P01-I13 | NaN/Infinity ditolak. | PASS | FINITE |
| P01-I14 | Invalid timestamp ditolak. | PASS | BAD |
| P01-I15 | Future timestamp tidak wajar ditolak. | PASS | BAD |
| P01-I16 | Zero tidak dianggap missing. | PASS | VALID dan STATE |
| P01-I17 | Null tidak dianggap zero. | PASS | STATE |
| P01-I18 | Quality invalid ditangani dengan benar. | PASS | STATE |
| P01-I19 | Unauthenticated ingestion ditolak. | PASS | SPOOF dan ROTATE |
| P01-I20 | Invalid device identity ditolak. | PASS | SPOOF dan ROTATE |
| P01-I21 | Client source spoofing ditolak. | PASS | SPOOF dan ISOLATE |
| P01-I22 | Source ditentukan oleh backend. | PASS | VALID dan ISOLATE |

### H. Idempotensi

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-ID01 | Sample baru tersimpan sekali. | PASS | RETRY dan HTTP |
| P01-ID02 | Identical duplicate tidak menambah row. | PASS | RETRY dan HTTP |
| P01-ID03 | Conflicting duplicate ditolak. | PASS | RETRY |
| P01-ID04 | Concurrent duplicate aman. | PASS | CONCUR, empat request pada dua app ke satu SQLite |
| P01-ID05 | Retry tidak menggandakan data. | PASS | RETRY, CONCUR dan HTTP |
| P01-ID06 | Transaction failure tidak menyisakan data parsial. | PASS | TX, trigger gagal setelah insert sebelum commit |

### I. Latest reading dan riwayat

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-R01 | Latest reading endpoint berfungsi. | PASS | STATE dan HTTP |
| P01-R02 | Latest valid reading benar. | PASS | STATE dan HTTP |
| P01-R03 | Latest invalid reading tidak dianggap latest valid. | PASS | STATE |
| P01-R04 | Empty state tanpa data palsu. | PASS | STATE |
| P01-R05 | History endpoint berfungsi. | PASS | HISTORY dan HTTP |
| P01-R06 | Pagination benar. | PASS | HISTORY |
| P01-R07 | Maximum pagination mendapat batas. | PASS | HISTORY dan BOUNDS |
| P01-R08 | Ordering deterministic. | PASS | HISTORY, timestamp sama diurutkan dengan id |
| P01-R09 | Time range filter benar. | PASS | HISTORY |
| P01-R10 | Invalid range ditolak. | PASS | HISTORY |
| P01-R11 | User lain tidak dapat membaca history. | PASS | OWN dan HTTP |
| P01-R12 | Device association historis terjaga. | PASS | HISTORY dan SOFTDELETE |

### J. Status perangkat

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-ST01 | Never-seen state benar. | PASS | STATE |
| P01-ST02 | Online/recent state benar. | PASS | STATE |
| P01-ST03 | Stale reading terdeteksi. | PASS | STATE |
| P01-ST04 | Offline communication terdeteksi. | PASS | STATE |
| P01-ST05 | Invalid latest reading tidak dianggap normal. | PASS | STATE |
| P01-ST06 | Backlog lama tidak dianggap fresh. | PASS | STATE |
| P01-ST07 | Freshness threshold configurable. | PASS | STATE dan CFG |

### K. Isolasi SIMULATION dan REAL

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-M01 | Simulation database dibuat terpisah. | PASS | CLI migrate development, CFG, dan ISOLATE |
| P01-M02 | Real database dibuat terpisah pada uji. | PASS | DBSAFE dan ISOLATE |
| P01-M03 | Simulation reading masuk simulation DB. | PASS | ISOLATE |
| P01-M04 | Real-mode fixture masuk temporary real DB. | PASS | ISOLATE, fixture khusus DB REAL sementara |
| P01-M05 | Simulation reading tidak bocor ke real DB. | PASS | ISOLATE |
| P01-M06 | Client tidak dapat memilih database. | PASS | BAD dan ISOLATE |
| P01-M07 | Virtual credential tidak berlaku untuk REAL mode. | PASS | ISOLATE |
| P01-M08 | Test fixture tidak diklaim sebagai pengukuran real. | PASS | ISOLATE dan catatan provenance di PROGRESS.md |
| P01-M09 | Existing user database tidak dimodifikasi oleh automated tests. | PASS | TemporaryDirectory, DBSAFE dan pemeriksaan DB development tanpa fixture |

### L. Keamanan dan error

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-S01 | SQL injection tidak berhasil. | PASS | BOUNDS, literal apostrof terikat dan identifier malformed ditolak |
| P01-S02 | Unauthorized access ditolak. | PASS | DENY dan ROTATE |
| P01-S03 | Object ownership enforced. | PASS | OWN |
| P01-S04 | Sensitive fields tidak muncul di API. | PASS | AUTH, DEVICE, BOUNDS dan OPENAPI |
| P01-S05 | Sensitive credentials tidak muncul pada log pengujian normal. | PASS | TX, CLI dan HTTP, nilai credential fixture diperiksa terhadap log |
| P01-S06 | Error response tidak expose stack trace. | PASS | TX dan BOUNDS |
| P01-S07 | CORS sesuai konfigurasi. | PASS | CORS dan REALCFG |
| P01-S08 | Request/pagination bounds bekerja. | PASS | BOUNDS dan HISTORY |
| P01-S09 | Secret tidak masuk repository. | PASS | Audit file berubah dan SECRETS |
| P01-S10 | .gitignore melindungi database dan .env. | PASS | IGNORE, pola file lokal di .gitignore |

### M. Runtime dan kontrak API

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-RUN01 | FastAPI startup berhasil. | PASS | HTTP, startup Uvicorn |
| P01-RUN02 | Actual HTTP /health berhasil. | PASS | HTTP, payload kompatibel 200 |
| P01-RUN03 | OpenAPI JSON tersedia. | PASS | HTTP dan OPENAPI |
| P01-RUN04 | Swagger UI dapat diakses. | PASS | HTTP, GET /docs 200 |
| P01-RUN05 | Provision test user pada env isolated. | PASS | HTTP, CLI dan input password fixture |
| P01-RUN06 | Actual HTTP login berhasil. | PASS | HTTP |
| P01-RUN07 | Actual HTTP plant creation berhasil. | PASS | HTTP |
| P01-RUN08 | Actual HTTP device provisioning berhasil. | PASS | HTTP |
| P01-RUN09 | Actual HTTP simulated reading berhasil. | PASS | HTTP |
| P01-RUN10 | Actual HTTP latest reading berhasil. | PASS | HTTP |
| P01-RUN11 | Actual HTTP sensor history berhasil. | PASS | HTTP |
| P01-RUN12 | Actual HTTP duplicate test berhasil. | PASS | HTTP, riwayat sebelum/sesudah retry identik |
| P01-RUN13 | Logout dan token revocation berhasil. | PASS | HTTP |
| P01-RUN14 | Restart server mempertahankan data. | PASS | HTTP, sesi dan data bertahan |
| P01-RUN15 | Server loopback dan berhenti terkontrol. | PASS | HTTP, bind 127.0.0.1 dan shutdown bersih |

### N. Regresi akhir dan dokumentasi

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P01-END01 | Seluruh automated tests PASS. | PASS | unittest discover, 40 lulus, 0 failure/error/skip |
| P01-END02 | Database migration tests PASS. | PASS | MIG, FK, MIGFAIL, DBSAFE dan HTTP |
| P01-END03 | Prototype website unchanged. | PASS | SHA-256 website sebelum/sesudah |
| P01-END04 | Prototype APK unchanged. | PASS | SHA-256 APK HTML sebelum/sesudah |
| P01-END05 | Foundation validator tetap PASS. | PASS | Validator foundation |
| P01-END06 | API contract sesuai implementasi. | PASS | OPENAPI, HTTP dan API_CONTRACT.md |
| P01-END07 | Backend README diperbarui. | PASS | apps/backend/README.md |
| P01-END08 | Root README diperbarui jika perlu. | PASS | README.md |
| P01-END09 | TASKS.md diperbarui. | PASS | TASKS.md |
| P01-END10 | PROGRESS.md diperbarui. | PASS | PROGRESS.md |
| P01-END11 | CHANGELOG.md diperbarui. | PASS | CHANGELOG.md |
| P01-END12 | Phase 02 belum diimplementasikan. | PASS | OPENAPI dan audit scope file |
| P01-END13 | Tidak ada commit/push tanpa persetujuan. | PASS | Audit Git awal/akhir, folder tanpa .git |

## Hasil acceptance Phase 02

Status **PASS** pada 30 Desember 2026 WIB. Ada **150 ID** berdasarkan audit, tes otomatis, dan runtime sesuai jenis bukti. P02.01–P02.07 dirinci oleh matriks A–L. [Data runtime, perintah, dan environment](../PROGRESS.md#phase-02--virtual-esp32--sensor-simulator)

### Referensi bukti Phase 02

**HASH** adalah perbandingan SHA-256 sebelum/sesudah. **SEC-AUDIT** adalah pemeriksaan batas impor/akses simulator, placeholder dan redaksi credential, verifikasi TLS, batas retry, dan DB development identik. **LIVE**, **REAL**, dan **OFFLINE** menjalankan Uvicorn loopback dengan DB sementara dan proses CLI nyata.

| Kode | Tes |
|---|---|
| CFG | [test_simulator_core.py](../tests/test_simulator_core.py) — `test_defaults_and_env_cli_precedence` |
| CONFIG-ERROR | [test_simulator_core.py](../tests/test_simulator_core.py) — `test_rejects_invalid_config_before_network` |
| ORIGIN | [test_simulator_core.py](../tests/test_simulator_core.py) — `test_only_loopback_or_explicit_verified_remote_https_origins` |
| HELP | [test_simulator_core.py](../tests/test_simulator_core.py) — `test_cli_help_scenario_list_and_safe_errors` |
| CLI-SEED | [test_simulator_core.py](../tests/test_simulator_core.py) — `test_cli_dry_run_seed_count_and_no_secret` |
| PROFILES | [test_simulator_core.py](../tests/test_simulator_core.py) — `test_scenario_values_sequences_and_units` |
| SCHEMA | [test_simulator_core.py](../tests/test_simulator_core.py) — `test_all_profiles_stay_within_schema_and_seed_is_repeatable` |
| SESSION | [test_simulator_core.py](../tests/test_simulator_core.py) — `test_distinct_sessions_utc_and_immutable_fault_payload` |
| SCHED | [test_simulator_core.py](../tests/test_simulator_core.py) — `test_default_and_demo_interval_no_future_acceleration`, `test_duration_offline_reconnect_and_delayed_reading`, `test_continuous_mode_handles_interrupt` |
| PREFLIGHT | [test_simulator_transport.py](../tests/test_simulator_transport.py) — `test_device_preflight_identity_mode_and_required_before_write` |
| RETRY | [test_simulator_transport.py](../tests/test_simulator_transport.py) — `test_connection_timeout_and_transient_retry_keep_same_bytes` |
| EXHAUST | [test_simulator_transport.py](../tests/test_simulator_transport.py) — `test_retry_exhaustion_stops_and_does_not_claim_a_saved_sample` |
| LIMIT | [test_simulator_transport.py](../tests/test_simulator_transport.py) — `test_rate_limit_respects_retry_after_and_bounds` |
| DEADLINE | [test_simulator_transport.py](../tests/test_simulator_transport.py) — `test_duration_limits_retry_sleep` |
| PERMANENT | [test_simulator_transport.py](../tests/test_simulator_transport.py) — `test_auth_validation_conflict_never_retries_and_error_body_is_not_logged` |
| DUP | [test_simulator_transport.py](../tests/test_simulator_transport.py) — `test_idempotent_and_conflict_counters_are_distinct` |
| INTERRUPT | [test_simulator_transport.py](../tests/test_simulator_transport.py) — `test_interrupt_during_post_closes_transport_and_reports_pending` |
| LIVE | [test_simulator_runtime.py](../tests/test_simulator_runtime.py) — `test_cli_real_http_profiles_faults_timeout_retry_and_restart` |
| REAL | [test_simulator_runtime.py](../tests/test_simulator_runtime.py) — `test_runtime_refuses_real_mode_physical_token_and_unbound_identifier` |
| OFFLINE | [test_simulator_runtime.py](../tests/test_simulator_runtime.py) — `test_works_after_offline_gap_and_exits_on_real_interrupt` |
| MIG | [test_phase01_database.py](../tests/test_phase01_database.py) — `test_fresh_migration_foreign_keys_indexes_and_rerun` |
| OPENAPI | [test_phase01_contract.py](../tests/test_phase01_contract.py) — `test_openapi_schemes_response_and_phase_scope` |

### A. Foundation dan regresi backend

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-F01 | Project root valid. | PASS | Audit root, struktur, dan inventaris sebelum perubahan |
| P02-F02 | Software-first roadmap aktif. | PASS | ROADMAP.md memakai urutan software-first |
| P02-F03 | Phase 01 prerequisite diperiksa. | PASS | 164 ID Phase 01 terdokumentasi. Suite awal 40/40 |
| P02-F04 | Foundation validator PASS. | PASS | check_foundation.py |
| P02-F05 | Seluruh foundation tests tetap PASS. | PASS | Enam FoundationTests |
| P02-F06 | Seluruh Phase 01 tests tetap PASS. | PASS | 34 tes backend Phase 01 |
| P02-F07 | Backend API contract tetap kompatibel. | PASS | OPENAPI, PREFLIGHT dan LIVE. Health legacy tetap kompatibel |
| P02-F08 | Database migration tetap valid. | PASS | MIG dan CLI migrate dua kali per DB sementara |
| P02-F09 | Website prototype SHA-256 unchanged. | PASS | HASH website |
| P02-F10 | APK prototype SHA-256 unchanged. | PASS | HASH APK HTML |

### B. Konfigurasi simulator

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-C01 | Simulator module dapat di-import. | PASS | CFG dan eksekusi module CLI |
| P02-C02 | CLI tersedia dan dapat dijalankan. | PASS | HELP dan LIVE |
| P02-C03 | Default interval 300 detik. | PASS | CFG dan SCHED |
| P02-C04 | Custom interval bekerja. | PASS | CFG, SCHED dan LIVE |
| P02-C05 | Invalid interval ditolak. | PASS | CONFIG-ERROR |
| P02-C06 | Invalid URL ditolak. | PASS | ORIGIN |
| P02-C07 | Invalid scenario ditolak. | PASS | CONFIG-ERROR |
| P02-C08 | Missing credential ditangani. | PASS | CONFIG-ERROR dan HELP |
| P02-C09 | Invalid retry/timeout ditolak. | PASS | CONFIG-ERROR |
| P02-C10 | Configuration example tidak berisi secret. | PASS | SEC-AUDIT, field token contoh kosong |

### C. Mode safety dan autentikasi perangkat

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-M01 | Backend simulation mode terverifikasi. | PASS | PREFLIGHT dan LIVE |
| P02-M02 | Backend real mode ditolak simulator. | PASS | REAL dan PREFLIGHT |
| P02-M03 | Unknown backend mode gagal secara aman. | PASS | PREFLIGHT |
| P02-M04 | Virtual device dapat di-provision. | PASS | LIVE menyiapkan device melalui API owner |
| P02-M05 | Plant association terverifikasi. | PASS | LIVE, plant_id semua reading sesuai |
| P02-M06 | Valid virtual credential diterima. | PASS | LIVE, preflight 200 dan ingest berhasil |
| P02-M07 | Invalid virtual credential ditolak. | PASS | PREFLIGHT dan REAL |
| P02-M08 | Inactive device ditolak. | PASS | LIVE, credential device nonaktif ditolak sebelum POST |
| P02-M09 | Revoked credential ditolak. | PASS | LIVE, token lama ditolak setelah rotasi |
| P02-M10 | Rotated credential valid dapat digunakan. | PASS | LIVE, token hasil rotasi dapat mengirim |
| P02-M11 | Device spoofing ditolak. | PASS | LIVE dan PREFLIGHT |
| P02-M12 | Simulator tidak menulis langsung ke DB. | PASS | SEC-AUDIT, impor simulator dan jalur HTTP |
| P02-M13 | Source SIMULASI ditetapkan backend. | PASS | LIVE dan test_valid_telemetry_utc_provenance_adc_and_sensor_ranges |
| P02-M14 | Simulation data tidak masuk real mode. | PASS | REAL, nol POST simulator dan history REAL kosong |
| P02-M15 | Backend menolak virtual device pada REAL mode dalam isolated test. | PASS | REAL, POST provisioning VIRTUAL mendapat 403 |

### D. Generator dan timestamp

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-G01 | Empat parameter sensor dihasilkan. | PASS | PROFILES, SCHEMA dan LIVE |
| P02-G02 | Soil moisture dalam rentang valid. | PASS | SCHEMA |
| P02-G03 | RH dalam rentang valid. | PASS | SCHEMA |
| P02-G04 | Temperature mengikuti backend contract. | PASS | SCHEMA |
| P02-G05 | Lux tidak negatif. | PASS | SCHEMA |
| P02-G06 | ADC simulasi mengikuti schema. | PASS | SCHEMA dan LIVE |
| P02-G07 | Numeric values finite. | PASS | SCHEMA |
| P02-G08 | Unit telemetry konsisten. | PASS | LIVE, nilai yang diterima cocok dengan field API dan nilai generator |
| P02-G09 | Source/calibration simulasi jelas. | PASS | PROFILES dan LIVE |
| P02-G10 | Random seed mereproduksi values sequence. | PASS | SCHEMA dan CLI-SEED |
| P02-G11 | Timestamp timezone-aware UTC. | PASS | SESSION, SCHED dan LIVE |
| P02-G12 | Runtime tidak menggunakan future timestamp untuk mempercepat simulasi. | PASS | SCHED dan LIVE, pengambilan aktual <= waktu penerimaan |
| P02-G13 | Timestamp dan payload tetap saat retry. | PASS | RETRY dan LIVE, byte keduanya identik |
| P02-G14 | Sample ID unik untuk sample baru. | PASS | SESSION dan LIVE, sample ID unik pada history |
| P02-G15 | Session baru tidak collision. | PASS | SESSION, run baru menghasilkan sesi berbeda |

### E. Skenario

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-S01 | Normal. | PASS | PROFILES dan LIVE |
| P02-S02 | Drying. | PASS | PROFILES dan LIVE |
| P02-S03 | Early-warning data profile. | PASS | PROFILES |
| P02-S04 | Low moisture. | PASS | PROFILES |
| P02-S05 | Wet soil. | PASS | PROFILES |
| P02-S06 | High temperature. | PASS | PROFILES |
| P02-S07 | Low temperature. | PASS | PROFILES |
| P02-S08 | Low humidity. | PASS | PROFILES |
| P02-S09 | High humidity. | PASS | PROFILES |
| P02-S10 | Low light. | PASS | PROFILES |
| P02-S11 | High light. | PASS | PROFILES |
| P02-S12 | Scenario list tersedia. | PASS | HELP, 26 nama dari registry |
| P02-S13 | Scenario sequence sesuai definisi. | PASS | PROFILES dan LIVE, urutan dijaga lewat sample ID |
| P02-S14 | Normal generator tidak menghasilkan fault tanpa sengaja. | PASS | SCHEMA |
| P02-S15 | Scenario fault terpisah dari data normal. | PASS | SCHEMA, SESSION dan LIVE, probe terpisah |

### F. Integrasi dan ingest

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-I01 | Sensor payload dikirim melalui HTTP. | PASS | LIVE, CLI subprocess ke Uvicorn loopback |
| P02-I02 | Device auth header sesuai kontrak. | PASS | PREFLIGHT, RETRY dan LIVE |
| P02-I03 | Valid reading tersimpan. | PASS | LIVE |
| P02-I04 | Empat parameter tersimpan benar. | PASS | LIVE, semua nilai profil normal cocok |
| P02-I05 | Sample ID tersimpan benar. | PASS | LIVE, uniqueness berdasarkan sample_id |
| P02-I06 | Timestamp measurement tersimpan benar. | PASS | LIVE, timestamp UTC dibaca kembali |
| P02-I07 | Source SIMULASI tersimpan. | PASS | LIVE, provenance SIMULASI |
| P02-I08 | Device/plant association benar. | PASS | LIVE, device_id/plant_id sesuai registry |
| P02-I09 | Latest endpoint menampilkan sample terbaru. | PASS | LIVE, latest_received cocok dengan sampel normal terakhir |
| P02-I10 | History endpoint menampilkan sequence. | PASS | LIVE, history urutan drying |
| P02-I11 | Unique reading count sesuai sample valid. | PASS | LIVE, 10 sampel normal = 10 baris unik |
| P02-I12 | User tidak sah tetap tidak dapat membaca data device milik user lain. | PASS | LIVE, cross-user latest dan history 404 |

### G. Fault injection dan idempotensi

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-E01 | Invalid soil ditolak. | PASS | LIVE, invalid-soil 422 |
| P02-E02 | Invalid RH ditolak. | PASS | LIVE, invalid-rh 422 |
| P02-E03 | Negative lux ditolak. | PASS | LIVE, negative-lux 422 |
| P02-E04 | Missing required field ditolak. | PASS | LIVE, missing-field 422 |
| P02-E05 | Invalid timestamp ditolak. | PASS | LIVE, invalid-timestamp 422 |
| P02-E06 | Wrong device identity ditolak. | PASS | LIVE, wrong-device 403 |
| P02-E07 | Source spoofing ditolak. | PASS | LIVE dan REAL, source yang bertentangan 403 |
| P02-E08 | Duplicate identik tidak membuat row baru. | PASS | LIVE, ID sama dan history tidak bertambah |
| P02-E09 | Conflicting duplicate ditolak. | PASS | LIVE dan DUP, 409 mempertahankan baseline |
| P02-E10 | Concurrent duplicate tetap aman. | PASS | Phase 01 test_concurrent_duplicates_across_two_app_instances |
| P02-E11 | Retry tidak menggandakan reading. | PASS | LIVE, respons hilang lalu retry 200 dengan 1 unique reading |
| P02-E12 | Invalid reading tidak menjadi latest valid reading. | PASS | LIVE, structured-invalid tersimpan di latest_received |

### H. Retry dan koneksi

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-R01 | Request memiliki timeout. | PASS | RETRY, timeout dipasang pada request |
| P02-R02 | Connection failure ditangani. | PASS | RETRY, connection refused mock |
| P02-R03 | Timeout ditangani. | PASS | RETRY dan LIVE, proxy loopback menahan respons |
| P02-R04 | Transient 5xx ditangani. | PASS | RETRY dan EXHAUST, 503 terkendali |
| P02-R05 | Retry terbatas. | PASS | EXHAUST dan LIMIT |
| P02-R06 | Retry menggunakan sample ID yang sama. | PASS | RETRY dan LIVE |
| P02-R07 | Retry menggunakan payload yang sama. | PASS | RETRY dan LIVE, byte payload persis sama |
| P02-R08 | 401 menghentikan pengiriman tidak sah. | PASS | PREFLIGHT, PERMANENT dan LIVE |
| P02-R09 | 403 menghentikan pengiriman tidak sah. | PASS | PERMANENT, 403 di luar probe menghentikan run |
| P02-R10 | 422 tidak di-retry terus-menerus. | PASS | PERMANENT, 422 tanpa retry |
| P02-R11 | 409 conflict tidak dibuat menjadi sample baru secara diam-diam. | PASS | PERMANENT, DUP dan LIVE, konflik tidak mendapat ID baru |
| P02-R12 | 429 ditangani secara bounded. | PASS | LIMIT, 429 Retry-After dan batas waktu tunggu |
| P02-R13 | Response ambigu diuji melalui retry idempotent. | PASS | LIVE, proxy mendapat 201 lalu retry 200 |
| P02-R14 | Tidak ada infinite retry. | PASS | EXHAUST dan DEADLINE |
| P02-R15 | HTTP connection ditutup dengan benar. | PASS | PREFLIGHT, RETRY, INTERRUPT dan OFFLINE |

### I. Device offline dan reconnect

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-O01 | Simulator dapat berhenti mengirim. | PASS | OFFLINE, jeda CLI di tengah run |
| P02-O02 | Device status awal terbaca. | PASS | LIVE dan OFFLINE, NEVER_SEEN setelah preflight |
| P02-O03 | Freshness berubah ketika tidak ada data. | PASS | OFFLINE, latest state dari FRESH ke STALE |
| P02-O04 | Backend mendeteksi stale/offline sesuai konfigurasinya. | PASS | OFFLINE, cutoff satu detik pada backend sementara |
| P02-O05 | Tidak ada direct DB status manipulation. | PASS | OFFLINE, seluruh perubahan diamati lewat API |
| P02-O06 | Simulator melanjutkan pengiriman. | PASS | OFFLINE, CLI lanjut selepas jeda |
| P02-O07 | Backend menerima reading baru. | PASS | OFFLINE, 2 unique readings |
| P02-O08 | Device status kembali recent/online. | PASS | OFFLINE, status ONLINE dan FRESH |
| P02-O09 | Reading lama tidak dianggap fresh. | PASS | OFFLINE, backlog tetap STALE ketika device ONLINE |
| P02-O10 | Offline test berjalan tanpa harus menunggu default interval penuh. | PASS | OFFLINE, interval demo .03 detik dan jeda 3 detik |

### J. Profil data penyiraman

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-W01 | Before-watering profile tersedia. | PASS | PROFILES dan LIVE |
| P02-W02 | Delayed-reading profile tersedia. | PASS | SCHED dan LIVE |
| P02-W03 | Recovery soil profile tersedia. | PASS | PROFILES dan LIVE |
| P02-W04 | Still-low soil profile tersedia. | PASS | PROFILES dan LIVE |
| P02-W05 | Profile menghasilkan sequence yang benar. | PASS | PROFILES dan LIVE, riwayat diverifikasi berurutan |
| P02-W06 | Tidak menciptakan watering log riil. | PASS | OPENAPI dan audit daftar rute simulator |
| P02-W07 | Tidak mengaktifkan pompa. | PASS | OPENAPI dan audit scope tanpa aktuator |
| P02-W08 | Tidak mengimplementasikan notification engine sebelum Phase 05. | PASS | OPENAPI dan audit scope Phase 02 |
| P02-W09 | Tidak mengklaim recovery secara otomatis hanya dari generator. | PASS | PROFILES dan LIVE, hasil berisi reading saja |

### K. CLI dan runtime

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-CLI01 | Help tersedia. | PASS | HELP |
| P02-CLI02 | List scenarios tersedia. | PASS | HELP |
| P02-CLI03 | Run scenario berjalan. | PASS | LIVE dan OFFLINE |
| P02-CLI04 | Custom count bekerja. | PASS | LIVE, normal count=10 |
| P02-CLI05 | Custom interval bekerja. | PASS | SCHED, LIVE dan OFFLINE |
| P02-CLI06 | Configurable seed bekerja. | PASS | CLI-SEED |
| P02-CLI07 | Limited run berhenti otomatis. | PASS | SCHED dan LIVE |
| P02-CLI08 | Ctrl+C berhenti dengan aman. | PASS | OFFLINE, proses CLI nyata menerima Ctrl+C dan keluar 130 |
| P02-CLI09 | Error menghasilkan exit status sesuai. | PASS | HELP, LIVE dan OFFLINE, exit 0/1/2/130 sesuai kondisi |
| P02-CLI10 | Execution summary tersedia. | PASS | CLI-SEED, LIVE dan OFFLINE |
| P02-CLI11 | Generated/accepted/failed dibedakan. | PASS | RETRY, EXHAUST, DUP dan LIVE |
| P02-CLI12 | Credential tidak muncul pada log. | PASS | HELP, CLI-SEED, PERMANENT dan LIVE |
| P02-CLI13 | Tidak ada background process yang tertinggal tanpa izin. | PASS | LIVE dan OFFLINE, proses simulator/Uvicorn ditutup. Audit proses lokal. |

### L. Regresi akhir

| ID | Pemeriksaan | Status | Bukti |
|---|---|---|---|
| P02-END01 | Seluruh simulator tests PASS. | PASS | Suite unittest, 23 tes simulator |
| P02-END02 | Seluruh backend tests existing PASS. | PASS | Suite unittest, 34 tes backend Phase 01 |
| P02-END03 | Seluruh foundation tests PASS. | PASS | Suite unittest, 6 tes foundation |
| P02-END04 | Actual HTTP runtime smoke test PASS. | PASS | LIVE, REAL dan OFFLINE |
| P02-END05 | Simulation database isolation PASS. | PASS | REAL dan baseline DB development identik |
| P02-END06 | Prototype website unchanged. | PASS | HASH website |
| P02-END07 | Prototype APK unchanged. | PASS | HASH APK HTML |
| P02-END08 | Dokumentasi simulator tersedia. | PASS | simulator/README.md dan SIMULATION_PLAN.md |
| P02-END09 | API contract tetap sinkron. | PASS | OPENAPI dan API_CONTRACT.md |
| P02-END10 | TASKS.md diperbarui. | PASS | TASKS.md |
| P02-END11 | PROGRESS.md diperbarui. | PASS | PROGRESS.md |
| P02-END12 | CHANGELOG.md diperbarui. | PASS | CHANGELOG.md |
| P02-END13 | Phase 03 belum diimplementasikan. | PASS | OPENAPI, audit file UI dan scope Phase 02 |
| P02-END14 | Tidak ada commit/push tanpa izin. | PASS | Audit Git awal/akhir, folder ekstraksi tanpa .git |

## Hasil acceptance Phase 03

**PASS, 30 Desember 2026 WIB.** 187 ID acceptance A–N. Sebanyak 76 tes otomatis lulus (65 Python, 9 Node, 2 browser). Validator foundation dan pemeriksaan visual tercatat terpisah. Gate P03.01–P03.07 di atas dirinci oleh matriks ini. [Checkpoint, perintah dan integritas](../PROGRESS.md) · [Perbandingan visual lima viewport](evidence/phase03/comparison.png)

| Kode bukti | Pemeriksaan yang dijalankan |
|---|---|
| ROOT / ROADMAP / BASE | Root ZIP diperiksa, Git tidak tersedia pada direktori proyek. Gate foundation, revisi 34 ID, Phase 01 164 ID dan Phase 02 150 ID tercatat. Preflight mengulang validator dan 63 tes. |
| HASH / FILES | Validator memeriksa SHA-256 dua prototype. Hash manifest dan database development juga dicocokkan. Inventaris perubahan dan status phase ada di PROGRESS, TASKS, ROADMAP dan CHANGELOG. |
| PY / MIG | Discovery menjalankan 6 tes foundation, 34 backend lama, 23 simulator dan 2 integrasi web. Suite migrasi menguji migrasi ulang, SQLite FK, rollback, identitas mode serta penolakan schema salah. |
| CONTRACT / OWNER / ASSET | Suite Phase 01 memeriksa OpenAPI, auth, CORS, health dan Swagger. `test_phase03_web_api.py` memeriksa metadata, filter numerik, scope owner/perangkat, 401/404/422, CSP dan batas mount aset. Browser memuat CSS, modul JS, sprite serta Chart.js. |
| HTTP | `apps/web/tests/browser.py` meluncurkan Chrome, backend Uvicorn, CLI provisioning dan migrasi uji. Halaman /app/ memakai fetch pada origin yang sama. Tidak ada pageerror atau kegagalan aset. |
| AUTH / NAV | Browser menguji login salah/benar, login wajib, logout, 401 dari /me setelah pencabutan, reload, back, form kosong, storage kosong dan polling berhenti. Enam menu, aria-current, fokus keyboard dan dialog diuji. Kontrol threshold serta aksi fase lanjutan diperiksa di DOM. |
| SCOPE | Dua tanaman dan dua perangkat pada tanaman utama. Peralihan scope menghapus kartu lama dan menampilkan hasil baru/empty. Respons lama ditahan saat beralih tanaman. Nama dan catatan berisi markup tampil sebagai teks. |
| SIM / FRESH | CLI mengirim normal, drying, low-moisture, wet-soil, high-temperature, low-light, duplicate dan structured-invalid. ID baris serta empat kartu dibandingkan dengan latest dan history. Silence menghasilkan Offline dan stale, sampel berikutnya Online. Pemblokiran request di browser menampilkan pesan kegagalan dan data terakhir. |
| REAL | Tes browser kedua memakai DB REAL sementara, satu fixture fisik berlabel test dan token 8 detik. Sumber REAL, lux nol, expiry dan 401 dari history diperiksa. Tidak ada bukti pengukuran perangkat fisik. |
| NODE | Sembilan tes `apps/web/tests/logic.test.js` mencakup WIB, null/nol, provenance yang konflik, stale, gap dan kronologi, CSV dan formula, respons API rusak, timeout, 401 dan lifecycle polling. |
| CHART / HISTORY | Chart.js hidup di Chrome. Dataset keempat parameter dibandingkan dengan history terurut. Callback tooltip dicocokkan dengan waktu tabel, nilai dan satuan. Pilihan 6 jam diverifikasi pada query HTTP. Tanggal terbalik, periode kosong, reset halaman, urutan ID dan cleanup chart diuji. |
| CSV | Chrome mengunduh halaman kedua. Tes mem-parsing berkas UTF-8 BOM dengan parser CSV, lalu mencocokkan sembilan kolom, jumlah record, timestamp asli, provenance dan setiap nilai terhadap API. Pemblokiran request menghasilkan umpan balik. Pencabutan sesi sebelum ekspor menghasilkan login ulang dan nol unduhan. |
| VIS | Screenshot referensi dan website masing-masing pada 1440×900, 1280×800, 768×1024, 390×844, 360×800. Dibandingkan secara visual. Browser mengukur overflow halaman dan lebar kanvas, memverifikasi scroll tabel mobile serta membandingkan font judul, background sidebar dan radius kartu. |
| AUDIT | Pemeriksaan kode produksi `apps/web/assets/js`, HTML, mount statis dan render DOM. Credential pengirim tetap di proses simulator. Sesi browser memakai memori, nama tanaman/notes memakai textContent, API tetap mewajibkan owner. Cakupan audit adalah implementasi lokal Phase 03. |

| ID | Kriteria | Status | Bukti |
|---|---|---|---|
| P03-F01 | Project root valid. | PASS | ROOT |
| P03-F02 | Software-first roadmap aktif. | PASS | ROADMAP |
| P03-F03 | Phase 01 prerequisite terverifikasi. | PASS | BASE |
| P03-F04 | Phase 02 prerequisite terverifikasi. | PASS | BASE |
| P03-F05 | Foundation validator PASS. | PASS | HASH |
| P03-F06 | Foundation tests PASS. | PASS | PY |
| P03-F07 | Phase 01 regression tests PASS. | PASS | PY |
| P03-F08 | Phase 02 regression tests PASS. | PASS | PY |
| P03-F09 | API contract tetap kompatibel. | PASS | CONTRACT |
| P03-F10 | Database migration tetap valid. | PASS | MIG |
| P03-D01 | Website SHA-256 before sesuai. | PASS | HASH |
| P03-D02 | APK SHA-256 before sesuai. | PASS | HASH |
| P03-D03 | Website implementation di apps/web. | PASS | FILES |
| P03-D04 | Layout mengikuti prototype website. | PASS | VIS |
| P03-D05 | Sidebar/navigation sesuai referensi. | PASS | VIS |
| P03-D06 | Design tokens sesuai referensi. | PASS | VIS |
| P03-D07 | Typography sesuai referensi. | PASS | VIS |
| P03-D08 | Sensor cards sesuai referensi. | PASS | VIS |
| P03-D09 | Chart styling sesuai referensi. | PASS | VIS |
| P03-D10 | Tidak ada redesign generik. | PASS | VIS |
| P03-D11 | Screenshot comparison dilakukan. | PASS | VIS |
| P03-D12 | Website SHA-256 akhir unchanged. | PASS | HASH |
| P03-D13 | APK SHA-256 akhir unchanged. | PASS | HASH |
| P03-W01 | Website server dapat dijalankan. | PASS | HTTP |
| P03-W02 | Website URL dapat diakses. | PASS | HTTP |
| P03-W03 | CSS berhasil dimuat. | PASS | ASSET |
| P03-W04 | JavaScript berhasil dimuat. | PASS | ASSET |
| P03-W05 | Chart.js berhasil dimuat. | PASS | CHART |
| P03-W06 | Tidak ada broken asset penting. | PASS | ASSET |
| P03-W07 | Tidak ada fatal console error pada flow normal. | PASS | HTTP |
| P03-W08 | Health API tetap berfungsi. | PASS | CONTRACT |
| P03-W09 | Swagger tetap berfungsi. | PASS | CONTRACT |
| P03-W10 | Server tidak mengekspos root repo. | PASS | ASSET |
| P03-A01 | Halaman login tersedia. | PASS | AUTH |
| P03-A02 | Login valid berhasil. | PASS | AUTH |
| P03-A03 | Login invalid ditolak. | PASS | AUTH |
| P03-A04 | Error login ditampilkan. | PASS | AUTH |
| P03-A05 | Unauthenticated dashboard ditolak. | PASS | AUTH |
| P03-A06 | Expired token ditangani. | PASS | REAL |
| P03-A07 | Logout berhasil. | PASS | AUTH |
| P03-A08 | Session invalidated sesuai backend. | PASS | AUTH |
| P03-A09 | Data user lama dibersihkan dari UI. | PASS | AUTH |
| P03-A10 | User lain tidak dapat membaca data plant/device yang tidak diizinkan. | PASS | OWNER |
| P03-A11 | Password tidak tersimpan di browser. | PASS | AUTH + AUDIT |
| P03-A12 | Device credential tidak terekspos. | PASS | AUDIT + OWNER |
| P03-N01 | Ringkasan dapat dibuka. | PASS | NAV |
| P03-N02 | Riwayat Sensor dapat dibuka. | PASS | NAV |
| P03-N03 | Prediksi AI dapat dibuka. | PASS | NAV |
| P03-N04 | Penyiraman dapat dibuka. | PASS | NAV |
| P03-N05 | Telegram Bot dapat dibuka. | PASS | NAV |
| P03-N06 | Pengaturan dapat dibuka. | PASS | NAV |
| P03-N07 | Active navigation state benar. | PASS | NAV |
| P03-N08 | Refresh halaman tidak merusak routing. | PASS | AUTH |
| P03-N09 | Browser navigation berfungsi. | PASS | NAV |
| P03-N10 | Keyboard navigation berfungsi. | PASS | NAV |
| P03-M01 | Soil moisture berasal dari API. | PASS | SIM |
| P03-M02 | Temperature berasal dari API. | PASS | SIM |
| P03-M03 | RH berasal dari API. | PASS | SIM |
| P03-M04 | Light lux berasal dari API. | PASS | SIM |
| P03-M05 | Nilai sesuai database/backend. | PASS | SIM + PY |
| P03-M06 | Unit benar. | PASS | SIM |
| P03-M07 | Timestamp sesuai. | PASS | CHART |
| P03-M08 | Timestamp ditampilkan WIB. | PASS | CHART |
| P03-M09 | Plant selection bekerja. | PASS | SCOPE |
| P03-M10 | Device selection bekerja jika relevan. | PASS | SCOPE |
| P03-M11 | Pergantian plant memperbarui data. | PASS | SCOPE |
| P03-M12 | Null tidak dianggap nol. | PASS | SIM + NODE |
| P03-M13 | Nol valid ditampilkan. | PASS | REAL + SIM |
| P03-M14 | Missing reading memiliki empty state. | PASS | SCOPE |
| P03-M15 | Quality invalid ditangani. | PASS | SIM |
| P03-M16 | Data stale ditandai. | PASS | FRESH |
| P03-M17 | Device status sesuai backend. | PASS | FRESH |
| P03-M18 | Mode SIMULASI ditampilkan. | PASS | SIM |
| P03-M19 | Tidak ada fake sensor fallback. | PASS | NODE + SIM |
| P03-L01 | Initial data fetch berhasil. | PASS | HTTP |
| P03-L02 | Reading baru otomatis tampil. | PASS | SIM |
| P03-L03 | Polling interval configurable. | PASS | CONTRACT + HTTP |
| P03-L04 | Polling tidak membuat data baru. | PASS | SIM + AUDIT |
| P03-L05 | Tidak ada duplicate timers. | PASS | NODE |
| P03-L06 | Polling berhenti saat logout. | PASS | AUTH |
| P03-L07 | Request plant lama tidak menimpa plant yang sedang dipilih. | PASS | SCOPE |
| P03-L08 | Network failure ditangani. | PASS | FRESH |
| P03-L09 | Data lama diberi stale/error label. | PASS | FRESH |
| P03-L10 | Reconnect memperbarui data. | PASS | FRESH |
| P03-CH01 | Chart menggunakan history API. | PASS | CHART |
| P03-CH02 | Grafik kelembapan tanah tersedia. | PASS | CHART |
| P03-CH03 | Grafik suhu tersedia. | PASS | CHART |
| P03-CH04 | Grafik RH tersedia. | PASS | CHART |
| P03-CH05 | Grafik cahaya tersedia. | PASS | CHART |
| P03-CH06 | Tooltip akurat. | PASS | CHART |
| P03-CH07 | Timestamp dan unit benar. | PASS | CHART |
| P03-CH08 | Data kronologis. | PASS | CHART |
| P03-CH09 | Parameter filter berfungsi. | PASS | CHART |
| P03-CH10 | Time range filter berfungsi. | PASS | HISTORY |
| P03-CH11 | Empty chart state tersedia. | PASS | HISTORY |
| P03-CH12 | Missing data tidak direkayasa. | PASS | NODE + CHART |
| P03-CH13 | Chart instance cleanup berjalan. | PASS | NAV |
| P03-CH14 | Chart responsive. | PASS | VIS |
| P03-CH15 | History table menampilkan data API. | PASS | HISTORY |
| P03-CH16 | Pagination berjalan. | PASS | HISTORY |
| P03-CH17 | Invalid date range ditangani. | PASS | HISTORY |
| P03-CH18 | Duplicate tidak muncul sebagai reading berbeda. | PASS | SIM + HISTORY |
| P03-E01 | Export button menghasilkan file. | PASS | CSV |
| P03-E02 | Header CSV benar. | PASS | CSV |
| P03-E03 | Row count sesuai scope export. | PASS | CSV |
| P03-E04 | Nilai CSV sesuai API. | PASS | CSV |
| P03-E05 | Timestamp CSV tetap akurat. | PASS | CSV |
| P03-E06 | Source SIMULASI/REAL tersedia. | PASS | CSV + NODE |
| P03-E07 | Text escaping berfungsi. | PASS | NODE |
| P03-E08 | Formula injection ditangani. | PASS | NODE |
| P03-E09 | Unauthorized export ditolak. | PASS | AUTH + CSV |
| P03-E10 | Export failure ditangani. | PASS | CSV |
| P03-S01 | Prediction page tersedia. | PASS | NAV |
| P03-S02 | Unavailable prediction ditampilkan jujur. | PASS | NAV |
| P03-S03 | Tidak ada forecast palsu. | PASS | NAV + AUDIT |
| P03-S04 | Tidak ada fake AI accuracy. | PASS | NAV + AUDIT |
| P03-S05 | Penyiraman page tersedia. | PASS | NAV |
| P03-S06 | Tidak ada fake watering history. | PASS | NAV |
| P03-S07 | Tidak ada fake watering persistence. | PASS | NAV + AUDIT |
| P03-S08 | Tidak ada kontrol pompa. | PASS | AUDIT |
| P03-S09 | Telegram page tersedia. | PASS | NAV |
| P03-S10 | Tidak ada klaim Telegram connected palsu. | PASS | NAV |
| P03-S11 | Pengaturan page tersedia. | PASS | NAV |
| P03-S12 | Threshold yang belum implemented tidak disimpan secara palsu. | PASS | NAV + AUDIT |
| P03-S13 | Future feature controls disabled atau memiliki feedback yang jelas. | PASS | NAV |
| P03-S14 | Phase 04 dan Phase 05 belum dimulai. | PASS | FILES |
| P03-U01 | Desktop 1440×900 diuji. | PASS | VIS |
| P03-U02 | Laptop 1280×800 diuji. | PASS | VIS |
| P03-U03 | Tablet sekitar 768 px diuji. | PASS | VIS |
| P03-U04 | Mobile sekitar 390 px diuji. | PASS | VIS |
| P03-U05 | Mobile 360 px diuji. | PASS | VIS |
| P03-U06 | Tidak ada unintended horizontal overflow. | PASS | VIS |
| P03-U07 | Sidebar/mobile navigation berfungsi. | PASS | VIS + NAV |
| P03-U08 | Text tidak terpotong secara keliru. | PASS | VIS |
| P03-U09 | Chart tidak keluar container. | PASS | VIS |
| P03-U10 | Tabel dapat digunakan pada mobile. | PASS | VIS |
| P03-U11 | Form dapat digunakan. | PASS | AUTH + HISTORY |
| P03-U12 | Label input jelas. | PASS | VIS + AUDIT |
| P03-U13 | Icon button memiliki accessible label. | PASS | NAV + AUDIT |
| P03-U14 | Focus indicator tersedia. | PASS | NAV |
| P03-U15 | Loading state tersedia. | PASS | SCOPE |
| P03-U16 | Empty state tersedia. | PASS | SCOPE |
| P03-U17 | Error feedback tersedia. | PASS | FRESH + AUTH |
| P03-SEC01 | Tidak ada frontend secret. | PASS | AUDIT |
| P03-SEC02 | Tidak ada device token. | PASS | AUDIT |
| P03-SEC03 | Tidak ada password disclosure. | PASS | AUTH + AUDIT |
| P03-SEC04 | XSS text injection ditangani. | PASS | SCOPE |
| P03-SEC05 | Authorization backend dipertahankan. | PASS | OWNER |
| P03-SEC06 | Unauthorized resource ditolak. | PASS | OWNER |
| P03-SEC07 | CSV injection ditangani. | PASS | NODE |
| P03-SEC08 | CORS sesuai environment. | PASS | CONTRACT |
| P03-SEC09 | Database tidak terekspos. | PASS | ASSET |
| P03-SEC10 | .env tidak terekspos. | PASS | ASSET |
| P03-I01 | Backend SIMULATION dapat dijalankan. | PASS | HTTP |
| P03-I02 | Virtual device autentikasi berhasil. | PASS | SIM |
| P03-I03 | Simulator normal tampil di website. | PASS | SIM |
| P03-I04 | Drying sequence tampil di history. | PASS | SIM |
| P03-I05 | Low-moisture reading tampil. | PASS | SIM |
| P03-I06 | Wet-soil reading tampil. | PASS | SIM |
| P03-I07 | High-temperature reading tampil. | PASS | SIM |
| P03-I08 | Low-light reading tampil. | PASS | SIM |
| P03-I09 | Auto refresh menampilkan sample baru. | PASS | SIM |
| P03-I10 | Invalid sample tidak dianggap valid. | PASS | SIM |
| P03-I11 | Duplicate tidak menambah reading ganda. | PASS | SIM |
| P03-I12 | Device offline tampil. | PASS | FRESH |
| P03-I13 | Device reconnect tampil. | PASS | FRESH |
| P03-I14 | UI values sama dengan API values. | PASS | SIM |
| P03-I15 | Export CSV sesuai data simulator. | PASS | CSV |
| P03-I16 | Data real tidak tercampur simulasi. | PASS | REAL + PY |
| P03-END01 | Frontend automated tests PASS. | PASS | NODE |
| P03-END02 | Backend regression tests PASS. | PASS | PY |
| P03-END03 | Simulator regression tests PASS. | PASS | PY |
| P03-END04 | Browser E2E mandatory tests PASS. | PASS | HTTP |
| P03-END05 | Visual review selesai dengan evidence. | PASS | VIS |
| P03-END06 | Runtime HTTP integration PASS. | PASS | HTTP |
| P03-END07 | Prototype website unchanged. | PASS | HASH |
| P03-END08 | Prototype APK unchanged. | PASS | HASH |
| P03-END09 | Foundation validator PASS. | PASS | HASH |
| P03-END10 | README diperbarui. | PASS | FILES |
| P03-END11 | Web README diperbarui. | PASS | FILES |
| P03-END12 | API contract sinkron. | PASS | CONTRACT |
| P03-END13 | TASKS.md diperbarui. | PASS | FILES |
| P03-END14 | PROGRESS.md diperbarui. | PASS | FILES |
| P03-END15 | CHANGELOG.md diperbarui. | PASS | FILES |
| P03-END16 | Tidak ada deployment tanpa izin. | PASS | ROOT |
| P03-END17 | Tidak ada commit/push tanpa izin. | PASS | ROOT |
| P03-END18 | Phase 04 belum diimplementasikan. | PASS | FILES |

## Hasil acceptance Phase 04

**PASS, 30 Desember 2026 WIB.** Seluruh 211 ID A–O. Total 84 tes lulus, 0 kegagalan, 0 error, 0 skip. Gate P04.01–P04.06 dirinci di bawah. [Perintah dan hasil runtime](../PROGRESS.md#phase-04--threshold--device-settings) · [Perbandingan visual](evidence/phase04/comparison.png)

| Kode bukti | Pemeriksaan |
|---|---|
| ENV | Root Windows dan roadmap diperiksa. Acceptance Phase 00, revisi software-first, Phase 01 (164 ID), Phase 02 (150 ID) dan Phase 03 (187 ID) tersedia. Preflight menjalankan 65 tes Python. Database uji bersifat sementara. |
| HASH | Validator foundation dan SHA-256 sebelum/sesudah untuk dua prototype, manifest, serta pemeriksaan hash database development. |
| REG | Discovery Python, 72 tes termasuk 6 foundation, 34 backend lama, 23 simulator, 2 API web, 7 Phase 04. Node menjalankan 9 tes logika. OpenAPI menguji daftar endpoint dan bearer. Phase 01 membuktikan device auth, rotasi, SQL terikat, dan kebijakan CORS. |
| NAV | Dua alur Chrome Phase 03 diulang. Enam menu, expired session fixture REAL, logout, offline/stale dan reconnect, Chart.js, history, CSV, dan validasi aset lulus. |
| MIG | `test_backfill_constraints_rerun_and_concurrent_initialization` migrasi fixture 0001 dengan user, tanaman, perangkat dan reading terisi. Record sebelum/sesudah identik. Rerun konkuren, UNIQUE/FK, rollback, dan inisialisasi empat tanaman konkuren diperiksa. |
| API | `test_defaults_noop_reset_and_history_preservation` mencocokkan default, GET, perubahan aktual, batas 1/99, no-op, reset, versi dan history. Tes Chrome mengeksekusi PUT, POST reset dan GET terhadap Uvicorn nyata. |
| INVALID | `test_invalid_payloads_leave_time_and_version_unchanged` mencakup soil negatif, nol, 100, pecahan, tipe, null, range terbalik/sama, precision, NaN/Infinity, toggle dan protected fields pada 422. Versi serta timestamp tetap. |
| EDGE | `test_current_boundaries_and_quality` membandingkan tiga posisi soil, min/max lingkungan, data kosong, invalid, stale, nonaktif dan offline. |
| VERSION | Dua PUT HTTP konkuren dengan versi sama menghasilkan satu 200 dan satu 409. Reset dan no-op dari versi stale ditolak. Test Chrome mempertahankan draft sampai pengguna memuat konfigurasi terbaru. |
| OWNER | Tes API menolak user tanpa bearer, token perangkat, bearer yang dicabut, akses lintas akun dan injeksi identifier/kind. Tes regresi Phase 01 mencakup penolakan SQL injection pada input dan credential rotation. |
| MODE | `test_simulation_and_real_settings_are_separate` menjalankan dua SQLite mode terpisah dengan ID tanaman sama. Update/reset SIMULATION tidak mengubah record REAL dan token simulasi ditolak oleh REAL. |
| WEB | `test_phase04_settings_and_restart` menguji loading, field dan tombol penyimpanan, request gagal yang mempertahankan draft, pencegahan submit ganda, rename, markup sebagai teks, konfirmasi navigasi/reset, 409 sesi kedua, polling konfigurasi bersih, reload/login ulang, dan storage browser kosong. |
| SAMPLES | Runner Phase 02 mengirim sampel ke Uvicorn. ID/baris dan status API dicocokkan dengan UI. Soil 35% beralih dari atas batas 30% menjadi mencapai/di bawah batas 40% tanpa write telemetri. Uji suhu, RH, cahaya, disable/enable, duplicate dan invalid dicatat di PROGRESS. |
| RESTART | Server loopback dihentikan dan dimulai lagi pada SQLite uji yang sama. Konfigurasi hasil reset, versi dan history identik. Sampel normal baru tetap diterima dan dievaluasi dengan versi yang sama. |
| VISUAL | Sepuluh screenshot resolusi asli dan satu dialog reset. Perbandingan 1440×900, 1280×800, 768×1024, 390×844 dan 360×800. Browser memeriksa overflow dan fokus keyboard. Panel perangkat memakai inventaris aktual pada posisi panel skenario referensi. |
| AUDIT / DOC | Pemeriksaan aset publik, perubahan backend dan web, Git tanpa metadata, scope roadmap, dokumentasi, serta proses uji sendiri yang ditutup. Pengujian APK, hardware, transport Telegram dan hosting berada pada phase masing-masing. |

| ID | Kriteria | Status | Bukti |
|---|---|---|---|
| P04-F01 | Project root valid. | PASS | ENV |
| P04-F02 | Software-first roadmap aktif. | PASS | ENV |
| P04-F03 | Phase 00–03 prerequisite diperiksa. | PASS | ENV |
| P04-F04 | Foundation validator PASS. | PASS | HASH |
| P04-F05 | Foundation tests PASS. | PASS | REG |
| P04-F06 | Backend Phase 01 tests PASS. | PASS | REG |
| P04-F07 | Simulator Phase 02 tests PASS. | PASS | REG |
| P04-F08 | Website Phase 03 tests PASS. | PASS | REG + NAV |
| P04-F09 | API compatibility dipertahankan. | PASS | REG + API |
| P04-F10 | Existing database tidak dihapus. | PASS | MIG + HASH |
| P04-DB01 | Threshold settings table tersedia. | PASS | MIG |
| P04-DB02 | Migration dapat dijalankan. | PASS | MIG |
| P04-DB03 | Migration rerun aman. | PASS | MIG |
| P04-DB04 | Foreign key valid. | PASS | MIG |
| P04-DB05 | Unique plant configuration enforced. | PASS | MIG |
| P04-DB06 | Existing plant mendapat default config. | PASS | MIG |
| P04-DB07 | New plant mendapat config yang valid. | PASS | MIG + API |
| P04-DB08 | Config tidak duplikat saat GET. | PASS | MIG + API |
| P04-DB09 | Concurrent initialization aman. | PASS | MIG |
| P04-DB10 | Existing users tetap tersedia. | PASS | MIG |
| P04-DB11 | Existing plants/devices tetap tersedia. | PASS | MIG |
| P04-DB12 | Existing sensor history tidak hilang. | PASS | MIG |
| P04-DB13 | Configuration persists after restart. | PASS | RESTART |
| P04-DB14 | Failed transaction tidak mengubah config. | PASS | MIG |
| P04-SO01 | Default soil threshold benar. | PASS | API |
| P04-SO02 | Threshold 1% diterima. | PASS | API |
| P04-SO03 | Threshold 99% diterima. | PASS | API |
| P04-SO04 | Threshold 0% ditolak. | PASS | INVALID |
| P04-SO05 | Threshold 100% ditolak. | PASS | INVALID |
| P04-SO06 | Nilai negatif ditolak. | PASS | INVALID |
| P04-SO07 | Decimal ditolak jika contract integer. | PASS | INVALID |
| P04-SO08 | Null ditolak. | PASS | INVALID |
| P04-SO09 | Tipe data invalid ditolak. | PASS | INVALID |
| P04-SO10 | Current di atas threshold benar. | PASS | EDGE |
| P04-SO11 | Current sama dengan threshold benar. | PASS | EDGE |
| P04-SO12 | Current di bawah threshold benar. | PASS | EDGE |
| P04-SO13 | Reading soil invalid ditangani. | PASS | EDGE |
| P04-SO14 | Missing reading tidak dianggap nol. | PASS | EDGE |
| P04-EN01 | Temperature min/max tersimpan. | PASS | API + WEB |
| P04-EN02 | Humidity min/max tersimpan. | PASS | API + WEB |
| P04-EN03 | Light min/max tersimpan. | PASS | API + WEB |
| P04-EN04 | Min lebih besar dari max ditolak. | PASS | INVALID |
| P04-EN05 | Min sama dengan max ditolak. | PASS | INVALID |
| P04-EN06 | Invalid temperature range ditolak. | PASS | INVALID |
| P04-EN07 | RH di luar 0–100 ditolak. | PASS | INVALID |
| P04-EN08 | Negative lux ditolak. | PASS | INVALID |
| P04-EN09 | Lux di luar batas contract ditolak. | PASS | INVALID |
| P04-EN10 | NaN dan Infinity ditolak. | PASS | INVALID |
| P04-EN11 | Exact minimum dianggap within range. | PASS | EDGE |
| P04-EN12 | Exact maximum dianggap within range. | PASS | EDGE |
| P04-EN13 | Below minimum terdeteksi. | PASS | EDGE + SAMPLES |
| P04-EN14 | Above maximum terdeteksi. | PASS | EDGE + SAMPLES |
| P04-EN15 | Temperature enable/disable bekerja. | PASS | EDGE + SAMPLES |
| P04-EN16 | Humidity enable/disable bekerja. | PASS | EDGE + WEB |
| P04-EN17 | Light enable/disable bekerja. | PASS | SAMPLES |
| P04-EN18 | Light default disabled. | PASS | API |
| P04-EN19 | Disabled range tidak menjadi violation. | PASS | EDGE |
| P04-EN20 | Disabled range tetap memiliki konfigurasi yang valid. | PASS | INVALID |
| P04-API01 | GET threshold berhasil. | PASS | API |
| P04-API02 | Update threshold berhasil. | PASS | API |
| P04-API03 | Response sesuai schema. | PASS | API + REG |
| P04-API04 | Invalid payload ditolak. | PASS | INVALID |
| P04-API05 | Unknown protected field ditolak. | PASS | INVALID |
| P04-API06 | Update bersifat atomic. | PASS | API + VERSION |
| P04-API07 | Reset threshold tersedia. | PASS | API + WEB |
| P04-API08 | Reset mengembalikan default. | PASS | API + WEB |
| P04-API09 | Reset tidak menghapus sensor data. | PASS | API + WEB |
| P04-API10 | OpenAPI contract sesuai implementation. | PASS | REG |
| P04-API11 | Error response konsisten. | PASS | INVALID + VERSION |
| P04-API12 | GET tidak mengubah konfigurasi. | PASS | API |
| P04-V01 | Initial config version valid. | PASS | API |
| P04-V02 | Update menaikkan version sesuai contract. | PASS | API + WEB |
| P04-V03 | Invalid update tidak menaikkan version. | PASS | INVALID |
| P04-V04 | Failed update tidak mengubah config. | PASS | INVALID + MIG |
| P04-V05 | Stale version ditolak. | PASS | VERSION |
| P04-V06 | Concurrent updates aman. | PASS | VERSION |
| P04-V07 | Conflict response 409 sesuai contract. | PASS | VERSION |
| P04-V08 | Server configuration tetap konsisten. | PASS | VERSION |
| P04-V09 | Frontend tidak melakukan blind overwrite. | PASS | WEB |
| P04-V10 | Reset menggunakan version protection. | PASS | VERSION |
| P04-ST01 | Soil status dihitung backend. | PASS | EDGE |
| P04-ST02 | Temperature status dihitung backend. | PASS | EDGE |
| P04-ST03 | RH status dihitung backend. | PASS | EDGE |
| P04-ST04 | Light status dihitung backend. | PASS | EDGE |
| P04-ST05 | Missing sensor status unknown. | PASS | EDGE |
| P04-ST06 | Invalid reading tidak dianggap normal. | PASS | EDGE |
| P04-ST07 | Stale reading tidak dianggap fresh. | PASS | EDGE |
| P04-ST08 | Offline state tetap ditangani. | PASS | EDGE + NAV |
| P04-ST09 | Current status mengikuti config terbaru. | PASS | WEB |
| P04-ST10 | Threshold update tidak membuat telemetry baru. | PASS | WEB |
| P04-ST11 | Threshold update tidak mengubah sensor reading. | PASS | WEB |
| P04-ST12 | Tidak ada fake prediction. | PASS | AUDIT + NAV |
| P04-P01 | Nama tanaman dibaca dari backend. | PASS | WEB |
| P04-P02 | Nama tanaman dapat diperbarui. | PASS | WEB |
| P04-P03 | Nama baru tampil di dashboard. | PASS | WEB |
| P04-P04 | Nama tidak valid ditolak. | PASS | OWNER |
| P04-P05 | Rename tidak membuat plant baru. | PASS | MIG + WEB |
| P04-P06 | Rename tidak menghapus history. | PASS | WEB |
| P04-P07 | Device ID tampil sesuai backend. | PASS | WEB |
| P04-P08 | Device name sesuai backend. | PASS | WEB |
| P04-P09 | Device rename bekerja jika didukung kontrak yang disepakati. | PASS | WEB |
| P04-P10 | Device mode/kind tidak dapat dipalsukan. | PASS | OWNER |
| P04-P11 | Last seen tampil benar. | PASS | WEB |
| P04-P12 | Device credential tidak terekspos. | PASS | OWNER + REG |
| P04-P13 | Credential rotation existing tetap PASS. | PASS | REG |
| P04-P14 | Device auth existing tetap PASS. | PASS | REG |
| P04-UI01 | Settings page dapat dibuka. | PASS | WEB |
| P04-UI02 | Form membaca API. | PASS | WEB |
| P04-UI03 | Soil threshold dapat diedit. | PASS | WEB |
| P04-UI04 | Temperature min/max dapat diedit. | PASS | WEB |
| P04-UI05 | Humidity min/max dapat diedit. | PASS | WEB |
| P04-UI06 | Light min/max dapat diedit. | PASS | WEB |
| P04-UI07 | Toggle threshold berfungsi. | PASS | WEB |
| P04-UI08 | Save button berfungsi. | PASS | WEB |
| P04-UI09 | Invalid input memiliki feedback. | PASS | WEB |
| P04-UI10 | Save loading state bekerja. | PASS | WEB |
| P04-UI11 | Double submit dicegah. | PASS | WEB |
| P04-UI12 | Save success berdasarkan API success. | PASS | WEB |
| P04-UI13 | Save failure ditampilkan. | PASS | WEB |
| P04-UI14 | Failed save mempertahankan draft. | PASS | WEB |
| P04-UI15 | Polling tidak overwrite dirty form. | PASS | WEB |
| P04-UI16 | Unsaved changes ditangani. | PASS | WEB |
| P04-UI17 | Reset memerlukan konfirmasi. | PASS | WEB |
| P04-UI18 | Reset berhasil setelah konfirmasi. | PASS | WEB |
| P04-UI19 | Conflict memiliki feedback jelas. | PASS | WEB |
| P04-UI20 | Nilai tersimpan setelah reload. | PASS | WEB |
| P04-UI21 | Tidak ada fake localStorage persistence. | PASS | WEB |
| P04-UI22 | Tidak ada fatal browser console error. | PASS | WEB |
| P04-D01 | Settings layout mengikuti prototype. | PASS | VISUAL |
| P04-D02 | Sidebar tidak berubah. | PASS | VISUAL |
| P04-D03 | Typography konsisten. | PASS | VISUAL |
| P04-D04 | Color system konsisten. | PASS | VISUAL |
| P04-D05 | Form konsisten dengan design system. | PASS | VISUAL |
| P04-D06 | Desktop visual review. | PASS | VISUAL |
| P04-D07 | Tablet visual review. | PASS | VISUAL |
| P04-D08 | Mobile visual review. | PASS | VISUAL |
| P04-D09 | Tidak ada unintended overflow. | PASS | VISUAL |
| P04-D10 | Label input jelas. | PASS | VISUAL |
| P04-D11 | Toggle dapat digunakan. | PASS | VISUAL + WEB |
| P04-D12 | Keyboard navigation dan focus bekerja. | PASS | VISUAL + NAV |
| P04-D13 | Website prototype hash unchanged. | PASS | HASH |
| P04-D14 | APK prototype hash unchanged. | PASS | HASH |
| P04-SY01 | Backend sebagai source of truth. | PASS | VERSION + WEB |
| P04-SY02 | Config persist setelah reload. | PASS | WEB |
| P04-SY03 | Config persist setelah logout/login. | PASS | WEB |
| P04-SY04 | Config persist setelah restart backend. | PASS | RESTART |
| P04-SY05 | Dua authorized browser session melihat config yang sama. | PASS | WEB |
| P04-SY06 | Stale draft conflict ditangani. | PASS | WEB |
| P04-SY07 | Dashboard threshold sesuai config terbaru. | PASS | WEB |
| P04-SY08 | Config tidak berubah karena polling. | PASS | WEB + SAMPLES |
| P04-SY09 | API siap digunakan oleh APK. | PASS | API |
| P04-SY10 | Tidak mengklaim APK live integration sudah diuji. | PASS | AUDIT |
| P04-I01 | Simulator normal tetap bekerja. | PASS | NAV + RESTART |
| P04-I02 | Drying profile tetap bekerja. | PASS | NAV + SAMPLES |
| P04-I03 | Low-moisture profile tetap bekerja. | PASS | SAMPLES |
| P04-I04 | Wet-soil profile tetap bekerja. | PASS | SAMPLES |
| P04-I05 | High-temperature status valid. | PASS | SAMPLES |
| P04-I06 | Low-temperature status valid. | PASS | SAMPLES |
| P04-I07 | High/low humidity status valid. | PASS | SAMPLES |
| P04-I08 | High/low light status valid. | PASS | SAMPLES |
| P04-I09 | Toggle light memengaruhi status, bukan nilai lux. | PASS | SAMPLES |
| P04-I10 | Invalid telemetry tetap ditangani. | PASS | SAMPLES |
| P04-I11 | Duplicate telemetry tidak mengganda. | PASS | SAMPLES |
| P04-I12 | Offline/reconnect tetap berfungsi. | PASS | NAV |
| P04-I13 | Simulator tidak mengubah settings. | PASS | SAMPLES |
| P04-I14 | Sensor readings tidak berubah saat threshold disimpan. | PASS | WEB |
| P04-I15 | Chart/history tetap berfungsi. | PASS | NAV + WEB |
| P04-I16 | Export CSV tetap berfungsi. | PASS | NAV + WEB |
| P04-SEC01 | SIMULATION settings terisolasi. | PASS | MODE |
| P04-SEC02 | REAL settings terisolasi. | PASS | MODE |
| P04-SEC03 | Simulation update tidak mengubah real. | PASS | MODE |
| P04-SEC04 | Simulation reset tidak mengubah real. | PASS | MODE |
| P04-SEC05 | Unauthenticated GET ditolak. | PASS | OWNER |
| P04-SEC06 | Unauthenticated update ditolak. | PASS | OWNER |
| P04-SEC07 | Cross-user GET ditolak. | PASS | OWNER |
| P04-SEC08 | Cross-user update ditolak. | PASS | OWNER |
| P04-SEC09 | Cross-user reset ditolak. | PASS | OWNER |
| P04-SEC10 | Unauthorized device update ditolak. | PASS | OWNER |
| P04-SEC11 | Expired session ditangani. | PASS | NAV |
| P04-SEC12 | Device credential bukan user token. | PASS | OWNER |
| P04-SEC13 | XSS pada dynamic content ditangani. | PASS | WEB |
| P04-SEC14 | Protected field injection ditolak. | PASS | INVALID + OWNER |
| P04-SEC15 | Tidak ada secret frontend. | PASS | AUDIT |
| P04-SEC16 | Test database terisolasi. | PASS | ENV + MODE |
| P04-SC01 | Tidak ada pump control. | PASS | AUDIT |
| P04-SC02 | Tidak ada penyiraman otomatis. | PASS | AUDIT |
| P04-SC03 | Tidak ada fake Random Forest. | PASS | AUDIT |
| P04-SC04 | Prediction Simulator belum dibuat. | PASS | AUDIT |
| P04-SC05 | Notification engine belum dibuat. | PASS | AUDIT |
| P04-SC06 | Telegram message belum dikirim. | PASS | AUDIT |
| P04-SC07 | Watering verification belum dibuat. | PASS | AUDIT |
| P04-SC08 | Android production belum dibuat. | PASS | AUDIT |
| P04-SC09 | Tidak ada firmware/hardware dependency. | PASS | AUDIT |
| P04-SC10 | Phase 05 belum dimulai. | PASS | AUDIT |
| P04-END01 | Seluruh unit tests PASS. | PASS | REG |
| P04-END02 | Seluruh integration tests PASS. | PASS | REG |
| P04-END03 | Seluruh existing regression tests PASS. | PASS | REG + NAV |
| P04-END04 | Browser E2E settings PASS. | PASS | WEB |
| P04-END05 | Actual HTTP integration PASS. | PASS | WEB + SAMPLES |
| P04-END06 | Runtime persistence PASS. | PASS | RESTART |
| P04-END07 | Visual review dengan evidence selesai. | PASS | VISUAL |
| P04-END08 | Foundation validator PASS. | PASS | HASH |
| P04-END09 | Website prototype unchanged. | PASS | HASH |
| P04-END10 | APK prototype unchanged. | PASS | HASH |
| P04-END11 | README diperbarui. | PASS | DOC |
| P04-END12 | API contract diperbarui. | PASS | DOC |
| P04-END13 | TASKS.md diperbarui. | PASS | DOC |
| P04-END14 | PROGRESS.md diperbarui. | PASS | DOC |
| P04-END15 | CHANGELOG.md diperbarui. | PASS | DOC |
| P04-END16 | Tidak ada commit/push tanpa izin. | PASS | AUDIT |
| P04-END17 | Tidak ada deployment tanpa izin. | PASS | AUDIT |

## Hasil acceptance Phase 05

**PASS, 30 Desember 2026 WIB.** Sebanyak 232 ID pada kelompok A–O. Total 96 tes otomatis lulus, 0 kegagalan, 0 error dan 0 skip. Validator serta visual review dihitung terpisah. [Hasil runtime dan perintah](../PROGRESS.md#phase-05--prediction-simulator--notification-engine) · [Perbandingan visual](evidence/phase05/comparison.png) · [Alur browser](evidence/phase05/workflow.png)

| Kode bukti | Pemeriksaan yang dijalankan |
|---|---|
| ENV / HASH | Root Windows tanpa metadata Git. Acceptance Phase 00–04 serta revisi roadmap diperiksa. Validator dan hash sebelum/sesudah mencakup kedua prototype. Hash file manifest dan database pengembangan cocok dengan baseline. |
| REG | Discovery Python 83 tes, Node 9, browser regresi 3 (Phase 03 dan 04). Pemeriksaan OpenAPI menegaskan path additive. Health, ingest, mode, history, threshold, sesi, offline/reconnect dan CSV tetap diuji. |
| MIG | SQLite fresh, upgrade 0001–0003, dan fixture 0002 terisi diuji. Akun, sesi, tanaman, device, reading dan versi threshold 2 tetap identik. Rerun, UNIQUE/partial indexes, FK check dan transaksi tercakup. |
| PROVIDER / PRED | Provider terpisah dari aturan. Tes `test_related_prediction_bounds_threshold_and_read_only_polling` memeriksa horizon, waktu, ID sumber, nilai 35→28, clamp, duplikasi dan GET. Riwayat hanya memakai timestamp sebelum sumber. Unit API menguji bahwa threshold mengubah rekomendasi tanpa menimpa estimasi. |
| RULE / FLOW | Tes `test_equality_stale_unavailable_and_environment_config_resolution`, `test_watering_waits_for_new_evidence_and_keeps_history`, `test_still_low_from_current_or_forecast_and_new_watering_allowed`, dan tes lingkungan. Batas, stale, invalid, independensi parameter, no-op GET, config-disabled/config-changed, pending, recovered dan still-low diperiksa. |
| TX / OUTBOX | Dua request konkuren, unique event/recipient/channel, duplikat sampel dan key siram diperiksa. Kegagalan diinjeksi setelah flush event/outbox dan rollback savepoint menyisakan reading plus job. Retry memulihkan hasil konsisten. Status pengiriman nyata tidak dicoba pada Phase 05. |
| API / REAL | API memeriksa bearer, scope owner, timestamp, volume, idempotency key, field terlindungi, pagination dan mode. REAL temporary memakai fixture fisik berlabel REAL. Model tidak tersedia, forecast null, dan current rendah tetap membuka peringatan. Token lintas mode ditolak. |
| RUN | Chrome, proses Uvicorn, SQLite sementara dan CLI menguji normal, drying, early warning, low moisture, wet soil, lingkungan, offline/reconnect, invalid, duplikat, delay, backlog, profile recovery dan masih rendah. Watering dan threshold berubah melalui UI, dengan bukti reading/forecast API. |
| CHROME | Satu tes E2E Phase 05 memverifikasi status normal, early, low, stale, forecast belum tersedia, titik forecast, dialog, kegagalan save, validasi volume, pending, history, logout dan render teks markup. Tes regresi Chrome menguji menu Telegram tetap belum terhubung dan sesi kedaluwarsa. |
| RESTART | Restart Uvicorn pada SQLite runtime yang sama mempertahankan riwayat prediksi/event/siram, pending, serta 30 outbox rencana dengan 0 percobaan. |
| VIS | Lima pasangan screenshot 1440×900, 1280×800, 768×1024, 390×844 dan 360×800. Dialog ponsel diuji pada 390 dan 360 px. Panel prediction, pending, pulih dan masih rendah ditinjau. |
| AUDIT / DOC | Review kode, aset publik, mode outbox dan dokumentasi. Tidak ada transport mock maupun live dalam produk, kredensial Telegram/FCM, checkpoint model palsu, kontrol pompa, commit/push atau deploy. Phase 06 mengikuti persetujuan pengguna. |

| ID | Kriteria | Status | Bukti |
|---|---|---|---|
| P05-F01 | Project root valid. | PASS | ENV |
| P05-F02 | Software-first roadmap aktif. | PASS | ENV |
| P05-F03 | Phase 00–04 prerequisite terverifikasi. | PASS | ENV + REG |
| P05-F04 | Foundation validator PASS. | PASS | HASH |
| P05-F05 | Backend Phase 01 regression PASS. | PASS | REG |
| P05-F06 | Simulator Phase 02 regression PASS. | PASS | REG |
| P05-F07 | Website Phase 03 regression PASS. | PASS | REG + CHROME |
| P05-F08 | Threshold Phase 04 regression PASS. | PASS | REG + CHROME |
| P05-F09 | Database existing tetap utuh. | PASS | MIG + HASH |
| P05-F10 | API compatibility dipertahankan. | PASS | API + REG |
| P05-DB01 | Prediction table tersedia. | PASS | MIG |
| P05-DB02 | Watering logs table tersedia. | PASS | MIG |
| P05-DB03 | Alert/notification tables tersedia. | PASS | MIG |
| P05-DB04 | Delivery outbox tersedia. | PASS | MIG |
| P05-DB05 | Migration fresh DB berhasil. | PASS | MIG |
| P05-DB06 | Migration existing DB berhasil. | PASS | MIG |
| P05-DB07 | Migration rerun aman. | PASS | MIG |
| P05-DB08 | Foreign key valid. | PASS | MIG |
| P05-DB09 | Unique constraints bekerja. | PASS | TX + MIG |
| P05-DB10 | Relevant indexes tersedia. | PASS | MIG + AUDIT |
| P05-DB11 | Transaction rollback bekerja. | PASS | TX |
| P05-DB12 | Data Phase 01–04 tidak hilang. | PASS | MIG |
| P05-DB13 | Prediction persists after restart. | PASS | RESTART |
| P05-DB14 | Notification persists after restart. | PASS | RESTART |
| P05-DB15 | Watering log persists after restart. | PASS | RESTART |
| P05-DB16 | Pending verification persists after restart. | PASS | RESTART |
| P05-PR01 | Prediction provider interface tersedia. | PASS | PROVIDER |
| P05-PR02 | Simulation provider dapat dijalankan. | PASS | PRED + RUN |
| P05-PR03 | Prediction berasal dari valid input. | PASS | PRED |
| P05-PR04 | Prediction output 0–100%. | PASS | PRED |
| P05-PR05 | Prediction output finite. | PASS | PRED |
| P05-PR06 | Prediction horizon 30 menit. | PASS | PRED |
| P05-PR07 | Target timestamp benar. | PASS | PRED |
| P05-PR08 | Source reading association benar. | PASS | PRED |
| P05-PR09 | Provider version tersedia. | PASS | PRED |
| P05-PR10 | Prediction berlabel SIMULASI. | PASS | PRED + RUN |
| P05-PR11 | Deterministic test reproducible. | PASS | PRED + RUN |
| P05-PR12 | Insufficient data ditangani. | PASS | PRED |
| P05-PR13 | Invalid data tidak menghasilkan fake prediction. | PASS | PRED + RUN |
| P05-PR14 | Stale data tidak dianggap fresh. | PASS | FLOW + RUN |
| P05-PR15 | Tidak menggunakan future reading. | PASS | PRED + AUDIT |
| P05-PR16 | Duplicate ingestion tidak menggandakan prediction. | PASS | PRED + TX |
| P05-PR17 | GET prediction tidak membuat record duplikat. | PASS | PRED |
| P05-PR18 | Threshold update tidak memalsukan angka prediction. | PASS | PRED |
| P05-PR19 | REAL mode tidak fallback ke SIMULASI. | PASS | REAL |
| P05-PR20 | Tidak ada fake AI metrics. | PASS | AUDIT |
| P05-R01 | Current dan forecast di atas threshold menghasilkan NORMAL. | PASS | RULE + RUN |
| P05-R02 | Current di atas, forecast rendah menghasilkan EARLY_WARNING. | PASS | RULE + RUN |
| P05-R03 | Current di bawah threshold menghasilkan LOW_MOISTURE. | PASS | RULE + RUN |
| P05-R04 | Current sama dengan threshold menghasilkan LOW_MOISTURE. | PASS | RULE |
| P05-R05 | Forecast sama dengan threshold menghasilkan EARLY_WARNING. | PASS | RULE |
| P05-R06 | Missing current menghasilkan unknown. | PASS | RULE |
| P05-R07 | Invalid current menghasilkan unknown. | PASS | RULE + RUN |
| P05-R08 | Forecast unavailable tidak dianggap kondisi normal otomatis. | PASS | REAL |
| P05-R09 | Valid current rendah tetap dapat membuka warning tanpa forecast. | PASS | REAL |
| P05-R10 | Stale reading tidak menghasilkan false recovery. | PASS | FLOW |
| P05-R11 | Threshold terbaru digunakan. | PASS | RULE + RUN |
| P05-R12 | Wet-soil wording tidak membuat klaim agronomi yang tidak didukung. | PASS | RULE + RUN |
| P05-AL01 | Early warning membuka episode. | PASS | PRED |
| P05-AL02 | Low moisture membuka episode. | PASS | FLOW |
| P05-AL03 | Escalation dalam episode konsisten. | PASS | PRED |
| P05-AL04 | Repeated warning tidak membuat episode ganda. | PASS | PRED + TX |
| P05-AL05 | Active alert tersedia melalui API. | PASS | API |
| P05-AL06 | History notification tersedia. | PASS | API |
| P05-AL07 | Reading normal yang memenuhi syarat dapat menyelesaikan episode. | PASS | FLOW |
| P05-AL08 | Recovery event dibuat satu kali. | PASS | FLOW + RUN |
| P05-AL09 | Reading normal berulang tidak menghasilkan recovery duplikat. | PASS | FLOW + RUN |
| P05-AL10 | Warning baru setelah recovery membuka episode baru. | PASS | FLOW |
| P05-AL11 | Reading stale tidak menutup episode. | PASS | FLOW + RUN |
| P05-AL12 | Out-of-order sample tidak mengembalikan state ke masa lalu. | PASS | TX |
| P05-AL13 | Notification read/ack tidak menutup active alert. | PASS | API + AUDIT |
| P05-AL14 | History tidak terhapus saat recovery. | PASS | FLOW + RESTART |
| P05-AL15 | Threshold update menyimpan resolution reason yang benar. | PASS | RULE |
| P05-AL16 | Alert transition aman dari concurrent evaluation. | PASS | TX |
| P05-EN01 | Temperature below minimum. | PASS | RUN |
| P05-EN02 | Temperature above maximum. | PASS | FLOW + RUN |
| P05-EN03 | Temperature recovery. | PASS | FLOW + RUN |
| P05-EN04 | Humidity below minimum. | PASS | RUN |
| P05-EN05 | Humidity above maximum. | PASS | RUN |
| P05-EN06 | Humidity recovery. | PASS | FLOW + RUN |
| P05-EN07 | Light below minimum. | PASS | FLOW |
| P05-EN08 | Light above maximum. | PASS | FLOW |
| P05-EN09 | Light recovery. | PASS | FLOW |
| P05-EN10 | Threshold disabled tidak membuka alert. | PASS | FLOW + RUN |
| P05-EN11 | Exact minimum masuk within range. | PASS | FLOW + REG |
| P05-EN12 | Exact maximum masuk within range. | PASS | FLOW + REG |
| P05-EN13 | Disabled active rule ditutup dengan alasan configuration disabled. | PASS | FLOW |
| P05-EN14 | Environmental episodes independen. | PASS | FLOW |
| P05-EN15 | Soil recovery tidak menutup environmental alert. | PASS | RULE |
| P05-EN16 | Invalid environmental reading tidak menghasilkan recovery palsu. | PASS | RULE |
| P05-W01 | Watering endpoint tersedia. | PASS | API |
| P05-W02 | Valid watering log tersimpan. | PASS | FLOW + RUN |
| P05-W03 | Volume valid sesuai contract. | PASS | FLOW + RUN |
| P05-W04 | Invalid volume ditolak. | PASS | API + CHROME |
| P05-W05 | Invalid timestamp ditolak. | PASS | API |
| P05-W06 | Notes divalidasi dan dirender aman. | PASS | API + CHROME |
| P05-W07 | Duplicate submit tidak menggandakan log. | PASS | FLOW + TX |
| P05-W08 | User/plant association benar. | PASS | API |
| P05-W09 | Watering history dapat dibaca. | PASS | API + CHROME |
| P05-W10 | Watering log tidak mengubah telemetry. | PASS | FLOW + RUN |
| P05-W11 | Watering log tidak mengaktifkan pompa. | PASS | AUDIT |
| P05-W12 | Watering log berlabel source yang benar. | PASS | FLOW + REAL |
| P05-W13 | Watering history persist. | PASS | RESTART |
| P05-V01 | Catat siram membuat pending state. | PASS | FLOW + RUN |
| P05-V02 | Warning aktif tetap ada setelah log dibuat. | PASS | FLOW + CHROME |
| P05-V03 | No duplicate unresolved verification sesuai kebijakan yang disepakati. | PASS | TX |
| P05-V04 | Reading sebelum watering tidak menyelesaikan verification. | PASS | FLOW |
| P05-V05 | Backlog reading lama ditolak sebagai verification evidence. | PASS | FLOW + RUN |
| P05-V06 | Reading invalid tidak memulihkan. | PASS | FLOW + RUN |
| P05-V07 | Reading stale tidak memulihkan. | PASS | RULE + RUN |
| P05-V08 | Forecast unavailable tidak memulihkan. | PASS | REAL |
| P05-V09 | Forecast dari reading sebelumnya tidak digunakan. | PASS | FLOW + REAL |
| P05-V10 | Threshold update saat pending tidak langsung menyelesaikan verification. | PASS | FLOW + RUN |
| P05-V11 | Fresh current dan forecast di atas threshold menghasilkan recovered. | PASS | FLOW + RUN |
| P05-V12 | Current masih rendah menghasilkan verified still low. | PASS | FLOW + RUN |
| P05-V13 | Forecast masih rendah menghasilkan verified still low. | PASS | FLOW |
| P05-V14 | Failed verification mempertahankan active alert. | PASS | FLOW + RUN |
| P05-V15 | Successful verification menutup soil active alert. | PASS | FLOW + RUN |
| P05-V16 | Recovery event tidak duplikat. | PASS | FLOW + RUN |
| P05-V17 | Verified reading ID tersimpan. | PASS | FLOW + RUN |
| P05-V18 | Verified prediction ID tersimpan. | PASS | FLOW + RUN |
| P05-V19 | Verification result tetap tersimpan setelah restart. | PASS | RESTART |
| P05-V20 | Pengguna dapat mencatat penyiraman baru sesuai aturan setelah failed verification. | PASS | FLOW + RUN |
| P05-V21 | Tidak ada recovery hanya karena tombol catat siram ditekan. | PASS | FLOW + RUN |
| P05-O01 | Delivery outbox event dapat dibuat. | PASS | OUTBOX |
| P05-O02 | Event ID unik. | PASS | TX + OUTBOX |
| P05-O03 | Duplicate alert tidak menggandakan outbox. | PASS | TX + OUTBOX |
| P05-O04 | Recovery event tersedia untuk transport phase berikutnya. | PASS | OUTBOX + RUN |
| P05-O05 | Pending delivery persists after restart. | PASS | RESTART |
| P05-O06 | Transaction alert/outbox konsisten. | PASS | TX |
| P05-O07 | Failed transaction tidak meninggalkan partial delivery state. | PASS | TX |
| P05-O08 | Mock delivery dipisahkan dari live delivery. | PASS | AUDIT |
| P05-O09 | Tidak ada status delivered palsu. | PASS | OUTBOX + RESTART |
| P05-O10 | Tidak ada Telegram message nyata. | PASS | AUDIT |
| P05-O11 | Tidak ada push notification nyata. | PASS | AUDIT |
| P05-O12 | Disabled notification preference tidak mematikan active alert. | PASS | OUTBOX |
| P05-O13 | Backlog simulasi tidak otomatis diteruskan ke production transport. | PASS | OUTBOX + AUDIT |
| P05-API01 | Prediction endpoint berfungsi. | PASS | API |
| P05-API02 | Recommendation data tersedia. | PASS | PRED |
| P05-API03 | Latest API tetap kompatibel. | PASS | REG |
| P05-API04 | Watering GET berfungsi. | PASS | API |
| P05-API05 | Watering POST berfungsi. | PASS | API |
| P05-API06 | Notification GET berfungsi. | PASS | API |
| P05-API07 | Active alert query berfungsi. | PASS | API |
| P05-API08 | History pagination berfungsi. | PASS | PRED + API |
| P05-API09 | Unauthorized requests ditolak. | PASS | API |
| P05-API10 | Cross-user prediction access ditolak. | PASS | API |
| P05-API11 | Cross-user watering access ditolak. | PASS | API |
| P05-API12 | Cross-user notification access ditolak. | PASS | API |
| P05-API13 | Protected field injection ditolak. | PASS | API |
| P05-API14 | Error response konsisten. | PASS | API |
| P05-API15 | OpenAPI contract sesuai implementasi. | PASS | REG |
| P05-UI01 | Prediction panel aktif. | PASS | CHROME |
| P05-UI02 | Current reading berasal dari API. | PASS | CHROME + RUN |
| P05-UI03 | Prediction berasal dari backend. | PASS | CHROME + RUN |
| P05-UI04 | Horizon +30 menit benar. | PASS | PRED + VIS |
| P05-UI05 | Label SIMULASI jelas. | PASS | CHROME + VIS |
| P05-UI06 | Custom threshold sesuai API. | PASS | RUN |
| P05-UI07 | Normal recommendation tampil. | PASS | CHROME |
| P05-UI08 | Early-warning recommendation tampil. | PASS | CHROME |
| P05-UI09 | Low-moisture recommendation tampil. | PASS | CHROME |
| P05-UI10 | Unknown/unavailable prediction ditangani. | PASS | CHROME + REAL |
| P05-UI11 | Stale reading ditandai. | PASS | CHROME |
| P05-UI12 | Prediction page berfungsi. | PASS | CHROME |
| P05-UI13 | Forecast chart tidak merekayasa data. | PASS | CHROME |
| P05-UI14 | Tidak ada fake accuracy/model metrics. | PASS | AUDIT + VIS |
| P05-WUI01 | Watering form aktif. | PASS | CHROME |
| P05-WUI02 | Valid form dapat disimpan. | PASS | CHROME |
| P05-WUI03 | Invalid form memiliki feedback. | PASS | CHROME |
| P05-WUI04 | Duplicate submit dicegah. | PASS | CHROME + TX |
| P05-WUI05 | Save failure tidak menampilkan sukses. | PASS | CHROME |
| P05-WUI06 | Pending verification tampil. | PASS | CHROME |
| P05-WUI07 | Warning tetap terlihat saat pending. | PASS | RUN |
| P05-WUI08 | Recovery tampil setelah sensor baru. | PASS | RUN |
| P05-WUI09 | Still-low verification tampil. | PASS | RUN |
| P05-WUI10 | Still-low tidak menghapus warning. | PASS | RUN |
| P05-WUI11 | Watering history menampilkan data API. | PASS | CHROME |
| P05-WUI12 | Notification history tetap tersedia. | PASS | CHROME |
| P05-WUI13 | Reload mempertahankan state backend. | PASS | RUN |
| P05-WUI14 | Tidak ada fake localStorage persistence. | PASS | CHROME + AUDIT |
| P05-WUI15 | Telegram belum diklaim connected. | PASS | CHROME |
| P05-WUI16 | Tidak ada kontrol pompa. | PASS | AUDIT |
| P05-I01 | Normal scenario menghasilkan normal ketika syarat threshold terpenuhi. | PASS | RUN |
| P05-I02 | Drying profile menghasilkan trend. | PASS | RUN + REG |
| P05-I03 | Early-warning scenario teruji. | PASS | RUN |
| P05-I04 | Low-moisture scenario teruji. | PASS | RUN |
| P05-I05 | Wet-soil profile teruji. | PASS | RUN |
| P05-I06 | Environmental scenarios teruji. | PASS | RUN + FLOW |
| P05-I07 | Offline/reconnect tetap bekerja. | PASS | RUN + REG |
| P05-I08 | Invalid readings tetap ditangani. | PASS | RUN |
| P05-I09 | Duplicate telemetry tidak menghasilkan alert duplikat. | PASS | RUN + TX |
| P05-I10 | Delayed reading mempertahankan pending. | PASS | RUN |
| P05-I11 | Watering recovery profile menyelesaikan verification yang memenuhi syarat. | PASS | RUN |
| P05-I12 | Watering still-low profile mempertahankan warning. | PASS | RUN |
| P05-I13 | Website state sesuai backend. | PASS | RUN |
| P05-I14 | Chart dan sensor history tetap berfungsi. | PASS | RUN + REG |
| P05-I15 | Export CSV tetap berfungsi. | PASS | RUN |
| P05-I16 | Tidak ada direct write ke real DB. | PASS | REAL + HASH |
| P05-D01 | Website layout tetap sesuai prototype. | PASS | VIS |
| P05-D02 | Sidebar tetap sama. | PASS | VIS |
| P05-D03 | Design system tetap sama. | PASS | VIS |
| P05-D04 | Desktop visual review. | PASS | VIS |
| P05-D05 | Tablet visual review. | PASS | VIS |
| P05-D06 | Mobile visual review. | PASS | VIS |
| P05-D07 | Tidak ada unintended overflow. | PASS | CHROME + VIS |
| P05-D08 | Tidak ada fatal console error. | PASS | CHROME |
| P05-D09 | Website SHA-256 unchanged. | PASS | HASH |
| P05-D10 | APK SHA-256 unchanged. | PASS | HASH |
| P05-D11 | SIMULATION dan REAL tetap isolated. | PASS | REAL |
| P05-D12 | Test DB terisolasi. | PASS | ENV |
| P05-D13 | Tidak ada secret frontend. | PASS | AUDIT |
| P05-D14 | Tidak ada live Telegram token. | PASS | AUDIT |
| P05-D15 | Tidak ada Firebase credential. | PASS | AUDIT |
| P05-D16 | XSS/unsafe note rendering ditangani. | PASS | CHROME |
| P05-END01 | Seluruh unit tests PASS. | PASS | REG |
| P05-END02 | Seluruh integration tests PASS. | PASS | REG |
| P05-END03 | Seluruh regression tests PASS. | PASS | REG |
| P05-END04 | Actual HTTP runtime PASS. | PASS | RUN |
| P05-END05 | Browser E2E PASS. | PASS | CHROME |
| P05-END06 | Watering recovery E2E PASS. | PASS | RUN |
| P05-END07 | Watering still-low E2E PASS. | PASS | RUN |
| P05-END08 | Restart persistence PASS. | PASS | RESTART |
| P05-END09 | Foundation validator PASS. | PASS | HASH |
| P05-END10 | Prototype integrity PASS. | PASS | HASH |
| P05-END11 | API documentation diperbarui. | PASS | DOC |
| P05-END12 | AI_PLAN diperbarui sesuai implementasi. | PASS | DOC |
| P05-END13 | TASKS.md diperbarui. | PASS | DOC |
| P05-END14 | PROGRESS.md diperbarui. | PASS | DOC |
| P05-END15 | CHANGELOG.md diperbarui. | PASS | DOC |
| P05-END16 | Phase 06 belum diimplementasikan. | PASS | AUDIT |
| P05-END17 | Tidak ada fake trained AI model. | PASS | AUDIT |
| P05-END18 | Tidak ada commit/push/deploy tanpa izin. | PASS | ENV + AUDIT |
