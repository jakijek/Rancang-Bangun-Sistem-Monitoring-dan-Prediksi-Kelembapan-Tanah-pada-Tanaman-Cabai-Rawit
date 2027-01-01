# Rencana prediksi PlantIQ

Koleksi REAL mendatang menggunakan DHT22/AM2302 untuk suhu dan RH. Catat perubahan instrumen, kalibrasi dan masa penggunaan pada metadata akuisisi. Gunakan pairing timestamp aktual untuk target tanah +30 menit. Observasi `INVALID` dan periode pergantian sensor perlu audit kualitas; data SIMULASI tetap terpisah.

Provider, feature schema dan evaluasi model REAL mengikuti keputusan dua sensor Phase 07A. Lux lama bersifat arsip dan tidak menjadi feature inference maupun training.

## Phase 05 — Prediction Simulator

Provider simulasi menerima sampel dan konteks sampai waktu pengambilan serta fixture skenario. Hasil deterministic untuk input/seed yang sama, berlabel SIMULASI dengan horizon +30 menit. Tahap ini menguji forecast numerik dan integrasi. Keluaran provider tidak bergantung pada threshold. Gunakan angka skenario untuk early warning, kondisi normal, rendah, dan forecast unavailable. Sumber simulasi tidak menghasilkan klaim Random Forest, confidence score, metrik MAE/RMSE/R² atau file model joblib.

## Kontrak provider

Provider menerima reading valid dan segar, riwayat/context dan metadata konteks yang tersedia sampai timestamp sampel. Keduanya mengembalikan ID reading, sample/horizon timestamp, forecast nullable, source, provider/version, model version bila ada, serta status dan alasan. Horizon dihitung dari sampel. Backend memilih provider berdasarkan mode; web/APK/Telegram memakai API dan field yang sama. Mode REAL sebelum model siap atau saat data invalid, stale, atau kurang fitur memberikan forecast null dengan alasan. Forecast valid untuk verifikasi harus terkait reading baru yang sama. Lihat [API_CONTRACT.md](API_CONTRACT.md).

## Phase 12 — Random Forest Regression pada data riil

Gunakan Pandas, NumPy dan scikit-learn untuk preprocessing, training offline dan evaluasi. Dataset publik harus diaudit lisensi, provenance, kualitas dan kesesuaian. Validasi final memakai data primer cabai rawit. Keluarkan seluruh SIMULASI dari training dan evaluasi. Pemisahan mode tetap berlaku setelah pergantian provider.

- Input: soil sekarang, lag 5/15/30 menit pada kelompok plant/perangkat, fitur rolling hanya dari masa lalu, suhu, RH, waktu siklik, minutes_since_watering dari event sebelum t. Exclude fitur yang belum tersedia saat inference.
- Output: indeks relatif soil pada t+30 menit, asumsi tidak ada penyiraman baru. Prediction timestamp adalah timestamp sample + 30 menit.
- Interval lima menit berarti target ideal 6 langkah jika data teratur; jangan shift baris sembarang saat missing/irregular. Gunakan timestamp alignment dan laporkan toleransi jika dipakai. Exclude target windows dengan watering setelah t, selama asumsi no intervention. Buat dataset audit report.
- Split kronologis train/val/test (rencana 70/15/15, sesuaikan jika terbatas); gap >= horizon 30 menit di batas split (6 interval untuk 5 min) agar label train tidak melewati test, pastikan tiap feature memakai masa lalu. Gunakan TimeSeriesSplit dengan gap untuk tuning; holdout final tidak digunakan memilih model.
- Baseline persistence forecast = soil(t); bandingkan RF. Hiperparameter awal n_estimators=100, max_depth=10, random_state=42, n_jobs=-1. Bukan optimal yang sudah dibuktikan.
- Evaluasi MAE dan RMSE dalam poin persentase indeks, R² (bisa negatif, tidak disebut accuracy). Laporkan row count aktual & test period, error by range, baseline. Jangan klaim sukses bila tidak mengalahkan baseline; teliti dan dokumentasikan hasil. Tidak ada angka akurasi yang ditetapkan sebelumnya.
- Model joblib hanya dari sumber trusted, metadata model version, feature schema/order dan unit, calibration compatibility, provenance dan versi/hash dataset, tanggal training, MAE/RMSE/R² dan baseline aktual, versi dependensi (termasuk scikit-learn), sample interval serta horizon. Model inference backend CPU; tidak di ESP32.
- Jika fitur tidak cukup, stale atau model belum tersedia, prediksi null + reason, bukan angka dummy di mode live. Demo diberi sumber SIMULASI dan data terpisah. Rekomendasi bukan hasil classification ML; threshold engine menerjemahkan numeric forecast. 
- Pemulihan setelah siram harus memiliki reading baru valid dan prediksi baru valid; jika tidak ada forecast jangan declare recovered.
## Implementasi Prediction Simulator Phase 05

Backend SIMULATION memakai provider deterministik `SIMULATION` versi `1`. Hasil diikat ke satu reading, diberi label SIMULASI, dibatasi 0–100%, dan ditargetkan tepat 30 menit setelah timestamp pengukuran. Profil early warning menurunkan 7 poin, drying 6 poin, dan profil basah/pulih 1 poin. Profil lain memakai fallback −2 poin atau proyeksi tren yang dibatasi dari sampai tiga sampel sebelumnya pada perangkat dan sesi yang sama bila rentang waktu memadai. Interval demo tidak menentukan horizon.

Provider hanya menghasilkan estimasi. `decisions.py` mengevaluasi threshold dan status penyiraman pada data itu. Provider REAL mengembalikan `REAL_MODEL_UNAVAILABLE`. Phase 12 dapat mengganti provider REAL setelah model scikit-learn dilatih dan dievaluasi dengan data yang memenuhi syarat. Phase 05 tidak menghasilkan MAE, RMSE, R² atau model terlatih.
