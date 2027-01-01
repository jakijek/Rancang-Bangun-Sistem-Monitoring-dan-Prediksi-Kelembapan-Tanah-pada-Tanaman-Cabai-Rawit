# Phase 08 — Audit awal

Audit 1 Januari 2027 WIB pada `D:/PlantIQ_Phase_00_Foundation`. Cabang `main`, HEAD `e63c666`, staging kosong. Sebelum perubahan Phase 08, 60 file tracked telah berubah. Source Android, kedua migrasi 0005–0006, dokumentasi, dan bukti Phase 07/07A sudah ada dalam working tree. Perubahan lokal dipertahankan dan dipakai sebagai baseline.

| Area | Temuan awal |
| --- | --- |
| Phase 07A | Matriks historis memuat 321 ID, dengan 279 PASS, 16 BLOCKED, 26 NOT RUN dan 0 FAIL. Status Phase 07A tetap histori. |
| API, simulator dan database | FastAPI/SQLite dengan migrasi 0001–0006, Virtual ESP32, tiga parameter, Prediction Simulator v2, mode terisolasi. Database development pengguna mempunyai SHA-256 `1575e79fc988fdc80fa54525daca649f5814958f8f49ea9225a1012f7f639ef6`. |
| Frontend | Website HTML/CSS/JS/Chart.js dan aplikasi React Native 0.81.5 / Expo SDK 54. Baseline visual dan hash tersedia dari Phase 07A. |
| APK lama | `apps/mobile/android/app/build/outputs/apk/debug/app-debug.apk`, 65.622.226 byte, modifikasi file 30 Desember 2026 03.24.14 UTC, SHA-256 `4c1baf598cea9cf9046fb536ab4604cfebf51269d664516af59ba73a5efbbeb3`. Package `com.plantiq.app` 0.7.0 (7), dev client x86_64 memerlukan Metro. Signature lulus `apksigner verify`. |
| Build tools | Node 24.14.1, npm 11.11.0, Python 3.13.7, Android SDK dan AVD Pixel_5 sudah terpasang. |
| Kanal eksternal | Belum ada otorisasi baru untuk bot/chat Telegram live, proyek Expo/FCM atau Android fisik. Worker mock dipakai untuk pekerjaan independen. |
| Services | Port backend 8000 dan Metro 8081 tidak mempunyai listener ketika audit dimulai. adb tidak menampilkan perangkat. |
| Dependency awal | npm audit penuh dan omit-dev melaporkan 4 HIGH, 18 MODERATE, 0 CRITICAL. Python pip check lulus. Audit advisori Python dibutuhkan terpisah. |

| Aset frozen | SHA-256 awal |
| --- | --- |
| `PlantIQ_Obsidian_Champagne(2).html` | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` |
| `PlantIQ_APK_Prototype(2).html` | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` |
| `manifest.json` | `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d` |

Kedua prototype lulus `scripts/check_foundation.py` sebelum implementasi. Pengujian memakai database, akun, perangkat dan pengiriman mock khusus uji.

