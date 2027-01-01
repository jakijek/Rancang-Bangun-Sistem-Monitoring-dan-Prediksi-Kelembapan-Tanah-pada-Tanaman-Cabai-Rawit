# AGENTS.md — PlantIQ

Keputusan 2 Januari 2027 menetapkan DHT22/AM2302 modul tiga pin sebagai sensor suhu dan RH. Phase 08A melanjutkan penerimaan software Phase 08. Bukti lama tetap historis.

## 1. Mandat proyek
PlantIQ ialah tugas besar IoT: **Rancang Bangun Sistem Monitoring dan Prediksi Kelembapan Tanah pada Tanaman Cabai Rawit Berbasis Internet of Things.**

Sumber spesifikasi: `docs/FINAL_SPEC.md`, `docs/ROADMAP.md`, kontrak di `docs/`, dan dua prototype dalam `prototypes/`. Kedua prototype adalah referensi visual yang dibekukan; bukan source produksi. Ikuti keputusan pengguna terbaru bila ada perubahan yang eksplisit, dokumentasikan keputusan tersebut.

## 2. Urutan software-first

- Gunakan `docs/ROADMAP.md` sebagai nomor phase resmi dan `docs/ACCEPTANCE.md` sebagai gate. Phase 01–08 mengerjakan backend, Virtual ESP32, web, threshold, Prediction Simulator/engine, Telegram, Android, dan integrasi software. Phase 09–14 mencakup persiapan hardware, wiring/firmware, dataset riil, Random Forest, deployment, dan penutupan.
- Backend menetapkan mode SIMULASI atau REAL. Kedua mode memakai kontrak API yang sama dengan storage, perangkat, credential dan kanal yang terisolasi. SIMULASI dilabeli pada payload, tampilan, ekspor dan pesan. Jangan gunakan simulasi untuk training/evaluasi riil.
- Setelah revisi dokumentasi, tunggu penerimaan gate foundation dan persetujuan pengguna untuk memulai Phase 01.

## 3. Scope tetap
- ESP32 DevKit V1 30 Pin Type-C CP2102, Capacitive Soil Moisture Sensor V1.2 (modul 3.3 V compatible), dan DHT22/AM2302 modul tiga pin.
- Tiga parameter: indeks kelembapan tanah relatif (%), suhu (°C), RH (%).
- Sampling/pengiriman nominal 5 menit, prediksi Random Forest Regression +30 menit, Python/scikit-learn.
- HTTPS REST API; FastAPI + SQLite; web HTML/CSS/JS/Chart.js; Android React Native + Expo (native, bukan WebView); Telegram Bot API; Expo/FCM untuk push Android.
- Tidak ada pompa, relay, aktuator, penyiraman otomatis, kontrol listrik dari web/APK/bot, atau sensor tambahan tanpa persetujuan.
- Threshold dapat diatur independen tiap parameter; nilai demo bukan rekomendasi agronomis universal.
- Satu backend menjadi sumber kebenaran bersama. Timestamp UTC di penyimpanan/API, display Asia/Jakarta. Jangan membuat dataset sintetis seolah riil atau hasil training palsu.

## 4. Aturan UI/UX
- `prototypes/PlantIQ_Obsidian_Champagne(2).html` = desktop/web final.
- `prototypes/PlantIQ_APK_Prototype(2).html` = APK final. Tab Beranda, Data, Prediksi, Bot, Setelan; penyiraman dan pusat notifikasi bukan tab tambahan.
- Jangan mengubah HTML/CSS/JS, mengganti nama, memformat atau menimpa kedua file dan manifest SHA-256. Periksa kedua hash sebelum/sesudah pekerjaan. Laporkan mismatch dan pertahankan file milik pengguna.
- Implementasi mengikuti layout, ritme spacing, warna, hierarchy, dan ikon dari file yang dipilih, bukan rancangan baru. Adaptasi native tanpa mengorbankan aksesibilitas. Jangan meniru template dashboard generik atau menambah badge/filler.
- Alur hasil AI, verifikasi penyiraman, dan notifikasi (lihat FINAL_SPEC) wajib tetap diterapkan meskipun belum ada di HTML pilihan. Letakkan fungsi tambahan dalam desain asli dengan perubahan minimal.
- Mode simulasi diberi label jelas; jangan tampilkan data demo sebagai telemetri riil. Jangan mengklaim HTML adalah APK installable.

