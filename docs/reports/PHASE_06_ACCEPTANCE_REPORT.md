# PlantIQ Phase 06 — Telegram Bot Integration

## 1. Final Status

**IMPLEMENTED — LIVE TELEGRAM ACCEPTANCE PENDING.** Pemeriksaan lokal memakai akun dan storage uji dengan transport mock. Environment lokal tidak memiliki token bot maupun chat uji dan belum ada otorisasi ke chat live. Bukti Bot API aktual ditandai BLOCKED. Phase 07 belum dimulai.

## 2. Implementation Summary

Pairing satu kali, status binding, perintah Telegram, konfirmasi siram/preferensi/unlink, notifikasi event dan status perangkat, worker delivery dengan retry dan lease, serta kontrol Telegram pada website.

## 3. Architecture

Virtual ESP32 mengirim ke FastAPI. Phase 05 tetap mengevaluasi prediksi, threshold, alert dan verifikasi. Worker memanggil service dengan konteks pemilik dan menyalurkan event outbox. Intake long polling dan delivery berjalan terpisah dalam worker. [Diagram dan kebijakan](../TELEGRAM_ARCHITECTURE.md)

## 4. Database

Migrasi `0004_telegram.sql` menambah binding, kode pairing, receipt update, callback, dispatch Telegram per baris outbox, dan state perangkat. `watering_logs.recorded_via` ditambahkan dengan default WEB. Lifecycle dan provenance Phase 05 tetap tersedia. Migrasi fresh, upgrade 0003, dan rerun lulus pada SQLite sementara. Record fixture sebelum/sesudah cocok. Database development belum dimigrasikan.

## 5. Telegram Bot

`/start`, `/help`, `/status`, `/prediksi`, `/rekomendasi`, `/threshold`, `/siram`, `/riwayat`, `/dashboard`, `/notifikasi`, dan `/unlink`. Pairing privat, callback bertenggat, satu binding aktif dan master opt-in. Staging delivery hanya untuk event setelah aktivasi binding. Baris rencana Phase 05 tetap tersimpan tanpa dispatch. Transport mock menggunakan inbox sintetis tanpa jaringan.

## 6. Website

Menu Telegram existing menampilkan keterhubungan, pairing/cancel/expiry, preferensi, uji, delivery dan unlink. Browser diuji pada 1440×900, 768×1024, 390×844 dan 360×800. Konten percakapan demo di prototype diganti dengan status dan instruksi chat nyata. Sidebar, panel telepon, kartu dan tipografi dipertahankan. [Perbandingan screenshot](../evidence/phase06/comparison.png) · [Dialog dan status](../evidence/phase06/workflow.png)

## 7. Acceptance Test Summary

| Grup | PASS | FAIL | BLOCKED | NOT RUN |
|---|---:|---:|---:|---:|
| A — Integritas | 5 | 0 | 0 | 0 |
| B — Konfigurasi dan runtime | 10 | 0 | 0 | 0 |
| C — Pairing | 16 | 0 | 0 | 0 |
| D — Perintah | 25 | 0 | 0 | 0 |
| E — Notification engine | 21 | 0 | 0 | 0 |
| F — Penyiraman | 21 | 0 | 0 | 0 |
| G — Delivery | 21 | 0 | 1 | 0 |
| H — Database/API/security | 18 | 0 | 0 | 0 |
| I — Website | 22 | 0 | 0 | 0 |
| J — Isolasi simulasi | 10 | 0 | 0 | 0 |
| K — Regresi | 14 | 0 | 0 | 0 |
| L — Telegram live | 0 | 0 | 18 | 0 |
| **Total** | **183** | **0** | **19** | **0** |

06-G05 terblokir untuk bukti live. Adapter dengan respons Bot API yang disuntikkan ke HTTPX menyimpan ID pesan dalam SQLite sementara. Hasil tersebut tidak menjadi bukti live. Total tes otomatis akhir **109 lulus** (95 unittest Python, 9 Node, 5 Chrome). Status tabel di atas menghitung kriteria acceptance.

