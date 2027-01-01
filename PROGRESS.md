# PROGRESS — PlantIQ

## Phase 08A — DHT22 Migration, Performance & Android Readiness

**IN PROGRESS, 2 Januari 2027 WIB.** HEAD `e63c666`, cabang `main`. Konfigurasi aktif mengganti SHT31-D dengan DHT22/AM2302 modul tiga pin. API, CSV dan skema 0006 dipertahankan. Pengujian fisik ESP32 dan sensor tetap pada Phase 09–10.

- Field hilang dan angka non-finite diuji. Sampel INVALID menyimpan null, mempertahankan warning tanah aktif dan tidak menghasilkan prediksi atau recovery.
- Profil 120 pembacaan menemukan operasi tambahan pada job prediksi sukses. Setelah perubahan, pembacaan serta hasil atau retry tetap dikomit atomik. Pengujian awal mencatat dua operasi SQL lebih sedikit per pembacaan sukses.
- Tiga run HTTP sebelum dan sesudah menggunakan 288 sampel. Satu run sesudah pada cold boot emulator melewati 250 ms. Pengujian kapasitas dan soak dilaporkan terpisah.
- APK x86_64 historis dipertahankan. Panduan ARM64, HTTPS lokal dan pengujian HP fisik tersedia. Telegram live, Expo/FCM dan Android fisik tetap menunggu prasyarat.

[Audit awal](docs/reports/PHASE_08A_INITIAL_AUDIT.md) · [Migrasi](docs/reports/PHASE_08A_DHT22_MIGRATION.md) · [Kinerja](docs/reports/PHASE_08A_PERFORMANCE_REPORT.md)

## Phase 08 — Software Integration & Acceptance

**IN PROGRESS, 1 Januari 2027 WIB.** Audit awal pada `main` di `e63c666` merekonsiliasi 321 ID Phase 07A dan menjaga baseline working tree, database pengguna, prototype serta manifest. Uji lanjutan memakai lingkungan SIMULATION terisolasi. [Audit awal](docs/reports/PHASE_08_INITIAL_AUDIT.md)

- Audit awal npm menemukan 4 HIGH dan 18 MODERATE. Audit Python menemukan temuan pada alat instalasi pip 25.2. Setelah pembaruan pip khusus `.venv` ke 26.3.1, pemindaian 27 paket selesai tanpa advisori yang diketahui.
- Regresi baseline menemukan timeout startup subprocess saat emulator dan audit berjalan. Timeout harness diperlonggar dan regresi final lulus 106 tes Python, 9 unit web, 7 unit native, typecheck dan lint. Chrome Phase 03–06 dan kedua tes integrasi Phase 08 lulus. Expo export dan build Android debug lulus.
- Fixture 288 sampel, CSV, dan 18 kombinasi rute/viewport lulus. Uji kontinu 961,11 detik menyimpan 61 pembacaan tanpa duplikat dengan backend, Chrome, simulator dan worker mock. Android tidak ikut pada soak. Target p95 ingest 250 ms belum tercapai.
- APK debug baru terpasang dan berjalan di Pixel 5 API 36. Chrome/APK/Telegram mock menyinkronkan ambang, pencatatan siram dan recovery menggunakan database uji yang sama. CSV native, notifikasi lokal dan isolasi akun teramati.
- APK standalone internal lulus instalasi, startup tanpa Metro, login HTTPS dan cold start. Matriks 360 ID mencatat 318 PASS, 0 FAIL, 20 BLOCKED dan 22 NOT RUN. [Laporan](docs/reports/PHASE_08_ACCEPTANCE_REPORT.md) · [Kelanjutan](docs/reports/PHASE_08_CONTINUATION.md)
- Live Telegram dan Expo/FCM, penerimaan Android fisik, dan izin recipient belum tersedia. Phase 09 belum dimulai.

## Phase 07A — Migrasi Dua Sensor & Kelanjutan Android

**IN PROGRESS, 1 Januari 2027 WIB.** Subphase Phase 07 pada HEAD `e63c666`, cabang `main` dan staging kosong. Migrasi 0006 mendukung tiga parameter aktif dan menjaga lux historis. Snapshot database 0001 dan fixture berisi data skema 0005 lulus uji migrasi, pemeriksaan integritas dan foreign key. SQLite pengguna dan dua prototype memiliki hash semula.

- Backend, Virtual ESP32, website, Expo native dan bot mock telah disesuaikan. Enam file produksi website dan empat file tes website berubah. Lima belas file website identik dengan checkpoint.
- Verifikasi lulus untuk `python scripts/check_foundation.py`, `python -m unittest discover -s tests -v` (106 tes), Node web (9), Chrome Phase 03–06 (5), `npm run typecheck`, `npm run lint`, `npm test` pada mobile (7), Expo export dan Gradle `:app:assembleDebug`. Matriks mencatat 279 PASS, 16 BLOCKED dan 26 NOT RUN.
- APK x86_64 terpasang di Pixel 5 API 36 dan memakai Metro. Login, pemulihan sesi, lima tab, notifikasi lokal, native share, ambang dua arah dan penyiraman sampai recovery teramati. Screenshot tiga ukuran dashboard tersimpan.
- Langkah berikutnya mulai dari butir NOT RUN dalam matriks. Acceptance live memerlukan bot/chat uji, Expo/FCM dan Android fisik yang diotorisasi. Dependency audit masih memiliki temuan high dan moderate. Phase 08 belum dimulai.

[Laporan Phase 07A](docs/reports/PHASE_07A_ACCEPTANCE_REPORT.md) · [Matriks](docs/reports/PHASE_07A_ACCEPTANCE_MATRIX.md) · [Bukti visual](docs/reports/PHASE_07A_VISUAL_REPORT.md)

## Phase 07 — Native Android Development

