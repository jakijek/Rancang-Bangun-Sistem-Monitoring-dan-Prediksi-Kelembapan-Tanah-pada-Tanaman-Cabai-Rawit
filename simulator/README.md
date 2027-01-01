# Virtual ESP32 PlantIQ

Phase 07A mengirim tiga parameter. Dry-run dan skenario aktif mengabaikan sensor cahaya.

Simulator berjalan sebagai proses Python eksternal. Generator → payload telemetry → REST API Phase 01 → SQLite SIMULASI. Provisioning menggunakan endpoint owner yang sudah tersedia. Simulator hanya membawa credential perangkat. Preflight `GET /api/v1/telemetry/capabilities` memverifikasi mode, source, device kind dan identifier melalui API. POST `/api/v1/readings` memakai autentikasi dan validasi yang sama untuk semua perangkat.

## Setup Windows

Jalankan dari root proyek dengan backend Phase 01 yang sudah dimigrasi dan dijalankan pada mode `SIMULATION`. Gunakan venv yang sama. Dependency simulator hanya httpx, yang juga tersedia dari requirements-dev backend.

```powershell
.\.venv\Scripts\python.exe -m pip install -r simulator/requirements.txt
.\.venv\Scripts\python.exe -m simulator --help
.\.venv\Scripts\python.exe -m simulator list-scenarios
```

Di `http://127.0.0.1:8000/docs`, login sebagai owner melalui `POST /api/v1/auth/login` dan pakai token Bearer untuk membuat tanaman melalui `POST /api/v1/plants`. Daftarkan perangkat dengan `POST /api/v1/devices`. Isikan `plant_id` hasil pembuatan tanaman, `device_identifier` misalnya `PLANTIQ-SIM-001`, nama perangkat, dan `device_kind=VIRTUAL`. Token perangkat ditampilkan ketika dibuat atau dirotasi. Pakai perangkat yang sudah ada untuk run selanjutnya.

Di terminal simulator, set identifier yang terdaftar dan masukkan token melalui prompt tersembunyi.

```powershell
$env:SIMULATOR_API_BASE_URL = 'http://127.0.0.1:8000'
$env:SIMULATOR_DEVICE_ID = 'PLANTIQ-SIM-001'
$env:SIMULATOR_DEVICE_TOKEN = ([PSCredential]::new('virtual-device', (Read-Host 'Device token' -AsSecureString))).GetNetworkCredential().Password
.\.venv\Scripts\python.exe -m simulator run --scenario normal --interval 3 --count 10
.\.venv\Scripts\python.exe -m simulator run --scenario drying --interval 3 --count 6 --seed 42
Remove-Item Env:SIMULATOR_DEVICE_TOKEN
```

Periksa latest dan history melalui API dengan Bearer pemilik serta cocokkan jumlah unik berdasarkan `session_id` dan `sample_id`. Ctrl+C menutup client dan menghasilkan summary dengan exit 130. Run terbatas yang selesai normal memakai exit 0. Fault yang menghasilkan penolakan sesuai definisi skenario juga selesai dengan exit 0. Konfigurasi salah menghasilkan exit 2, dan kegagalan preflight/delivery menghasilkan exit 1.

## Konfigurasi

CLI mengesampingkan environment bila flag terkait diberikan. `.env.example` adalah contoh konfigurasi proses. Token selalu berasal dari `SIMULATOR_DEVICE_TOKEN`.

| Environment | Flag | Default |
|---|---|---|
| SIMULATOR_API_BASE_URL | --api-base-url | `http://127.0.0.1:8000` |
| SIMULATOR_DEVICE_ID | --device-id | Wajib, termasuk dry-run |
| SIMULATOR_DEVICE_TOKEN | — | Wajib untuk pengiriman nyata |
| SIMULATOR_SCENARIO | --scenario | normal |
| SIMULATOR_INTERVAL_SECONDS | --interval | 300 detik |
| SIMULATOR_SEED | --seed | 42 |
| SIMULATOR_NOISE | --noise | 0, skala 0–1 |
| SIMULATOR_COUNT | --count | Satu sampel bila tanpa batas lain, dua untuk offline-reconnect |
| SIMULATOR_DURATION_SECONDS | --duration | Tanpa batas durasi tambahan |
| SIMULATOR_TIMEOUT_SECONDS | --timeout | 5 detik |
| SIMULATOR_MAX_RETRIES | --max-retries | 3 retry setelah percobaan pertama |
| SIMULATOR_RETRY_BACKOFF_SECONDS | --retry-backoff | 0,5 detik |
| SIMULATOR_MAX_BACKOFF_SECONDS | --max-backoff | 30 detik |
| SIMULATOR_OFFLINE_SECONDS | --offline-seconds | 610 detik |
| SIMULATOR_DELAY_SECONDS | --delay-seconds | 10 detik |
| SIMULATOR_LOG_LEVEL | --log-level | INFO |
| — | --continuous, --dry-run, --allow-remote | Nonaktif |

