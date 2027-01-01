# PlantIQ Phase 07 — Native Android Development

## 1. Status

**IN PROGRESS.** Aplikasi native, API Android dan delivery worker tersedia. Pemeriksaan backend lokal selesai. Build, visual dan runtime Android diperiksa terpisah dari remote push. Phase 06 tetap lulus lokal dengan mock dan pending untuk Telegram live.

| Gate | Status | Bukti yang diperlukan |
| --- | --- | --- |
| P07.01 | BLOCKED | APK berhasil dipasang dan berjalan pada emulator API 36. Gate memerlukan pengujian tambahan pada HP Android fisik. |
| P07.02 | BLOCKED | Lima tab dan tiga ukuran layar diamati pada emulator. Pemeriksaan di HP fisik masih terbuka. |
| P07.03 | PASS | Login dengan akun bersama, pemulihan sesi, empat sensor SIMULASI, perangkat dan freshness terlihat pada emulator. |
| P07.04 | NOT RUN | Grafik, CSV dan threshold dua arah melalui APK serta website. |
| P07.05 | NOT RUN | Penyiraman sampai recovery lulus pada APK, Bot menampilkan status mock dan notifikasi lokal muncul. Pairing lintas platform masih perlu bukti native. |
| P07.06 | NOT RUN | Stale, device offline dan dua status prediksi terlihat. Uji empty dan gangguan jaringan perangkat masih terbuka. |
| P07.07 | BLOCKED | Proyek Expo/FCM sah dan observasi pengiriman remote pada perangkat. |

## 2. Implementasi

React Native 0.81 dan Expo SDK 54 memakai API FastAPI yang sama dengan website dan Telegram. Fondasi memakai desain Obsidian & Champagne dari prototype Android frozen. Versi aplikasi `0.7.0`, version code `7`, package ID `com.plantiq.app`.

## 3. Arsitektur native

React Navigation mengelola tab dan layar terlindungi. SecureStore menyimpan sesi, TanStack Query mengelola data scope akun/mode/tanaman, Expo Notifications menyediakan channel lokal dan remote, dan React Native SVG menggambar grafik. [Arsitektur](../ANDROID_ARCHITECTURE.md)

## 4. Layar

| Layar | Implementasi |
| --- | --- |
| Login | Validasi, lihat/sembunyikan kata sandi, loading, restore, expiry dan logout. |
| Beranda | Pembacaan, status perangkat dan kesegaran, forecast +30 menit, rekomendasi, sensor lingkungan dan tren. |
| Data | Empat grafik, tooltip, riwayat berhalaman, rentang WIB dan CSV melalui Sharesheet. |
| Prediksi | Pembacaan terkait, target, provider, ambang, grafik dan riwayat. |
| Bot | Status akun, kode pairing/cancel, preferensi, hasil uji dan unlink. |
| Setelan | Akun, ambang berversi, reset dengan konfirmasi, perangkat, dan preferensi. |
| Penyiraman | Konfirmasi, idempotensi dan riwayat verifikasi dari backend. |
| Notifikasi | Riwayat, jumlah belum dibaca, status episode, mark read dan detail dengan ownership. |

## 5. Backend dan database

