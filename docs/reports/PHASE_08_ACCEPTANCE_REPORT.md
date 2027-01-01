# PlantIQ Phase 08 — Software Integration & Acceptance

## 1. Overall status

**IN PROGRESS.** Integrasi lokal dan dependency hardening diverifikasi. Penerimaan penuh masih memerlukan bukti Android fisik, kanal live, dan penutupan kriteria runtime yang terbuka.

## 2. Initial audit

HEAD `e63c666` di `main`. Staging kosong. Working tree awal sudah berisi perubahan Phase 07/07A, termasuk Android native dan migrasi 0006. APK baseline adalah development client x86_64 yang membutuhkan Metro. [Audit awal](PHASE_08_INITIAL_AUDIT.md)

## 3. Phase 07A outstanding acceptance closure

Baseline asli 279 PASS, 0 FAIL, 16 BLOCKED, 26 NOT RUN. Seluruh 42 butir yang terbuka ditelusuri per ID. Hasil tambahan menutup 11 butir. Overlay Phase 07A kini 290 PASS, 0 FAIL, 16 BLOCKED, 15 NOT RUN. [Pemetaan per butir](PHASE_08_PREVIOUS_ACCEPTANCE_CLOSURE.md)

## 4. Security audit

Npm audit penuh dan omit-dev melaporkan 0 advisori setelah sebelumnya 4 high dan 18 moderate. Perbaikan mencakup CSS selector, tar, glob, minimatch dan image-size. Expo tetap pada SDK 54 dengan patch kompatibilitas input aset Metro. pip 25.2 pada virtualenv proyek diperbarui ke 26.3.1, lalu pip-audit melaporkan 0 advisori pada 27 paket. OSV tidak mengembalikan advisori untuk Chart.js 4.5.1. [Detail versi, advisory dan dependency path](PHASE_08_SECURITY_AUDIT.md)

## 5. Two-sensor integration

Virtual ESP32 mengirim indeks tanah, suhu dan RH tanpa lux. API menerima ketiga nilai dan mempertahankan data lux legacy pada SQLite. Migrasi 0006 diuji pada salinan read-only database pengguna dan fixture skema 0005 berisi histori. Verifikasi FK, integritas, jumlah baris dan pembacaan baru tanpa lux lulus. Prediction Simulator memakai horizon +30 menit. Threshold, notifikasi dan ekspor aktif memakai tiga parameter. [Bukti backup](../evidence/phase08/database/read-only-backup.json) · [Kontrak dua sensor](../TWO_SENSOR_MIGRATION.md)

## 6. Runtime integration results

Regresi 106 tes Python, 9 unit website dan 7 unit Android, serta Chrome menjalankan ingest, fault, offline/reconnect, threshold, lifecycle penyiraman, isolasi akun dan kedua transport mock. Fixture 45→40, 34→26 dan 25→22 konsisten di API, Chrome dan Telegram mock. Pengujian 15 skenario memisahkan bukti langsung dan batas bukti. [Laporan E2E](PHASE_08_E2E_REPORT.md)

## 7. Website acceptance

Chrome 159 menutup regresi fungsional dan responsivitas. Enam rute diuji pada 1440×900, 768×1024 dan 390×844 tanpa overflow horizontal, error console relevan, NaN atau undefined. CSS, HTML dan JavaScript produksi mengikuti checkpoint 07A. [Bukti visual](PHASE_08_VISUAL_REPORT.md)

## 8. Native Android acceptance

Pixel 5 emulator API 36, x86_64, memasang APK baru dan memuat bundle yang diperbaiki. Login salah ditolak dan login valid memuat Beranda dari backend. Lima tab, tiga viewport, CSV, penyiraman hingga recovery, dan pemulihan sesi setelah cold start direkam. Setelah logout, akun kedua tidak mewarisi tanaman akun pertama. Chrome menyimpan 31%, Android melihat 31% dan menyimpan 33%, lalu Chrome dan Telegram mock membaca 33%. Android fisik belum tersedia untuk P08.07. [Bukti visual](PHASE_08_VISUAL_REPORT.md)

## 9. APK artifact

Gradle `:app:assembleDebug` menghasilkan `apps/mobile/android/app/build/outputs/apk/debug/app-debug.apk`. Package ID `com.plantiq.app`, versi 0.7.0 (7), min SDK 24, target SDK 36, x86_64. Ukuran 69.274.326 byte. SHA-256 `a195d88b845979a7fa55e07521d959359264d16e94bcb2945c7dc2f6e73fa8bb`. `apksigner verify` keluar dengan kode 0. Asset APK debug tidak memuat bundle JavaScript. Static export Expo menghasilkan bundle terpisah, dan runtime debug memakai Metro. [Metadata APK](../evidence/phase08/android/debug-apk.json)

