# Changelog — PlantIQ

## 2 Januari 2027 — Phase 08A

- Tetapkan DHT22/AM2302, label generik sensor udara dan dokumentasi wiring GPIO21.
- Uji field hilang, nilai non-finite dan penyiraman yang tetap menunggu pembacaan valid.
- Kurangi operasi antrean prediksi pada jalur ingest berhasil. Pertahankan rollback, retry persisten dan kontrak tiga parameter.

## 1 Januari 2027 — Phase 08 Software Integration & Acceptance

- Rekonsiliasi checkpoint Phase 07A dan uji integrasi Virtual ESP32, API, SQLite, Chrome dan kanal mock.
- Perbarui dependensi Expo SDK 54 yang terdampak, pertahankan kompatibilitas Metro untuk pemrosesan aset, dan audit ulang npm/Python.
- Tambahkan runner acceptance PowerShell, fixture 288 sampel, hasil runtime kontinu, matriks 360 kriteria serta panduan demo.

## 1 Januari 2027 — Phase 07A Migrasi Dua Sensor & Kelanjutan Android

- Migrasi SQLite 0006 mempertahankan pembacaan dan nilai lux historis, sekaligus menerima pembacaan valid tiga parameter.
- Menghapus cahaya dari monitoring aktif, simulator, ekspor, threshold klien dan respons bot. Episode cahaya lama ditutup sebagai parameter pensiun.
- Mempertahankan source Android Phase 07, workflow notifikasi dan penyiraman, serta kedua prototype frozen.

## 30 Desember 2026 — Phase 07 Native Android Development

- Menambah aplikasi React Native + Expo dengan sesi SecureStore, lima tab, grafik native, berbagi CSV, ambang berversi, status Telegram, pencatatan siram dan pusat notifikasi.
- Menambah migrasi 0005 dan rute mobile untuk instalasi, read receipt dan pencatatan siram Android. Worker push memakai ledger tersendiri per instalasi.
- Mencatat hasil pengujian API, software Android, website, dan prasyarat remote. [Laporan acceptance](docs/reports/PHASE_07_ACCEPTANCE_REPORT.md)

## 30 Desember 2026 — Phase 06 Telegram Bot Integration

- Menambah migrasi 0004, pairing chat pribadi, callback dan receipt, preferensi, serta penanda TELEGRAM untuk sumber pencatatan siram.
- Menambah worker long polling dan delivery outbox dengan recheck binding, lease, retry, klasifikasi hasil ambigu dan event offline/online.
- Mengaktifkan halaman Telegram existing dengan state backend, kode bertenggat, uji delivery dan unlink. Mock dan live dibedakan.
- Acceptance lokal lulus. Live menunggu token dan chat uji yang diizinkan. [Laporan acceptance](docs/reports/PHASE_06_ACCEPTANCE_REPORT.md)

## 30 Desember 2026 — Phase 05 Prediction Simulator & Notification Engine