Schema `0005` menambah empat tabel untuk instalasi, status baca, provenance siram dan ledger dispatch. Rute mobile memiliki OpenAPI terpisah. Riwayat lama tetap berisi nilai channel lama. Catatan dari Android memakai `recorded_via: ANDROID`. [Kontrak API](../API_CONTRACT.md#android-phase-07)

## 6. Integrasi

- **PASS API runtime.** Uvicorn dan website `/app/` memberi HTTP 200. Virtual ESP32 CLI mengirim sampel SIMULASI dengan hasil terukur tanah 31% dan forecast 24%, sehingga backend membuka EARLY_WARNING.
- **PASS API dan Telegram mock.** Pencatatan Android 201, replay 200, payload berbeda dengan key sama 409. Riwayat API dan perintah Telegram `/riwayat` menampilkan catatan ANDROID. Sampel recovery yang valid memberi status VERIFIED_RECOVERED dengan referensi reading dan prediction.
- **PASS API fixture.** Pembacaan notifikasi tidak menyelesaikan episode. Akun lain tidak dapat membaca detail atau mengubah read state pemilik. Recovery menutup episode sambil mempertahankan riwayat.
- **PASS mock/backend.** Suite Python menjalankan tes Telegram Phase 06, threshold dan mode isolation. Worker Android dan Telegram tetap independen pada fixture failure. Telegram live masih pending pada gate asalnya.
- **PASS browser.** Skenario threshold Phase 04 dan prediksi serta penyiraman Phase 05 berjalan melalui Chrome dan API.
- **FAIL browser.** Regresi lengkap Phase 03 dan Phase 06 belum lulus. Phase 03 mencapai validasi grafik, CSV dan isolasi REAL sebelum berhenti pada ketersediaan prediksi di sesi uji. Phase 06 mencapai pairing dan preferensi, lalu gagal pada delivery mock atau snapshot antrean setelah restart. Kegagalan delivery mock yang sama direproduksi pada salinan Git `e63c666` sebelum perubahan Phase 07. Semua tes website dijalankan dari source frozen.

## 7. Push

| Bukti | Status | Hasil |
| --- | --- | --- |
| Mock | PASS | Registrasi dan pemilik, opt-in SIMULASI, rotasi, token invalid, outbox, retry, ticket dan receipt mock teruji. |
| Lokal | PASS | Izin Android diberikan dan notifikasi UJI LOKAL terlihat di panel sistem emulator. [Screenshot](../evidence/phase07/android-notification-local.png) |
| Remote Expo/FCM | BLOCKED | Memerlukan konfigurasi proyek Expo/FCM dan akses perangkat Android yang diotorisasi. |

## 8. Build APK

**PASS build dan pemasangan emulator.** Gradle 8.14.3, Android SDK 36 dan NDK 28.2.13676358 menghasilkan APK debug x86_64 sebesar 65.622.226 byte. `aapt` mengonfirmasi `com.plantiq.app`, versionCode `7`, versionName `0.7.0` dan target API 36. ADB memasang dan meluncurkan package di emulator Pixel 5 API 36. Aplikasi development memuat bundle dari Metro lokal.

Build awal gagal karena `expo-font` 58.0.12, lalu dikunci pada 14.0.12 sesuai SDK 54. Java 24 sebagai runtime Gradle memicu peringatan Prefab. JBR 21 IntelliJ tidak menyertakan `jlink`. Build yang berhasil memakai JBR 21.0.6 untuk Gradle dan JDK 24 untuk compiler melalui toolchain, tanpa pengunduhan Android SDK tambahan. [Panduan konfigurasi](../ANDROID_SETUP.md#runtime-gradle-dan-compiler-terpisah) · [SHA-256 APK](../evidence/phase07/android-debug.sha256) · [Perbaikan upstream Prefab](https://android.googlesource.com/platform/tools/base/+/3bd49f6c73792e02c916589453c342fb1ddc691f)

## 9. Matriks acceptance

Regresi Python **103 PASS**, termasuk delapan tes Phase 07. Mobile domain **7 PASS**, JavaScript website **9 PASS**. TypeScript, lint, pemeriksaan dependency Expo dan Android Metro export lulus. Bukti runtime dibedakan dari pemeriksaan source dan pengujian helper. [Matriks 288 kriteria](PHASE_07_ACCEPTANCE_MATRIX.md)

## 10. Visual

Screenshot Beranda native tersedia pada [360×640](../evidence/phase07/android-native-home-360x640.png), [390×844](../evidence/phase07/android-native-home-390x844.png), dan [430×932](../evidence/phase07/android-native-home-430x932.png). [Data](../evidence/phase07/android-data.png), [Prediksi](../evidence/phase07/android-prediksi.png), [Bot](../evidence/phase07/android-bot.png) dan [Setelan](../evidence/phase07/android-setelan.png) ditangkap pada emulator yang sama. Seluruh pembacaan pada bukti berlabel SIMULASI.

Referensi HTML frozen tersedia pada [360×640](../evidence/phase07/prototype-reference-360x640.png), [390×844](../evidence/phase07/prototype-reference-390x844.png) dan [430×932](../evidence/phase07/prototype-reference-430x932.png). Kartu gelap, hierarki angka, baris sensor dan lima tab dipertahankan. Dialog konfirmasi, [pending](../evidence/phase07/android-watering-pending.png) dan [recovery penyiraman](../evidence/phase07/android-watering-recovered.png) memakai status dari backend.

## 11. Integritas website

**PASS.** 25 file cocok dengan [baseline SHA-256](../evidence/phase07/website-baseline.sha256). Status dan diff Git untuk `apps/web` kosong.

## 12. Integritas prototype

**PASS.** `scripts/check_foundation.py` berhasil. SHA-256 kedua prototype, manifest dan SQLite development cocok dengan baseline.

| File | SHA-256 |
| --- | --- |
| Website prototype | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` |
| APK prototype | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` |
| Manifest | `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d` |
| SQLite development | `1575e79fc988fdc80fa54525daca649f5814958f8f49ea9225a1012f7f639ef6` |

## 13. Security

Respons instalasi menyembunyikan token, pemeriksaan ownership berlaku pada feed dan pengaturan, dan build release memakai API HTTPS. Pelacakan dispatch mencatat status yang diambil dari provider. Status receipt provider terpisah dari bukti di perangkat. Pemindaian pola token pada berkas perubahan tidak menemukan kredensial. Manifest debug Expo menyertakan izin overlay developer dan izin bawaan dependency notifikasi. Manifest utama memblokir akses overlay, audio, dan penyimpanan eksternal. Override PostCSS menangani satu temuan tingkat tinggi. Audit npm masih mencatat 4 high dan 7 moderate pada tooling Expo/Metro serta dependensi render SVG.

## 14. File berubah

- `apps/mobile/` untuk konfigurasi, aset, package lock, navigasi, modul API, layar dan tes domain.
- `apps/backend/` untuk schema 0005, model, router, worker dan integrasi outbox.
- `tests/` untuk pengujian Android dan ekspektasi skema pada regresi sebelumnya.
- Dokumentasi setup, arsitektur, kontrak, keamanan, laporan dan bukti integritas.

## 15. Cara menjalankan

[Build dan instalasi lokal](../ANDROID_SETUP.md) · [Pengaturan push](../PUSH_NOTIFICATION_SETUP.md)

## 16. Verifikasi manual

Bandingkan lima tab pada tiga ukuran emulator, uji install/launch, login dan pemulihan sesi, perubahan ambang lintas klien, log siram dan recovery, notifikasi lokal, serta aksesibilitas. Gunakan perangkat fisik untuk P07.01 dan proyek Expo/FCM resmi untuk P07.07.

## 17. Blocker

Perangkat Android fisik belum terhubung. Remote push belum memiliki proyek/kredensial uji yang diotorisasi.

## 18. Langkah selanjutnya

Lengkapi acceptance Phase 07 pada Android fisik dan verifikasi Expo/FCM pada konfigurasi yang disetujui. Kesiapan masuk Phase 08 mengikuti hasil gate Phase 07.
