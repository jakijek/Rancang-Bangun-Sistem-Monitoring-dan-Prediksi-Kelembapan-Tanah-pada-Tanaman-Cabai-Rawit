# PlantIQ — Spesifikasi final

Konfigurasi aktif dua sensor berlaku sejak Phase 07A. Aset dan laporan Phase 00–07 mempertahankan konfigurasi historisnya.
Keputusan pengguna: dua file final `prototypes/PlantIQ_Obsidian_Champagne(2).html` dan `prototypes/PlantIQ_APK_Prototype(2).html` dibekukan, tanpa eksplorasi desain baru.

## Tujuan dan ruang lingkup
- Judul: Rancang Bangun Sistem Monitoring dan Prediksi Kelembapan Tanah pada Tanaman Cabai Rawit Berbasis Internet of Things.
- Target akademik: 2 modul sensor (3 parameter), IoT, machine learning numerik, rekomendasi yang dipahami. Objek satu pot cabai rawit. Budget hardware target <=Rp500.000 (perkiraan, bukan quotation).
- ESP32 DevKit V1 30 Pin Type-C CP2102, Capacitive V1.2 yang kompatibel dengan 3,3 V, dan DHT22/AM2302 modul tiga pin.
- Interval nominal lima menit; Random Forest Regression memprediksi indeks kelembapan 30 menit mendatang, dengan asumsi tidak ada penyiraman baru. Data primer cabai sendiri wajib untuk validasi final.
- Satu backend (FastAPI) dan database (SQLite awal); web HTML/CSS/JS/Chart.js; Android React Native Expo; Telegram Bot; HTTPS; push Expo/FCM setelah dikonfigurasi.
- Tidak ada kontrol/pompa/relay otomatis. Pencatatan penyiraman manual hanya tindakan administratif.
- Tidak ada VWC tervalidasi, diagnosis penyakit, data real yang direkayasa, klaim akurasi sebelum evaluasi.
- Web dan APK menggunakan data dan settings yang sama. Demo terpisah dan ditandai.

## Arsitektur software-first

| Mode | Alur |
|---|---|
| SIMULASI | Virtual ESP32 → Sensor Simulator → REST API → FastAPI → SQLite simulasi → Prediction Simulator → threshold dan notification engine → web, APK, Telegram |
| REAL | ESP32 dan dua sensor → firmware Arduino C++ → REST API → FastAPI → SQLite riil → Random Forest Regression → threshold dan notification engine → web, APK, Telegram |

Phase 01–08 membangun dan menguji software dengan simulasi. Perangkat fisik dimulai pada Phase 09–10, data primer pada Phase 11, training dan inferensi riil pada Phase 12, integrasi produksi pada Phase 13. Pandas, NumPy dan scikit-learn dipakai untuk pengolahan dan pemodelan riil.

Backend memilih mode melalui konfigurasi sebelum startup. Nilai konfigurasi APP_MODE adalah SIMULATION atau REAL, dengan label provenance API SIMULASI atau REAL. Tiap instance menggunakan storage SQLite, registry perangkat, akun, credential, dan channel tujuan yang terisolasi. Mode dan `source` (SIMULASI atau REAL) diverifikasi saat ingest. Rekam timestamp pengambilan yang sebenarnya pada clock sumber, ID perangkat/sampel, status quality dan sesi/skenario bila relevan. Web, APK, dan Telegram berbagi kontrak API serta data sensor, status perangkat, forecast, threshold, log siram, notifikasi dan status verifikasi dari backend yang sama. SIMULASI diberi label pada UI, ekspor dan pesan. Data skenario tidak memenuhi syarat training/evaluasi riil.

