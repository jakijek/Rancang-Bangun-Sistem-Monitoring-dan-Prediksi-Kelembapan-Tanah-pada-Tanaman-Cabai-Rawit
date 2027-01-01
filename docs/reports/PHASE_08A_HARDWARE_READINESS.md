# PlantIQ Phase 08A — Keputusan kesiapan hardware

| Bidang | Keputusan | Dasar |
|---|---|---|
| Kontrak software dua sensor | READY | Kontrak tiga parameter, isolasi sumber, penolakan nilai di luar batas dan penanganan data INVALID teruji pada SQLite dan API. |
| Software core | PENDING | Regresi fungsional lulus. Gate kinerja di bawah beban dan bukti stabilitas lintas klien dilaporkan terpisah. |
| Security | READY untuk pengujian lokal | Audit dependensi dan tes otorisasi lulus. Konfigurasi keamanan produksi masih berada di luar Phase 08A. |
| Android fisik | PENDING | Dibutuhkan HP yang diotorisasi dan hasil instalasi serta konektivitas nyata. |
| Integrasi eksternal | PENDING | Telegram live, Expo/FCM, dan penerimaan di perangkat masih memerlukan konfigurasi yang diotorisasi. |
| Persiapan hardware Phase 09 | CONDITIONALLY READY | Inspeksi awal ESP32 dan modul DHT22 dapat dijadwalkan setelah persetujuan pengguna. Persiapan sensor tanah menunggu unit fisik. |

ESP32 DevKit V1 dan DHT22 tiga pin dilaporkan tersedia. Persiapan berikutnya pada Phase 09 mencakup identifikasi pin VCC/DATA/GND dari label modul, pengecekan pull-up, dan pengukuran sebelum penyambungan. Dokumen mengalokasikan GPIO21 untuk DATA pada 3,3 V serta GPIO34 untuk keluaran analog sensor tanah melalui pembagi tegangan. Periksa unit serta rangkaian aktual sebelum pengambilan data REAL. Belum ada verifikasi wiring, pembacaan sensor fisik, atau kalibrasi.

[Panduan wiring](../HARDWARE_WIRING.md) · [Migrasi DHT22](PHASE_08A_DHT22_MIGRATION.md)
