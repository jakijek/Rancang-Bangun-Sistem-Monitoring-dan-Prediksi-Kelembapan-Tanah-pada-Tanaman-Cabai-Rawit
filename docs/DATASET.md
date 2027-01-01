# Dataset riil — candidate audit dan data primer

Phase 08A menetapkan DHT22/AM2302 sebagai sensor suhu/RH. Catat tipe modul dan masa pakai pada metadata sumber dataset Phase 11, termasuk pergantian instrumen dan versi kalibrasi. Data lama tetap memakai provenance yang tercatat. Kegagalan sensor disimpan sebagai `INVALID` dengan parameter yang gagal bernilai null.

Dataset aktif Phase 07A memakai kelembapan tanah, suhu dan RH. Kolom cahaya dari dataset eksternal tetap berada pada data raw historis dan dikeluarkan dari fitur, CSV aktif dan data training/evaluasi PlantIQ. Validasi model memakai data REAL cabai rawit, dengan split kronologis dan target aktual +30 menit.
Tidak ada file dataset riil yang telah diunduh atau dibundel pada Phase 00. Jangan membuat dataset palsu untuk memenuhi syarat. Sumber publik berikut telah diidentifikasi dari metadata/dokumentasi, belum audit seluruh raw file.

| Kandidat | Sumber & informasi | Catatan penggunaan |
|---|---|---|
| Growing Chillies 2017 | https://thingspeak.mathworks.com/channels/196075 ; author jorgensund; public channel, sensor suhu/soil/RH/light, interval 5 menit | cabai, bukan cabai rawit yang terverifikasi, cahaya dalam persen bukan lux, lisensi reuse perlu konfirmasi; endpoint https://api.thingspeak.com/channels/196075/feeds.csv?results=8000 (akses CSV belum diverifikasi) |
| Environmental Sensor Dataset for LSTM-Based Predictive Irrigation | https://data.mendeley.com/datasets/jtsyb593fy/1 ; DOI 10.17632/jtsyb593fy.1; CC BY 4.0; metadata 960 observasi, 20 hari, tiap 30 menit | testbed smart garden, pump status; raw satuan/timestamp dan kualitas harus diaudit. Target 30 menit satu interval asli, bukan 6 sampel; pump after t tidak boleh jadi input |
| Tomatica tomato-sensor-data | https://huggingface.co/datasets/tomatica/tomato-sensor-data ; metadata 5.196 rekaman, wilayah Jawa Barat, CC BY 4.0; timestamp/temp/RH/lux/soil | tomat, bukan cabai; interval tidak tetap, kelompokkan plant/site, audit durasi, schema antar CSV berbeda. Jangan memaksa target +30 menit tanpa pasangan timestamp yang valid |
| PlantIQ primer (wajib final) | Cabai rawit sendiri, pot/media dan sensor final, logging setiap 5 menit | data target model final; dokumentasikan pengambilan, log watering manual, waktu, versi kalibrasi, kondisi & missing |

## Penyimpanan menurut provenance

| Kelas | Sumber dan penggunaan |
|---|---|
| SIMULASI | Fixture dan telemetri Virtual ESP32 di DB simulasi; gunakan untuk demo/regresi saja. Kelompokkan per sesi/skenario dan beri label pada semua ekspor. |
| Publik teraudit | Data pengukuran eksternal dengan lisensi, provenance, versi, satuan dan asumsi yang diperiksa; dapat dipakai untuk eksperimen sesuai izin serta kelayakan. |
| Primer PlantIQ REAL | Pengukuran cabai rawit dari sensor fisik yang masuk melalui ingest REAL, disertai log penyiraman, ID, UTC, quality dan kalibrasi. Wajib untuk validasi final. |

Fitur/training/evaluasi Phase 12 hanya memakai data pengukuran riil yang memenuhi audit. Simpan fixture, raw publik, raw primer, dan hasil processed secara terpisah. Ekspor simulasi tidak dipromosikan ke penyimpanan riil.

## Audit sumber dan koleksi primer (Phase 11)
- Periksa akses, lisensi, attribution, file asli, versi, download date, hash, sumber data asli, jumlah baris valid, timestamp timezone, durasi, interval, unit, ID tanaman, gap, duplicate, null, suspect ranges, dan apakah data sintetis.
- Jangan mengonversi light % ke lux tanpa kalibrasi, menggabungkan skala kelembapan sensor berbeda secara naif, mencampur interval, atau mencampur train/test antar site/plant.
- Simpan raw immutable dan manifest setiap file. Data publik berlisensi tidak otomatis cocok untuk training production. Eksperimen awal boleh bila disahkan; model final validasi pada primer.
- Dokumentasi jumlah teoritis (bukan hasil nyata): 288/hari, 2.016/7 hari, 4.032/14 hari, 6.048/21 hari, 8.640/30 hari. Mulai logging primer Phase 11 setelah ingest ESP32 pada Phase 10 stabil, target 21–30 hari jika jadwal memungkinkan.
- Jangan memaksa tanaman kekeringan atau menyiram berlebihan demi data. Catat perawatan normal dan kondisi lingkungan.
- Catat waktu log aktual, device timestamp (UTC), received_at, source, plant_id, device_id, sample_id, soil_adc, soil_moisture_pct, temperature_c, humidity_pct, quality flag, calibration_version. Simpan watering event terpisah dengan event_id, occurred_at, recorded_at, volume_ml optional, note; minutes_since_watering dihitung hanya dari event yang sudah diketahui saat t.
- Target soil_target_30m berasal dari pengukuran t+30 menit yang valid, kelompok perangkat/tanaman dan periode sama. Tolak gap tanpa target, jangan interpolasi target palsu. Untuk asumsi no new watering, keluarkan horizon train/eval yang melintasi event penyiraman setelah t; jangan pakai volume masa depan sebagai feature.
- File raw/public/processed ada di folder data (README placeholder); jangan commit data besar atau PII. Export CSV bawa unit dan source/quality flag, UTC.
