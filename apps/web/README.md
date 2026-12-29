# Website PlantIQ

Jalankan perintah berikut dari root proyek setelah menyiapkan venv dan dependency backend. Migrasi dapat dijalankan ulang pada database SIMULATION yang sama. Jalankan `create-user` satu kali untuk akun baru. CLI meminta kata sandi melalui prompt tersembunyi.

```powershell
$env:PYTHONPATH = 'apps/backend'
$env:APP_MODE = 'SIMULATION'
$env:DATABASE_URL = 'sqlite:///data/plantiq_simulation.sqlite3'
.\.venv\Scripts\python.exe -m plantiq_api.manage migrate
.\.venv\Scripts\python.exe -m plantiq_api.manage create-user --username operator --display-name 'Operator PlantIQ'
.\.venv\Scripts\python.exe -m plantiq_api.manage serve
```

Buka [website lokal](http://127.0.0.1:8000/app/) dan masuk dengan akun yang diprovisi. Di [Swagger lokal](http://127.0.0.1:8000/docs), pemilik dapat membuat tanaman dan mendaftarkan perangkat `VIRTUAL`. Di terminal kedua, tetapkan identifier dan credential perangkat melalui prompt pada [panduan simulator](../../simulator/README.md), lalu jalankan `.\.venv\Scripts\python.exe -m simulator run --scenario drying --interval 3 --count 6`. Pembacaan berikutnya muncul otomatis. Ctrl+C di terminal layanan menghentikan server.

## Struktur

HTML dalam `index.html` memuat form login, shell dan template enam menu. CSS, ikon dan tata letak mengacu pada [prototype web final](../../prototypes/PlantIQ_Obsidian_Champagne%282%29.html). FastAPI menyajikan dokumen di `/app/` dan aset di `/app/assets/`. Aplikasi memakai ES Modules dan Chart.js 4.5.1 UMD yang disertakan lokal. Lisensi MIT untuk Chart.js dan @kurkle/color ada di `assets/vendor/`. Tidak ada proses build atau CDN saat membuka website.

| Modul JS | Tanggung jawab |
|---|---|
| app.js | Login, lifecycle sesi, navigasi hash, pemilihan tanaman/perangkat, filter, pengambilan data dan pengunduhan |
| api.js | URL relatif dari meta `plantiq-api-base`, bearer, timeout, pembatalan, validasi respons dan pemetaan error |
| poll.js | Satu siklus aktif, jeda tab tersembunyi dan backoff setelah gagal |
| data.js | Format Indonesia/WIB, representasi status/kualitas, titik grafik dan encoding CSV |
| view.js | Navigasi, template, tabel dan kontrol yang merender teks API melalui DOM |
| chart.js | Pembaruan, tooltip, gap dan penghancuran instance Chart.js |

## Sesi dan telemetri

Token pengguna disimpan di memori tab. Refresh memerlukan login kembali. Keluar membersihkan data layar dan meminta backend mencabut sesi. Bila koneksi terputus saat logout, pesan menjelaskan status pencabutan. Expiry dan HTTP 401 mengarahkan pengguna ke login.

Ringkasan menampilkan empat nilai dari `latest_valid`, waktu pengukuran WIB, status perangkat, dan kualitas dari backend. Backend menetapkan label SIMULASI/REAL. Jika metadata tidak dapat dipastikan, layar menandai sumber belum diketahui. Pemilih hanya tampil saat ada beberapa pilihan. Nilai kosong memakai tanda pisah. Pembacaan nol tetap tampil sebagai nol.

Default polling adalah 7 detik. Atur `WEB_POLL_INTERVAL_SECONDS` pada proses backend (1–120 detik). Interval sampling perangkat nominal tetap 5 menit. Jika koneksi gagal, pengguna dapat mencoba lagi dan melihat waktu serta label data terakhir.

Grafik memuat maksimal 300 pembacaan per rentang 6 jam, 24 jam, atau 7 hari dan memberi tanda ketika masih ada data lain. Tabel riwayat menampilkan 15 baris per halaman dengan urutan terbaru. Filter tanggal memakai WIB dan dikonversi ke UTC. Tombol **Ekspor halaman ini** meminta ulang halaman aktif menggunakan otorisasi pemilik, lalu mengunduh CSV UTF-8 BOM. Timestamp UTC dan sumber tersimpan pada setiap baris.

Pada **Pengaturan**, form threshold membaca konfigurasi dari backend. Ubah batas tanah, rentang dan toggle lingkungan, lalu pilih **Simpan pengaturan**. Reset meminta konfirmasi. Draft tetap di memori saat save gagal. Setelah 409, pilih **Muat pengaturan terbaru** dan konfirmasi untuk mengganti draft.

Ringkasan dan Prediksi menampilkan pembacaan sumber, waktu target WIB, prediksi +30 menit, rekomendasi server dan peringatan aktif. Prediksi memakai titik terpisah pada grafik tanah. Halaman Prediksi juga memuat riwayat notifikasi. Pada **Penyiraman**, catat tindakan manual dengan waktu, volume dan catatan yang opsional. Jika waktu kosong, server mencatat waktu saat ini. Backend mengembalikan status menunggu, pulih, atau masih rendah. Kesalahan simpan mempertahankan input dan retry memakai kunci yang sama untuk payload yang sama. Telegram dijadwalkan pada Phase 06, model riil pada Phase 12.

## Tes dari root

Menu Telegram memakai pairing melalui backend, checkbox notifikasi dan izin SIMULASI, pengiriman uji terjadwal, serta konfirmasi putus akun. Label transport membedakan mock dan live. Jalankan `.\.venv\Scripts\python.exe -B apps/web/tests/browser_phase06.py` untuk alur lokal dengan transport mock.

```powershell
node --test apps/web/tests/logic.test.js
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip install -r apps/web/tests/requirements.txt
.\.venv\Scripts\python.exe -B apps/web/tests/browser.py
.\.venv\Scripts\python.exe -B apps/web/tests/browser_phase04.py
.\.venv\Scripts\python.exe -B apps/web/tests/browser_phase05.py
```

Tes browser memakai Chrome lokal, Playwright di venv, server loopback dan SQLite sementara. Set `PLANTIQ_BROWSER_CHANNEL=msedge` jika memakai Edge. Set `PLANTIQ_WEB_EVIDENCE` ke direktori keluaran untuk menyimpan screenshot lima ukuran. [Matriks dan bukti Phase 03](../../docs/ACCEPTANCE.md#hasil-acceptance-phase-03)
