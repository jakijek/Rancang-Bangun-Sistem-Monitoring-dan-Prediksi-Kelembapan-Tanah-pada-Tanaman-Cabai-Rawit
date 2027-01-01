# Telegram PlantIQ

Phase 08A mempertahankan tiga parameter di `/status`. Pada observasi INVALID, bot menyebut field yang tidak tersedia dan memberi timestamp pada nilai valid terakhir jika tersedia. Acceptance live tetap memerlukan bot serta chat pribadi yang diotorisasi.

Gunakan skenario suhu, RH dan kelembapan tanah untuk verifikasi Phase 07A. Transport mock dan live mempertahankan gate masing-masing.

Backend FastAPI dan worker berjalan pada komputer yang sama, memakai mode serta SQLite yang sama. Website tersedia di `http://127.0.0.1:8000/app/#telegram`. Bot memakai long polling. Panel website membedakan konfigurasi server, akun yang terhubung, preferensi, serta hasil delivery mock/live.

## Setup lokal Windows atau VS Code

Jalankan dari root proyek. Venv yang sudah ada dapat digunakan kembali.

```powershell
.\.venv\Scripts\python.exe -m pip install -r apps/backend/requirements-dev.txt
$env:PYTHONPATH = 'apps/backend'
$env:APP_MODE = 'SIMULATION'
$env:DATABASE_URL = 'sqlite:///data/plantiq_simulation.sqlite3'
.\.venv\Scripts\python.exe -m plantiq_api.manage migrate
```

