# Kontrak API dan database PlantIQ

Phase 08A menetapkan DHT22/AM2302 untuk suhu dan RH. Field, satuan dan skema 0006 tetap sama. `VALID` memerlukan tiga pengukuran aktif yang finite. Saat sensor gagal, gunakan `INVALID` dan `null` untuk parameter yang tidak tersedia. Rekaman tetap ada di riwayat, tidak menjadi input prediksi atau bukti pemulihan. API memisahkan pembacaan terbaru dari pembacaan valid terakhir.

Phase 07A menerima ingest tanpa `light_lux`. Input lux lama yang finite dan nonnegatif tetap diterima sebagai arsip, dan respons reading lama tetap memuat nilainya. Penyimpanan baru tanpa lux menghasilkan NULL. Threshold legacy diterima untuk kompatibilitas lalu diabaikan, dengan status cahaya DISABLED. CSV aktif dari website dan Android hanya memuat tiga parameter. [Migrasi dua sensor](TWO_SENSOR_MIGRATION.md)

## Android Phase 07

Rute di bawah memakai awalan `/api/v1` dan bearer sesi akun. Skema `0005` menambahkan instalasi, status baca, provenance siram dan ledger push.

| Method dan rute | Kontrak |
| --- | --- |
| POST `/mobile/installations/register` | UUID `installation_id`, `push_token`, `enabled`, `simulation_opt_in`. Registrasi terikat pada sesi. Token aktif akun lain menghasilkan 409. |
| GET/PATCH/DELETE `/mobile/installations/{installation_id}` | Baca atau ubah preferensi instalasi pemilik, atau cabut instalasi. PATCH menerima dua boolean, DELETE idempotent. Token dan identitas penerima dihilangkan dari respons. |
| GET `/mobile/notifications` | Riwayat milik akun dengan `limit`/`offset`, `has_more` dan `unread`. Status `read` dan `active` terpisah. |
| GET `/mobile/notifications/{event_id}` | Detail event milik akun untuk navigasi native. ID tidak tersedia menghasilkan 404. |
| PATCH `/mobile/notifications/{event_id}/read` | Tandai dibaca secara idempotent, kembalikan detail terkini. |
| POST `/mobile/notifications/read-all` | Tandai semua event akun dibaca, HTTP 204. |
| POST `/mobile/plants/{plant_id}/watering` | Schema `WateringInput`, 201 untuk catatan baru dan 200 untuk replay. `recorded_via` bernilai `ANDROID` pada hasil dan riwayat bersama. |

Data keputusan, perangkat, threshold, prediksi dan akun Telegram memakai rute yang sudah ada. Route status in-app tidak mengubah status episode atau riwayat penyiraman.

## Telegram Phase 06

Semua endpoint di bawah `/api/v1/telegram` memakai bearer dan membatasi resource ke akun sesi. Telegram long polling memanggil service internal dalam proses worker. Tidak ada URL webhook atau rute publik untuk memasukkan update sintetis.

| Method dan path | Respons atau body |
|---|---|
| GET `/status` | Konfigurasi fitur/transport, status pairing/binding, username bila tersedia, preferensi, dan hasil delivery terpisah. Chat ID tidak dikembalikan. |
| POST `/link/request` | 201 dengan `code`, `expires_at` UTC, dan `deep_link` jika username bot live dikonfigurasi. Respons `no-store`. Maksimal lima permintaan per menit per akun. |
| DELETE `/link/request` | 204 membatalkan kode yang masih aktif. |
| DELETE `/binding` | 204 mencabut binding dan antrean yang belum dikirim. |
| PATCH `/preferences` | Boolean opsional `notifications_enabled` dan `simulation_opt_in`. Wajib setidaknya satu. Mengembalikan status setelah perubahan. |
| POST `/test-message` | 202 antrean uji milik binding akun. Tidak menerima body atau target. Satu uji per menit per akun. Live mensyaratkan chat cocok dengan ID uji lokal. |
| GET `/deliveries` | Riwayat akun dengan `limit`, `offset`, `has_more`, dan marker `mock/live`. |