## 8. Previous Phase Regression

PASS untuk foundation, Phase 01 autentikasi/migrasi/telemetri, Phase 02 CLI dan fault recovery, Phase 03 web/CSV/sesi, Phase 04 threshold dan concurrency, dan Phase 05 prediksi/penyiraman/outbox. Preflight mengungkap ketergantungan fixture expiry Phase 03 pada token pemilik yang dibuat sebelum Chrome siap. Fixture akhir memakai sampel respons ingest dan menunggu sesi browser sungguh kedaluwarsa. Migrasi dan daftar path dalam tes lama diselaraskan ke 0004.

## 9. Prototype Integrity

| File | SHA-256 sebelum | SHA-256 sesudah | Hasil |
|---|---|---|---|
| PlantIQ_Obsidian_Champagne(2).html | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` | `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0` | MATCH |
| PlantIQ_APK_Prototype(2).html | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` | `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` | MATCH |

Manifest cocok dengan `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d`. Database development cocok dengan `1575e79fc988fdc80fa54525daca649f5814958f8f49ea9225a1012f7f639ef6`.

## 10. Security Audit

Digest pairing, expiry, single-use, IDOR, validasi private chat dan callback, limiter, mode, recheck binding, uncertainty policy, dan plain text diuji. URL bot dan pairing tidak dicetak. API tidak mengembalikan raw chat ID atau token bot. Bukti pairing dirender ulang dengan field kode ditutupi sebelum screenshot. `pip check` lulus. HTTPX sudah dipakai oleh simulator dan tes; kini dideklarasikan sebagai dependency runtime backend. Workspace tidak memiliki `.git`; audit dilakukan pada file lokal. Tidak ada commit, push atau deploy.

## 11. Runtime Evidence

Chrome 159 memakai Uvicorn loopback, SQLite disposable, user fixture, Virtual ESP32, dan worker mock. HTTP pairing 201, test 202, pembatalan/unlink 204, dan GET status/history 200 dicocokkan dengan hasil UI. Profils normal, drying, early, low, recovery dan still-low memicu state yang sesuai. Offline dan online menghasilkan event setelah deadline. Network failure sementara diuji dengan RETRY lalu terkirim mock. Test chat yang gagal menampilkan terminal failure di website. Restart mempertahankan status akun, preferensi, history dan satu event post-activation yang masih pending, lalu worker memprosesnya sekali. Akun kedua tidak melihat data ataupun delivery akun pertama.

| Bukti delivery | Observasi |
|---|---|
| Event historis sebelum pairing | Tidak ada dispatch eligible atas warning historis |
| Sementara/rate limit | RETRY, backoff terbatas dan `Retry-After` diuji |
| Koneksi diblokir | FAILED dengan kode error yang disanitasi |
| Timeout ambigu/lease kedaluwarsa | UNCERTAIN, nol pengiriman ulang |
| Restart | History mock memuat DELIVERED, FAILED dan PENDING; pending diproses setelah server hidup kembali |
| Telegram live | BLOCKED. Tidak ada pesan dikirim ke Telegram atau pihak ketiga |

## 12. Files Changed

Backend menambah migrasi 0004 dan `telegram_accounts.py`, `telegram_bot.py`, `telegram_delivery.py`, `telegram_models.py`, `telegram_schemas.py`, `telegram_transport.py`, `telegram_worker.py`, dan `connectivity.py`. Mengubah konfigurasi, CLI, app lifecycle, router, model/schema keputusan, service keputusan serta deklarasi HTTPX. Website menambah `assets/js/telegram.js` dengan perubahan HTML, CSS, API client, app lifecycle dan riwayat siram. Tes utama `tests/test_phase06_telegram.py` dan `apps/web/tests/browser_phase06.py` ditambah perubahan fixture regresi. Dokumentasi setup, arsitektur, kontrak, strategi, UI, security, acceptance, roadmap, riwayat perubahan serta screenshot disertakan.

