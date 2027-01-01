# Phase 08 — Skenario integrasi runtime

Bukti di bawah memakai fixture SIMULATION. Transport mock Telegram dan Android menguji pemrosesan layanan lokal. Perangkat fisik dan delivery live memerlukan acceptance terpisah.

| Skenario | Hasil aktual dan batas |
| --- | --- |
| 01 Startup | Uvicorn, SQLite, Virtual ESP32, Chrome dan worker mock berjalan pada lingkungan terisolasi. Catatan APK dan scope proses bersama ada di laporan native. |
| 02 Normal monitoring | API menerima tiga parameter tanpa lux. Chrome menampilkan pengukuran dari API. Fixture 45→40 memberi NORMAL pada API, Chrome dan Telegram mock. |
| 03 Threshold update | Chrome menyimpan 31% dan APK membacanya. APK menyimpan 33%, kemudian Chrome dan Telegram mock `/threshold` membaca 33%. Chrome Phase 04 memverifikasi konflik versi. |
| 04 Early warning | Fixture 34→26 pada ambang 30 memberi EARLY_WARNING di API, Chrome dan command Telegram mock. Worker mengirim satu pesan mock. Receipt perangkat fisik BLOCKED. |
| 05 Eskalasi | Fixture 25→22 memberi LOW_MOISTURE. Replay dua pembacaan warning mempertahankan dua event logis dengan level berbeda, dengan dua pengiriman mock. |
| 06 Manual watering | Emulator membuka dialog, membatalkan tanpa membuat log, lalu menyimpan satu log ANDROID dengan status PENDING. Riwayat hasil yang sama tampil pada Chrome dan `/riwayat` Telegram mock. Konfirmasi siram Telegram mock membuat log TELEGRAM yang tampak PENDING di Chrome dan APK. |
| 07 Recovery | Virtual ESP32 mengirim pembacaan baru, backend menyimpan VERIFIED_RECOVERED dan APK memperlihatkan label pemulihan. Regresi Chrome/Telegram memeriksa satu event. Uji remote BLOCKED. |
| 08 Still-low | Virtual ESP32 mengirim `watering-still-low` untuk log TELEGRAM fixture yang terlihat di Chrome dan APK. SQLite mencatat VERIFIED_STILL_LOW. Regresi engine memeriksa alert tetap aktif. |
| 09 Suhu dan RH | Skenario CLI tinggi/rendah terpisah untuk suhu dan RH diuji lewat browser Phase 05 tanpa event cahaya. |
| 10 Offline dan reconnect | Tes HTTP simulator dan Chrome memeriksa gap, invalid, stale, dan reconnect. Bukti native bergantung pada runtime Android. |
| 11 Kegagalan kanal | Uji transport mock dan backend memeriksa retry, pemisahan recipient serta independensi worker Telegram dan Android. |
| 12 Restart | Tes HTTP, migrasi dan mock memeriksa persistensi data, pengaturan, histori, binding dan job. |
| 13 Ekspor | CSV website diparse dan cocok dengan halaman API. Tes 288 menelusuri tiga halaman API tanpa identitas ganda. CSV native rentang 24 jam terbuka di Android share sheet dan parser membaca 84 baris SIMULASI dengan tiga kolom pengukuran, tanpa lux atau credential. |
| 14 Isolasi akun | Fixture dua akun memeriksa 404 pada API tanaman, pembacaan, statistik, setelan, prediksi, penyiraman dan notifikasi. Mock menambah isolasi pairing dan installation. APK logout lalu masuk dengan akun kedua tanpa mewarisi tanaman akun pertama. |
| 15 Native demo akhir | Dev APK menjalankan login, dashboard, grafik, prediksi, penyiraman, pusat notifikasi, Telegram, threshold, ekspor dan logout. APK standalone diuji untuk instalasi, login HTTPS, dashboard dan cold start dengan Metro mati. |

[Perintah reproduksi](../SOFTWARE_DEMO_GUIDE.md) · [Matriks per butir](PHASE_08_ACCEPTANCE_MATRIX.md) · [Laporan utama](PHASE_08_ACCEPTANCE_REPORT.md)

