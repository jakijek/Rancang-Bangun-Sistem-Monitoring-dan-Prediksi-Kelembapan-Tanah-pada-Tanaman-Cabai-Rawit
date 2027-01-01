# PlantIQ Phase 08A — Kesiapan Android fisik

Gradle diarahkan ke `arm64-v8a` untuk APK internal yang terpisah, dengan identitas `com.plantiq.app` dan versioning proyek yang ada. Artefak x86_64 debug dan standalone Phase 08 tetap di lokasi aslinya. `EXPO_PUBLIC_API_BASE_URL` ditentukan saat build. Opsi localhost mengizinkan satu sertifikat publik fixture yang cocok untuk HTTPS melalui USB. Endpoint HTTPS lain menggunakan trust store sistem. Signing internal memakai konfigurasi debug keystore yang ada dan bukti cetak sertifikat publik.

## Perangkat dan jaringan

| Pemeriksaan | Status |
|---|---|
| HP terotorisasi terlihat melalui ADB, termasuk ABI dan versi Android | BLOCKED |
| Instalasi, peluncuran tanpa Metro, login, dan sinkronisasi HTTPS di HP | BLOCKED |
| Navigasi, histori, prediksi, kontrol threshold, pencatatan siram dan status konektivitas di HP | BLOCKED |
| Izin, token, penerimaan push aktif/background dan deep link dari provider di HP | BLOCKED |

Tidak ada HP terotorisasi pada sesi ini. Untuk USB, cocokkan `arm64-v8a` melalui `adb shell getprop ro.product.cpu.abilist`, buat fixture HTTPS dengan sertifikat publik dan kunci privat lokal, lalu lakukan `adb reverse tcp:8443 tcp:8443`. Login dan baca satu sampel baru dengan fixture aktif untuk membuktikan konektivitas. Panduan juga mencakup origin HTTPS LAN yang diotorisasi.

[Panduan pengujian di HP](../ANDROID_PHYSICAL_TEST_GUIDE.md) · [Skrip build ARM64](../../scripts/build_phase08a_arm64.ps1)