**IN PROGRESS, 30 Desember 2026 WIB.** Implementasi native dan API tambahan tersedia. Acceptance APK, visual, dan integrasi perangkat dicatat pada [laporan Phase 07](docs/reports/PHASE_07_ACCEPTANCE_REPORT.md). Expo/FCM remote memerlukan konfigurasi proyek dan perangkat Android nyata untuk gate formal.

- Perubahan berada di `apps/mobile`, `apps/backend`, dokumentasi, dan pengujian non-web. SQLite development existing dipertahankan. Run Android memakai SIMULATION sementara dengan backend loopback.
- Perintah verifikasi utama adalah `npm test`, `npm run typecheck`, `npm run lint`, `expo export --platform android`, `gradlew :app:assembleDebug`, `python -m unittest discover -s tests -v`, tes browser existing dan `python scripts/check_foundation.py`.
- Prebuild dan Metro export berhasil. Build pertama menemukan `expo-font` 58 dari peer dependency. Dependensi sudah dikunci ke versi SDK 54. Build emulator memakai NDK 28.2.13676358 yang sudah terpasang dan menonaktifkan pengunduhan SDK otomatis. Pada PowerShell, kirim properti Gradle sebagai array string. CMake gagal dengan Java 24 karena peringatan Prefab. Pengujian beralih ke runtime Java 21 bawaan IntelliJ, kemudian berhenti pada JDK image transform karena `jlink.exe` tidak tersedia. Percobaan lokal memisahkan runtime Gradle Java 21 dan Java toolchain JDK 24.
- Regresi Python terbaru mencatat 103 PASS termasuk 8 tes Phase 07. Mobile domain 7 PASS, JavaScript website 9 PASS, dan Chrome Phase 04–05 PASS. Regresi Chrome Phase 03 dan 06 mencatat kegagalan spesifik. Kegagalan delivery mock Phase 06 juga ditemukan pada baseline Git `e63c666`.
- Build Gradle dengan runtime Java 21 dan compiler JDK 24 menghasilkan APK debug x86_64. Pemasangan dan login pada Pixel 5 API 36, lima tab, tiga ukuran layar, notifikasi lokal dan log siram sampai recovery teramati. Artefak lokal dan SHA-256 dicatat pada laporan.
- Acceptance live Telegram Phase 06 tetap pending. Remote Android membutuhkan proyek Expo/FCM yang diotorisasi dan notifikasi yang diamati pada perangkat. Gate P07.01 membutuhkan HP Android nyata.

## Phase 06 — Telegram Bot Integration

**IMPLEMENTED — LIVE TELEGRAM ACCEPTANCE PENDING, 30 Desember 2026 WIB.** Backend, worker, dan website terintegrasi dan lulus pengujian lokal dengan transport mock. Telegram live menunggu token bot yang dipasang di environment lokal dan otorisasi ke chat uji pribadi. Phase 07 belum dimulai. [Laporan 202 kriteria](docs/reports/PHASE_06_ACCEPTANCE_REPORT.md)

| Pemeriksaan | Hasil |
|---|---|
| Acceptance | 183 PASS, 0 FAIL, 19 BLOCKED, 0 NOT RUN. Blocker adalah 06-G05 (konfirmasi response live) dan 06-L01–L18. |
| Python | PASS. `.\.venv\Scripts\python -B -m unittest discover -s tests -v` menjalankan 95 tes, termasuk 12 tes Telegram dan 83 regresi. |
| Node | PASS. `node --test apps/web/tests/logic.test.js` menjalankan 9 tes. `node --check` memeriksa ES Modules. |
| Browser | PASS. 5 tes Chrome, terdiri dari 2 Phase 03 dan masing-masing 1 untuk Phase 04, 05, dan 06. |
| Total tes | 109 lulus, 0 gagal, 0 error, 0 skip pada hasil akhir. Validator dan inspeksi visual dihitung terpisah. |
| Integritas | PASS. Validator foundation, pip check, kedua hash prototype, manifest dan file DB development cocok. |

**Runtime Phase 06.** Windows, Python 3.13.7, Node 24.14.1, Playwright 1.56 dan Chrome 159.0.8154.113. `.\.venv\Scripts\python -B apps/web/tests/browser_phase06.py` memakai Uvicorn loopback, SQLite disposable, akun fixture, simulator CLI, worker dan adapter mock. Hasil akhir runtime mencatat 11 dispatch dengan status DELIVERED, FAILED dan PENDING. Pembacaan serta prediksi tetap masuk saat delivery gagal. Retry, offline/reconnect, recovery dan still-low teruji. Setelah restart backend dan worker, binding serta riwayat tetap tersedia dan antrean pending dapat diproses. Kode pairing disembunyikan sebelum pengambilan bukti screenshot. [Perbandingan](docs/evidence/phase06/comparison.png) · [Alur website](docs/evidence/phase06/workflow.png)

**Perubahan.** Migrasi 0004, modul akun/worker/adapter/command/delivery Telegram, monitoring koneksi perangkat, API frontend, halaman Telegram existing, serta `recorded_via` pada riwayat siram. Tes baru terlihat di `tests/test_phase06_telegram.py` dan `apps/web/tests/browser_phase06.py`. Rincian file, hasil dan langkah verifikasi ada di laporan. Migrasi fresh dan upgrade fixture 0003 lulus, termasuk preservasi prediksi, riwayat siram, event dan outbox Phase 05.

| File | SHA-256 sebelum dan sesudah |
|---|---|
| Prototype web | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` |
| Prototype APK | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` |
| Manifest | `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d` |
| SQLite development SIMULASI | `1575e79fc988fdc80fa54525daca649f5814958f8f49ea9225a1012f7f639ef6` |

Tidak ada proses uji yang ditinggalkan. Workspace tanpa Git metadata. Database development tidak dimigrasikan oleh pengujian. Langkah pertama untuk live adalah menyiapkan bot dan chat uji yang diizinkan secara lokal, menjalankan migrasi 0004 pada database yang akan digunakan, lalu memulai worker dengan polling eksplisit. [Panduan live](docs/TELEGRAM_SETUP.md)

