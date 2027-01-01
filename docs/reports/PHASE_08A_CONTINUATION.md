# Phase 08A — Checkpoint

Repo `main` di `e63c666`. Migrasi schema tetap 0006. Database pengguna, prototype dan APK emulator baseline dipertahankan. Source yang berubah mencakup label web/native, status Telegram, pemrosesan ingest, tes sensor, benchmark, dan build ARM64.

- Profil ingest sebelum dan sesudah tersimpan, bersama tiga run HTTP × 288 per versi. Hasil pertama sesudah perubahan sempat melewati target ketika emulator cold boot. Benchmark 7 dan 30 hari memakai database tersendiri.
- APK debug x86_64 lama dipasang ke AVD khusus dan Metro melayani JavaScript Phase 08A. Boot Android lambat dan sempat menampilkan System UI ANR. Gate soak memerlukan APK benar-benar aktif dari awal sampai akhir.
- Build ARM64 memakai `scripts/build_phase08a_arm64.ps1`. Origin serta opsi sertifikat publik fixture tersedia. Verifikasi ABI dan signature dari APK final sebelum mengklaim dukungan artefak.
- Tidak ada HP fisik, bot/chat live, atau konfigurasi Expo/FCM yang diotorisasi pada audit. Phase 09 belum dimulai.

[Matriks dan bukti](PHASE_08A_ACCEPTANCE_MATRIX.md) · [Kinerja](PHASE_08A_PERFORMANCE_REPORT.md)
