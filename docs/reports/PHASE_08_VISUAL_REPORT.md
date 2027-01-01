# Phase 08 — Bukti visual

## Website

Chrome 159 menjalankan HTML/CSS/JS produksi dari Uvicorn pada database SIMULATION. Pengujian 18 kombinasi rute dan ukuran memeriksa overflow horizontal, console/page error, kegagalan asset dan tampilan nilai. Regresi visual Phase 03 membandingkan family font, latar masthead, radius kartu, chart containment dan navigasi dengan prototype. Source produksi website identik dengan checkpoint sebelum Phase 08.

- Dashboard [1440×900](../evidence/phase08/website/integration/dashboard-1440x900.png), [768×1024](../evidence/phase08/website/integration/dashboard-768x1024.png), [390×844](../evidence/phase08/website/integration/dashboard-390x844.png)
- Pada 390×844 [riwayat](../evidence/phase08/website/integration/history-390x844.png), [prediksi](../evidence/phase08/website/integration/prediction-390x844.png), [penyiraman](../evidence/phase08/website/integration/watering-390x844.png), [Telegram](../evidence/phase08/website/integration/telegram-390x844.png), dan [pengaturan](../evidence/phase08/website/integration/settings-390x844.png)

## Android

Emulator Pixel 5, Android API 36, x86_64. APK debug baru terpasang dan bundle Phase 08 tampil melalui Metro. Uji login menolak kredensial salah lalu berhasil dengan akun fixture. Lima tab mengikuti urutan prototype. Beranda memperlihatkan tiga parameter, waktu WIB, status koneksi, perkiraan +30 menit dan label SIMULASI. Chrome dan Telegram mock memakai tanaman yang sama pada backend pengujian.

- [Login](../evidence/phase08/android/login.png)
- Beranda [360×640](../evidence/phase08/android/beranda-360x640.png), [390×844](../evidence/phase08/android/beranda-390x844.png), [430×932](../evidence/phase08/android/beranda-430x932.png)
- [Data](../evidence/phase08/android/data.png), [Prediksi](../evidence/phase08/android/prediksi.png), [Bot](../evidence/phase08/android/bot.png), [Setelan](../evidence/phase08/android/setelan.png)
- [CSV native dan share sheet](../evidence/phase08/android/csv-share.png), [konfirmasi siram](../evidence/phase08/android/android-watering-confirmation.png), [status PENDING](../evidence/phase08/android/android-watering-pending.png), [hasil pulih](../evidence/phase08/android/android-watering-recovered.png)
- [Pusat notifikasi](../evidence/phase08/android/notification-center.png), [notifikasi uji lokal](../evidence/phase08/android/android-notification-local.png), [ambang 31% dari website](../evidence/phase08/android/android-setelan.png), [log Android pada website](../evidence/phase08/android/shared-watering.png), [log Telegram pada website](../evidence/phase08/android/telegram-watering-web.png) dan [log Telegram pada APK](../evidence/phase08/android/telegram-watering-android.png)
- [Isolasi akun kedua setelah logout](../evidence/phase08/android/account-isolation.png)
- Standalone internal dengan Metro mati [login](../evidence/phase08/android/standalone-login.png) dan [Beranda dari HTTPS fixture](../evidence/phase08/android/standalone-beranda.png)
- [Website dari backend yang sama](../evidence/phase08/android/shared-website.png), [ringkasan data fixture](../evidence/phase08/android/shared-runtime.json), [metadata APK](../evidence/phase08/android/debug-apk.json)