## Phase 05 — Prediction Simulator & Notification Engine

**PASS — 30 Desember 2026 WIB.** Backend menghitung estimasi SIMULASI +30 menit, rekomendasi dan episode aktif, menyimpan catatan siram serta bukti verifikasi, dan mencatat rencana outbox. Website menampilkan hasil melalui menu existing. Phase 06 menunggu persetujuan pengguna. [Matriks 232 ID](docs/ACCEPTANCE.md#hasil-acceptance-phase-05)

| Pemeriksaan | Hasil |
|---|---|
| Prasyarat | PASS. Foundation, revisi software-first, Phase 01–04 diperiksa. Regresi akhir menutup semua suite lama. |
| Skema | PASS. `0003_prediction_and_alerts.sql` diuji pada SQLite fresh serta upgrade fixture 0001/0002. Rerun aman. Record lama termasuk versi threshold tetap cocok. SQLite development tidak dimigrasikan oleh pengujian. |
| Python | PASS. `.\.venv\Scripts\python -B -m unittest discover -s tests -v` menjalankan 83 tes. Distribusi 6 foundation, 34 backend Phase 01, 23 simulator Phase 02, 2 web API Phase 03, 7 threshold Phase 04, 11 Phase 05. |
| Node | PASS. `node --test apps/web/tests/logic.test.js`, 9 tes. |
| Chrome | PASS. `.\.venv\Scripts\python -B apps/web/tests/browser.py`, `browser_phase04.py`, dan `browser_phase05.py` dari `apps/web/tests`, masing-masing 2, 1, dan 1 tes. Alur Phase 05 terakhir selesai dalam 45,909 detik. |
| Total | 96 tes, 96 lulus, 0 gagal, 0 error, 0 skip pada hasil akhir. Validator dan visual review di luar jumlah tersebut. |

Pengujian memakai Windows, Python 3.13.7, Node 24.14.1, Playwright 1.56.0, Chrome 159.0.8154.113 dan Uvicorn loopback. SQLite SIMULATION dan REAL bersifat disposable. Fixture browser menutup koneksi SQLite mentah secara eksplisit sebelum penghapusan direktori sementara. Proses browser, backend, dan simulator yang dibuat saat pengujian telah ditutup.

### Hasil aktual

| Bukti | Hasil API dan browser |
|---|---|
| Early warning | `early-warning-profile` menghasilkan 35%, forecast SIMULASI 28% dan batas 30%. Satu event baru pada episode tersebut meskipun profil diulang. |
| Pending dan recovery | Catatan manual menghasilkan PENDING dan warning tetap aktif. Reload, sampel historis dan perubahan ambang menjadi 32% tidak langsung menyelesaikan verifikasi. Sampel baru yang sesuai dan forecast terkait menghasilkan VERIFIED_RECOVERED. Profil `watering-recovery` menyimpan reading ID 17 pada hasil browser fixture. |
| Masih rendah | Profil `watering-still-low` menghasilkan VERIFIED_STILL_LOW dengan episode tanah tetap aktif. Catatan baru dapat dibuat sesudahnya. |
| Offline / invalid | Setelah silence, perangkat Offline dan warning tetap ada. Sampel invalid tidak menyelesaikan pending. Pembacaan valid baru dengan forecast terkait memulihkan hasil. |
| Lingkungan | 40/15 °C membuka status di atas/di bawah batas. 95/35% RH membuka status di atas/di bawah batas. Cahaya default nonaktif tidak membuka alert. Uji API memakai batas lux aktif untuk pelanggaran dan pemulihan tepat di batas. |
| Dedup dan restart | Duplicate telemetry menyimpan satu prediksi. Logical recovery sekali per episode. Setelah restart, riwayat dan pending identik. Tersimpan 30 baris outbox PENDING fixture, scope SIMULATION_ONLY, attempts 0. |
| Kegagalan pemrosesan | Injeksi kegagalan setelah flush event mengembalikan prediksi, episode, notifikasi serta outbox dalam savepoint. Reading dan job bertahan. Retry memproses kembali secara konsisten. |
| REAL | Test DB menerima fixture fisik REAL. Provider mengembalikan real model unavailable, prakiraan null. Warning current rendah masih dapat muncul dan tidak ada recovery dari forecast yang hilang. |

### Desain dan perubahan

Lima viewport dibandingkan dengan prototype web pada 1440×900, 1280×800, 768×1024, 390×844, dan 360×800. Panel gelap, navigasi dan hierarki referensi dipertahankan. Situs menambahkan keterangan mode/waktu, titik forecast terpisah, dialog simpan manual dan riwayat di dalam menu existing. [Perbandingan](docs/evidence/phase05/comparison.png) · [Alur browser](docs/evidence/phase05/workflow.png)

Backend menambah migrasi 0003 dan `decision_models.py`, `decision_schemas.py`, `prediction.py`, `decisions.py`. Perubahan integrasi berada pada config, lifecycle app, API errors/router, ingest dan service threshold. Website menambah `decisions.js` dan menyesuaikan HTML/CSS, polling, API client serta grafik. Tes baru berada di `tests/test_phase05_decisions.py` dan `apps/web/tests/browser_phase05.py`. Ekspektasi suite existing diselaraskan ke migrasi 0003 dan aksi UI aktif. README, kontrak, rencana AI/simulasi, UI/UX, pengujian, security, scope, acceptance, roadmap dan changelog diperbarui.

| File | SHA-256 sebelum dan sesudah |
|---|---|
| Prototype web | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` |
| Prototype APK | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` |
| Manifest | `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d` |
| SQLite development SIMULASI | `1575e79fc988fdc80fa54525daca649f5814958f8f49ea9225a1012f7f639ef6` |

Tidak ada blocker dalam scope Phase 05. Database development memerlukan perintah `migrate` sebelum server versi baru dimulai. Workspace tanpa `.git`. Tidak ada commit, push, akses akun eksternal, deployment atau transport live. **Phase 06 — Telegram Bot Integration** menunggu persetujuan pengguna.

## Phase 04 — Threshold & Device Settings

**PASS — 30 Desember 2026 WIB.** Threshold tanah, suhu, RH dan cahaya tersimpan di backend per tanaman. Website memakai form terpisah untuk nama tanaman, nama perangkat dan threshold. Pengaturan tetap konsisten setelah reload, login ulang, dua sesi Chrome dan restart backend. Phase 05 menunggu persetujuan. [Matriks 211 ID](docs/ACCEPTANCE.md#hasil-acceptance-phase-04)

| Pemeriksaan | Hasil |
|---|---|
| Prasyarat | PASS. Gate Phase 00–03 dan revisi software-first diperiksa. Suite preflight Python lulus 65 tes. |
| Migrasi | PASS. CLI menjalankan 0002 berulang di database uji SIMULATION dan REAL. Fixture berisi data 0001 diuji pada migrasi konkuren. Record akun, tanaman, perangkat dan reading sama sebelum/sesudah. Hash DB development cocok dengan baseline. Database development memerlukan `migrate` sebelum startup versi baru. |
| `.\.venv\Scripts\python -B -m unittest discover -s tests -v` | PASS. 72 tes (6 foundation, 34 backend, 23 simulator, 2 web API, 7 Phase 04). |
| `node --test apps/web/tests/logic.test.js` | PASS. 9 tes. |
| `.\.venv\Scripts\python -B apps/web/tests/browser.py` | PASS. 2 regresi Chrome, termasuk expiry, offline/stale dan reconnect. |
| `.\.venv\Scripts\python -B apps/web/tests/browser_phase04.py` | PASS. 1 alur settings E2E, 41,027 detik. Dua konteks Chrome, Uvicorn nyata, SQLite disposable, simulator CLI. |
| Total | 84 lulus, 0 gagal, 0 error, 0 skip pada hasil akhir. Validator dan inspeksi visual dihitung terpisah. |

Environment uji memakai Windows, Python 3.13.7, Node 24.14.1, Playwright 1.56.0 dan Chrome 159.0.8154.113. Regresi awal menyesuaikan ekspektasi versi migrasi 0002 dan selector dialog siram setelah penambahan dialog reset. Peringatan deprekasi TestClient/httpx masih muncul. Proses browser dan Uvicorn uji telah ditutup.

### Bukti simulator dan sinkronisasi

| Skenario | Nilai aktual dan ambang | Status aktual |
|---|---|---|
| normal / drying | Tanah 62%, lalu 45 → 42 → 38 → 35 → 32 → 29% | Terlihat pada Ringkasan dan riwayat |
| before-watering | Tanah 35%, perubahan ambang 30 → 40% | ABOVE_THRESHOLD → AT_OR_BELOW_THRESHOLD, reading dan history identik |
| low-moisture / wet-soil | 24% / 82%, minimum 40% | AT_OR_BELOW_THRESHOLD / ABOVE_THRESHOLD |
| high-temperature / low-temperature | 40 / 15 °C, rentang 20–34 °C | ABOVE_MAXIMUM / BELOW_MINIMUM |
| high-humidity / low-humidity | 95 / 35% RH, rentang 50–85% RH | ABOVE_MAXIMUM / BELOW_MINIMUM |
| high-temperature setelah toggle off | 40 °C | DISABLED |
| low-light | 0 lx pada toggle off, lalu 0 lx pada rentang aktif 10–25.000 lx | DISABLED / BELOW_MINIMUM |
| high-light | 50.000 lx dengan batas maksimum 25.000 lx | ABOVE_MAXIMUM |
| duplicate / structured-invalid | Satu baris tambahan unik / tanpa pembacaan tanah valid baru | ABOVE_THRESHOLD / UNKNOWN |

Sesi kedua mempertahankan draft 55% saat sesi pertama menyimpan 40% (versi 2). PUT sesi kedua mendapat 409 dan nilai server tetap 40%. Pengguna memuat ulang konfigurasi dari backend. Reset versi 4 tetap tersimpan setelah restart dan sampel normal baru tidak mengubah konfigurasi. Nama markup ditampilkan sebagai teks. Chart, pagination dan CSV tetap dapat digunakan.

### Visual dan integritas

Pengaturan dibandingkan dengan prototype pada 1440×900, 1280×800, 768×1024, 390×844 dan 360×800. Panel kedua menampilkan perangkat aktual. Aksi simpan dipisah sesuai endpoint, dan dialog reset ditambahkan. Tata letak dua panel, navigasi, warna, dan tipografi mengikuti referensi. [Perbandingan](docs/evidence/phase04/comparison.png) · [Dialog reset](docs/evidence/phase04/website-reset-dialog.png)

| File | SHA-256 sebelum dan sesudah |
|---|---|
| Prototype web | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` |
| Prototype APK | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` |
| Manifest | `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d` |
| SQLite development SIMULASI | `1575e79fc988fdc80fa54525daca649f5814958f8f49ea9225a1012f7f639ef6` |

Perubahan backend mencakup `0002_threshold_settings.sql`, `thresholds.py`, `threshold_schemas.py`, model, skema HTTP, router, middleware CORS, error fields dan integrasi latest. Website menambah `settings.js` serta menyesuaikan template, CSS, app, API client dan rendering kartu. Tes Phase 04 ada di `tests/test_phase04_thresholds.py` dan `apps/web/tests/browser_phase04.py`. Ekspektasi versi, endpoint dan dialog pada suite regresi existing diperbarui. Dokumentasi serta bukti gambar menyertai perubahan.

Tidak ada blocker untuk scope Phase 04. Workspace tanpa `.git`. Tidak ada commit, push atau deployment. Phase berikutnya adalah **Phase 05 — Prediction Simulator & Notification Engine**, setelah persetujuan pengguna.

## Phase 03 — Website Development

**PASS — 30 Desember 2026 WIB.** Website tersedia di `http://127.0.0.1:8000/app/` saat server development berjalan. API memakai `http://127.0.0.1:8000/api/v1` dan Swagger `http://127.0.0.1:8000/docs`. Proses uji Chrome serta Uvicorn telah ditutup. Root proyek `D:\PlantIQ_Phase_00_Foundation` adalah direktori ekstraksi tanpa metadata Git. Tidak ada commit, push atau deployment.

| Kelompok | Hasil aktual |
|---|---|
| Prasyarat | PASS. Foundation dan revisi software-first (34 ID), Phase 01 (164), Phase 02 (150). Preflight mengulang 63 tes dan validator. |
| Regresi Python | PASS. `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v` menjalankan 65 tes dalam 82,956 detik. Rincian 6 foundation, 34 backend Phase 01, 23 simulator dan 2 integrasi web/API. |
| JavaScript | PASS. `node --test apps/web/tests/logic.test.js`, 9 tes. |
| Chrome E2E | PASS. `.\.venv\Scripts\python.exe -B apps/web/tests/browser.py`, 2 tes dalam 56,851 detik. Sesi REAL sementara untuk expiry dan nol, SIMULATION terpisah untuk login, enam menu, scope, jaringan, simulator, grafik, history dan CSV. |
| Total akhir | 76 tes, 76 lulus, 0 gagal, 0 error, 0 skip. Validator dan pemeriksaan visual dihitung terpisah. |
| Integritas | PASS. `.\.venv\Scripts\python.exe -B scripts/check_foundation.py` dan `.\.venv\Scripts\python.exe -m pip check`. Dua hash prototype, manifest dan hash file database development cocok sebelum/sesudah. |

**Runtime uji.** Windows, Python 3.13.7, Node 24.14.1, FastAPI 0.170.3, SQLite 3.50.4, Uvicorn 0.58.0, Playwright 1.56.0 dan Chrome 159.0.8154.113. Runner membuat akun dan perangkat uji pada database sementara, memilih port loopback bebas, menetapkan polling 1 detik serta cutoff stale 5 detik. Development memakai polling 7 detik. Starlette mengeluarkan peringatan deprekasi integrasi TestClient/httpx pada suite Python.

**Hasil simulator.** Setiap baris berikut dicocokkan antara CLI yang mengirim data melalui HTTP, GET latest/history dan empat kartu Chrome. Angka adalah data simulasi.

| Skenario | Tanah (%) | Suhu (°C) | RH (%) | Cahaya (lx) |
|---|---:|---:|---:|---:|
| normal | 62 | 27,4 | 74 | 9.800 |
| drying, akhir 6 sampel | 29 | 27,4 | 74 | 9.800 |
| low-moisture | 24 | 33,5 | 54 | 21.000 |
| wet-soil | 82 | 25,8 | 82 | 3.400 |
| high-temperature | 62 | 40 | 74 | 9.800 |
| low-light | 62 | 27,4 | 74 | 0 |

Riwayat drying mencatat 45 → 42 → 38 → 35 → 32 → 29%. Duplicate menghasilkan satu reading unik. Structured-invalid mempertahankan latest valid. Setelah pengirim diam, UI menandai Offline dan stale. Sampel baru mengembalikan status Online. Request yang diblokir hanya pada halaman uji menghasilkan pesan gagal dengan data terakhir. CSV dari halaman kedua dibandingkan sel demi sel terhadap API. Pencabutan sesi sesaat sebelum ekspor menghentikan unduhan. Fixture REAL terisolasi mengonfirmasi lux nol dan label REAL tanpa perangkat fisik.

**Visual.** Pada desktop, sidebar, empat kartu, panel gelap dan grafik berada pada posisi dan proporsi referensi. Pada ponsel, navigasi dapat digeser dan kartu tersusun dua kolom. Pemilih scope menggantikan tombol skenario demo. Label data dan tombol keluar mencerminkan sesi aktif. Screenshot diambil saat ujung skenario drying bernilai 29%. [Perbandingan](docs/evidence/phase03/comparison.png) · [Sepuluh gambar resolusi asli](docs/evidence/phase03/)

**File dan keputusan implementasi.** Website terdiri atas `apps/web/index.html`, `assets/css`, `assets/icons`, `assets/js`, `assets/vendor`, `package.json`, `tests/` dan README web. Backend menyesuaikan `main.py`, `config.py`, `schemas.py`, `telemetry.py` dan `routers/v1.py`. Tes API berada di `tests/test_phase01_contract.py` dan `tests/test_phase03_web_api.py`. Dokumentasi mencakup README, .env.example, TASKS, PROGRESS, CHANGELOG, API_CONTRACT, UI_UX, ROADMAP, TESTING_STRATEGY, ACCEPTANCE dan gambar bukti. CSV dibatasi pada halaman aktif (maksimal 15 baris). Data chart dibatasi hingga 300 pembacaan per rentang dan diberi penanda bila terpotong.

| File terlindung | SHA-256 sebelum dan sesudah |
|---|---|
| Prototype web | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` |
| Prototype APK | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` |
| Manifest prototype | `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d` |
| Database pengembangan SIMULASI | `1575e79fc988fdc80fa54525daca649f5814958f8f49ea9225a1012f7f639ef6` |

**Menjalankan ulang.** Ikuti [setup website](apps/web/README.md), jalankan `.\.venv\Scripts\python.exe -m plantiq_api.manage serve`, kemudian `.\.venv\Scripts\python.exe -m simulator run --scenario normal --interval 3 --count 10` di terminal yang telah diberi credential perangkat virtual. Masuk lewat UI memakai akun CLI. [Matriks 187 ID](docs/ACCEPTANCE.md#hasil-acceptance-phase-03)

**Langkah berikutnya.** Tidak ada blocker Phase 03. Phase 04 — Threshold & Device Settings menunggu persetujuan pengguna. Phase 04–14, pengujian hardware dan deployment berstatus NOT RUN.

## Phase 02 — Virtual ESP32 & Sensor Simulator

**PASS — 30 Desember 2026 WIB.** Seluruh 150 acceptance Phase 02 lulus. Audit sebelum implementasi mengonfirmasi gate Phase 00 dan Phase 01, revisi roadmap software-first, validator, serta 40 tes awal. Phase 03–14 berstatus NOT RUN. Implementasi dan tes berlangsung pada Windows, Python 3.13.7, FastAPI 0.170.3, Uvicorn 0.58.0, SQLite 3.50.4 dan httpx 0.29.0, memakai .venv existing.

Simulator eksternal di `simulator/` mencakup CLI, konfigurasi, clock, generator, 26 skenario, client HTTP dan runner. Backend menambah GET `/api/v1/telemetry/capabilities` dengan autentikasi perangkat existing. Kontrak ingest, migrasi 0001 dan /health tetap kompatibel. File yang diperbarui mencakup router, schema dan telemetry backend, assertion OpenAPI untuk rute baru, README, konfigurasi contoh, .gitignore, SECURITY, dokumen API/simulasi/testing/gate, roadmap dan checkpoint proyek. Test subproses dan fixture tersedia pada `tests/test_simulator_*.py`, `simulator_support.py` dan `simulator_runtime_support.py`.

| Perintah dan pemeriksaan | Status dan bukti |
|---|---|
| `python scripts/check_foundation.py` dari .venv | PASS, exit 0 dan hash cocok |
| `python -m pip check` dari .venv | PASS, exit 0 |
| `python -m unittest discover -s tests -v` sebelum perubahan | PASS, 40 tes, exit 0 |
| `python -m unittest discover -s tests -v` setelah implementasi | PASS, exit 0. 6 foundation, 34 Phase 01 dan 23 Phase 02. Total 63, gagal 0, error 0, skip 0. |
| API/Credential dan isolasi | PASS. CLI menolak preflight REAL sebelum POST walau diberi credential fisik valid. Token virtual silang, token lama setelah rotasi, perangkat nonaktif, dan identifier berbeda ditolak. Owner lain mendapat 404. REAL sementara menyimpan 0 reading. |
| Runtime | PASS. CLI dan Uvicorn nyata pada loopback, migrasi 0001 diulang pada database sementara. State OFFLINE/STALE terlihat setelah silence, kemudian ONLINE/FRESH. Backlog tetap STALE. Ctrl+C CLI keluar 130 dan Uvicorn berhenti terkontrol. |
| Security dan integritas workspace | PASS. Simulator tidak mengimpor backend/ORM atau membuka DB, HTTP lokal loopback, TLS verification aktif, remote HTTPS opt-in. Secret placeholder kosong dan token fixture tidak muncul di log runtime. |

### Hitungan aktual runtime CLI

`Percobaan POST` hanya menghitung telemetry. `Unik` dihitung melalui history berizin. Rejected HTTP mencakup konflik pada baseline yang sudah diterima. Tabel mengabaikan request preflight, request verifikasi khusus test harness, dan tes yang berhenti sebelum menghasilkan sample.

| Skenario | Generated | Percobaan POST | Accepted | Unik | Reject HTTP | Replay 200 | Retry |
|---|---:|---:|---:|---:|---:|---:|---:|
| Normal | 10 | 10 | 10 | 10 | 0 | 0 | 0 |
| Drying | 6 | 6 | 6 | 6 | 0 | 0 | 0 |
| Before-watering dan waiting | 2 | 2 | 2 | 2 | 0 | 0 | 0 |
| Watering recovery | 5 | 5 | 5 | 5 | 0 | 0 | 0 |
| Watering still-low | 4 | 4 | 4 | 4 | 0 | 0 | 0 |
| Duplicate identik | 1 | 2 | 1 | 1 | 0 | 1 | 0 |
| Conflicting duplicate | 1 | 2 | 1 | 1 | 1 | 0 | 0 |
| Tujuh payload fault | 7 | 7 | 0 | 0 | 7 | 0 | 0 |
| Structured invalid | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| Timeout setelah commit | 1 | 2 | 1 | 1 | 0 | 1 | 1 |
| Normal setelah rotasi | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| Offline/reconnect | 2 | 2 | 2 | 2 | 0 | 0 | 0 |
| Normal sebelum Ctrl+C | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| Total | 42 | 45 | 35 | 35 | 8 | 2 | 1 |

Backend utama fixture mempertahankan 31 reading saat restart. Proxy tes menerima 201 dari backend sebelum menahan respons. Retry mengirim bytes/timestamp sama dan mendapat 200 dengan tepat satu reading unik. Reading INVALID terstruktur tidak menggantikan latest valid. Endpoint source spoofing menolak request yang tidak sesuai mode. Tes simulator membedakan 7 logical samples yang ditolak dan 8 respons reject.

| File | SHA-256 sebelum/sesudah |
|---|---|
| Website | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` |
| APK HTML | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` |
| Manifest | `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d` |
| DB development SIMULATION | `1575e79fc988fdc80fa54525daca649f5814958f8f49ea9225a1012f7f639ef6` |

Peringatan deprekasi Starlette/httpx pada TestClient tetap terlihat. Pengujian runtime memakai HTTP loopback dan mock/fixture transport terkendali, termasuk Ctrl+C pada konsol test terpisah. Tidak ada uji visual baru. Antrian pengiriman tidak dipersist setelah restart, dan data SIMULASI tetap khusus demo/uji. Folder ekstraksi tidak memiliki .git. Tidak ada init, commit, push, perubahan database pengguna, atau deployment.

**Blocker Phase 02 tidak ada.** Checkpoint berikutnya menunggu persetujuan pengguna untuk **Phase 03 — Website Development**. [Matriks acceptance Phase 02](docs/ACCEPTANCE.md#hasil-acceptance-phase-02)


## Phase 01 — Backend, Database & Authentication — 30 Desember 2026, WIB

**Status PASS.** Permintaan implementasi memberi persetujuan untuk memulai Phase 01. Prasyarat Phase 00 diterima berdasarkan pemeriksaan ulang F00.1–F00.7 dan hasil revisi roadmap 34/34. Riwayat prasyarat sebelum implementasi ada di bawah. **Phase 02–14 NOT RUN.**

- Lingkungan Windows PowerShell 5.1, Python 3.13.7, SQLite 3.50.4, Git 2.54.0.windows.1, Node 24.14.1. Environment proyek dibuat dengan `python -m venv .venv`, `python -m pip install -r apps/backend/requirements-dev.txt`, dan `python -m pip check`. Versi uji FastAPI 0.170.3, Pydantic 2.14.4, SQLAlchemy 2.1.10, argon2-cffi 25.1.0, Uvicorn 0.58.0, httpx 0.29.0, Starlette 1.11.2 dan tzdata 2026.6.
- Implementasi menambah konfigurasi, tabel SQLite dan migrasi, CLI lokal, Bearer sesi, kepemilikan tanaman/perangkat, credential perangkat per mode, ingest idempotent, latest/history dan freshness. `main:app` mempertahankan foundation, sedangkan `main:create_app` dan `manage serve` mengaktifkan Phase 01. Paket dependency, .env.example, dokumentasi serta tes Phase 01 diperbarui.
- Migration `0001_initial.sql` diterapkan dengan `python -m plantiq_api.manage migrate` pada DB SIMULATION development `data/plantiq_simulation.sqlite3` dan dapat diulang. DB development hanya berisi schema tanpa akun/sampel fixture. Tes migrasi, rollback, restart dan isolasi REAL memakai DB sementara. File DB REAL permanen tidak dibuat. Fixture REAL di DB sementara adalah data uji untuk memverifikasi mode.
- Password Argon2id, sesi dan credential perangkat tersimpan sebagai digest, ownership diperiksa, mode terikat DB, input/error dibatasi dan log aplikasi menggunakan request ID. Tes memeriksa CORS, batas body/pagination, redaksi error/log dan pola ignore. Git tidak tersedia pada folder ekstraksi. Tidak ada init, commit, push, akses akun eksternal atau deployment.

| Pemeriksaan | Bukti |
|---|---|
| F00.1–F00.7 dan prototype | PASS. Struktur, lingkungan, validator, suite existing, HTTP health legacy, kedua HTML preview dan checkpoint diperiksa. Render visual opsional sudah tercatat pada sesi revisi. |
| `python scripts/check_foundation.py` | PASS. Kedua hash SHA-256 sesuai manifest/baseline. |
| `python -m pip check` | PASS. Tidak ada dependency rusak. |
| `python -m unittest discover -s tests -v` | PASS. 40 tes, 0 failure, 0 error, 0 skip. Enam foundation dan 34 tambahan Phase 01. |
| `test_actual_http_simulation_acceptance_and_restart` | PASS. Dua startup/migrasi loopback, OpenAPI JSON dan Swagger, provisioning fixture, login, plant, device, ingest 201, duplicate 200 tanpa baris tambahan, invalid 422, tanpa auth 401, cross-user 404, persist setelah restart, logout 204, token revoked 401, shutdown terkontrol. |
| Race condition dan rollback ingest | PASS. Empat retry bersamaan di dua app terhadap satu SQLite menghasilkan satu insert. Kegagalan update perangkat membatalkan insert reading. |
| Gate Phase 01 | PASS. [164 ID dan bukti](docs/ACCEPTANCE.md#hasil-acceptance-phase-01). |

TestClient tetap menampilkan StarletteDeprecationWarning terkait httpx. Tes berjalan tanpa skip. Uji HTTPS produksi, perangkat fisik, implementasi Virtual ESP32, serta layanan eksternal berstatus NOT RUN pada gate berikutnya.

| Prototype | SHA-256 sebelum/sesudah |
|---|---|
| Website | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` |
| APK HTML | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` |

Tidak ada blocker Phase 01. Checkpoint terakhir adalah migrasi 0001 dan gate lokal PASS. Lanjutkan **Phase 02 — Virtual ESP32 & Sensor Simulator** setelah persetujuan pengguna.


## Checkpoint revisi software-first — 30 Desember 2026, WIB

- Scope selesai pada revisi roadmap, arsitektur, kontrak, acceptance dan regresi starter. Roadmap resmi berisi Phase 00–14, checkpoint software di Phase 08, dan pekerjaan perangkat fisik mulai Phase 09. Implementasi Phase 01–14 berstatus NOT RUN.
- Status formal Phase 00 tetap starter ready, menunggu penerimaan pengguna. Hasil tes di bawah adalah regresi revisi yang dijalankan di Windows target. Gate formal belum dirilis sebagai PASS.
- Perubahan mencakup AGENTS, README, PROMPT, TASKS, PROGRESS, CHANGELOG, SECURITY, .env.example, sembilan dokumen teknis dan sepuluh README subfolder. Dokumen baru adalah SIMULATION_PLAN, TESTING_STRATEGY dan PHASE_MIGRATION. Daftar dan pemetaan domain ada di [PHASE_MIGRATION.md](docs/PHASE_MIGRATION.md).
- Environment audit Windows PowerShell 5.1, Python 3.13.7, Git 2.54.0.windows.1, Node v24.14.1, VS Code 1.151.1. Repo hasil ekstraksi tidak memiliki .git. Status staging/working tree Git tidak tersedia. Inventaris dan SHA-256 workspace dibandingkan sebelum dan sesudah. Tidak ada git init, commit, push, deployment atau pembelian.
- Folder awal tidak memiliki .venv dan Python global belum memiliki FastAPI/Uvicorn. Untuk validasi saja, buat .venv dalam folder temporer di luar workspace dengan `python -m venv` dan jalankan `python -m pip install -r apps/backend/requirements-dev.txt` di venv. Terpasang FastAPI 0.170.3, Uvicorn 0.58.0, httpx 0.29.0 dan Starlette 1.11.2. Paket dependency proyek tidak diubah.

| Pemeriksaan revisi | Status dan bukti |
|---|---|
| `python scripts/check_foundation.py` | PASS, struktur dan dua prototype |
| `python -m unittest discover -s tests -v` | PASS, 6 tests, 0 failure/error/skip. Suite ini mencakup 1 TestClient API dan 1 integration HTTP preview dengan 2 file. Suite domain belum ada. |
| `python -m uvicorn plantiq_api.main:app --app-dir apps/backend --host 127.0.0.1 --port 0` | PASS, HTTP GET /health 200 loopback, payload PlantIQ/ok/00/foundation |
| `python scripts/serve_prototypes.py --port 0` | PASS, HTTP 200 untuk masing-masing HTML, SHA-256 respons sesuai baseline |
| Render awal Chrome headless | PASS untuk preview HTML web desktop 1440×1000 dan prototype Android pada emulasi 390×844. Instalasi APK dan uji Android nyata berstatus NOT RUN. |
| Referensi, scope dan konfigurasi | Audit mencakup urutan 15 phase, 102 ID acceptance, referensi aktif, 52 tautan internal, 27 file diperbarui, 3 file baru, 22 file identik dan nol penghapusan. .env.example hanya nilai lokal/placeholder tanpa secret. |
| Hardware, data primer/AI, layanan live Telegram/push, APK nyata dan produksi | NOT RUN, gate phase mendatang |

StarletteDeprecationWarning untuk httpx pada TestClient masih tampil. Seluruh tes existing tetap lulus menggunakan dependensi yang dideklarasikan. Warning dan hasil uji dicatat tanpa perubahan assertion atau dependency.

| Prototype | SHA-256 sebelum dan sesudah |
|---|---|
| Website | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` |
| APK HTML | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` |

Langkah pertama sesi berikutnya adalah membaca checkpoint dan mengaudit file, lalu menerima gate formal Phase 00 sesuai cakupan yang masih diperlukan. Mulai **Phase 01 — Backend, Database & Authentication** setelah ada persetujuan pengguna.

## Riwayat paket awal — sebelum revisi software-first


## Checkpoint awal
- Phase aktif: 00 — Project Foundation.
- Status overall: STARTER READY / acceptance pada komputer pengguna belum dilakukan.
- Tanggal paket: 29 Desember 2026 (Asia/Jakarta).
- Prototype: kedua file final (2) disalin byte-for-byte; tidak memakai versi Native_Mobile sebagai sumber desain.
- Batas scope: health API dan preview server minimal, tanpa sensor asli, deployment, dataset training, APK native, atau pengiriman Telegram.
- Repo: ZIP tanpa .git; tidak ada commit atau remote. Inisialisasi repo setelah pengguna menyetujui.
- Model/dataset: sumber eksternal terdokumentasi; belum ada raw dataset unduhan, training, atau metrik AI aktual. Dataset primer masih harus dikumpulkan.
- Hosting: kompatibilitas Python, domain, TLS, kuota belum diketahui.
- Hardware: modul fisik belum diuji; wiring merupakan rencana, bukan jaminan keselamatan.

## Hasil validasi pembuat paket
Environment pembuat starter: Python 3.12.16, Git 2.56.1, Node v24.24.0; FastAPI 0.141.1, Uvicorn 0.52.1, httpx 0.28.1 sudah tersedia. Tidak ada fresh pip install atau venv Windows pada lingkungan ini.

| Pemeriksaan | Hasil aktual |
|---|---|
| python scripts/check_foundation.py | PASS, struktur dan SHA-256 dua prototype |
| python -m unittest discover -s tests -v | PASS, 6 tests, 0 failures/errors/skips |
| Uvicorn real HTTP GET /health loopback, port ephemeral | PASS, HTTP 200 dan payload sesuai |
| scripts/serve_prototypes.py real HTTP GET kedua HTML | PASS, HTTP 200 dan SHA-256 response sesuai |
| Node --check script prototype | PASS kedua file |
| Visual browser/device | NOT RUN (tidak ada browser/render device dalam uji ini) |
| Fresh install dependency dan acceptance Windows target | NOT RUN (wajib melalui Codex pengguna) |
| Hardware, AI, Telegram, APK, deployment | NOT RUN (phase berikutnya) |

Catatan: lingkungan pembuat mengeluarkan StarletteDeprecationWarning terkait httpx pada TestClient, tetapi tes health tetap PASS. Pada acceptance target periksa kompatibilitas dependency dan pin versi yang benar-benar berhasil; jangan menyembunyikan warning. Tidak ada commit/push/deployment.

## Langkah pertama di VS Code
1. Extract dan buka folder root.
2. Jalankan PROMPT.md di Codex.
3. Audit environment dan install dependency di .venv.
4. Jalankan validator, unit tests, health API, dan preview HTML.
5. Catat hasil; berhenti untuk persetujuan Phase 01.

## Template checkpoint lanjutan
- Tanggal/jam:
- Phase:
- Status (PASS / FAIL / BLOCKED / NOT RUN):
- File berubah:
- Perintah tes dan hasil:
- Keputusan dan blocker:
- Git status:
- Langkah pertama sesi berikutnya:
