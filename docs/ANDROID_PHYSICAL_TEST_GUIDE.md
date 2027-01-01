# Panduan uji PlantIQ pada HP Android

Phase 08A memakai backend, akun, dan database SIMULATION khusus uji. Pada HP yang diizinkan, buka **Setelan → Tentang ponsel**, ketuk **Nomor bentukan** sesuai petunjuk perangkat, aktifkan **USB debugging** di **Opsi pengembang**, sambungkan kabel data, lalu setujui fingerprint komputer. Gunakan serial dari perangkat itu.

```powershell
$adb = "$env:LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
& $adb devices -l
$serial = Read-Host 'Serial Android uji yang diotorisasi'
& $adb -s $serial shell getprop ro.product.cpu.abilist
```

Pilih `arm64-v8a` bila ABI tersebut terdaftar. APK x86_64 Phase 08 tetap tersedia untuk emulator. Untuk ABI lain, bangun artefak yang cocok sebelum mencoba pemasangan. [Metadata artefak](reports/PHASE_08A_ANDROID_PHYSICAL_READINESS.md)

## Build dan jalur koneksi

Gunakan Node ≥22, Android SDK 36, dan toolchain di panduan Android. Siapkan prebuild dengan `npm ci` dan `npm exec -- expo prebuild --platform android --no-install` bila direktori native belum tersedia.

- **Emulator debug** memakai `http://10.0.2.2:8000` dan Metro. Komunikasi dengan Metro dapat memakai `adb reverse tcp:8081 tcp:8081`.
- **USB standalone** memakai origin `https://localhost:8443`. Jalankan backend TLS pada loopback host. Sertifikat fixture harus memiliki SAN `localhost` dan public PEM dapat dipasang hanya untuk domain localhost melalui parameter `-LocalhostCertificate`. Private key tetap pada host.
- **LAN/HTTPS** memakai hostname backend yang dapat dijangkau pada jaringan uji yang diotorisasi. Sertifikat harus valid untuk hostname dan dipercaya Android. Tetapkan origin saat build. Batasi binding serta firewall pada jaringan dan perangkat uji.
- **Produksi** memerlukan origin HTTPS dan signing yang disetujui. Artefak Phase 08A menggunakan signature lokal untuk uji internal.

Contoh backend USB dari root. Provision akun dan Virtual ESP32 seperti di panduan demo. Jalankan server backend dengan sertifikat dan private key fixture yang sudah disiapkan lokal.

```powershell
$env:APP_MODE = 'SIMULATION'
$env:APP_ENV = 'development'
$env:PYTHONPATH = 'apps/backend'
$env:DATABASE_URL = 'sqlite:///./data/simulation/android-usb-demo.sqlite3'
$certificate = Read-Host 'Path sertifikat publik PEM untuk localhost'
$localKey = Read-Host 'Path private key pada host'
.\.venv\Scripts\python.exe -m plantiq_api.manage migrate
.\.venv\Scripts\python.exe -m uvicorn plantiq_api.main:app --host 127.0.0.1 --port 8443 --ssl-certfile $certificate --ssl-keyfile $localKey
```

Jalankan build dan pemasangan pada terminal lain. Untuk konfigurasi Gradle yang menggunakan JBR IntelliJ serta compiler terpisah, tambahkan `-GradleInitScript` dan `-CompilerJdk` sesuai panduan Android.

```powershell
$certificate = Read-Host 'Path sertifikat publik PEM untuk localhost'
.\scripts\build_phase08a_arm64.ps1 -ApiOrigin https://localhost:8443 -LocalhostCertificate $certificate
& $adb -s $serial reverse tcp:8443 tcp:8443
$apk = 'apps/mobile/android/app/build/outputs/apk/internal-arm64/PlantIQ-internal-arm64.apk'
& $adb -s $serial install -r $apk
& $adb -s $serial shell am start -W -n com.plantiq.app/.MainActivity
```

## Acceptance perangkat

1. Hentikan Metro milik sesi uji dan pastikan backend HTTPS masih aktif. Buka PlantIQ dari cold start.
2. Login dan cocokkan satu pembacaan baru Virtual ESP32 dengan backend, label SIMULASI, serta waktu WIB. Instalasi dan konfigurasi adb reverse masing-masing belum membuktikan konektivitas.
3. Uji lima tab, ekspor CSV, perubahan ambang, penyiraman dan restart sesi.
4. Jika Telegram live dan Expo/FCM telah diotorisasi, uji pairing dan pengiriman live sesuai setup. Simpan bukti pesan yang benar-benar diterima dengan credential disamarkan. [Telegram](TELEGRAM_SETUP.md) · [Push Android](PUSH_NOTIFICATION_SETUP.md)
5. Hentikan proses fixture pada terminal pemiliknya dengan Ctrl+C. Cabut reverse hanya untuk port uji dengan `adb -s $serial reverse --remove tcp:8443`. Nonaktifkan USB debugging bila sudah selesai.

[Panduan toolchain Android](ANDROID_SETUP.md) · [Panduan demo](SOFTWARE_DEMO_GUIDE.md)