## Parameter
| Nama API | Unit | Sumber |
|---|---|---|
| soil_adc | ADC raw | GPIO34 ADC1 |
| soil_moisture_pct | indeks relatif % 0–100 | kalibrasi dua titik |
| temperature_c | °C | DHT22/AM2302 |
| humidity_pct | % RH | DHT22/AM2302 |
| timestamp | ISO 8601 UTC | NTP ESP32 + received_at server |
| device_id | ID | perangkat yang terdaftar |

## Rekomendasi dan status
Konfigurasi Phase 04 tersimpan per tanaman. Nilai awal simulasi adalah tanah 30% (integer 1–99), suhu 20–35 °C aktif (−20–80 °C) dan RH 50–85% aktif (0–100%). Suhu dan RH memakai kelipatan 0,1. Semua batas lingkungan harus finite dan min < max. Nilai tepat batas lingkungan termasuk dalam rentang. Tanah mencapai ambang saat nilai ≤ batas. Default bukan rekomendasi agronomi. Status saat ini berasal dari backend. Phase 05 menyediakan forecast SIMULASI, episode alert, dan verifikasi siram. Model REAL belum tersedia.
- **Belum perlu penyiraman (NORMAL)**: pembacaan dan prediksi > threshold.
- **Bersiap untuk penyiraman (EARLY_WARNING)**: current > threshold, forecast <= threshold.
- **Periksa tanah sekarang (LOW_MOISTURE)**: current <= threshold.
- **Tunda penyiraman**: hanya setelah konteks kondisi basah diketahui, bukan klaim universal dari angka generik; pesan bersyarat.
- **Data belum tersedia / perangkat offline / prediksi belum tersedia**: status UNKNOWN dengan alasan seperti STALE; jangan mengklaim kondisi normal atau recovery; current rendah yang valid tetap dapat memberi peringatan walau forecast tidak tersedia.
- **Menunggu pembacaan sensor terbaru (WAITING_VERIFICATION)**: seorang pengguna telah menyiram dan mencatat volume/waktu. Jangan menaikkan angka kelembapan secara fiktif atau menghapus warning. Tunggu sampel valid dengan timestamp setelah waktu tindakan yang tercatat (occurred_at) dan prediksi yang didasarkan pada sampel tersebut; baru evaluasi sesuai threshold terbaru. Jika masih rendah/early, warning tetap aktif dan riwayat log mencatat hasil. Jika kedua nilai > threshold, tutup warning dan kirim satu event pemulihan (RECOVERED). Data stale/tidak valid atau tanpa forecast belum boleh pulih. Pengaturan threshold saat pending tidak langsung menyelesaikan pending.
- Tombol catat siram tidak mengaktifkan alat apa pun. Cegah satu log pending tertimpa/duplikat; retry pembacaan berikutnya. Riwayat tidak hilang setelah recovery.
- Notifikasi aplikasi aktif berbeda dari sejarah pesan Telegram/OS. Telegram dapat mengirim pesan pemulihan; tidak menjamin menghapus push lama dari tray Android.
- Pengaturan notifikasi Telegram tidak mematikan warning lokal. Dedup berdasarkan plant + episode + transition + channel; retry pengiriman tidak menduplikasi event logis. Perangkat offline > 2 interval nominal (rencana 10 menit, dapat disesuaikan) = stale.
- Phase 05 menyediakan skenario early → catat → pending → pembacaan pulih atau masih rendah → riwayat. Phase 07 menerapkan alur ini di APK dan Phase 08 menguji konsistensinya antarkanal. Letakkan fungsi yang belum ada pada prototype tanpa mengganti desain. Rubrik uji mengikuti [TESTING_STRATEGY.md](TESTING_STRATEGY.md).

## Data & deployment
Timestamp UTC persist, tampil WIB. Ingest dengan idempotency key. Forecast 30 menit dari sample_timestamp, bukan dari waktu server menerima backlog. Model version & timestamp tersimpan. PHP-only shared hosting mungkin hanya mampu web statis; konfirmasi Python/VPS sebelum deployment. Provider, domain, dan API host tidak diasumsikan.
