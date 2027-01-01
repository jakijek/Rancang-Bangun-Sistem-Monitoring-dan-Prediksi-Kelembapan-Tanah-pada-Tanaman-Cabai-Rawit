# Phase 08 — Checkpoint kelanjutan

HEAD awal `e63c666`, cabang `main`, staging kosong. Database pengguna dipertahankan. Skema aktif `0006`, tanpa migrasi baru. Audit kedua prototype dan manifest menggunakan hash yang tercatat di laporan awal.

- Python regression lulus 106 tes setelah batas startup subprocess pengujian dinaikkan. Operasi API, batas validasi dan assertion asli dipertahankan.
- Browser Phase 08 membuktikan tiga fixture prediksi pada API, Chrome dan Telegram mock. Uji performa 288 sampel menyimpan semua baris tanpa duplikat. p95 ingest pada run bersamaan terukur 579,39 ms terhadap target 250 ms.
- npm audit baseline 4 high dan 18 moderate. Binding gambar v2 memerlukan byte aset. Metro 0.83.8 berhasil mengekspor bundle, tetapi watcher-nya menyebabkan dev client kehilangan koneksi saat Expo SDK 54 memproses file event. Patch postinstall mempertahankan Metro bawaan Expo, memakai parser 2.0.3 dan meneruskan byte aset. Batas override glob/minimatch dipersempit untuk mempertahankan API callback bagi konsumen versi lama.
- APK debug baru x86_64 dibuat oleh Gradle dan dipasang ke Pixel 5 API 36. Metro stabil setelah perbaikan input aset. Valid/invalid login, lima tab, cold start, CSV, logout, isolasi akun, notifikasi lokal, dan penyiraman lintas Chrome/APK/Telegram mock dibuktikan. APK berukuran 69.274.326 byte dan signature terverifikasi.
- Build standalone internal memakai HTTPS localhost dengan sertifikat test sementara dan debug signing. Pemasangan, startup dengan Metro mati, login HTTPS, telemetri dan cold start lulus. TLS sertifikat uji dibatasi ke localhost dan konfigurasi manifest dipulihkan.
- Matriks akhir Phase 08 mencatat 318 PASS, 0 FAIL, 20 BLOCKED dan 22 NOT RUN. Overlay Phase 07A menutup 11 butir, dengan 290 PASS, 16 BLOCKED dan 15 NOT RUN. Lanjutkan dari butir matriks yang terbuka, terutama soak bersama Android, acceptance perangkat fisik dan konfigurasi live.
- Acceptance live memerlukan otorisasi Telegram, Expo/FCM dan perangkat fisik. Mock tetap default. Phase 09 belum dimulai.

Perintah verifikasi utama dari repository root adalah `powershell -File scripts/phase08_acceptance.ps1 -Mode Full`. Lihat bukti per kriteria dan jalankan ulang hanya gate terbuka saat melanjutkan. [Regresi dan acceptance](PHASE_08_ACCEPTANCE_REPORT.md) · [Security audit](PHASE_08_SECURITY_AUDIT.md)