- Menambah migrasi 0003, provider SIMULASI +30 menit, pencatatan prediksi dan job retry durabel.
- Menyimpan episode dan event snapshot, hasil verifikasi siram manual, preferensi dan outbox terisolasi per mode.
- Mengaktifkan Ringkasan, Prediksi dan Penyiraman dengan data backend, titik forecast, status alert, dialog siram dan riwayat.
- Menjalankan uji migrasi, concurrency, rollback, runtime Chrome/simulator dan restart. [Bukti acceptance](docs/ACCEPTANCE.md#hasil-acceptance-phase-05)

## 30 Desember 2026 — Phase 04 Threshold & Device Settings

- Menambah migrasi SQLite 0002 untuk threshold per tanaman, backfill dan inisialisasi saat tanaman dibuat.
- Menambah operasi baca, simpan dan reset dengan bearer pemilik, validasi server dan konflik versi.
- Menampilkan evaluasi empat sensor dari API latest dan timestamp komunikasi/pengukuran di Pengaturan. Menyediakan edit nama tanaman/perangkat, dukungan draft, reset dengan konfirmasi dan umpan balik konflik.
- Menambah tes migrasi, batas, concurrency, mode, serta browser dengan dua sesi dan restart Uvicorn. [Bukti acceptance](docs/ACCEPTANCE.md#hasil-acceptance-phase-04)

## 30 Desember 2026 — Phase 03 Website Development

- Menambahkan website enam menu di `/app/` dengan login, sesi di memori, scope tanaman/perangkat, polling, empat kartu, Chart.js lokal, history dan CSV halaman aktif.
- Menambahkan endpoint konteks monitoring khusus pengguna dan filter perangkat opsional pada dua endpoint baca. Skema SQLite tetap pada migrasi 0001.
- Menyediakan tampilan tertunda untuk threshold, prediksi, siram dan Telegram sesuai jadwal roadmap.
- Menambahkan tes API, Node dan Chrome dengan fixture SIMULASI/REAL terpisah, bukti visual lima ukuran dan matriks 187 ID. [Hasil acceptance](docs/ACCEPTANCE.md#hasil-acceptance-phase-03)

## 30 Desember 2026 — Phase 02 Virtual ESP32 & Sensor Simulator

- Menambahkan simulator eksternal dengan CLI, generator seeded, 26 skenario, jadwal monotonic, UTC pengukuran, fault injection, dan retry bounded menggunakan payload identik.
- Menambahkan preflight autentikasi perangkat untuk memastikan mode SIMULATION. Pipeline ingest dan health existing dipertahankan. Tidak ada migrasi database baru.
- Menuntaskan 150 ID acceptance dan 63 tes. Runtime HTTP loopback mengonfirmasi 10/10 reading normal unik, retry setelah commit, stale/offline dan reconnect, isolasi, rotasi credential, restart, serta Ctrl+C. Kedua prototype, manifest dan database development byte-for-byte identik.


## 30 Desember 2026 — Phase 01 Backend, Database & Authentication

- Menambahkan API v1, migrasi SQLite 0001, isolasi SIMULATION/REAL, Bearer sesi, CLI user, kepemilikan tanaman/perangkat serta credential perangkat yang dapat dirotasi dan dicabut.
- Menambahkan telemetry tervalidasi, idempotensi transaksional, latest/history dan status komunikasi/freshness. Health legacy dan prototype dipertahankan.
- Menguji 164 ID acceptance Phase 01, 40 tes lulus dan smoke HTTP Uvicorn nyata dengan restart. DB SIMULATION development dimigrasi tanpa menyimpan fixture. REAL hanya dipakai pada DB uji sementara.


## 30 Desember 2026 — Revisi roadmap software-first

- Menetapkan Phase 00–14, integrasi software pada Phase 08 dan perangkat fisik mulai Phase 09. Menyelaraskan workflow, kontrak API, pemisahan mode, threshold, prediksi, verifikasi siram, dataset, wiring, UI/UX, security, dan deployment.
- Menambahkan SIMULATION_PLAN, TESTING_STRATEGY dan PHASE_MIGRATION. Memperbarui placeholder konfigurasi mode dan README subfolder. Acceptance memuat 102 kriteria dengan jenis bukti dan kebutuhan live.
- Validator, enam tes existing (nol gagal/error/skip), health HTTP loopback, dua respons preview dan render awal browser lulus. Hash kedua HTML dan manifest cocok dengan baseline. Versi environment, warning TestClient dan status phase dicatat di PROGRESS.
- Status formal Phase 00 dipertahankan. Implementasi Phase 01 masih menunggu persetujuan.

## Phase 00 starter
- Ditambahkan: spesifikasi final, roadmap, kontrak, aturan Codex dan checklist.
- Ditambahkan: dua prototype yang dipilih pengguna tanpa modifikasi beserta SHA-256.
- Ditambahkan: skeleton health API, preview server, validator foundation, unit tests, serta konfigurasi dasar.
- Belum diimplementasi: firmware/telemetry, DB aplikasi, AI, dashboard production, Android native, Telegram, deployment.