**Mode mock.** Untuk memeriksa alur yang juga menerima update sintetis, jalankan suite berikut. Runner membuat akun, SQLite, HTTP loopback, Chrome, dan worker mock sendiri. Worker mock CLI tidak menerima pesan dari aplikasi Telegram; inbox sintetis diinjeksi oleh tes.

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_phase06_telegram.py -v
$env:PLANTIQ_WEB_EVIDENCE = 'docs/evidence/phase06'
.\.venv\Scripts\python.exe -B apps/web/tests/browser_phase06.py
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
node --test apps/web/tests/logic.test.js
```

**Mode live.** Buat bot pribadi milik sendiri lewat BotFather, simpan token hanya pada environment proses lokal, dan izinkan chat uji pribadi yang Anda kuasai. Pakai bot dan database terpisah untuk SIMULATION dan REAL. Jangan gunakan chat pihak ketiga untuk acceptance. Label log dan screenshot tidak boleh berisi token, kode pairing yang masih aktif, atau chat ID pribadi. [Panduan BotFather resmi](https://core.telegram.org/bots/features#botfather-creating-and-managing-bots)

Siapkan konfigurasi berikut pada terminal backend dan terminal worker. Nilai prompt diisi sendiri dan tidak diperlukan di chat. Isian chat ID dipakai untuk membatasi tombol uji live ke satu chat pribadi yang sudah diotorisasi. Username bot tidak memakai awalan @. URL dashboard opsional.

```powershell
$env:PYTHONPATH = 'apps/backend'
$env:APP_MODE = 'SIMULATION'
$env:DATABASE_URL = 'sqlite:///data/plantiq_simulation.sqlite3'
$env:TELEGRAM_ENABLED = 'true'
$env:TELEGRAM_TRANSPORT = 'live'
$env:TELEGRAM_POLLING_ENABLED = 'true'
$env:TELEGRAM_DELIVERY_ENABLED = 'true'
$env:TELEGRAM_ALLOW_SIMULATION_DELIVERY = 'true'
$env:PLANTIQ_DASHBOARD_URL = 'http://127.0.0.1:8000/app/'
$env:TELEGRAM_BOT_USERNAME = Read-Host 'Username bot'
$env:TELEGRAM_BOT_TOKEN = ([PSCredential]::new('telegram', (Read-Host 'Token bot lokal' -AsSecureString))).GetNetworkCredential().Password
$env:TELEGRAM_TEST_CHAT_ID = ([PSCredential]::new('telegram', (Read-Host 'ID chat pribadi yang Anda izinkan' -AsSecureString))).GetNetworkCredential().Password
```

Pada terminal backend jalankan `.\.venv\Scripts\python.exe -m plantiq_api.manage serve`. Pada terminal worker jalankan `.\.venv\Scripts\python.exe -m plantiq_api.manage telegram`. Worker memeriksa identitas bot dan webhook, lalu menjalankan polling dan delivery pada loop terpisah dalam satu proses. Hanya satu poller per token diizinkan pada host ini. Telegram juga dapat menolak consumer lain dengan konflik. Gunakan Ctrl+C pada masing-masing terminal untuk berhenti. Hapus variabel lokal secret saat selesai dengan `Remove-Item Env:TELEGRAM_BOT_TOKEN,Env:TELEGRAM_TEST_CHAT_ID`. 

## Linking dan verifikasi manual live

1. Masuk ke website dengan akun CLI yang telah diprovisi. Klik **Hubungkan Telegram**. Buka deep link atau salin perintah `/start` ke chat pribadi bot. Kode kedaluwarsa dalam 5 menit secara default.
2. Tunggu website mengonfirmasi akun. Uji `/status` dan `/prediksi` setelah menjalankan `normal` dari simulator. URL loopback pada ponsel menunjuk ke ponsel itu sendiri.
3. Aktifkan notifikasi dan izin SIMULASI pada website. Pilih **Kirim notifikasi uji** dan pastikan satu pesan terlihat di chat yang telah diizinkan. Respons HTTP 202 hanya berarti permintaan masuk antrean.
4. Kirim `early-warning-profile --count 1` dan ulangi untuk menguji deduplikasi. Di Telegram, gunakan `/siram`, konfirmasi, lalu periksa PENDING di website. Kirim `watering-recovery` untuk menguji satu recovery. Ulangi dengan log baru dan `watering-still-low` untuk memeriksa warning yang tetap aktif. [Perintah simulator](../simulator/README.md)
5. Nonaktifkan preferensi dan ulangi kondisi warning baru. Alert website tetap muncul. Putuskan akun dan periksa penolakan `/status`. Penghubungan baru memerlukan kode baru. Backlog Phase 05 tidak dijadwalkan oleh worker.

| Perintah | Fungsi |
|---|---|
| `/start`, `/help` | Menu, penghubungan, dan panduan |
| `/status`, `/prediksi`, `/rekomendasi`, `/threshold` | Status sensor, estimasi, verifikasi, dan ambang dari backend |
| `/siram`, `/riwayat` | Konfirmasi tindakan manual dan lima catatan terakhir |
| `/dashboard` | URL yang dikonfigurasi |
| `/notifikasi`, `/unlink` | Preferensi atau cabut binding, dengan konfirmasi |

Perintah data memilih tanaman aktif pertama. Gunakan argumen ID, misalnya `/status 2`, untuk tanaman aktif lain milik akun tersebut. Ambang diubah di website.

## Troubleshooting

| Status | Pemeriksaan |
|---|---|
| Belum dikonfigurasi | Periksa flag, transport dan environment pada **kedua** proses. Backend tetap berfungsi tanpa token. |
| Polling conflict | Hentikan poller lain dan periksa webhook pada bot milik Anda. Worker tidak menghapus webhook otomatis. |
| Terhubung tetapi tidak ada pesan | Periksa delivery flag, opt-in SIMULASI server dan akun, preferensi tanaman, serta waktu event relatif terhadap aktivasi. |
| Uji gagal | Pastikan chat yang terhubung sama dengan chat uji yang diizinkan dan bot tidak diblokir. |
| Hasil tidak pasti | Periksa chat sebelum mencoba ulang secara manual. Timeout setelah request mungkin telah diterima Telegram. Worker tidak mengulang status `UNCERTAIN`. |

Dokumentasi resmi mengenai polling, webhook, dan respons pengiriman tersedia di [Telegram Bot API](https://core.telegram.org/bots/api) dan [panduan deep linking](https://core.telegram.org/bots/features#deep-linking).
