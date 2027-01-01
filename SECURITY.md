# Keamanan dan privasi PlantIQ

Phase 08A mempertahankan otorisasi perangkat dan transaksi SQLite. Pada ingest, pembacaan dan hasil keputusan, atau pembacaan dan job retry, dikomit dalam satu transaksi. HTTPS APK internal mempertahankan verifikasi TLS. Sertifikat fixture publik opsional dibatasi pada localhost.

Phase 08 memindai dependensi npm, Python dan Chart.js vendored. Hasil audit, keputusan kompatibilitas selama remediasi, dan batas bukti live dicatat terpisah. [Audit dependensi Phase 08](docs/reports/PHASE_08_SECURITY_AUDIT.md)

Phase 07A memvalidasi foreign key dan integritas database sebelum commit migrasi. Backup pengujian dibuat memakai SQLite backup API. Snapshot berisi hasil fase lama tetap terpisah dari database aktif.

## Android Phase 07

- Bearer sesi dan UUID instalasi disimpan menggunakan SecureStore. Cache telemetri dalam memori diisolasi dan dibersihkan saat sesi ditutup.
- API memeriksa bearer, ownership dan mode. Otorisasi push memerlukan sesi registrasi yang masih aktif, epoch instalasi yang sesuai dan preferensi yang berlaku saat worker mengklaim event.
- Provider menggunakan origin Expo tetap dengan TLS terverifikasi. Payload hanya berisi judul source, pesan generik dan referensi event. Aplikasi memvalidasi akses backend sebelum membuka detail.
- HTTP lokal memerlukan konfigurasi build pengembangan. Layanan FCM, access token dan material signing disiapkan di luar repository.

## Diterapkan pada Phase 01

- Akun diprovisi dengan CLI lokal dan prompt password tersembunyi. Password memakai Argon2id. Token Bearer acak disimpan sebagai digest dengan batas usia dan revokasi. Logout mencabut satu sesi, dan deaktivasi akun mencabut seluruh sesi serta menolak ingest perangkat miliknya.
- Credential perangkat berbeda dari sesi pengguna. Server hanya memperlihatkannya pada create atau rotate. Credential aktif terikat pada perangkat, tanaman yang dimiliki akun, dan mode. Token lama dirotasi atau dicabut dalam transaksi. Get/list hanya menyajikan metadata.
- SQLite file terpisah untuk SIMULATION dan REAL, dengan identitas mode yang diperiksa saat migrasi dan startup. REAL memerlukan URL database eksplisit dan APP_SECRET kuat. Digest credential memakai HMAC-SHA-256 saat APP_SECRET ada. SIMULATION lokal tanpa secret memakai SHA-256 atas token server-issued yang acak dan dipisahkan menurut mode/jalur. Mengubah APP_SECRET membuat digest lama tidak cocok. Rencanakan reprovision bila mengganti secret.
- Gunakan parameter SQL terikat, foreign keys, transaksi, dan indeks. Ownership dicek pada API. Validasi Pydantic membatasi field, tipe, nilai, body 16 KiB, dan pagination. Mode dan plant dari registry dipakai saat ingest. Source yang bertentangan ditolak.
- Login membatasi lima percobaan per username dan 25 per alamat koneksi dalam 60 detik, termasuk percobaan berhasil. SQLite mendukung limiter lintas proses yang berbagi DB. CLI lokal mengabaikan proxy headers. Origin CORS harus eksplisit, dan origin browser REAL/production harus HTTPS.
- Error domain menyajikan kode, request ID dan detail validasi terbatas tanpa value input. Error internal dicatat melalui request ID. Access log dimatikan melalui CLI, engine menyembunyikan parameter, dan token dikirim di header. Preview server hanya melayani folder prototype.
- Simpan database, TOKEN/APP_SECRET, konfigurasi, data, key, keystore dan log sensitif di luar area publik. Jangan memasukkan nilai secret di `.env.example`. Backup SQLite konsisten dan uji restore dalam lingkungan terpisah saat gate deployment.