401 untuk sesi tidak sah, 409 untuk binding/konfigurasi yang belum tersedia atau bertentangan, 422 untuk input tidak valid, dan 429 dengan `Retry-After` untuk limiter. Hasil 202 belum membuktikan pengiriman; status terminal terlihat melalui `/deliveries`. API penyiraman menambah `recorded_via` dengan nilai WEB atau TELEGRAM. `source` tetap SIMULASI atau REAL. [Arsitektur worker dan kebijakan cutoff](TELEGRAM_ARCHITECTURE.md)

## Prediksi, verifikasi dan notifikasi Phase 05

Semua path berikut berada di bawah `/api/v1/plants/{plant_id}` dan memerlukan bearer pemilik. GET memakai `limit` 1–100 (default 20), `offset` ≥0, dan envelope `items, limit, offset, has_more`. GET tidak mengubah database.

| Operasi | Respons |
|---|---|
| GET `/predictions` | Riwayat prediksi, source, prediksi terkait sampel terpilih, status ketersediaan dan rekomendasi saat ini. Query `device_id` opsional tervalidasi. |
| GET `/watering` | Riwayat serta `pending` nullable untuk verifikasi yang masih menunggu. |
| POST `/watering` | 201 pada pembuatan, 200 pada pengulangan identik. Body `idempotency_key` wajib (8–128 karakter), `occurred_at` dengan zona, `volume_ml` positif sampai 10.000 dan `note` maksimum 200 karakter bersifat opsional. |
| GET `/notifications` | Riwayat event, `active_alerts`, preferensi dan `delivery_available: false`. |
| PUT `/notifications/preferences` | Menyimpan boolean `telegram_enabled` dan `android_push_enabled` untuk rencana pengiriman. Keduanya default true untuk perencanaan outbox. Evaluasi alert tetap independen. |

Prediksi menyertakan `source_reading_id`, `model_provider`, `provider_version`, `forecast_horizon_minutes: 30`, waktu sumber, target dan generate (UTC), `prediction_status`, angka nullable dan alasan. Rekomendasi memuat `status`, teks, alasan, nilai saat ini, ambang, timestamp/sumber pembacaan, dan `config_version`. Status `UNAVAILABLE` pada feed berarti angka historis yang mungkin masih berada di objek `prediction` tidak boleh ditampilkan sebagai forecast saat ini. REAL memakai provider unavailable sampai model tersedia. `latest` Phase 04 tetap kompatibel.

Satu log `PENDING` per tanaman. Jika `occurred_at` tidak dikirim, gunakan waktu pencatatan. Tolak waktu mendatang. `verification_after` adalah waktu pencatatan server, sehingga pengukuran dan penerimaan baru sama-sama harus melewati log. Gunakan forecast 30 menit yang berasal dari reading tersebut dan threshold terbaru. Hasil tersimpan sebagai `VERIFIED_RECOVERED` atau `VERIFIED_STILL_LOW` dengan reading ID, prediction ID dan waktu verifikasi. Body berbeda untuk key lama mendapat 409 `WATERING_KEY_CONFLICT`; log baru saat pending mendapat 409 `WATERING_PENDING`. 401, 404, dan 422 mengikuti envelope Phase 01.

Notifikasi menyimpan event severity, parameter, nilai, versi dan snapshot threshold. Episode aktif dipisahkan dari riwayat. Perubahan konfigurasi lingkungan dapat menyelesaikan episode dengan `CONFIGURATION_DISABLED` atau `CONFIGURATION_CHANGED`. GET tidak menyelesaikan alert. Outbox internal unik per event, channel, penerima. Baris `PENDING` Phase 05 belum dijadwalkan dan berlabel `SIMULATION_ONLY` atau `UNBOUND_REAL`. Tidak ada endpoint outbound atau proses transport. Menonaktifkan preferensi menekan rencana yang belum terkirim.

## Pengaturan Phase 04

