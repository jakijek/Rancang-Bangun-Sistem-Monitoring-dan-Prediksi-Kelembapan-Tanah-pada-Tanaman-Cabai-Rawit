# Arsitektur Telegram Phase 06

Sejak Phase 07A, status live dan threshold bot memakai tiga parameter aktif. Event lux lama tersimpan sebagai riwayat. Episode cahaya ditutup sebagai PARAMETER_RETIRED tanpa pesan recovery baru.

```mermaid
flowchart LR
  S[Virtual ESP32] --> API[FastAPI dan service PlantIQ]
  WEB[Website] --> API
  API --> DB[(SQLite per mode)]
  DB --> W[Worker Telegram]
  W -->|sendMessage| TG[Telegram Bot API]
  TG -->|getUpdates| W
  W -->|Authorization binding dan aksi| API
```

Panah dari worker ke API menunjukkan pemanggilan service Python dengan konteks pemilik, tanpa route internal publik. Bot tidak menghitung ulang threshold, forecast atau status recovery.

1. **Penghubungan.** Website mengirim bearer pemilik. Backend membuat kode one-time dan menyimpan digest, TTL serta mode. Bot menerima `/start` dari private chat. Dalam transaksi yang sama, backend memeriksa identitas Telegram, pemilik masih aktif, keunikan binding, lalu menandai kode terpakai dan menyimpan binding. Website polling status.
2. **Perintah.** Poller menerima update tepercaya dari Bot API. Receipt unik per bot dan update serta transaksi yang sama mencegah replay mutasi. Chat grup tidak mendapat data pribadi. Callback sensitif terikat pada binding, ID tanaman, aksi dan expiry dua menit. Respons dikirim setelah commit.
3. **Siram.** Tombol konfirmasi memanggil service siram Phase 05. `recorded_via` mencatat TELEGRAM, dan `source` tetap SIMULASI/REAL. Hanya sampel serta forecast terkait yang baru dan memenuhi aturan existing dapat menyelesaikan pending.
4. **Delivery.** Event Phase 05 masuk outbox existing. Saat pembuatan event, backend membuat dispatch Telegram hanya jika binding aktif dan event lewat activation cutoff. Worker mengklaim transaksi atomik, memeriksa ulang pemilik, binding, mode, izin dan preferensi, lalu melakukan HTTP di luar transaksi.

Migrasi 0004 menambah binding, kode, receipt, aksi, metadata dispatch dan state komunikasi perangkat. Outbox Phase 05 dipertahankan. Status `telegram_dispatches` adalah sumber status Telegram. Baris history Phase 05 yang belum terikat dispatch tetap inert. Test-message adalah dispatch tanpa event sensor, dan tidak mengubah status tanaman.

## Delivery dan kegagalan

- `PENDING/RETRY → CLAIMED → DELIVERED` memerlukan respons sukses. Remote message ID disimpan. Marker `mock/live` dipertahankan. Mock tidak pernah dilaporkan sebagai pengiriman Telegram live.
- Gagal koneksi sebelum pengiriman, 429 dan kegagalan Telegram sementara yang eksplisit mendapat backoff 2ⁿ detik dan batas percobaan. Pada 429, tunggu sekurangnya `retry_after`; instruksi di luar jendela retry hariannya menjadi terminal. Token salah dan chat ditolak menjadi `FAILED`.
- Timeout atau response lost setelah request mungkin diterima, termasuk crash dengan lease yang kedaluwarsa, menghasilkan `UNCERTAIN` tanpa retry otomatis.
- Unlink dan disable membatalkan antrean yang belum dikirim. Worker memeriksa ulang penerima sebelum jaringan. Request yang sudah berada dalam penerbangan tidak dapat ditarik. Layanan eksternal tidak menjamin exactly-once.
- Aktivasi dicatat saat preferensi master dan izin sumber menjadi sah. Event baru saja yang memenuhi eligibility. Relink memulai opt-in baru dan tidak meneruskan backlog binding sebelumnya. Mode SIMULATION memerlukan izin server dan binding. Semua pesan data tersebut membawa label SIMULASI.
- CLI menjalankan polling dan delivery pada thread terpisah. Lock lokal per token dan konflik Telegram mencegah polling ganda. Worker tidak menghapus webhook. Koneksi Telegram tidak ada pada transaksi ingestion.

[Dokumentasi metode Telegram Bot API](https://core.telegram.org/bots/api) · [Klasifikasi exception HTTPX](https://www.python-httpx.org/exceptions/)