## Batas pengujian dan rencana

Acceptance memakai HTTP lokal, data fixture dan DB sementara untuk runtime/regresi. Isolasi mode REAL diuji memakai fixture yang jelas ditandai pada DB sementara. Pengujian TLS, sistem proxy produksi, restore produksi, pengiriman Telegram/push dan ESP32 fisik mengikuti gate mendatang. Nilai `APP_SECRET` belum dikelola oleh layanan key management. Limiter saat ini khusus login, dan masa retensi data, akun, serta sesi perlu disepakati sebelum produksi.

Phase 02 menambahkan preflight dengan autentikasi perangkat yang sama dengan ingest, tanpa mutasi DB atau status komunikasi. CLI mengirim telemetry setelah API membuktikan mode SIMULATION dan perangkat VIRTUAL yang cocok. Origin HTTP dibatasi ke loopback. Target HTTPS uji memerlukan opt-in, verifikasi TLS aktif, dan redirect dinonaktifkan. Token masuk lewat environment proses, dengan retry bounded dan log tanpa nilai credential. 

Telegram direncanakan memakai token server-side, pairing sekali pakai dan chat berizin. Android akan memakai secure storage dan token instalasi Expo/FCM server-side. Pemisahan mode berlaku ke outbox/tujuan kanal saat fitur tersebut dibuat. Data SIMULASI dilarang masuk training/evaluasi riil. [Wiring](docs/HARDWARE_WIRING.md) · [Deployment](docs/DEPLOYMENT.md)

## Telegram Phase 06

Pairing digest dengan expiry dan single-use menautkan akun hanya di private chat. Binding menyimpan ID numerik Telegram, status dan mode, tanpa mengandalkan username. Callback mutasi terikat binding dan expiry. Receipt mencegah replay yang mengubah state. Website memakai bearer existing dan hanya melihat datanya sendiri. Test notification tidak menerima chat ID dari request.

Token bot berasal dari environment worker. Adapter tidak meneruskan URL atau isi error Telegram ke log, dan request logging HTTPX dinonaktifkan karena URL Bot API mengandung token. Worker mengecek ulang penerima sebelum delivery, menempatkan hasil remote ambigu ke UNCERTAIN, dan memisahkan receipt mock dari live. Baris Phase 05 tanpa dispatch tidak dikirim otomatis. Live hanya diuji melalui bot dan chat pribadi pengguna yang diotorisasi. [Kebijakan delivery](docs/TELEGRAM_ARCHITECTURE.md)
## Pengaturan per tanaman

Threshold hanya dibaca dan diubah oleh bearer pengguna yang memiliki tanaman. Token perangkat berlaku untuk ingest/preflight melalui kontrak existing. PUT/reset memvalidasi versi yang diharapkan dalam transaksi sebelum write. Konflik 409 tidak memicu retry otomatis di web. Draft berjalan di memori tab. Mode instance memilih database terpisah dan API setelan tidak menerima parameter untuk mengubah mode atau identitas perangkat.

## Prediksi, penyiraman dan notifikasi Phase 05

Rute prediksi, riwayat siram, notifikasi dan preferensi memeriksa bearer serta kepemilikan tanaman. Token perangkat hanya untuk preflight dan ingest. Catatan siram memakai key idempotensi per tanaman, ukuran dan waktu tervalidasi, serta rendering teks di browser. Konfigurasi REAL menolak provider SIMULATION. Outbox menggunakan ID pemilik internal, bukan alamat chat, token push atau rahasia. Baris rencana SIMULATION ditandai `SIMULATION_ONLY`; baris REAL diberi `UNBOUND_REAL`. Tidak ada binding kanal atau proses transport. Kegagalan pemrosesan hanya mencatat ID reading dan jumlah percobaan.