| Method | Path | Perilaku |
|---|---|---|
| GET | `/api/v1/plants/{plant_id}/thresholds` | Baca konfigurasi milik pengguna. Tidak ada write. |
| PUT | `/api/v1/plants/{plant_id}/thresholds` | Ganti seluruh sepuluh field konfigurasi dalam satu transaksi. Wajib `expected_version`. |
| POST | `/api/v1/plants/{plant_id}/thresholds/reset` | Kembalikan default. Body hanya `{"expected_version": n}`. |

Ketiganya mengembalikan HTTP 200 dengan `plant_id`, seluruh field konfigurasi, `config_version`, `created_at`, dan `updated_at` UTC. Pengguna wajib mengirim bearer. Request tanpa sesi mendapat 401, akses lintas akun 404, dan payload invalid 422 dengan field yang diizinkan pada `error.details`. Penulisan pada tanaman nonaktif ditolak. Versi kedaluwarsa menghasilkan 409 kode `THRESHOLD_VERSION_CONFLICT`. Versi awal 1 dan naik ketika nilai berubah. No-op dengan versi benar mempertahankan versi dan timestamp. No-op dari versi lama tetap mendapat 409.

| Field | Default | Validasi |
|---|---|---|
| `soil_min_pct` | 30 | Integer 1–99 |
| `temperature_min_c`, `temperature_max_c`, `temperature_enabled` | 20, 35, true | −20–80 °C, kelipatan 0,1 |
| `humidity_min_pct`, `humidity_max_pct`, `humidity_enabled` | 50, 85, true | 0–100% RH, kelipatan 0,1 |

Rentang finite dengan `min < max` tetap wajib saat toggle nonaktif. Toggle hanya menerima JSON boolean. Null, string numerik, field tambahan, versi buatan klien dan body parsial ditolak. Default mengacu pada prototype simulasi. Migrasi `0002` mengisi satu konfigurasi per tanaman di database instance masing-masing.

`GET /api/v1/plants/{plant_id}/latest` menambah `threshold_config_version` dan `threshold_status`. Status per `soil`, `temperature`, `humidity`, `light` berisi `value`, `minimum`, `status`, serta `maximum` dan `enabled` untuk lingkungan. Tanah memakai `AT_OR_BELOW_THRESHOLD` saat nilai ≤ batas dan `ABOVE_THRESHOLD` saat lebih besar. Lingkungan memakai `BELOW_MINIMUM`, `WITHIN_RANGE` (inklusif), `ABOVE_MAXIMUM`, atau `DISABLED`. Status aktif hanya memakai sampel valid dan fresh dari perangkat online yang juga merupakan latest received. Jika syarat itu tidak terpenuhi, nilai evaluasi null dan status `UNKNOWN` (atau `DISABLED`). `latest_valid` serta freshness tetap tersedia untuk data terakhir. Tiap entri `devices` menambah `last_valid_at` untuk pengukuran valid pada kombinasi tanaman/perangkat. Aksi threshold tidak menulis telemetri.

Website menggunakan PATCH tanaman dan perangkat yang sudah ada untuk perubahan nama. Pembaruan nama perangkat dari web hanya mengirim `device_name`.

## Pembacaan website Phase 03

`GET /api/v1/monitoring/context` memerlukan bearer pengguna. Contoh respons development adalah `{"mode":"SIMULATION","source":"SIMULASI","poll_interval_seconds":7}`. Instance REAL mengirim `REAL` untuk kedua field sumber. Interval adalah konfigurasi server dalam detik.

`GET /api/v1/plants/{plant_id}/latest` dan `GET /api/v1/plants/{plant_id}/readings` menerima query opsional `device_id` berupa ID numerik inventaris pengguna. ID perangkat pada payload pengukuran adalah string identifier. Query memvalidasi pemilik dan hubungan perangkat dengan tanaman. Salah hubungan atau pemilik menghasilkan 404, ID yang gagal validasi menghasilkan 422. Tanpa filter perangkat, perilaku agregat Phase 01 tetap berlaku.

