# Simulasi PlantIQ

Rencana perangkat aktif Phase 08A memakai DHT22/AM2302. Simulator tetap menghasilkan suhu dan RH generik mengikuti kontrak yang sama. Interval lima menit nominal dan interval demo dipakai untuk uji software. Interval pembacaan fisik serta karakteristik modul hanya diuji pada Phase 10.

## Implementasi Phase 02

Virtual ESP32 adalah external client Python. CLI memilih skenario, generator menghasilkan tiga parameter dan raw ADC simulasi, lalu runner mengirim ke REST API FastAPI Phase 01. Backend memverifikasi perangkat VIRTUAL dan menulis hanya ke SQLite SIMULASI. Simulator tidak memuat ORM backend atau membuka database. Latest dan history dibaca memakai akun pemilik. [Kontrak API](API_CONTRACT.md) · [Panduan CLI](../simulator/README.md)

Mode proses backend adalah `SIMULATION` dengan provenance API `SIMULASI`. Simulator mengonfirmasi mode lewat capability endpoint yang memerlukan device credential, lalu memverifikasi jenis dan identifier perangkat. Default origin adalah HTTP loopback. Remote dibatasi pada HTTPS tervalidasi dengan opt-in untuk test server yang disetujui. Pengaturan backend REAL, credential REAL, database riil, sesi user dan proses provisioning tetap independen.

Interval pengiriman default 300 detik. Demo memperpendek jeda publish dan setiap sampel tetap memakai waktu pengambilan aktual (UTC). Scheduling memakai clock monotonic. Clock dan sleep dapat diinjeksi pada tes. Stale/offline runtime diuji melalui timeout backend sementara dan diamati melalui latest/status API. Test harness tidak memaksa status dengan mengubah DB. Seed mereproduksi urutan nilai dengan parameter yang sama. Sesi baru dan waktu pengambilan mengikuti run baru.

## Katalog skenario

| CLI | Perilaku yang diuji |
|---|---|
| normal | 62% tanah, 27,4 °C, 74% RH |
| drying | Tanah 45 → 42 → 38 → 35 → 32 → 29% |
| early-warning-profile | Profil uji tanah 35 → 33 → 31 → 28% untuk Phase 05 |
| low-moisture | Tanah 24% |
| wet-soil | Tanah 82% |
| high-temperature | 40 °C |
| low-temperature | 15 °C |
| low-humidity | 35% RH |
| high-humidity | 95% RH |
| offline-reconnect | Sampel pertama, hening selama jeda konfigurasi, lanjut dengan ID baru |
| before-watering | Baseline tanah 35% |
| waiting-for-next-sample | Jeda sebelum sampel pertama |
| watering-recovery | Tanah 35 → 39 → 46 → 52 → 55% |
| watering-still-low | Tanah 24 → 25 → 26 → 27% |
| structured-invalid | Tersimpan dengan quality INVALID dan nilai tanah null. Tidak menjadi latest valid. |
| duplicate | Simpan sampel, lalu replay payload persis sama. API mengembalikan reading yang sama. |
| conflicting-duplicate | Simpan sampel, lalu pakai kembali ID dengan nilai soil berbeda. API memberi 409. |
| invalid-soil, invalid-rh | Nilai di luar schema ditolak 422. |
| missing-field, invalid-timestamp | Field wajib hilang atau waktu salah ditolak 422. |
| wrong-device, source-spoofing | Token tidak cocok dengan identifier atau provenance. API menolak 403. |

Angka di atas adalah nilai profil default tanpa noise. Rentang input sensor dan unit mengikuti API. Raw ADC memakai skala simulasi 12-bit dengan versi `sim-v1`. Profil watering hanya menghasilkan reading dan jeda. Status verifikasi, log tindakan manual, forecast, threshold serta notification engine mengikuti phase berikutnya.

## Retry dan pengujian kegagalan

Setiap run membuat session ID baru, dan setiap logical sample memakai kombinasi device, sesi dan sequence. Sampel dikodekan menjadi bytes sebelum delivery. Timeout, gangguan koneksi dan respons 5xx/429 memicu retry terbatas dengan timestamp dan byte identik. Fixture transport menguji connection refused dan 5xx secara deterministik. Acceptance loopback memakai proxy uji yang meneruskan POST ke backend, menahan respons sukses, lalu mengizinkan client retry. History memverifikasi hanya satu reading tersimpan. Simulator berhenti setelah batas retry, kegagalan credential atau hasil fault yang berbeda dari kontrak. Queue tidak bertahan lintas restart.

Gunakan database sementara per test run. Pisahkan credential, DB, dan ekspor per mode. Data SIMULASI dipakai untuk demo/regresi, dan tidak masuk train/eval riil.

## Fitur lanjutan

Phase 04 menerapkan threshold terpusat. Phase 05 memasang Prediction Simulator, outbox dan verifikasi siram melalui reading dan forecast terkait. Phase 08 menguji konsistensi lintas kanal. Phase 10 mendaftarkan ESP32 fisik pada instance uji REAL dengan DB dan credential berbeda. Phase 11 mengambil dataset primer REAL dengan manifest dan versi kalibrasi. Prediksi REAL tersedia setelah model Phase 12 lolos evaluasi. Phase 13 memverifikasi deployment REAL.
## Skenario Phase 05 yang dapat dijalankan

Dengan backend SIMULATION skema 0003 dan perangkat virtual terdaftar, jalankan `python -m simulator run --scenario early-warning-profile --count 1 --interval 3` untuk 35% dan prediksi 28% pada ambang 30%. Catat aksi melalui website, lalu jalankan `watering-recovery` untuk pembacaan di atas batas atau `watering-still-low` untuk kegagalan verifikasi. Mulai dengan log pending baru untuk tiap hasil. `structured-invalid` menguji kualitas. Untuk offline, hentikan pengirim dan tunggu cutoff server, lalu lanjutkan dengan pembacaan valid. `waiting-for-next-sample` menguji penundaan CLI; fixture timestamp historis menguji backlog yang masuk setelah pencatatan. [Detail runtime](../PROGRESS.md)