`--continuous` berjalan tanpa count/duration hingga dihentikan. Bila count dan duration diberikan bersama, batas pertama yang tercapai menghentikan pengambilan sampel baru. `--dry-run` hanya mencetak payload dan summary. Contoh tanpa credential dan tanpa koneksi:

```powershell
.\.venv\Scripts\python.exe -m simulator run --device-id PLANTIQ-SIM-001 --dry-run --scenario drying --interval 0.05 --count 6
```

Lihat [katalog lengkap](../docs/SIMULATION_PLAN.md#katalog-skenario) untuk profil sensor, offline/reconnect, watering, dan fault. Nilai profil valid bertahan di titik terakhir bila run melebihi panjang kurva. Untuk offline/reconnect, gunakan jeda lebih panjang dari batas stale backend. Gunakan backend uji sementara dengan batas lebih pendek untuk acceptance cepat.

## Retry, keamanan, dan batasan

- Timestamp berupa UTC waktu pengambilan aktual. Interval demo mempercepat pengiriman. Pengujian clock/freshness memakai clock injeksi atau konfigurasi backend sementara. `soil_adc` diturunkan secara deterministik dari indeks simulasi dengan versi `sim-v1`.
- Identitas sesi baru dibuat setiap run. Setiap percobaan ulang memakai byte, sample ID, dan timestamp yang sama. Retry jaringan, timeout, 429 dan 5xx menggunakan backoff eksponensial dengan jitter. `Retry-After` yang valid dihormati. Jika melampaui batas tunggu atau sisa durasi, run berhenti dengan error. Error autentikasi, konflik atau payload membatalkan run normal tanpa retry. Pengujian fault yang sengaja dibuat harus mendapat kode penolakan yang diharapkan.
- HTTP diperbolehkan pada loopback. Untuk target uji HTTPS yang telah disetujui, gunakan `--allow-remote`. Verifikasi TLS aktif. Redirect dan proxy environment dinonaktifkan. Preflight menolak target REAL, mode tidak diketahui, dan credential atau identifier yang tidak cocok. Endpoint hanya membaca kondisi backend dan tidak mengubah freshness.
- Output log tidak mencetak credential, header, atau body respons. Summary membedakan logical samples, percobaan HTTP, replay, reject dan kegagalan. Kolom `created_responses` menghitung balasan HTTP 201 yang terlihat. Hitung baris unik melalui history owner karena commit dapat terjadi sebelum respons hilang.
- Queue bersifat in-memory dalam satu run. Jika run dihentikan saat pengiriman, cek history pemilik untuk sampel dengan hasil yang belum diketahui. Restart memakai sesi baru. Generator tidak melakukan log penyiraman dan data SIMULASI tidak masuk training/evaluasi riil. [API](../docs/API_CONTRACT.md) · [Strategi tes](../docs/TESTING_STRATEGY.md)

## Troubleshooting

- `capabilities_unavailable` atau `unknown_target_mode` berarti endpoint preflight belum tersedia atau mode target tidak sesuai. Jalankan backend API factory Phase 01/02, bukan health legacy saja.
- `device_authentication_failed` berarti credential salah, lama, atau perangkat/plant/akun nonaktif. `virtual_device_mismatch` berarti token terikat pada identifier berbeda.
- `request_timeout_retries_exhausted` berarti API tidak mengonfirmasi sampel sebelum retry habis. Periksa history dan status server sebelum memulai sesi baru.
