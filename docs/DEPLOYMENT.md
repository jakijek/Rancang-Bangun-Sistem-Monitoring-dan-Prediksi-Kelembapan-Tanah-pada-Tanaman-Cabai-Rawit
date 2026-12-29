# Rencana environment dan deployment PlantIQ

## Lokal — Foundation dan Phase 01–08

Starter memakai Uvicorn dan preview HTML pada loopback sesuai [README](../README.md). Untuk pengembangan software, konfigurasi backend SIMULASI menggunakan SQLite persisten lokal atau DB disposable untuk pengujian. Pisahkan konfigurasi dan penyimpanan SIMULASI/REAL, token virtual/riil, akun dan tujuan notifikasi. Placeholder di `.env.example` berlaku saat fitur phase terkait diimplementasi. Uji migrasi, restart, backup/restore pada DB uji dan validasi kontrak sebelum menjalankan klien bersama.

Untuk Phase 07–08, APK uji/HP nyata mengakses backend simulasi pada alamat uji yang terjangkau melalui jalur yang disetujui dengan konfigurasi TLS/akses sesuai environment. Loopback pada HP merujuk ke HP itu sendiri. Uji push memakai project Expo/FCM dan instalasi sandbox yang disetujui, sedangkan pengujian Telegram memakai transport mock atau bot/chat uji tersendiri setelah izin. Bukti live mencatat penerimaan aktual. Biaya dan ketersediaan build dinilai ketika akan dipakai.

## REAL — Phase 10, 12 dan 13

Phase 10 memakai instance REAL uji untuk intake ESP32. Phase 12 memasang provider terlatih setelah validasi. Phase 13 menyiapkan deployment permanen setelah persetujuan pengguna atas hosting, akses/domain, credential, layanan, serta biaya bila ada.

- Verifikasi provider, dukungan Python/FastAPI persisten, SSH/akses, reverse proxy, DNS, storage, sertifikat, dan kuota. Jika tersedia hosting PHP-only, siapkan opsi web statis dan backend Python terpisah untuk disetujui.
- Simpan SQLite di volume persisten nonpublik. Siapkan service restart, healthcheck, log rotation, firewall, TLS, rate limits, dan UTC clock. Pilih service system atau container sesuai host. Docker bersifat opsi.
- Sajikan UI/API pada domain yang disepakati dengan CORS eksplisit dan base URL HTTPS. Firmware memverifikasi sertifikat server. Kelola migration, rollback, backup konsisten dan restore di instance terpisah.
- Pilih Telegram webhook dengan HTTPS dan secret atau worker polling tunggal. Gunakan credential server-side dan pairing berizin. Build APK internal/publik sesuai jalur yang disetujui, dengan signing dan Expo/FCM sesuai konfigurasi.
- Jalankan bukti produksi pada ESP32 fisik, web, APK terinstal dan Telegram. Cocokkan mode, sensor, model, threshold, penerimaan warning/recovery, reconnect, restart dan backup/restore sebelum gate Phase 13. Rincian di [ACCEPTANCE.md](ACCEPTANCE.md).

Status deployment saat ini NOT RUN. Host, akses dan TLS produksi belum diverifikasi.