Gradle `:app:assembleRelease` menghasilkan APK internal `apps/mobile/android/app/build/outputs/apk/release/app-release.apk` berukuran 42.521.000 byte. SHA-256 `00a1f48acbd7d03dfd6198d665f8a195f99ce6f2bec2ce7b00471ee926cb0155`. Package, versi dan ABI sama. Signature lokal debug terverifikasi. Bundle JavaScript termuat di dalam APK. Dengan Metro mati, APK terpasang, membuka layar masuk, membaca Virtual ESP32 lewat HTTPS, dan memulihkan sesi setelah cold start. Origin `https://localhost:8443` dan trust anchor dibatasi ke localhost untuk fixture. Untuk lingkungan lain, build ulang memakai origin HTTPS dan signing yang sesuai. [Metadata standalone](../evidence/phase08/android/standalone-apk.json) · [Pemeriksaan asset](../evidence/phase08/security/standalone-apk-scan.json)

## 10. Telegram integration

Chrome, Uvicorn, Virtual ESP32 dan Telegram mock menguji pairing, perintah, dedup, retry, pengiriman dan pemulihan. Outcome pengiriman mock tidak memasuki acceptance live. Identitas bot, pairing dan penerimaan pesan live menunggu token bot dan chat yang diotorisasi.

## 11. Android push

Regresi backend mencakup instalasi terautentikasi, registrasi berulang, rotasi token, pencabutan saat logout, dispatch dan receipt simulasi pada transport mock, serta pemisahan kanal. PlantIQ · UJI LOKAL terlihat di notification shade emulator. Provider Expo/FCM, receipt live dan penerimaan perangkat fisik berstatus BLOCKED.

## 12. Performance and stability

Fixture 24 jam menyimpan 288 sampel dan 0 duplikat. p50/p95 ingest lokal 222,90/579,39 ms. Pembaruan browser setelah sampel terakhir 4.077,11 ms. Run kontinu 961,11 detik menghasilkan 61 pembacaan, 61 prediksi, 0 duplikat dan 1 event offline setelah simulator berhenti. p95 API latest 255,14 ms dan p95 sinkronisasi browser 1.157,28 ms. Target ingest p95 250 ms tidak tercapai pada run fixture. Android tidak ikut dalam pengukuran kontinu. [Laporan dan JSON kinerja](PHASE_08_PERFORMANCE_REPORT.md)

## 13. Phase 08 acceptance matrix

360 kriteria A–T mencatat **318 PASS, 0 FAIL, 20 BLOCKED dan 22 NOT RUN**. Hasil ini dihitung terpisah dari 321 kriteria Phase 07A. [Matriks dan bukti](PHASE_08_ACCEPTANCE_MATRIX.md)

## 14. Prototype integrity

| Aset | Expected = sebelum = sesudah | Hasil |
| --- | --- | --- |
| `PlantIQ_Obsidian_Champagne(2).html` | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` | MATCH |
| `PlantIQ_APK_Prototype(2).html` | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` | MATCH |
| `manifest.json` | `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d` | MATCH |

## 15. Files changed

- `apps/mobile/package.json`, `package-lock.json` dan `scripts/metro-image-size.cjs` memperbarui dependensi dan memastikan input aset Expo kompatibel.
- `apps/web/tests/browser_phase08.py` menguji fixture nominal, API, CSV, visual dan Telegram mock.
- `tests/test_phase01_runtime.py` mengatur timeout startup harness untuk workstation berbeban, dengan assertion API dipertahankan.
- `scripts/phase08_acceptance.ps1` menyediakan perintah Fast, Full, Security dan Native.
- `README.md`, `TASKS.md`, `PROGRESS.md`, `CHANGELOG.md`, dokumentasi acceptance, panduan demo, laporan dan bukti Phase 08 diperbarui.

## 16. How to run

Dari repository root, jalankan skrip acceptance. Panduan memuat startup backend, website, Virtual ESP32, Telegram mock, Android push mock, instalasi APK, dan cleanup.

```powershell
powershell -File scripts/phase08_acceptance.ps1 -Mode Fast
powershell -File scripts/phase08_acceptance.ps1 -Mode Full -EvidenceDirectory docs/evidence/phase08/rerun
```

[Panduan demo PowerShell](../SOFTWARE_DEMO_GUIDE.md) · [Prosedur build Android](../ANDROID_SETUP.md)

## 17. Manual actions required

Otorisasikan bot/chat uji Telegram, proyek Expo/FCM dan perangkat Android fisik untuk gate live. Pasang kredensial hanya pada environment lokal sesuai panduan. Siapkan backend HTTPS yang bisa dijangkau perangkat uji untuk build release.

## 18. Hardware readiness

Software core **NOT READY** untuk gate formal. Integrasi eksternal **PENDING**. Keamanan **READY** untuk lingkup lokal yang diuji. Phase 09 **NOT READY**. [Rincian gate](PHASE_08_HARDWARE_READINESS.md)

## 19. Next recommended step

Tutup acceptance lokal dan bukti Android fisik, lalu tinjau otorisasi memulai Phase 09. Git tetap di `e63c666`. Tidak ada commit, push, deployment, atau perubahan database pengguna.

