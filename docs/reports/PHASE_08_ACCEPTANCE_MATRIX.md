# Matriks acceptance Phase 08

Matriks memuat 360 kriteria Phase 08. PASS dibatasi pada scope bukti. Bukti mock dan emulator tidak memenuhi gate live atau Android fisik. Status Phase 07A direkonsiliasi tersendiri.

| Kelompok | PASS | FAIL | BLOCKED | NOT RUN | NOT APPLICABLE |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 12 | 0 | 0 | 0 | 0 |
| B | 12 | 0 | 0 | 0 | 0 |
| C | 15 | 0 | 0 | 0 | 0 |
| D | 18 | 0 | 0 | 0 | 0 |
| E | 17 | 0 | 0 | 1 | 0 |
| F | 20 | 0 | 0 | 0 | 0 |
| G | 16 | 0 | 0 | 0 | 0 |
| H | 16 | 0 | 0 | 0 | 0 |
| I | 20 | 0 | 0 | 0 | 0 |
| J | 20 | 0 | 0 | 0 | 0 |
| K | 23 | 0 | 0 | 1 | 0 |
| L | 19 | 0 | 0 | 6 | 0 |
| M | 20 | 0 | 0 | 0 | 0 |
| N | 16 | 0 | 0 | 4 | 0 |
| O | 11 | 0 | 0 | 7 | 0 |
| P | 15 | 0 | 0 | 0 | 0 |
| Q | 15 | 0 | 0 | 3 | 0 |
| R | 18 | 0 | 0 | 0 | 0 |
| S | 15 | 0 | 0 | 0 | 0 |
| T | 0 | 0 | 20 | 0 | 0 |
| **Total** | **318** | **0** | **20** | **22** | **0** |

