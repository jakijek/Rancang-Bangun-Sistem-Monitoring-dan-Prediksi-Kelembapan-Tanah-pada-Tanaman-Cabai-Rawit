# Phase 08A — Migrasi DHT22/AM2302

DHT22/AM2302 modul tiga pin menggantikan rencana SHT31-D. Perangkat final ialah ESP32 DevKit V1 30 pin, Capacitive Soil Moisture Sensor V1.2 dan DHT22/AM2302. ESP32 dan DHT22 dimiliki menurut pengguna. Sensor tanah masih ditunggu.

| Klasifikasi referensi | Tindakan |
| --- | --- |
| Konfigurasi dan wiring aktif | Tetapkan DATA DHT22 ke GPIO21, VCC 3V3 setelah verifikasi dan GND bersama. Rencana GPIO22 dan pemindaian I²C pensiun. |
| Label aktif | Web `assets/js/data.js` dan Android `src/domain.ts` memakai label generik Sensor udara. Android menandai nilai yang masih tampil saat bermasalah sebagai Valid terakhir. |
| Status Telegram | `/status` menyebut parameter yang tidak tersedia pada sampel INVALID dan menampilkan timestamp nilai valid terakhir. |
| Simulator/API/database | Ketiga parameter memakai nama dan satuan semula. Monitoring, threshold, ekspor dan prediksi +30 menit memakai kontrak yang sama. Skema 0006 dan provenance lama dipertahankan. |
| Dokumen historis, migrasi dan prototype | Tetap menjadi catatan konfigurasi lama. |

`VALID` memerlukan ketiga pengukuran finite. Observasi `INVALID` dengan `null` membawa status kegagalan secara eksplisit. Tes mencakup suhu, RH, keduanya, dan indeks tanah yang tidak tersedia, serta NaN/Infinity. Data invalid menahan prediksi dan verifikasi siram serta mempertahankan warning tanah aktif dari pembacaan valid sebelumnya.

Dokumentasi hardware mencatat nominal pengiriman lima menit, interval pembacaan DHT22 minimum dua detik, pull-up, inspeksi label dan divider tanah 10 kΩ/15 kΩ → GPIO34 ADC1 dengan kapasitor 100 nF. Tidak ada upload firmware, uji modul fisik, dataset REAL baru, atau pelatihan Random Forest pada Phase 08A. [Wiring dan rujukan](../HARDWARE_WIRING.md)