Web memakai login/me/logout dan daftar plants/devices yang sudah ada. Ekspor meminta ulang history dengan bearer, filter, limit dan offset halaman aktif, maksimal 15 baris. Format CSV adalah UTF-8 BOM, CRLF dan header `timestamp,device_id,soil_adc,soil_moisture_pct,temperature_c,humidity_pct,quality,source`. Nilai null menjadi sel kosong, angka tetap numerik, timestamp tetap UTC, petik ganda dalam teks digandakan, teks berpotensi formula mendapat awalan apostrof. Sumber diambil per reading. File tidak dibuat jika permintaan gagal.

## Rute aktif

| Method/path | Autentikasi | Hasil sukses |
|---|---|---|
| GET /health | Publik | 200 dengan payload kompatibel `{"project":"PlantIQ","status":"ok","phase":"00","mode":"foundation"}` |
| GET /docs, GET /openapi.json | Publik | 200, Swagger UI dan OpenAPI JSON |
| POST /api/v1/auth/login | Publik, rate limit | 200, `access_token`, `token_type=bearer`, `expires_at` |
| GET /api/v1/auth/me | Bearer | 200, id, username, display_name, is_active dan timestamp akun |
| POST /api/v1/auth/logout | Bearer | 204, sesi yang dipakai dicabut |
| GET /api/v1/plants | Bearer | 200, daftar tanaman akun termasuk yang nonaktif |
| POST /api/v1/plants | Bearer | 201, satu tanaman milik akun |
| GET/PATCH /api/v1/plants/{plant_id} | Bearer, pemilik | 200, detail atau update tanaman |
| DELETE /api/v1/plants/{plant_id} | Bearer, pemilik | 204, nonaktifkan tanaman dan credential perangkat terkait |
| GET /api/v1/devices | Bearer | 200, daftar perangkat akun |
| POST /api/v1/devices | Bearer, pemilik tanaman | 201, perangkat dengan token sekali tampil |
| GET/PATCH /api/v1/devices/{device_id} | Bearer, pemilik | 200, detail atau update perangkat |
| POST /api/v1/devices/{device_id}/rotate-credential | Bearer, pemilik | 200, perangkat dan token baru |
| POST /api/v1/devices/{device_id}/deactivate atau DELETE /api/v1/devices/{device_id} | Bearer, pemilik | 204, cabut credential perangkat dan tandai nonaktif |
| GET /api/v1/telemetry/capabilities | X-Device-Token | 200, preflight mode dan identitas perangkat (Phase 02) |
| POST /api/v1/readings | X-Device-Token | 201 untuk sampel baru, 200 untuk replay identik |
| GET /api/v1/plants/{plant_id}/latest | Bearer, pemilik | 200, sampel dan status terbaru |
| GET /api/v1/plants/{plant_id}/readings | Bearer, pemilik | 200, halaman riwayat pengukuran |
| GET /api/v1/plants/{plant_id}/readings/statistics | Bearer, pemilik | 200, jumlah pembacaan VALID, minimum, maksimum, dan rata-rata ketiga parameter aktif |

ID pada URL tanaman/perangkat adalah integer internal. Dalam payload telemetry, `device_id` adalah string `device_identifier` yang terdaftar. `Authorization: Bearer <token>` berlaku untuk resource pengguna. Credential pengirim harus dikirim melalui `X-Device-Token`. Akun lain menerima 404 untuk resource milik akun berbeda.

### Login, tanaman, dan perangkat