| ID | Kriteria | Status | Bukti atau batas |
| --- | --- | --- | --- |
| 08-A01 | Current checkpoint teridentifikasi. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A02 | Existing implementation terinventarisasi. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A03 | User local changes dipertahankan. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A04 | Prototype website hash sesuai baseline. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A05 | Prototype Android hash sesuai baseline. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A06 | Kedua prototype tidak berubah setelah testing. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A07 | Existing website design dipertahankan. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A08 | Existing Android design dipertahankan. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A09 | Software-first roadmap konsisten. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A10 | Tidak terdapat destructive Git operation. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A11 | Existing project tidak diinisialisasi ulang. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-A12 | Historical acceptance report tetap tersedia. | PASS | Audit awal, Git, hash prototipe dan checkpoint Phase 07A |
| 08-B01 | Phase 07A matrix berhasil dibaca. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B02 | Seluruh original criterion ID teridentifikasi. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B03 | Historical summary diverifikasi. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B04 | Seluruh 16 BLOCKED ditinjau jika baseline cocok. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B05 | Seluruh 26 NOT RUN ditinjau jika baseline cocok. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B06 | Missing evidence diidentifikasi. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B07 | Applicable regression sebelumnya dijalankan. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B08 | Updated status memiliki evidence. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B09 | Tidak ada duplicate acceptance ID. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B10 | Outstanding blockers terdokumentasi. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B11 | Tidak ada false PASS. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-B12 | Previous-to-current traceability tersedia. | PASS | Rekonsiliasi 321 ID dan laporan closure 42 kriteria |
| 08-C01 | Backend menerima tiga parameter. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C02 | Sensor payload tanpa lux diterima. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C03 | Simulator menghasilkan tiga parameter. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C04 | Website menampilkan tiga parameter. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C05 | APK menampilkan tiga parameter. | PASS | APK debug menampilkan indeks tanah, suhu dan RH pada data API aktual. |
| 08-C06 | Telegram menampilkan tiga parameter. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C07 | Threshold hanya membutuhkan tiga parameter. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C08 | Prediction tidak membutuhkan lux. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C09 | Tidak ada new light warning. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C10 | Tidak ada fake zero lux. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C11 | Historical lux tetap aman. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C12 | Active CSV export sesuai konfigurasi. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C13 | Documentation sesuai dua sensor. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C14 | Tidak ada relay atau automatic watering. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-C15 | Simulation dan real mode tetap terpisah. | PASS | Regresi kontrak tiga parameter, Virtual ESP32 dan Chrome/Telegram mock |
| 08-D01 | Fresh database migration berhasil. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D02 | Existing schema migration berhasil. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D03 | Migration tidak menghilangkan data. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D04 | Foreign key integrity valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D05 | Database integrity valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D06 | User persistence valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D07 | Plant dan device persistence valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D08 | Sensor history persistence valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D09 | Prediction history persistence valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D10 | Threshold persistence valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D11 | Watering log persistence valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D12 | Telegram binding persistence valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D13 | Android installation persistence valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D14 | Notification persistence valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D15 | Outbox persistence valid. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D16 | Duplicate constraint bekerja. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D17 | Transaction rollback bekerja. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-D18 | Backup restore diuji pada isolated environment. | PASS | Regresi SQLite, fixture migrasi terisi, dan backup database development read-only |
| 08-E01 | Valid website login berhasil. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E02 | Valid Android login berhasil. | PASS | Login valid memuat Cabai Rawit pada emulator. |
| 08-E03 | Invalid credential ditolak. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E04 | Empty credential ditolak. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E05 | Session restoration bekerja. | PASS | Aplikasi dihentikan dan dibuka ulang. Sesi dipulihkan dari SecureStore. |
| 08-E06 | Expired session ditangani. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E07 | Revoked session ditolak. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E08 | Logout bekerja. | PASS | Logout native kembali ke layar masuk, kemudian akun kedua masuk secara terpisah. |
| 08-E09 | Protected routes terlindungi. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E10 | Cross-account access ditolak. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E11 | Cross-plant access ditolak. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E12 | Cross-device access ditolak. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E13 | Device credential terpisah dari user credential. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E14 | Telegram authorization benar. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E15 | Push installation ownership benar. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E16 | Credential tidak muncul pada logs. | PASS | HTTP runtime, kontrak auth, browser dan mock per kanal |
| 08-E17 | Account switch membersihkan cache. | PASS | Android masuk sebagai akun kedua tanpa Cabai Rawit dan tanpa kartu tanaman akun pertama. |
| 08-E18 | Unauthorized deep link ditolak. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-F01 | Actual simulator CLI berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F02 | Normal scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F03 | Drying scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F04 | Early-warning scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F05 | Low-moisture scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F06 | Wet-soil scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F07 | High-temperature scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F08 | Low-temperature scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F09 | High-humidity scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F10 | Low-humidity scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F11 | Offline scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F12 | Reconnect scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F13 | Invalid reading ditangani. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F14 | Duplicate sample tidak tersimpan dua kali. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F15 | Delayed reading ditangani. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F16 | Out-of-order reading tidak merusak latest state. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F17 | Bounded retry bekerja. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F18 | Stable sample identity dipertahankan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F19 | Watering recovery scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-F20 | Still-low scenario berjalan. | PASS | Regresi CLI simulator aktual, fault, timestamp, replay dan restart |
| 08-G01 | Soil threshold dapat diperbarui. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G02 | Temperature range dapat diperbarui. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G03 | Humidity range dapat diperbarui. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G04 | Invalid range ditolak. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G05 | Invalid numeric input ditolak. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G06 | Boundary condition benar. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G07 | Enabled/disabled state benar. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G08 | Reset defaults membutuhkan konfirmasi. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G09 | Settings persisten setelah restart. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G10 | Website update terlihat di Android. | PASS | Chrome menyimpan 31%, APK menampilkan 31%. |
| 08-G11 | Android update terlihat di website. | PASS | APK menyimpan 33%, Chrome menampilkan 33%. |
| 08-G12 | Telegram membaca threshold terbaru. | PASS | Telegram mock /threshold menampilkan 33% dengan SIMULASI. |
| 08-G13 | Concurrent conflict ditangani. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G14 | Tidak terjadi silent overwrite. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G15 | Threshold update tidak memalsukan reading. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-G16 | Threshold update tidak memalsukan watering recovery. | PASS | API threshold, browser Phase 04, mock Telegram dan verifikasi versi |
| 08-H01 | Prediction generation berhasil. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H02 | Prediction horizon +30 menit. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H03 | Forecast timestamp benar. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H04 | Measurement reference benar. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H05 | NORMAL recommendation benar. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H06 | EARLY_WARNING recommendation benar. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H07 | LOW_MOISTURE recommendation benar. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H08 | Equality soil threshold benar. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H09 | Equality forecast threshold benar. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H10 | Forecast unavailable ditangani. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H11 | Stale measurement ditangani. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H12 | Tidak menggunakan future measurement. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H13 | Prediction provider memiliki source jelas. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H14 | Tidak ada fake Random Forest accuracy. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-H15 | Website dan APK recommendation konsisten. | PASS | Chrome dan APK menampilkan 62% saat ini, perkiraan 60% dan kondisi normal. |
| 08-H16 | Telegram recommendation konsisten. | PASS | Regresi prediksi +30 menit dan fixture 45→40, 34→26, 25→22 |
| 08-I01 | Website watering berhasil. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I02 | Android watering berhasil. | PASS | Pencatatan native pada emulator menyimpan satu log ANDROID. |
| 08-I03 | Telegram watering berhasil. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I04 | Cancel tidak membuat record. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I05 | Double submission tidak membuat duplicate. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I06 | Retry tidak membuat duplicate. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I07 | Source pencatatan benar. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I08 | PENDING verification tersedia. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I09 | Alert tidak langsung hilang. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I10 | Fresh recovery menghasilkan VERIFIED_RECOVERED. | PASS | Sampel baru Virtual ESP32 memulihkan log PENDING sampai VERIFIED_RECOVERED. |
| 08-I11 | Still-low menghasilkan VERIFIED_STILL_LOW. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I12 | Historical reading tidak menyelesaikan verification. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I13 | Invalid reading tidak menyelesaikan verification. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I14 | Stale reading tidak menyelesaikan verification. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I15 | Cross-plant reading tidak menyelesaikan verification. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I16 | Recovery event hanya satu kali. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I17 | Watering history konsisten antarklien. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I18 | Watering tidak mengubah raw sensor values. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-I19 | Offline mutation tidak menghasilkan fake success. | PASS | Chrome Phase 05 mengabort POST penyiraman, menampilkan gagal, dan mempertahankan isi formulir sebelum retry sah. |
| 08-I20 | Tidak ada actuator command. | PASS | Regresi API, Chrome dan Telegram mock, termasuk log terverifikasi serta gagal verifikasi |
| 08-J01 | Early warning menghasilkan event. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J02 | Repeated warning tidak spam. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J03 | Escalation bekerja. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J04 | Recovery bekerja. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J05 | High temperature event bekerja. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J06 | Low temperature event bekerja. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J07 | High humidity event bekerja. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J08 | Low humidity event bekerja. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J09 | Disabled parameter tidak menghasilkan warning. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J10 | Offline event bekerja. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J11 | Online recovery bekerja. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J12 | Configuration resolution dibedakan. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J13 | Outbox unique identity benar. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J14 | Concurrent worker claim aman. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J15 | Worker restart recovery bekerja. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J16 | Temporary error menghasilkan bounded retry. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J17 | Permanent error menghasilkan terminal failure. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J18 | Ambiguous delivery ditangani. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J19 | Historical backlog tidak dikirim otomatis. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-J20 | Telegram dan Android channel independen. | PASS | Keputusan, channel mock, restart worker, koneksi dan outbox |
| 08-K01 | Dashboard berhasil dimuat. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K02 | Sensor cards benar. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K03 | Device status benar. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K04 | Latest timestamp benar. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K05 | Chart kelembapan tanah bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K06 | Chart suhu bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K07 | Chart humidity bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K08 | History dan filter bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K09 | Pagination bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K10 | CSV export bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K11 | Prediction page bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K12 | Watering confirmation bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K13 | Telegram page bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K14 | Threshold settings bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K15 | Device settings bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K16 | Reload persistence bekerja. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K17 | Desktop layout valid. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K18 | Tablet layout valid. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K19 | Smartphone layout valid. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K20 | Tidak ada relevant console error. | PASS | Browser Phase 08 memantau console error, pageerror dan respons aset. |
| 08-K21 | Tidak ada NaN atau undefined. | PASS | Enam rute diperiksa pada tiga viewport nyata di Chrome. |
| 08-K22 | Tidak ada dead button. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-K23 | Tidak ada unintended visual regression. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-K24 | Existing visual identity dipertahankan. | PASS | Chrome Phase 03–06, regresi Node dan 18 pemeriksaan layout Phase 08 |
| 08-L01 | Native runtime berhasil dijalankan. | PASS | Bukti Android pada emulator API 36 |
| 08-L02 | Lima bottom tabs sesuai prototype. | PASS | Bukti Android pada emulator API 36 |
| 08-L03 | Beranda berfungsi. | PASS | Bukti Android pada emulator API 36 |
| 08-L04 | Data screen berfungsi. | PASS | Bukti Android pada emulator API 36 |
| 08-L05 | Prediksi screen berfungsi. | PASS | Bukti Android pada emulator API 36 |
| 08-L06 | Bot screen berfungsi. | PASS | Bukti Android pada emulator API 36 |
| 08-L07 | Setelan screen berfungsi. | PASS | Bukti Android pada emulator API 36 |
| 08-L08 | Notification center berfungsi. | PASS | Bukti Android pada emulator API 36 |
| 08-L09 | Watering confirmation berfungsi. | PASS | Bukti Android pada emulator API 36 |
| 08-L10 | Pull-to-refresh bekerja. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-L11 | Native chart interaction bekerja. | PASS | Tiga pilihan metrik pada Data diuji dari APK terpasang. |
| 08-L12 | CSV export bekerja. | PASS | CSV 24 jam teruji pada APK. Parser membaca 84 baris SIMULASI. |
| 08-L13 | Native share/save bekerja. | PASS | File CSV terlihat pada native Android share sheet. |
| 08-L14 | Back navigation bekerja. | PASS | Bukti Android pada emulator API 36 |
| 08-L15 | Keyboard handling benar. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-L16 | Safe area benar. | PASS | Bukti Android pada emulator API 36 |
| 08-L17 | Cold start bekerja. | PASS | Bukti Android pada emulator API 36 |
| 08-L18 | Session restoration bekerja. | PASS | Bukti Android pada emulator API 36 |
| 08-L19 | App foreground refetch bekerja. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-L20 | Background handling benar. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-L21 | Offline state benar. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-L22 | Online recovery bekerja. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-L23 | Tidak terdapat core WebView implementation. | PASS | Bukti Android pada emulator API 36 |
| 08-L24 | Native screenshots tersedia. | PASS | Bukti Android pada emulator API 36 |
| 08-L25 | Tidak terdapat unintended redesign. | PASS | Bukti Android pada emulator API 36 |
| 08-M01 | Secure pairing bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M02 | Expired token ditolak. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M03 | Reused pairing token ditolak. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M04 | Unauthorized private command ditolak. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M05 | Group chat restriction bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M06 | /start bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M07 | /help bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M08 | /status bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M09 | /prediksi bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M10 | /threshold bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M11 | /rekomendasi bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M12 | /siram bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M13 | /riwayat bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M14 | /dashboard sesuai configuration. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M15 | /notifikasi bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M16 | /unlink bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M17 | Duplicate update tidak membuat mutasi ganda. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M18 | Notification toggle bekerja. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M19 | Mock delivery terverifikasi. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-M20 | Bot token tidak terekspos. | PASS | Tes Python Telegram dan browser Phase 06 dengan inbox dan worker mock |
| 08-N01 | Notification channel tersedia. | PASS | Channel notifikasi lokal menerima notifikasi uji di notification shade Android. |
| 08-N02 | Permission flow bekerja. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-N03 | Permission denied ditangani. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-N04 | Installation registration berhasil. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N05 | Unauthorized registration ditolak. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N06 | Repeated registration tidak membuat duplicate. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N07 | Token refresh ditangani. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N08 | Logout mencabut installation authorization. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N09 | Account switch aman. | PASS | Cache scope akun diperiksa setelah logout dan login akun kedua; otorisasi instalasi diuji melalui API. |
| 08-N10 | Notification preference bekerja. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N11 | Simulation opt-in diberlakukan. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N12 | Mock delivery bekerja. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N13 | Local notification presentation diuji. | PASS | Notifikasi PlantIQ · UJI LOKAL tampil pada emulator setelah trigger dari Setelan. |
| 08-N14 | Foreground handling bekerja. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-N15 | Deep link authorization bekerja. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-N16 | Invalid token ditangani. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N17 | Delivery retry sesuai policy. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N18 | Historical backlog tidak dibroadcast. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N19 | Provider acceptance dibedakan dari device receipt. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-N20 | Tidak ada duplicate business mutation dari push. | PASS | Backend Android, worker mock, registrasi, retry, revokasi dan dedup |
| 08-O01 | Website dan APK menggunakan backend yang sama. | PASS | Data API, kesamaan klien, dan evidence runtime lintas kanal |
| 08-O02 | Sensor values konsisten. | PASS | Chrome, APK dan Telegram mock menampilkan 62%, 27,4°C dan 74% RH dari fixture backend yang sama. |
| 08-O03 | Measurement timestamps konsisten. | NOT RUN | Waktu UTC API dan WIB pada layar teramati. Kesamaan exact reading ID/timestamp di seluruh kanal belum direkam. |
| 08-O04 | Device state konsisten. | PASS | Data API, kesamaan klien, dan evidence runtime lintas kanal |
| 08-O05 | Threshold state konsisten. | PASS | Ambang 31% dan 33% tersinkron dua arah pada Chrome/APK, dengan 33% tampil pada Telegram mock. |
| 08-O06 | Prediction values konsisten. | PASS | Kode prediksi dan nilai backend yang sama ditampilkan pada Chrome dan APK fixture normal. |
| 08-O07 | Prediction target timestamp konsisten. | NOT RUN | Target +30 menit diuji API; tidak ada pencocokan timestamp target untuk setiap klien pada run native. |
| 08-O08 | Recommendation state konsisten. | PASS | Data API, kesamaan klien, dan evidence runtime lintas kanal |
| 08-O09 | Website watering terlihat pada APK. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-O10 | Android watering terlihat pada website. | PASS | Chrome dan Telegram mock menampilkan log recovery yang berasal dari APK. |
| 08-O11 | Telegram watering terlihat pada kedua client. | PASS | Log PENDING dari konfirmasi Telegram mock muncul pada Chrome dan APK. |
| 08-O12 | Recovery state konsisten. | PASS | Hasil VERIFIED_RECOVERED dari pembacaan baru terlihat pada APK, Chrome dan Telegram mock. |
| 08-O13 | Telegram binding konsisten. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-O14 | Unlink state tersinkronisasi. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-O15 | Notification history konsisten sesuai policy. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-O16 | Semua client membedakan SIMULASI dan REAL. | NOT RUN | Bukti spesifik Phase 08 belum tersedia. |
| 08-O17 | Synchronization latency diukur. | PASS | Data API, kesamaan klien, dan evidence runtime lintas kanal |
| 08-O18 | Tidak ada cross-account data leakage. | PASS | Data API, kesamaan klien, dan evidence runtime lintas kanal |
| 08-P01 | CSV dapat dibaca parser. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P02 | Header sesuai schema. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P03 | Numeric values dapat diproses. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P04 | Timestamp dapat diproses. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P05 | Date filtering benar. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P06 | Export completeness sesuai query. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P07 | Tidak ada duplicate reading identity. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P08 | Tidak ada fake lux. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P09 | Data source tersedia. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P10 | Tidak ada credential pada export. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P11 | Ownership isolation benar. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P12 | Measurement dan watering timestamp dapat dikaitkan. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P13 | Future target alignment plan valid. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P14 | Model training belum dijalankan. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-P15 | Simulation dataset tidak masuk real dataset. | PASS | CSV Chrome dan API pagination terhadap fixture 288, kontrak dataset dan pengujian isolasi |
| 08-Q01 | Backend outage ditangani. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-Q02 | Simulator outage ditangani. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-Q03 | Network reconnect dipulihkan. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-Q04 | Telegram outage tidak mengganggu Android. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-Q05 | Android push outage tidak mengganggu Telegram. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-Q06 | Database rollback menjaga konsistensi. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-Q07 | Worker restart tidak kehilangan pending jobs. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-Q08 | Repeated refresh tidak menyebabkan request storm. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-Q09 | Polling listener tidak terduplikasi. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-Q10 | 24-hour equivalent data test dijalankan. | PASS | 288 sampel melalui HTTP, 1 replay dan 0 baris ganda. |
| 08-Q11 | 7-day equivalent data test dijalankan jika memungkinkan. | NOT RUN | Fixture 2.016 pembacaan belum dijalankan. |
| 08-Q12 | 30-day equivalent data test dijalankan jika memungkinkan. | NOT RUN | Fixture 8.640 pembacaan belum dijalankan. |
| 08-Q13 | Runtime stability test dijalankan. | NOT RUN | 961,11 detik untuk backend, simulator, Chrome dan worker mock. Android tidak aktif pada interval ini. |
| 08-Q14 | API response time diukur. | PASS | p50/p95 HTTP dan latensi Chrome diukur. Target p95 ingest belum tercapai. |
| 08-Q15 | Memory trend diperiksa. | PASS | Empat sampel PSS Android dan working set backend selama 76 detik tercatat; soak memori jangka panjang tidak diuji. |
| 08-Q16 | Tidak terjadi unexpected crash. | PASS | Tidak ada crash pada Chrome/API pada soak. Bukti aplikasi native dilaporkan terpisah. |
| 08-Q17 | Tidak terjadi duplicate ingestion. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-Q18 | Tidak terjadi uncontrolled notification spam. | PASS | Regresi HTTP/Chrome, fault injection dan hasil performa workstation |
| 08-R01 | Actual dependency audit dijalankan. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R02 | Historical HIGH findings ditelusuri. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R03 | Historical MODERATE findings ditelusuri. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R04 | Direct dependency risk diperiksa. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R05 | Transitive dependency risk diperiksa. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R06 | Applicable compatible patches diterapkan. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R07 | Post-remediation audit dijalankan. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R08 | Tidak ada unresolved applicable critical/high issue. | PASS | Npm audit akhir penuh dan omit-dev serta pip-audit menunjukkan 0 advisori yang diketahui pada paket yang dipindai. |
| 08-R09 | Residual moderate findings terdokumentasi. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R10 | Tidak ada hardcoded Telegram token. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R11 | Tidak ada Firebase private key di client. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R12 | Environment files terlindungi. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R13 | Database files tidak disiapkan untuk Git. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R14 | Sensitive log exposure diperiksa. | PASS | Pola rahasia dan nilai test credential dipindai pada 24 log/evidence dan bundle terpisah. |
| 08-R15 | Android credential storage aman. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R16 | Authorization regression lulus. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-R17 | Dependency updates tidak merusak runtime. | PASS | npm audit, TypeScript, lint, unit, Expo export, build APK dan runtime Metro diverifikasi pada perubahan ini. |
| 08-R18 | Tidak ada automatic forced dependency upgrade. | PASS | Audit per dependensi npm/Python/OSV, Git ignore dan regresi akses |
| 08-S01 | Existing artifact diperiksa. | PASS | APK baseline atau bukti build dan pemasangan yang tercatat |
| 08-S02 | Source terbaru sesuai artifact. | PASS | Build debug diregenerasi dari source Phase 08 dan memuat bundle final melalui Metro. |
| 08-S03 | Native build berhasil. | PASS | APK baseline atau bukti build dan pemasangan yang tercatat |
| 08-S04 | APK file tersedia dan tidak kosong. | PASS | APK baseline atau bukti build dan pemasangan yang tercatat |
| 08-S05 | APK package ID valid. | PASS | APK baseline atau bukti build dan pemasangan yang tercatat |
| 08-S06 | APK version valid. | PASS | APK baseline atau bukti build dan pemasangan yang tercatat |
| 08-S07 | SHA-256 tersedia. | PASS | APK baseline atau bukti build dan pemasangan yang tercatat |
| 08-S08 | APK dapat diinstal. | PASS | APK debug baseline terpasang pada emulator yang diotorisasi. |
| 08-S09 | APK dapat dibuka. | PASS | APK baseline atau bukti build dan pemasangan yang tercatat |
| 08-S10 | Backend dapat diakses dari APK. | PASS | APK baseline atau bukti build dan pemasangan yang tercatat |
| 08-S11 | Metro dependency diuji. | PASS | Dev client gagal memuat saat layanan Metro berhenti, lalu startup berhasil dengan Metro yang kompatibel. |
| 08-S12 | Standalone internal APK diuji jika dihasilkan. | PASS | APK release lokal terpasang dan memuat JavaScript tanpa listener Metro. Login HTTPS, telemetri Virtual ESP32 dan pemulihan sesi cold start lulus. |
| 08-S13 | APK restart bekerja. | PASS | Cold start Dev APK memulihkan sesi lokal melalui SecureStore. |
| 08-S14 | Actual installation evidence tersedia. | PASS | adb Success, signature verified dan screenshot aplikasi dari APK baru. |
| 08-S15 | Build instructions dapat direproduksi. | PASS | APK baseline atau bukti build dan pemasangan yang tercatat |
| 08-T01 | Telegram bot identity valid. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T02 | Telegram live account pairing berhasil. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T03 | Telegram live /status menunjukkan tiga parameter. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T04 | Telegram live /prediksi berhasil. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T05 | Telegram early warning benar-benar diterima. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T06 | Telegram repeated warning tidak spam. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T07 | Telegram live /siram berhasil. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T08 | Telegram recovery benar-benar diterima. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T09 | Android actual remote push token valid. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T10 | Backend remote push dispatch berhasil. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T11 | Provider receipt diperiksa jika tersedia. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T12 | Android device benar-benar menerima warning. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T13 | Notification tap membuka screen yang benar. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T14 | Background delivery teruji. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T15 | Cold-start routing teruji. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T16 | Android recovery notification diterima. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T17 | Disabled preference mencegah new delivery. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T18 | Logout mencegah unauthorized subsequent delivery. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T19 | SIMULASI label terlihat pada actual messages. | BLOCKED | Memerlukan otorisasi, konfigurasi live dan penerima yang diizinkan |
| 08-T20 | Actual evidence tidak mengandung credential. | BLOCKED | Bukti penerimaan live belum tersedia. |