## 13. How to Run

Dari root PowerShell, set `PYTHONPATH=apps/backend` dan environment mode/database yang diinginkan. Gunakan interpreter venv.

```powershell
.\.venv\Scripts\python.exe -m pip install -r apps/backend/requirements-dev.txt
.\.venv\Scripts\python.exe -m plantiq_api.manage migrate
.\.venv\Scripts\python.exe -m plantiq_api.manage serve
# Terminal kedua, setelah konfigurasi bot yang sama
.\.venv\Scripts\python.exe -m plantiq_api.manage telegram
# Test
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
node --test apps/web/tests/logic.test.js
.\.venv\Scripts\python.exe -B apps/web/tests/browser_phase06.py
```

[Setup PowerShell lengkap](../TELEGRAM_SETUP.md)

## 14. Manual Verification

Set token BotFather dan chat uji pribadi melalui environment lokal, lalu aktifkan live dan jalankan backend/worker. Hubungkan dari website, aktifkan preferensi dan izin SIMULASI, jalankan `/status` serta `/prediksi`, kemudian klik uji. Setelah penerimaan terkonfirmasi, uji warning, `/siram`, recovery, disable, dan unlink. [Langkah live terperinci](../TELEGRAM_SETUP.md#linking-dan-verifikasi-manual-live)

## 15. Known Issues and Limitations

Belum ada bukti jaringan Telegram. Test mock tidak membuktikan penerimaan chat. Bot memakai long polling dan worker lokal, tanpa webhook. Commit lokal tidak menjamin pengiriman remote persis sekali. Data simulasi membutuhkan dua opt-in, pada konfigurasi server dan binding. Rekam ulang bukti bila mode atau bot tujuan berubah.

## 16. Next Phase Recommendation

Selesaikan acceptance live Phase 06 dengan bot pribadi yang diotorisasi. Phase 07 — Native Android Development menunggu persetujuan berikutnya.

## Bukti per kriteria

| Kode | Bukti yang diperiksa |
|---|---|
| HASH / SCOPE | Validator, SHA-256 sebelum/sesudah, dokumen roadmap dan inspeksi perubahan lokal. |
| CONFIG / WORKER | Konfigurasi default, URL tervalidasi, guard token, kontrak long polling/webhook, lock lokal dan shutdown thread mock. |
| LINK / COMMAND | `TelegramTests` menguji pairing, status/perintah, kode hashed, replay, username, angka sensor, expiry, kelompok dan cross-mode. |
| ENGINE / WATER | `TelegramTests` dan regresi Phase 05 membuktikan batas, snapshot, kejadian lingkungan, dedup, callback siram, pending/recovery/still-low dan kepemilikan. |
| DELIVERY / TRANSPORT | `test_outbox_cutoff_retry_lease_permanent_and_uncertain_outcomes`, adapter `httpx.MockTransport`, dan tes gate sim/live. Lock SQLite/claim, retry, 429, timeout ambigu, chat forbidden, token invalid dan eligibility. |
| MIG / SECURITY | Migrasi fixture, FK/unique, storage hash, no-store, bearer, private chat, log tersanitasi, secret scan dan marker mock/live. |
| RUN / RESTART | `apps/web/tests/browser_phase06.py` dengan Uvicorn, CLI simulator, SQLite uji, worker mock, ledger dan restart. |
| BROWSER / VISUAL | Playwright Chrome, status jaringan dan pairing, dialog, preferensi, uji sukses/gagal dan empat viewport. |
| REG | 95 unittest termasuk 12 Phase 06, 9 Node, syntax check dan empat tes regresi Chrome Phase 03–05. |
| LIVE | Prasyarat external belum tersedia. Tidak ada pengiriman ke akun live. |

| ID | Kriteria | Status | Bukti |
|---|---|---|---|
| 06-A01 | Kedua prototype tersedia dengan SHA-256 yang sesuai. | PASS | HASH |
| 06-A02 | Hash prototype sebelum dan sesudah implementasi sama. | PASS | HASH |
| 06-A03 | Tidak ada perubahan manifest integritas tanpa izin. | PASS | HASH |
| 06-A04 | Roadmap software-first tetap utuh. | PASS | SCOPE |
| 06-A05 | Tidak ada implementasi Phase 07 atau hardware fisik. | PASS | SCOPE |
| 06-B01 | Backend berjalan ketika Telegram disabled. | PASS | REG |
| 06-B02 | Website berjalan tanpa token Telegram. | PASS | REG |
| 06-B03 | Missing token ditangani tanpa crash. | PASS | CONFIG |
| 06-B04 | Mock transport berfungsi tanpa internet atau bot token. | PASS | RUN |
| 06-B05 | Invalid configuration menghasilkan error yang jelas. | PASS | CONFIG |
| 06-B06 | Bot worker dapat startup dan shutdown secara graceful. | PASS | WORKER |
| 06-B07 | Polling dan webhook tidak berjalan secara bersamaan. | PASS | CONFIG |
| 06-B08 | Duplicate polling consumer ditangani dengan aman. | PASS | WORKER |
| 06-B09 | Token tidak muncul pada log, API response, atau frontend. | PASS | SECURITY |
| 06-B10 | Automated test tidak mengirim pesan Telegram sungguhan. | PASS | RUN |
| 06-C01 | Authenticated user dapat membuat pairing token. | PASS | LINK |
| 06-C02 | Unauthenticated request ditolak. | PASS | LINK |
| 06-C03 | Pairing token terikat dengan user dan mode yang benar. | PASS | LINK |
| 06-C04 | Pairing token valid menghasilkan account binding. | PASS | LINK |
| 06-C05 | Token invalid ditolak. | PASS | LINK |
| 06-C06 | Token expired ditolak. | PASS | LINK |
| 06-C07 | Token yang sudah dipakai tidak bisa digunakan ulang. | PASS | LINK |
| 06-C08 | Concurrent token redemption hanya berhasil satu kali. | PASS | LINK |
| 06-C09 | Cross-account binding takeover ditolak. | PASS | LINK |
| 06-C10 | Cancelled atau revoked token ditolak. | PASS | LINK |
| 06-C11 | Group chat tidak dapat melakukan private account linking. | PASS | LINK |
| 06-C12 | Linking state tersimpan setelah restart. | PASS | RESTART |
| 06-C13 | Unlink mencabut akses command pribadi. | PASS | LINK |
| 06-C14 | Re-link membutuhkan token baru. | PASS | RUN |
| 06-C15 | Telegram user ID dan chat ID tidak mengalami overflow. | PASS | LINK |
| 06-C16 | Perubahan username Telegram tidak merusak identitas binding. | PASS | LINK |
| 06-D01 | /start untuk pengguna belum terhubung berfungsi. | PASS | COMMAND |
| 06-D02 | /start dengan token valid berfungsi. /start dengan token invalid tidak mengubah binding. | PASS | LINK |
| 06-D03 | /start untuk akun terhubung menampilkan menu. | PASS | COMMAND |
| 06-D04 | /help menampilkan command yang tersedia. | PASS | COMMAND |
| 06-D05 | /status menampilkan data aktual dari backend. | PASS | COMMAND |
| 06-D06 | /status menangani empty data. | PASS | COMMAND |
| 06-D07 | /status menangani stale data dan offline device. | PASS | RUN |
| 06-D08 | /prediksi menampilkan prediction horizon yang benar. | PASS | COMMAND |
| 06-D09 | /prediksi menampilkan source SIMULASI. | PASS | COMMAND |
| 06-D10 | /prediksi menangani unavailable prediction. | PASS | COMMAND |
| 06-D11 | /rekomendasi konsisten dengan backend. | PASS | COMMAND |
| 06-D12 | /threshold menampilkan threshold terbaru. | PASS | COMMAND |
| 06-D13 | /threshold menunjukkan enabled/disabled state. | PASS | COMMAND |
| 06-D14 | /riwayat menampilkan riwayat milik pengguna. | PASS | WATER |
| 06-D15 | /dashboard menggunakan URL konfigurasi yang valid. | PASS | COMMAND |
| 06-D16 | /notifikasi membaca dan memperbarui preference backend. | PASS | COMMAND |
| 06-D17 | /unlink bekerja setelah konfirmasi. | PASS | WATER |
| 06-D18 | Unknown command ditangani tanpa crash. | PASS | COMMAND |
| 06-D19 | Seluruh inline buttons mengarah ke action yang sesuai. | PASS | COMMAND |
| 06-D20 | Unauthorized callback ditolak. | PASS | LINK |
| 06-D21 | Expired callback ditolak. | PASS | LINK |
| 06-D22 | Callback lama setelah unlink tidak dapat melakukan mutasi. | PASS | WATER |
| 06-D23 | User-controlled text tidak merusak message formatting. | PASS | COMMAND |
| 06-D24 | Data pribadi tidak tersedia melalui group chat. | PASS | LINK |
| 06-D25 | Duplicate Telegram update tidak menyebabkan mutasi ganda. | PASS | LINK |
| 06-E01 | NORMAL tidak memicu soil moisture warning. | PASS | RUN |
| 06-E02 | Current 34%, prediction 26%, threshold 30% menghasilkan EARLY_WARNING. | PASS | ENGINE |
| 06-E03 | Current 25%, threshold 30% menghasilkan LOW_MOISTURE. | PASS | ENGINE |
| 06-E04 | Current sama dengan threshold diproses sesuai rule Phase 05. | PASS | REG |
| 06-E05 | EARLY_WARNING berulang tidak menghasilkan spam. | PASS | ENGINE |
| 06-E06 | EARLY_WARNING menuju LOW_MOISTURE menghasilkan satu escalation yang sesuai. | PASS | RUN |
| 06-E07 | LOW_MOISTURE berulang tidak menghasilkan event duplikat. | PASS | ENGINE |
| 06-E08 | High temperature event menghasilkan notifikasi sesuai rule. | PASS | ENGINE |
| 06-E09 | Low temperature event menghasilkan notifikasi sesuai rule. | PASS | ENGINE |
| 06-E10 | High humidity event menghasilkan notifikasi sesuai rule. | PASS | ENGINE |
| 06-E11 | Low humidity event menghasilkan notifikasi sesuai rule. | PASS | ENGINE |
| 06-E12 | High light event menghasilkan notifikasi jika diaktifkan. | PASS | ENGINE |
| 06-E13 | Low light event menghasilkan notifikasi jika diaktifkan. | PASS | ENGINE |
| 06-E14 | Disabled threshold tidak memicu threshold notification. | PASS | ENGINE |
| 06-E15 | Environmental reading pada batas inklusif diproses benar. | PASS | REG |
| 06-E16 | Device offline menghasilkan satu event yang relevan. | PASS | RUN |
| 06-E17 | Device reconnect menghasilkan recovery sesuai policy. | PASS | RUN |
| 06-E18 | Perubahan threshold tidak menghasilkan klaim pemulihan kondisi fisik palsu. | PASS | ENGINE |
| 06-E19 | Out-of-order reading tidak mengulang alert historis. | PASS | REG |
| 06-E20 | Restart backend dan worker tidak menghasilkan duplicate event. | PASS | RESTART |
| 06-E21 | Episode baru setelah recovery dapat menghasilkan alert baru. | PASS | ENGINE |
| 06-F01 | /siram meminta konfirmasi. | PASS | WATER |
| 06-F02 | Cancel tidak membuat watering record. | PASS | WATER |
| 06-F03 | Confirm membuat watering log melalui backend service. | PASS | WATER |
| 06-F04 | Watering source tercatat sebagai TELEGRAM. | PASS | WATER |
| 06-F05 | Duplicate confirm hanya menghasilkan satu record. | PASS | WATER |
| 06-F06 | Watering log tidak mengubah sensor reading. | PASS | WATER |
| 06-F07 | Status PENDING verification ditampilkan. | PASS | WATER |
| 06-F08 | Alert tetap aktif selama verification pending. | PASS | WATER |
| 06-F09 | Fresh valid reading dengan kondisi yang memenuhi rule menghasilkan VERIFIED_RECOVERED. | PASS | RUN |
| 06-F10 | Reading masih rendah menghasilkan VERIFIED_STILL_LOW. | PASS | RUN |
| 06-F11 | Recovery event dikirim satu kali. | PASS | RUN |
| 06-F12 | Still-low verification tidak mengirim recovery palsu. | PASS | WATER |
| 06-F13 | Reading lama tidak menyelesaikan verification. | PASS | WATER |
| 06-F14 | Reading invalid tidak menyelesaikan verification. | PASS | WATER |
| 06-F15 | Reading dari plant lain tidak menyelesaikan verification. | PASS | WATER |
| 06-F16 | Stale reading tidak menyelesaikan verification. | PASS | REG |
| 06-F17 | Perubahan threshold saat pending tidak menjadi bukti recovery. | PASS | RUN |
| 06-F18 | Website dan Telegram menampilkan watering state yang sama. | PASS | RUN |
| 06-F19 | Watering log dari website tersedia melalui /riwayat. | PASS | WATER |
| 06-F20 | Watering log dari Telegram tersedia melalui website. | PASS | RUN |
| 06-F21 | Tidak ada perintah relay, pompa, atau watering automation. | PASS | SCOPE |
| 06-G01 | Notification event menghasilkan eligible Telegram delivery. | PASS | DELIVERY |
| 06-G02 | Outbox delivery mempunyai unique delivery key. | PASS | MIG |
| 06-G03 | Mock transport merekam expected message payload. | PASS | DELIVERY |
| 06-G04 | Mock result tidak dianggap sebagai live delivery. | PASS | DELIVERY |
| 06-G05 | Successful live response menyimpan message ID jika tersedia. | BLOCKED | LIVE |
| 06-G06 | Temporary API error menghasilkan bounded retry. | PASS | DELIVERY |
| 06-G07 | Rate limit menghormati retry policy dan Retry-After. | PASS | DELIVERY |
| 06-G08 | Permanent error menghasilkan terminal failure. | PASS | DELIVERY |
| 06-G09 | Invalid token tidak menyebabkan retry tanpa batas. | PASS | TRANSPORT |
| 06-G10 | Bot blocked by user ditangani dengan aman. | PASS | TRANSPORT |
| 06-G11 | Network timeout yang ambigu menggunakan uncertainty policy. | PASS | DELIVERY |
| 06-G12 | Concurrent workers tidak mengambil job yang sama secara tidak terkendali. | PASS | DELIVERY |
| 06-G13 | Worker restart tidak menghilangkan pending delivery. | PASS | RESTART |
| 06-G14 | Expired worker lease dapat dipulihkan secara aman. | PASS | DELIVERY |
| 06-G15 | Telegram unavailable tidak menggagalkan sensor ingestion. | PASS | RUN |
| 06-G16 | Telegram unavailable tidak menggagalkan prediction engine. | PASS | RUN |
| 06-G17 | Failure reason tersimpan tanpa secret leakage. | PASS | TRANSPORT |
| 06-G18 | Historical outbox Phase 05 tidak dikirim otomatis. | PASS | RUN |
| 06-G19 | Preference disabled menghentikan eligible delivery baru. | PASS | DELIVERY |
| 06-G20 | Binding revoked menghentikan pending/future delivery terkait. | PASS | DELIVERY |
| 06-G21 | Recipient tidak dapat diganti menggunakan arbitrary chat ID. | PASS | SECURITY |
| 06-G22 | Recipient binding diverifikasi kembali sebelum delivery. | PASS | DELIVERY |
| 06-H01 | Migration berhasil pada database kosong. | PASS | MIG |
| 06-H02 | Migration berhasil dari schema Phase 05. | PASS | MIG |
| 06-H03 | Existing data tetap utuh setelah migration. | PASS | MIG |
| 06-H04 | Telegram binding persisten setelah restart. | PASS | RESTART |
| 06-H05 | Notification preference persisten setelah restart. | PASS | RESTART |
| 06-H06 | Delivery history persisten setelah restart. | PASS | RESTART |
| 06-H07 | Pairing token tidak tersimpan plaintext. | PASS | LINK |
| 06-H08 | Unauthorized Telegram API endpoint ditolak. | PASS | LINK |
| 06-H09 | Cross-account access ditolak. | PASS | LINK |
| 06-H10 | Cross-plant access ditolak. | PASS | RUN |
| 06-H11 | Test notification endpoint tidak menerima target arbitrary. | PASS | SECURITY |
| 06-H12 | Pairing dan test-message rate limit berfungsi. | PASS | LINK |
| 06-H13 | Bot token tidak terekspos melalui API. | PASS | SECURITY |
| 06-H14 | Bot token tidak terdapat dalam tracked source files. | PASS | SECURITY |
| 06-H15 | Malformed Telegram update ditangani dengan aman. | PASS | LINK |
| 06-H16 | Concurrent business operations mempertahankan data consistency. | PASS | WATER |
| 06-H17 | API response dan contract lama tetap kompatibel. | PASS | REG |
| 06-H18 | Simulated dan real identities tidak tercampur. | PASS | LINK |
| 06-I01 | Menu Telegram Bot menampilkan connection state aktual. | PASS | BROWSER |
| 06-I02 | Hubungkan Telegram menghasilkan pairing request aktual. | PASS | BROWSER |
| 06-I03 | Pairing expiry ditampilkan secara akurat. | PASS | BROWSER |
| 06-I04 | Cancel pairing berfungsi. | PASS | BROWSER |
| 06-I05 | Website memperbarui state setelah binding berhasil. | PASS | BROWSER |
| 06-I06 | Reload halaman mempertahankan binding state. | PASS | BROWSER |
| 06-I07 | Logout/login ulang mempertahankan binding milik akun yang benar. | PASS | BROWSER |
| 06-I08 | Notification toggle tersimpan di backend. | PASS | BROWSER |
| 06-I09 | Disabled notification tidak menghapus active alert. | PASS | RUN |
| 06-I10 | Test-message action menjalankan request yang sesuai. | PASS | BROWSER |
| 06-I11 | Test-message failure ditampilkan secara jujur. | PASS | BROWSER |
| 06-I12 | Unlink membutuhkan konfirmasi. | PASS | BROWSER |
| 06-I13 | Unlink memperbarui UI berdasarkan hasil backend. | PASS | BROWSER |
| 06-I14 | Data akun yang berbeda tidak bocor antarsession. | PASS | RUN |
| 06-I15 | Network failure tidak memunculkan fake connected state. | PASS | BROWSER |
| 06-I16 | Loading dan error state berfungsi. | PASS | BROWSER |
| 06-I17 | Seluruh tombol Telegram yang diaktifkan berfungsi. | PASS | BROWSER |
| 06-I18 | Layout desktop tetap sesuai prototype. | PASS | VISUAL |
| 06-I19 | Layout tablet tetap responsif. | PASS | VISUAL |
| 06-I20 | Layout smartphone tidak mengalami horizontal overflow. | PASS | VISUAL |
| 06-I21 | Tidak ada console error yang berasal dari perubahan Phase 06. | PASS | BROWSER |
| 06-I22 | Warna, typography, navigation dan visual hierarchy tetap sesuai desain final. | PASS | VISUAL |
| 06-J01 | Virtual ESP32 dapat mengirim data ke backend. | PASS | RUN |
| 06-J02 | Prediction Simulator menerima input terkait. | PASS | RUN |
| 06-J03 | Notification engine menghasilkan event dari simulator. | PASS | RUN |
| 06-J04 | Mock Telegram transport menerima event yang eligible. | PASS | RUN |
| 06-J05 | Seluruh simulated message memiliki label SIMULASI. | PASS | RUN |
| 06-J06 | Live simulation delivery ditolak tanpa explicit opt-in. | PASS | TRANSPORT |
| 06-J07 | Simulation data tidak masuk real dataset. | PASS | REG |
| 06-J08 | Simulation prediction tidak dilabeli sebagai trained AI. | PASS | ENGINE |
| 06-J09 | Real-mode recipient tidak menerima simulation event melalui binding yang tidak berwenang. | PASS | LINK |
| 06-J10 | Phase 06 dapat diuji tanpa hardware fisik. | PASS | RUN |
| 06-K01 | Seluruh acceptance test Phase 01 lulus. | PASS | REG |
| 06-K02 | Seluruh acceptance test Phase 02 lulus. | PASS | REG |
| 06-K03 | Seluruh acceptance test Phase 03 lulus. | PASS | REG |
| 06-K04 | Seluruh acceptance test Phase 04 lulus. | PASS | REG |
| 06-K05 | Seluruh acceptance test Phase 05 lulus. | PASS | REG |
| 06-K06 | Website login dan logout tetap berfungsi. | PASS | REG |
| 06-K07 | Sensor charts dan history tetap berfungsi. | PASS | REG |
| 06-K08 | CSV export tetap berfungsi. | PASS | REG |
| 06-K09 | Threshold persistence tetap berfungsi. | PASS | REG |
| 06-K10 | Concurrent threshold update tetap aman. | PASS | REG |
| 06-K11 | Device freshness dan offline status tetap benar. | PASS | REG |
| 06-K12 | Prediction Simulator mempertahankan horizon +30 menit. | PASS | REG |
| 06-K13 | Backend API tetap dapat digunakan tanpa Telegram. | PASS | REG |
| 06-K14 | Lint, formatting check, typecheck dan build yang berlaku lulus. | PASS | REG |
| 06-L01 | Bot identity dapat diverifikasi melalui Telegram API. | BLOCKED | LIVE |
| 06-L02 | Pengguna menjalankan /start pada bot sungguhan. | BLOCKED | LIVE |
| 06-L03 | Website pairing berhasil dengan Telegram sungguhan. | BLOCKED | LIVE |
| 06-L04 | Website menunjukkan account linked yang benar. | BLOCKED | LIVE |
| 06-L05 | /status memberikan response aktual melalui Telegram. | BLOCKED | LIVE |
| 06-L06 | /prediksi memberikan response aktual berlabel SIMULASI. | BLOCKED | LIVE |
| 06-L07 | Test notification diterima di test chat yang berwenang. | BLOCKED | LIVE |
| 06-L08 | Virtual ESP32 drying scenario menghasilkan warning nyata melalui Telegram. | BLOCKED | LIVE |
| 06-L09 | Repeated warning tidak menghasilkan spam. | BLOCKED | LIVE |
| 06-L10 | /siram melalui Telegram membuat record pada backend. | BLOCKED | LIVE |
| 06-L11 | Watering record terlihat pada website. | BLOCKED | LIVE |
| 06-L12 | Recovery reading menghasilkan satu recovery notification nyata. | BLOCKED | LIVE |
| 06-L13 | Still-low reading tidak menghasilkan fake recovery. | BLOCKED | LIVE |
| 06-L14 | Menonaktifkan preferensi menghentikan event delivery baru. | BLOCKED | LIVE |
| 06-L15 | Unlink menghentikan authorization dan pengiriman berikutnya. | BLOCKED | LIVE |
| 06-L16 | Live test tidak mengirim historical backlog Phase 05. | BLOCKED | LIVE |
| 06-L17 | Live simulated messages mempunyai label SIMULASI. | BLOCKED | LIVE |
| 06-L18 | Evidence pengiriman tidak mengandung secret atau informasi pribadi yang tidak diperlukan. | BLOCKED | LIVE |