- Login menerima `username` dan `password`. Username 3–64 karakter ASCII berupa huruf/angka di awal, lalu huruf, angka, titik, garis bawah, atau tanda hubung. Username disimpan lowercase. Login ditakar per username dan alamat koneksi. Sesi default 3.600 detik dengan konfigurasi `TOKEN_EXPIRY` dalam satuan detik.
- POST tanaman menerima `name`, `species` (default `Cabai Rawit`) dan `description` opsional. PATCH menerima perubahan field tersebut. Respons menambahkan `id`, `owner_id`, `is_active`, `created_at` dan `updated_at`. Tanaman nonaktif tetap dapat dibaca beserta sampel historis.
- POST perangkat menerima `plant_id`, `device_identifier`, `device_name` dan `device_kind` (`VIRTUAL` atau `PHYSICAL`). PATCH menerima `device_name` atau pemindahan `plant_id` ke tanaman aktif lain dalam akun yang sama. Status komunikasi asosiasi baru menunggu laporan baru. Respons metadata memuat `id`, `owner_id`, `is_active`, `last_seen_at`, `created_at` dan `updated_at`. Hanya create dan rotate mengembalikan `device_token`, dengan `Cache-Control: no-store`. Token lama langsung ditolak setelah rotate/deactivate.

### Ingest dan provenance

Sebelum POST telemetry, Virtual ESP32 memanggil GET `/api/v1/telemetry/capabilities`. Response SIMULATION berbentuk `{"mode":"SIMULATION","source":"SIMULASI","device_identifier":"sim-001","device_kind":"VIRTUAL"}`. Perangkat REAL yang terotorisasi mendapat mode/source REAL dan kind PHYSICAL. Endpoint memakai verifikasi perangkat aktif yang sama dengan ingest, termasuk status plant dan akun. Credential invalid atau dicabut mendapat 401, dan mode perangkat yang tidak sesuai mendapat 403. Response sukses memakai `Cache-Control: no-store` dan tidak memperbarui `last_seen_at`. Simulator berhenti jika mode, source, kind atau identifier tidak sesuai. Payload `/health` tetap kompatibel.

Contoh berikut adalah fixture SIMULASI. Gunakan waktu pengambilan aktual saat menguji freshness.

```json
{
  "sample_id": "sim-001:session-01:42",
  "device_id": "sim-001",
  "timestamp": "2026-12-30T01:00:00+07:00",
  "soil_adc": 1500,
  "soil_moisture_pct": 35,
  "temperature_c": 31.2,
  "humidity_pct": 65,
  "quality": "VALID",
  "source": "SIMULASI",
  "calibration_version": "fixture-v1",
  "session_id": "session-01",
  "scenario_id": "normal"
}
```

- `APP_MODE=SIMULATION` memakai instance dengan storage simulasi, jenis perangkat VIRTUAL, serta source API SIMULASI. `APP_MODE=REAL` memakai storage REAL dan jenis PHYSICAL. Mode terikat ke DB saat migrasi. Server memverifikasi credential, identitas perangkat yang diklaim dan source opsional. Server menambahkan `id`, `plant_id`, `source`, `received_at` dan `created_at`.
- `sample_id` maksimum 128 karakter, identifier perangkat/kalibrasi/sesi/skenario maksimum 64. Gunakan ASCII alfanumerik sebagai karakter pertama dan alfanumerik, titik, garis bawah, garis hubung atau titik dua selanjutnya. Sesi dan skenario khusus SIMULASI.
- Tiga field pengukuran aktif harus dikirim. Indeks kelembapan tanah dan RH 0–100, suhu −40 hingga 125 °C sebagai batas input sensor, lux finite dan ≥0, ADC 12-bit integer 0–4095. Angka harus finite, dengan tipe JSON numerik. `VALID` mengharuskan tiga nilai tersedia dan, untuk REAL, raw ADC beserta versi kalibrasi. `INVALID` terstruktur disimpan untuk diagnosis, termasuk `null` untuk nilai yang tidak tersedia. Payload di luar kontrak ditolak 422. `null` dan nol tetap berbeda.
- Timestamp ISO 8601/RFC 3339 memakai zona eksplisit dan detik dengan hingga enam angka pecahan. Backend mencatat UTC. Toleransi ke depan 120 detik. Pembacaan lama bisa diterima sebagai backlog dan dihitung umurnya dari waktu pengambilan.
- Database memastikan kombinasi perangkat internal dan sample ID unik. Payload terkanonisasi menyamakan timestamp UTC, format label dan angka numerik ekuivalen. Ulangan identik mengembalikan record dan status 200 tanpa mengubah plant, pengukuran, atau `received_at` asli. Isi berbeda mendapat 409 `SAMPLE_CONFLICT`. Retry setelah timeout memakai sample ID, waktu dan payload yang sama. Gunakan backoff/jitter terbatas untuk gangguan sementara.

