# Migrasi dua sensor PlantIQ

Sejak 2 Januari 2027, konfigurasi aktif suhu/RH memakai DHT22/AM2302 modul tiga pin. Keputusan Phase 07A di bawah adalah histori. Kontrak tiga parameter dan skema 0006 tetap berlaku. Riwayat pengukuran tidak diberi ulang label sensor. [Migrasi Phase 08A](reports/PHASE_08A_DHT22_MIGRATION.md)

Keputusan 1 Januari 2027 menetapkan ESP32 DevKit V1 30 Pin Type-C CP2102, Capacitive Soil Moisture V1.2 3,3 V dan GY-SHT31-D. Parameter aktif adalah indeks tanah (%), suhu (°C) dan RH (%). BH1750/GY-302 dikeluarkan dari scope perangkat, skenario aktif, threshold, grafik dan ekspor. Penyiraman tetap dicatat manual.

## SQLite dan API

Migrasi `0006_two_sensor.sql` membangun ulang tabel pembacaan dengan kolom, ID, constraint unik, index dan referensi yang sama. CHECK untuk kualitas VALID hanya memerlukan tiga pengukuran aktif. Pengiriman tanpa `light_lux` menyimpan NULL. Data legacy yang menyertakan lux valid tetap disimpan dan dikembalikan pada endpoint riwayat. Nilai lux masih bagian dari fingerprint retry legacy.

Seluruh migrasi berjalan dalam transaksi SQLite. Foreign key enforcement dilepas pada koneksi migrasi saat membangun ulang tabel dan dikembalikan setelah commit atau rollback. `foreign_key_check` dan `integrity_check` dijalankan sebelum commit. Riwayat migrasi 0001–0005 tetap berlaku. Gunakan backup SQLite yang konsisten, uji pada salinan terisolasi, lalu jalankan `python -m plantiq_api.manage migrate` untuk database tujuan yang sudah disetujui. Pemulihan bila perlu memakai backup tersebut dengan aplikasi versi yang sesuai skemanya.

## Ambang, notifikasi dan prediksi

Ambang tanah, suhu dan RH memakai konfigurasi dan versi pengguna yang sudah ada. Kolom konfigurasi cahaya tetap tersimpan sebagai data historis. Permintaan legacy yang menyertakan field cahaya divalidasi lalu diabaikan, dengan status current cahaya DISABLED. Migrasi menutup episode cahaya aktif sebagai `PARAMETER_RETIRED` dan menahan pengiriman legacy yang belum selesai. Histori notifikasi tetap dapat dibuka. Kondisi ini tidak menjadi recovery sensor.

Prediction Simulator v2 menggunakan indeks tanah, tren pembacaan terdahulu dalam sesi yang sama, waktu antarpembacaan, serta koreksi terbatas dari suhu dan RH. Horizon tetap +30 menit. Koefisien ini untuk simulasi. Prediksi v1 tersimpan tetap terbaca dengan nilai, versi dan ID semula. Phase 12 memakai data REAL dengan fitur lag tanah, suhu, RH dan waktu. Lux historis tidak dipakai melatih model.

## Klien dan bukti

Website dan Android menampilkan tiga parameter aktif dan menyajikan CSV tanpa kolom cahaya. Telegram menghapus cahaya dari respons pemantauan dan pengaturan. Kedua prototype frozen tetap menyajikan rancangan historisnya. [Audit checkpoint](reports/PHASE_07A_CHECKPOINT_AUDIT.md) · [Acceptance](reports/PHASE_07A_ACCEPTANCE_REPORT.md)
