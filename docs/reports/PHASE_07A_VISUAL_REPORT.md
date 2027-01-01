# Phase 07A — Bukti visual

## Website

Chrome 159 menjalankan website produksi lokal dari Uvicorn dengan database SIMULATION terisolasi dan data Virtual ESP32. Ketiga ukuran lulus pemeriksaan overflow horizontal. Pada dashboard ada tiga metrik, kartu dan grafik cahaya dikeluarkan, dan grid mengisi ruang dengan tiga metrik. Sidebar, navigasi, palet dan tipografi mengikuti baseline.

- Dashboard [1440×900](../evidence/phase07a/website-dashboard-1440x900.png), [768×1024](../evidence/phase07a/website-dashboard-768x1024.png), [390×844](../evidence/phase07a/website-dashboard-390x844.png)
- [Riwayat](../evidence/phase07a/website-history.png), [Prediksi](../evidence/phase07a/website-prediction.png), [Setelan](../evidence/phase07a/website-settings.png), [Penyiraman](../evidence/phase07a/website-watering.png), [Telegram](../evidence/phase07a/website-telegram.png)
- [Perbandingan hash website](../evidence/phase07a/website-integrity.md)

## Android native

Pixel 5 AVD, API 36, x86_64. Dev client diinstal melalui adb dan dilayani Metro. Ukuran uji diatur pada emulator pada 160 dpi. Beranda menampilkan kartu tanah dengan perkiraan +30 menit, dua baris lingkungan SHT31-D, dan bilah lima tab seperti rancangan yang dipilih. Penyesuaian native meliputi insets, pengguliran konten dan ukuran target sentuh. Pada 360×640, kartu lingkungan berada di bawah lipatan layar, sementara navigasi tetap tersedia.

- [Masuk](../evidence/phase07a/android-login.png)
- Beranda [360×640](../evidence/phase07a/android-beranda-360x640.png), [390×844](../evidence/phase07a/android-beranda-390x844.png), [430×932](../evidence/phase07a/android-beranda-430x932.png)
- [Data](../evidence/phase07a/android-data.png), [Prediksi](../evidence/phase07a/android-prediksi.png), [Bot](../evidence/phase07a/android-bot.png), [Setelan](../evidence/phase07a/android-setelan.png)
- Penyiraman [konfirmasi](../evidence/phase07a/android-watering-confirmation.png), [menunggu verifikasi](../evidence/phase07a/android-watering-pending.png), [pulih](../evidence/phase07a/android-watering-recovered.png)
- [Pusat notifikasi](../evidence/phase07a/android-notification-center.png), [notifikasi uji lokal di notification shade](../evidence/phase07a/android-notification-local.png), [Android share sheet untuk CSV](../evidence/phase07a/android-csv-share.png)

Alur Android mencatat sumber ANDROID dan status PENDING pada backend, lalu menjadi VERIFIED_RECOVERED setelah Virtual ESP32 mengirim pembacaan baru. Chrome menampilkan log Android yang pulih. APK menampilkan log PENDING baru dari website. Akun kembali ke Beranda setelah proses aplikasi dihentikan dan dibuka ulang. Website menyimpan ambang 32%, Android membaca 32% dan menyimpan 33%, lalu website membaca 33%. Chrome Phase 04 memeriksa konflik versi. [Log WEB tampil di APK](../evidence/phase07a/android-web-watering-pending.png)

Perbandingan tiga ukuran dibatasi pada Beranda. Layar lainnya direkam pada 390×844. Bukti fisik Android dan pengiriman remote berstatus BLOCKED.