## 5. Workflow per phase
1. Baca AGENTS.md, README.md, TASKS.md, PROGRESS.md, docs/ROADMAP.md, docs/FINAL_SPEC.md, dan dokumen terkait phase.
2. Audit kondisi repo, Git status jika repo Git tersedia, versi tools, dan prereqs. Lapor blocker. Jangan baca atau mencetak secret.
3. Kerjakan hanya phase yang diminta. Jangan lompat ke phase berikut. Jangan hapus data lama, file user, atau reset database.
4. Perubahan fokus, modular, kecil; gunakan environment variable. Jangan jalankan installer global, perubahan PATH, deployment, push, commit, pembelian, atau akses akun eksternal tanpa persetujuan.
5. Tambahkan/ubah tes sesuai fitur. Jalankan tes dan validasi kontrak, lakukan pengujian nyata yang memungkinkan. PASS memerlukan bukti sesuai gate. Mock tidak meluluskan live delivery, build tidak membuktikan instalasi, dan simulasi tidak memverifikasi sensor asli.
6. Perbarui TASKS.md, PROGRESS.md, CHANGELOG.md; catat perintah, hasil, batas pengujian, dan langkah selanjutnya. Status: PASS / FAIL / BLOCKED / NOT RUN. Jangan centang tes yang belum dijalankan.
7. Berhenti di akhir phase; laporkan file berubah, tes PASS/FAIL, blocker, status Git, dan rekomendasi langkah selanjutnya. Jangan lanjut otomatis.

## 6. Gate Phase 00
Phase 00 membangun foundation, bukan produk lengkap. Pertahankan health API minimal, dokumen, struktur, verifier, dan dua prototype. Pertahankan status dan histori gate yang sudah tercatat; lakukan regresi sesuai scope. Uji `python scripts/check_foundation.py`, `python -m unittest discover -s tests -v`, health endpoint aktual, dan preview HTML lokal. Tidak perlu hardware, Wi-Fi, Telegram, database produksi, model, Expo build, Docker atau hosting aktif pada tahap ini. Jika hal tersebut belum tersedia, catat NOT RUN untuk phase terkait.
Git init boleh diminta kepada user/dijalankan hanya setelah konfirmasi; dilarang commit/push otomatis.

## 7. Security & safety
- Tidak menyimpan token Telegram, Wi-Fi, API key, kredensial DB, atau secret asli di code/Git/ZIP; `.env.example` hanya placeholder.
- Firmware tidak menonaktifkan verifikasi TLS di produksi. Sumber daya USB tunggal; GPIO 3.3 V, cek pin label fisik, multimeter, tes satu per satu. Tidak menjamin anti-korslet sebelum perangkat diuji.
- Data offline, error, atau stale tidak boleh dianggap kondisi normal. Recovery wajib didukung pembacaan baru yang valid serta prediksi terkait, bukan sekadar tombol catat siram.
- Gunakan otorisasi akun/perangkat, validasi payload, idempotensi, dan retry terukur. UI hanya membaca/menyetel konfigurasi yang diizinkan, bukan mengendalikan pompa.
- Jangan mengaburkan batas lisensi dataset atau mengunduh dari sumber yang tidak diizinkan.
- Jangan mengarang metrik AI, coverage, hasil perangkat, atau hasil deploy.

## 8. Continuation & credit limit rule
Jika waktu/kredit/context hampir habis, catat checkpoint tepat di PROGRESS.md (langkah terakhir, file yang diubah, tes, status, langkah pertama berikutnya). Jangan mulai pekerjaan baru. Saat melanjutkan, audit checkpoint dan ulangi tes relevan; jangan mengulang phase dari awal atau commit otomatis.