### Monitoring

`latest` mengembalikan `latest_received` menurut waktu penerimaan, `latest_valid` menurut measurement time, `latest_received_state`, `latest_valid_state`, `stale_after_seconds` dan daftar `devices`. Reading state memuat `quality`, `age_seconds` dan `freshness` (NO_DATA, FRESH atau STALE). Device state memuat `device_id`, `last_seen_at` dan status NEVER_SEEN, ONLINE, OFFLINE atau INACTIVE. Waktu komunikasi dapat diperbarui oleh ingest terstruktur yang diterima atau replay identik. Freshness tetap memakai timestamp pengukuran. Data kosong menghasilkan pembacaan dan umur `null`. Default stale/offline adalah ketika umur melebihi 600 detik.

History menerima `limit` 1–100 (default 20), `offset` 0–1.000.000 (default 0), serta `start` dan `end` inklusif dengan zona. Urutan adalah timestamp pengukuran menurun kemudian id menurun. Hasil berbentuk `{"items":[],"limit":20,"offset":0,"has_more":false}` bila kosong. Gunakan `has_more` untuk halaman lanjutan. Offset pagination dapat bergeser jika sampel baru masuk. Gunakan batas `end` tetap bila menelusuri rentang historis.

### Error dan batas

Error domain berbentuk `{"error":{"code":"...","message":"...","request_id":"..."}}`. Validasi dapat menambahkan `details` berisi `field` dan `issue`, tanpa nilai input. Status yang digunakan meliputi 400 (request rusak), 401 (autentikasi gagal), 403 (identitas/mode), 404 (resource), 409 (konflik), 413 (body lebih dari 16 KiB), 422 (validasi), 429 (rate limit dengan `Retry-After`), dan 500 (kegagalan internal). Jangan menaruh token di URL. CORS dibatasi ke origin eksplisit yang dikonfigurasi.

## Rute dan entitas fase mendatang

| Phase | Rute dan kontrak rencana |
|---|---|
| 03 | GET /api/v1/plants/{id}/export.csv, filter sesuai history, UTC, satuan, source dan quality |
| 12 | Provider Random Forest REAL pada kontrak prediction existing |
| 06 | POST /api/v1/telegram/link untuk pairing, endpoint webhook bila dipakai |
| 07 | POST/DELETE /api/v1/push-tokens sesuai scope instalasi |

Provider Phase 05 memakai SIMULASI dan mengganti provider untuk REAL setelah model layak pada Phase 12. Threshold tanah integer 1–99 dan alert pada `current <= threshold`. Batas min/max lingkungan inklusif, finite, min < max, dengan toggle independen. Status tanah memakai NORMAL, EARLY_WARNING, LOW_MOISTURE, WAITING_VERIFICATION, RECOVERED dan UNKNOWN dengan alasan seperti STALE. Verifikasi memerlukan pembacaan baru valid setelah waktu siram dan forecast valid dari reading yang sama. Keduanya harus lebih besar dari threshold terbaru. Simpan transisi dan outbox secara atomik pada Phase 05.

Phase 01 menyimpan akun, sesi login, limiter, tanaman, perangkat, dan sensor readings. Phase 04 menyimpan threshold dalam `threshold_settings`. Migrasi SQL berversi dan checksum serta metadata identitas mode dikelola melalui CLI. Rencana tabel untuk prediksi, watering, notifikasi, outbox, link Telegram dan token push mengikuti phase yang bersangkutan. [Spesifikasi](FINAL_SPEC.md) · [Acceptance](ACCEPTANCE.md)
