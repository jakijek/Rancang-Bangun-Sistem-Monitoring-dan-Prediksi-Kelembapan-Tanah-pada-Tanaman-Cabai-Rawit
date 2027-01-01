# Panduan demonstrasi software PlantIQ

Konfigurasi hardware yang direncanakan memakai DHT22/AM2302 untuk suhu/RH dan Capacitive V1.2 untuk tanah. Demo ini tetap memakai Virtual ESP32. Label sensor udara di web dan Android bersifat generik agar riwayat lama tidak berubah provenance.

Demonstrasi memakai Virtual ESP32 dan Prediction Simulator. Modul fisik dan Random Forest belum diuji atau dilatih pada Phase 08. Paket debug x86_64 untuk emulator memakai Metro. Siapkan Python beserta `.venv`, Node ≥22, Chrome, Android SDK 36, emulator yang telah diotorisasi, serta paket mobile sesuai lockfile.

## Backend dan website

Pada PowerShell dari root repositori, gunakan path database demo yang berbeda dari database kerja. Simpan kata sandi demo pada tempat privat.

```powershell
$env:PYTHONPATH = 'apps/backend'
$env:APP_ENV = 'development'
$env:APP_MODE = 'SIMULATION'
$env:DATABASE_URL = 'sqlite:///./data/simulation/plantiq-demo.sqlite3'
$env:TELEGRAM_TRANSPORT = 'mock'
$env:ANDROID_PUSH_TRANSPORT = 'mock'
.\.venv\Scripts\python.exe -m plantiq_api.manage migrate
.\.venv\Scripts\python.exe -m plantiq_api.manage create-user --username operator-demo --display-name 'Operator Demo'
.\.venv\Scripts\python.exe -m plantiq_api.manage serve
```

Buka `http://127.0.0.1:8000/app/` dan masuk sebagai operator demo. Untuk provisioning, gunakan Swagger di `/docs`. Panggil `POST /api/v1/auth/login`, masukkan token sebagai Bearer di Swagger, buat tanaman dengan `POST /api/v1/plants`, lalu daftarkan perangkat `VIRTUAL` melalui `POST /api/v1/devices`. Simpan token perangkat di tempat privat. [Panduan setup backend](../apps/backend/README.md)

## Virtual ESP32 dan alur demo

```powershell
$env:SIMULATOR_DEVICE_ID = 'PLANTIQ-SIM-DEMO'
$env:SIMULATOR_DEVICE_TOKEN = ([PSCredential]::new('virtual-device', (Read-Host 'Device token' -AsSecureString))).GetNetworkCredential().Password
.\.venv\Scripts\python.exe -m simulator run --scenario normal --interval 3 --count 3
```

Gunakan identifier yang Anda daftarkan. Cocokkan indeks tanah, suhu, RH, tanaman dan waktu WIB pada website dan Android. Ubah ambang tanah dari Setelan, periksa di klien lain, lalu kembalikan ke 30% untuk demo. Nilai ambang tersebut merupakan fixture.

```powershell
.\.venv\Scripts\python.exe -m simulator run --scenario early-warning-profile --interval 3 --count 1
```

Pada konfigurasi demo, tampilkan peringatan dini dan perkiraan +30 menit. Pilih **Catat penyiraman**, konfirmasi, dan periksa status menunggu pembacaan. Jalankan skenario berikut setelah log berhasil disimpan.

```powershell
.\.venv\Scripts\python.exe -m simulator run --scenario watering-recovery --interval 3 --count 5
Remove-Item Env:SIMULATOR_DEVICE_TOKEN
```

Periksa hasil verifikasi di riwayat dan status pulih. Halaman Riwayat website mengunduh CSV halaman terpilih. Tab Data Android mengekspor rentang terpilih melalui share sheet. Periksa label SIMULASI serta kolom indeks tanah, suhu dan RH sebelum memperlihatkan file.

## Worker Telegram dan notifikasi

Untuk demo mock yang berulang, jalankan `browser_phase06.py`. Suite menyediakan inbox sintetis, pairing dan pengiriman mock yang terisolasi. Jika perlu menjalankan worker CLI untuk inspeksi lokal, atur environment database demo yang sama pada terminal worker.

```powershell
$env:TELEGRAM_ENABLED = 'true'
$env:TELEGRAM_TRANSPORT = 'mock'
$env:TELEGRAM_POLLING_ENABLED = 'true'
$env:TELEGRAM_DELIVERY_ENABLED = 'true'
.\.venv\Scripts\python.exe -m plantiq_api.manage telegram
```

Worker Android mock dapat dijalankan terpisah dengan `ANDROID_PUSH_ENABLED=true`, `ANDROID_PUSH_TRANSPORT=mock` dan `python -m plantiq_api.manage android-push`. Aktifkan izin SIMULASI pada operator uji sesuai panduan. Pengiriman live hanya boleh didemokan setelah ada izin untuk bot, chat atau perangkat sasaran dan pesan terlihat pada perangkat yang menerima. [Setup Telegram](TELEGRAM_SETUP.md) · [Setup push](PUSH_NOTIFICATION_SETUP.md)

## Android

```powershell
$adb = "$env:LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
& $adb devices -l
& $adb -s emulator-5554 install -r apps/mobile/android/app/build/outputs/apk/debug/app-debug.apk
& $adb -s emulator-5554 reverse tcp:8081 tcp:8081
Set-Location apps/mobile
$env:EXPO_PUBLIC_API_BASE_URL = 'http://10.0.2.2:8000'
npm start -- --localhost
```

Buka PlantIQ di emulator dan masukkan URL Metro `http://127.0.0.1:8081`. Masuk dengan akun yang sama seperti website. Jika gagal, periksa health backend, port Metro, origin API pada bundle, kesesuaian ABI dan mode SIMULATION. Untuk memperlihatkan notifikasi lokal, gunakan tombol uji notifikasi pada Setelan. [Panduan build Android](ANDROID_SETUP.md)

## Selesai

Hentikan hanya backend, worker, simulator dan Metro yang dijalankan untuk demo melalui Ctrl+C pada terminal masing-masing. Pertahankan database demo untuk demonstrasi berikutnya.
