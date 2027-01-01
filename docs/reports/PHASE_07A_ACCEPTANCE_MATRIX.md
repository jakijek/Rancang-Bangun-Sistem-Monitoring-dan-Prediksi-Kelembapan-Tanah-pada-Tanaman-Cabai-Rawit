# Matriks acceptance Phase 07A

PASS berlaku untuk kondisi yang diuji atau diperiksa pada scope butir. Bukti per kelompok dapat berasal dari API, Chrome, emulator, transport mock atau audit file. BLOCKED menunjukkan prasyarat live belum tersedia. NOT RUN menunjukkan bukti spesifik belum tersedia.

| Kelompok | PASS | FAIL | BLOCKED | NOT RUN |
| --- | ---: | ---: | ---: | ---: |
| A | 12 | 0 | 0 | 0 |
| B | 18 | 0 | 0 | 0 |
| C | 16 | 0 | 0 | 0 |
| D | 18 | 0 | 0 | 0 |
| E | 15 | 0 | 0 | 0 |
| F | 15 | 0 | 0 | 0 |
| G | 18 | 0 | 0 | 0 |
| H | 19 | 0 | 0 | 1 |
| I | 22 | 0 | 0 | 2 |
| J | 18 | 0 | 0 | 0 |
| K | 9 | 0 | 0 | 7 |
| L | 18 | 0 | 0 | 7 |
| M | 10 | 0 | 0 | 2 |
| N | 19 | 0 | 0 | 3 |
| O | 16 | 0 | 0 | 2 |
| P | 20 | 0 | 0 | 0 |
| Q | 16 | 0 | 0 | 2 |
| R | 0 | 0 | 16 | 0 |
| **Total** | **279** | **0** | **16** | **26** |

| ID | Kriteria | Status | Bukti atau batas |
| --- | --- | --- | --- |
| 07A-A01 | Current Git checkpoint teridentifikasi. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A02 | Existing Phase 07 changes terinventarisasi. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A03 | Existing user changes tidak ditimpa. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A04 | Existing Android project dipertahankan. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A05 | Previous test evidence diperiksa. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A06 | Prototype website hash valid. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A07 | Prototype APK hash valid. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A08 | Kedua prototype tidak berubah setelah implementasi. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A09 | Existing website baseline diperiksa atau keterbatasannya dicatat. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A10 | Unrelated website source tetap identik. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A11 | Tidak terdapat destructive Git command. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-A12 | Roadmap Phase 00–14 tetap konsisten. | PASS | Audit checkpoint, Git dan verifier prototype |
| 07A-B01 | Migration berhasil pada fresh test database. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B02 | Migration berhasil pada existing schema terakhir. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B03 | Historical sensor readings tetap tersedia. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B04 | Historical lux values tidak hilang. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B05 | New reading tanpa lux tersimpan. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B06 | Missing lux tidak diubah menjadi angka nol. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B07 | Existing users tetap utuh. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B08 | Existing plants dan devices tetap utuh. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B09 | Existing thresholds tetap tersimpan. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B10 | Existing predictions tetap tersimpan. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B11 | Existing watering logs tetap tersimpan. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B12 | Existing verification history tetap tersimpan. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B13 | Existing Telegram bindings tetap tersimpan. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B14 | Existing notification history tetap tersimpan. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B15 | Existing installations tidak hilang. | PASS | Fixture 0005 mempertahankan instalasi dari sesi lama sesudah migrasi. |
| 07A-B16 | Database integrity check lulus. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B17 | Foreign key integrity check lulus. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-B18 | Repeated migration startup tidak merusak data. | PASS | Uji migrasi 0001 dan 0005 pada salinan terisolasi |
| 07A-C01 | Valid three-parameter payload diterima. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C02 | Payload tanpa lux diterima. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C03 | Invalid soil measurement ditolak sesuai policy. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C04 | Invalid temperature ditolak sesuai policy. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C05 | Invalid humidity ditolak sesuai policy. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C06 | Required field yang hilang ditangani sesuai contract. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C07 | Invalid device credential ditolak. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C08 | Duplicate sample tidak membuat record ganda. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C09 | Latest endpoint bekerja tanpa lux. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C10 | History endpoint bekerja tanpa lux. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C11 | Statistics endpoint bekerja tanpa lux. | PASS | Statistik tiga parameter diuji untuk payload modern dan legacy, data kosong, validasi rentang serta isolasi akun. |
| 07A-C12 | Active export bekerja tanpa lux. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C13 | Legacy payload ditangani sesuai compatibility policy. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C14 | Simulation/real isolation tetap berlaku. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C15 | Cross-account access ditolak. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-C16 | Timestamp validation tetap berlaku. | PASS | Uji kontrak FastAPI dan ekspor Chrome |
| 07A-D01 | Normal scenario menghasilkan tiga parameter. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D02 | Drying scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D03 | Early-warning scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D04 | Low-moisture scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D05 | Wet-soil scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D06 | High-temperature scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D07 | Low-temperature scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D08 | High-humidity scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D09 | Low-humidity scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D10 | Offline scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D11 | Reconnect scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D12 | Invalid-reading scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D13 | Duplicate-reading scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D14 | Watering recovery scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D15 | Still-low scenario berfungsi. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D16 | Active simulator tidak mengirim light measurement. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D17 | Deterministic seed tetap bekerja. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-D18 | Retry tidak menghasilkan duplicate reading. | PASS | Uji simulator, termasuk loopback HTTP dan retry |
| 07A-E01 | Soil moisture threshold dapat dibaca. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E02 | Soil moisture threshold dapat diperbarui. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E03 | Temperature threshold dapat diperbarui. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E04 | Humidity threshold dapat diperbarui. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E05 | Invalid minimum/maximum ditolak. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E06 | Invalid numeric input ditolak. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E07 | Out-of-range input ditolak. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E08 | Enabled/disabled state benar. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E09 | Light threshold tidak aktif. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E10 | Reset default menghasilkan tiga parameter aktif yang sesuai. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E11 | Existing settings tidak ditimpa saat startup. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E12 | Settings persisten setelah restart. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E13 | Concurrent settings conflict ditangani. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-E14 | Website dan APK membaca settings yang sama. | PASS | Chrome menyimpan 32%, APK membaca 32% dan menyimpan 33%, Chrome membaca 33%. |
| 07A-E15 | Telegram membaca settings yang sama. | PASS | Uji threshold, Telegram mock, dan Chrome Phase 04 |
| 07A-F01 | Prediction berhasil tanpa lux. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F02 | Prediction horizon +30 menit. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F03 | Forecast timestamp sesuai measurement. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F04 | Current 42%, forecast 38%, threshold 30% menghasilkan NORMAL. | PASS | Uji API 42→38 pada ambang 30%. |
| 07A-F05 | Current 34%, forecast 26%, threshold 30% menghasilkan EARLY_WARNING. | PASS | Uji API 34→26 pada ambang 30%. |
| 07A-F06 | Current 25%, forecast 22%, threshold 30% menghasilkan LOW_MOISTURE. | PASS | Uji API 25→22 pada ambang 30%. |
| 07A-F07 | Current sama dengan threshold menghasilkan LOW_MOISTURE. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F08 | Forecast sama dengan threshold dapat menghasilkan EARLY_WARNING. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F09 | Prediction unavailable ditangani. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F10 | Stale reading tidak dianggap normal. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F11 | Missing lux tidak memicu prediction failure. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F12 | No future-data leakage. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F13 | SIMULASI label benar. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F14 | Tidak terdapat fake AI accuracy. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-F15 | Existing historical predictions tetap tersedia. | PASS | Uji keputusan dan fixture prediksi tiga parameter |
| 07A-G01 | Early warning menghasilkan satu event. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G02 | Repeated early warning tidak menghasilkan spam. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G03 | Low moisture menghasilkan escalation yang benar. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G04 | Repeated low moisture tidak menghasilkan duplicate. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G05 | Temperature warnings berfungsi. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G06 | Humidity warnings berfungsi. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G07 | Disabled threshold tidak memicu warning. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G08 | Tidak ada new light warning. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G09 | Legacy light episode ditangani dengan configuration reason. | PASS | Episode fixture 0005 ditutup dengan PARAMETER_RETIRED, histori tetap tersedia. |
| 07A-G10 | Pending light delivery tidak dikirim setelah migration. | PASS | Outbox fixture berubah PENDING→DISABLED; guard worker menolak pengiriman cahaya. |
| 07A-G11 | Tidak ada fake light recovery. | PASS | Fixture migrasi mempertahankan satu event cahaya historis dan tidak membuat recovery. |
| 07A-G12 | Device offline event benar. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G13 | Device reconnect event benar. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G14 | Recovery event tidak duplikat. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G15 | Restart tidak menyebabkan notification spam. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G16 | Channel failure tidak menggagalkan sensor ingestion. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G17 | Recipient isolation tetap berlaku. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-G18 | Historical backlog tidak terkirim otomatis. | PASS | Uji engine, migrasi, outbox dan transport mock |
| 07A-H01 | Watering confirmation tersedia. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H02 | Cancel tidak membuat record. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H03 | Confirm membuat satu watering record. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H04 | Double tap tidak membuat record ganda. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H05 | Ambiguous timeout tidak membuat record ganda. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H06 | Sensor readings tidak berubah setelah confirmation. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H07 | Status PENDING ditampilkan. | PASS | Status PENDING diverifikasi di website dan APK. |
| 07A-H08 | Alert tetap aktif saat pending. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H09 | Fresh recovery reading menghasilkan VERIFIED_RECOVERED. | PASS | Virtual ESP32 mengubah log Android menjadi VERIFIED_RECOVERED. |
| 07A-H10 | Still-low reading menghasilkan VERIFIED_STILL_LOW. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H11 | Historical reading tidak menghasilkan recovery. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H12 | Stale reading tidak menghasilkan recovery. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H13 | Invalid reading tidak menghasilkan recovery. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H14 | Cross-plant reading tidak menghasilkan recovery. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H15 | Threshold change tidak menjadi physical recovery. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H16 | Watering history persisten. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-H17 | Website watering terlihat di APK. | PASS | Log WEB muncul sebagai PENDING pada APK. |
| 07A-H18 | APK watering terlihat di website. | PASS | Chrome menampilkan log ANDROID dengan hasil pulih. |
| 07A-H19 | Telegram watering terlihat di kedua client. | NOT RUN | Bot mock dan API melihat riwayat; tampilan log yang sama pada web dan APK belum direkam. |
| 07A-H20 | Tidak terdapat automatic watering command. | PASS | Uji API, Chrome Phase 05 dan Telegram mock |
| 07A-I01 | Login website bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I02 | Dashboard menunjukkan tiga parameter. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I03 | Tidak ada active light card. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I04 | Tidak ada empty grid bekas light card. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I05 | Soil moisture chart bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I06 | Temperature chart bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I07 | Humidity chart bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I08 | Tidak ada active lux chart. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I09 | Sensor history bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I10 | Date filter bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I11 | Active CSV export bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I12 | Prediction page bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I13 | Watering page bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I14 | Telegram page bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I15 | Settings page bekerja. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I16 | Tidak ada light threshold control aktif. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I17 | Desktop layout tetap konsisten. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I18 | Tablet layout responsif. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I19 | Mobile browser layout responsif. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I20 | Tidak ada NaN atau undefined. | NOT RUN | Penyapuan teks NaN atau undefined pada seluruh rute belum dijalankan. |
| 07A-I21 | Tidak ada new browser console errors. | NOT RUN | Audit log console lengkap di seluruh rute dan ukuran belum dijalankan. |
| 07A-I22 | Color palette dan typography tetap konsisten. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I23 | Sidebar dan navigation tetap sama. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-I24 | Perubahan website terbatas pada scope migrasi. | PASS | Chrome Phase 03–06 dan bukti visual website |
| 07A-J01 | Existing pairing flow bekerja. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J02 | Invalid pairing token ditolak. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J03 | Expired pairing token ditolak. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J04 | /status menunjukkan tiga parameter. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J05 | /status tidak menampilkan active lux. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J06 | /prediksi bekerja tanpa lux. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J07 | /threshold menunjukkan tiga parameter. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J08 | /rekomendasi konsisten dengan backend. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J09 | /siram membutuhkan konfirmasi. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J10 | /riwayat menunjukkan watering history. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J11 | /notifikasi bekerja. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J12 | /dashboard bekerja sesuai URL configuration. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J13 | /unlink mencabut binding. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J14 | Unauthorized chat ditolak. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J15 | Tidak ada light delivery baru. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J16 | Mock transport bekerja. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J17 | Retry dan deduplication tetap bekerja. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-J18 | Credentials tidak terekspos. | PASS | Uji perintah, binding, outbox dan Chrome Phase 06 mock |
| 07A-K01 | Native app startup berhasil. | PASS | Audit kode native, dependensi dan data sesi |
| 07A-K02 | Login valid berhasil. | PASS | Audit kode native, dependensi dan data sesi |
| 07A-K03 | Invalid credential ditolak. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-K04 | Session restoration bekerja. | PASS | Proses aplikasi dihentikan; aplikasi dibuka ulang dan kembali ke Beranda. |
| 07A-K05 | Secure credential storage digunakan. | PASS | Pemulihan sesi memakai Expo SecureStore, dikonfirmasi saat cold start. |
| 07A-K06 | Session expiration ditangani. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-K07 | Logout bekerja. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-K08 | Account cache dibersihkan. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-K09 | Protected routes terlindungi. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-K10 | Lima bottom tabs tersedia. | PASS | Audit kode native, dependensi dan data sesi |
| 07A-K11 | Urutan tabs sesuai prototype. | PASS | Audit kode native, dependensi dan data sesi |
| 07A-K12 | Android hardware back bekerja. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-K13 | Safe area benar. | PASS | Audit kode native, dependensi dan data sesi |
| 07A-K14 | Keyboard tidak menutup input. | NOT RUN | Focus dan entri melalui keyboard berlangsung; pemeriksaan aksesibilitas lintas ukuran belum lengkap. |
| 07A-K15 | Notification center dapat dibuka. | PASS | Audit kode native, dependensi dan data sesi |
| 07A-K16 | Tidak terdapat core WebView implementation. | PASS | Audit kode native, dependensi dan data sesi |
| 07A-L01 | Beranda membaca actual API. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L02 | Soil moisture tampil dengan benar. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L03 | Temperature tampil dengan benar. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L04 | Humidity tampil dengan benar. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L05 | Tidak ada active light card. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L06 | Dua secondary cards seimbang. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L07 | Pull-to-refresh bekerja. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-L08 | Last updated benar. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L09 | Device status benar. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L10 | AI recommendation card bekerja. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L11 | Data screen bekerja. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L12 | Tiga sensor measurement charts bekerja. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-L13 | Date filter bekerja. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-L14 | CSV export bekerja. | PASS | Ekspor pada emulator menghasilkan file CSV berlabel SIMULASI. |
| 07A-L15 | Native share/save bekerja. | PASS | Android share sheet terbuka dengan satu file CSV. |
| 07A-L16 | Prediksi screen bekerja. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L17 | Bot screen bekerja. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L18 | Setelan screen bekerja. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L19 | Threshold editor bekerja. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L20 | Manual watering action bekerja. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L21 | Offline state benar. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-L22 | Empty data tidak menghasilkan fake values. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-L23 | SIMULASI label tersedia. | PASS | Emulator API 36 dan backend SIMULATION |
| 07A-L24 | Reconnect memperbarui data. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-L25 | Tidak terdapat dead button pada fitur aktif. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-M01 | Notification history berasal dari backend. | PASS | Uji API notifikasi, riwayat dan isolasi akun |
| 07A-M02 | Unread count benar. | PASS | Uji API notifikasi, riwayat dan isolasi akun |
| 07A-M03 | Mark-as-read bekerja. | PASS | Uji API notifikasi, riwayat dan isolasi akun |
| 07A-M04 | Read state persisten. | PASS | Uji API notifikasi, riwayat dan isolasi akun |
| 07A-M05 | Read notification tidak menyelesaikan alert. | PASS | Uji API notifikasi, riwayat dan isolasi akun |
| 07A-M06 | Resolved warning tidak muncul sebagai active alert. | PASS | Uji API notifikasi, riwayat dan isolasi akun |
| 07A-M07 | Notification history tetap tersedia. | PASS | Uji API notifikasi, riwayat dan isolasi akun |
| 07A-M08 | Tidak ada active light warning. | PASS | Uji API notifikasi, riwayat dan isolasi akun |
| 07A-M09 | Notification detail navigation bekerja. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-M10 | Permission denied tidak merusak notification center. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-M11 | Account-specific notification isolation bekerja. | PASS | Uji API notifikasi, riwayat dan isolasi akun |
| 07A-M12 | Recovery event ditampilkan satu kali. | PASS | Uji API notifikasi, riwayat dan isolasi akun |
| 07A-N01 | Android notification channel tersedia. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N02 | Permission request bekerja. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-N03 | Permission denied ditangani. | NOT RUN | Bukti khusus butir ini belum dicatat. |
| 07A-N04 | Mock push transport bekerja. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N05 | Local notification test terpisah dari remote push. | PASS | PlantIQ · UJI LOKAL teramati di notification shade Android. |
| 07A-N06 | Authenticated installation registration berhasil. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N07 | Unauthorized registration ditolak. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N08 | Duplicate registration tidak membuat duplicate recipient. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N09 | Token rotation ditangani. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N10 | Logout mencabut installation authorization. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N11 | Cross-account push access ditolak. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N12 | Disabled preference menghentikan eligible delivery. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N13 | Historical backlog tidak terkirim setelah registration. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N14 | Simulation opt-in diberlakukan. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N15 | Invalid provider token ditangani. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N16 | Temporary provider failure menghasilkan bounded retry. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N17 | Permanent failure ditangani. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N18 | Android failure tidak menghambat Telegram. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N19 | Telegram failure tidak menghambat Android. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N20 | Deep link authorization bekerja. | NOT RUN | Pemeriksaan rute terlindungi dari push cold start maupun mode berbeda belum menyeluruh. |
| 07A-N21 | Tidak tersedia active light push baru. | PASS | Uji API instalasi, worker dan push mock |
| 07A-N22 | Provider acceptance dibedakan dari device delivery. | PASS | Uji API instalasi, worker dan push mock |
| 07A-O01 | Login visual sesuai existing identity. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O02 | Beranda sesuai prototype dengan tiga parameter. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O03 | Data screen sesuai prototype. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O04 | Prediksi screen sesuai prototype. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O05 | Bot screen sesuai prototype. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O06 | Setelan screen sesuai prototype. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O07 | Recommendation card sesuai prototype. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O08 | Bottom navigation sesuai prototype. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O09 | Notification center konsisten. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O10 | Watering confirmation konsisten. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O11 | Typography dan colors konsisten. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O12 | Tidak ada overlapping content. | NOT RUN | Pemeriksaan seluruh layar pada tiga ukuran belum selesai. |
| 07A-O13 | Tidak ada clipped text. | NOT RUN | Pemeriksaan clipping seluruh layar pada tiga ukuran belum selesai. |
| 07A-O14 | Small screen usable. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O15 | Standard Android screen usable. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O16 | Large Android screen usable. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O17 | Native screenshot evidence tersedia. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-O18 | Tidak terdapat unsolicited redesign. | PASS | Perbandingan visual emulator terhadap prototype APK |
| 07A-P01 | Existing Expo configuration valid. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P02 | Dependency compatibility valid. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P03 | TypeScript typecheck lulus. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P04 | Lint lulus. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P05 | Mobile automated tests lulus. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P06 | JavaScript bundle berhasil. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P07 | Android SDK terdeteksi. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P08 | JDK dan Gradle compatibility valid. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P09 | Android emulator dapat dijalankan jika tersedia. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P10 | Installable APK berhasil dibangun. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P11 | APK file path dapat diverifikasi. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P12 | APK file size dan SHA-256 tersedia. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P13 | Package ID dan version benar. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P14 | APK berhasil diinstal. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P15 | Installed APK dapat dibuka. | PASS | APK terpasang, dev client memuat bundle melalui Metro dan tampil Beranda. |
| 07A-P16 | Android runtime dapat mengakses backend. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P17 | Virtual ESP32 data terlihat di installed APK. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P18 | Cold start bekerja. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P19 | Native smoke test lulus. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-P20 | Build process terdokumentasi dan dapat diulang. | PASS | TypeScript, Expo, Gradle, SDK tools dan adb |
| 07A-Q01 | Phase 00 foundation audit selesai. | PASS | Regresi dan audit file |
| 07A-Q02 | Phase 01 applicable regression lulus. | PASS | Regresi dan audit file |
| 07A-Q03 | Phase 02 applicable regression lulus. | PASS | Regresi dan audit file |
| 07A-Q04 | Phase 03 applicable regression lulus. | PASS | Regresi dan audit file |
| 07A-Q05 | Phase 04 applicable regression lulus. | PASS | Regresi dan audit file |
| 07A-Q06 | Phase 05 applicable regression lulus. | PASS | Regresi dan audit file |
| 07A-Q07 | Phase 06 non-live regression lulus. | PASS | Regresi dan audit file |
| 07A-Q08 | Previous Phase 07 work tidak hilang. | PASS | Regresi dan audit file |
| 07A-Q09 | Backend authentication tetap aman. | PASS | Regresi dan audit file |
| 07A-Q10 | Database ownership isolation tetap berlaku. | PASS | Regresi dan audit file |
| 07A-Q11 | Simulation/real separation tetap berlaku. | PASS | Regresi dan audit file |
| 07A-Q12 | Tidak terdapat Telegram token di source. | PASS | Pola token Telegram tidak ditemukan pada scan source dan .env.example. |
| 07A-Q13 | Tidak terdapat private server credential di APK. | NOT RUN | Pemeriksaan isi APK untuk credential belum direkam terpisah. |
| 07A-Q14 | Tidak ada sensitive token di logs. | NOT RUN | Pemeriksaan lengkap artefak log untuk seluruh proses belum tercatat. |
| 07A-Q15 | No unauthorized push recipient. | PASS | Regresi dan audit file |
| 07A-Q16 | Unrelated website files unchanged. | PASS | Regresi dan audit file |
| 07A-Q17 | Both prototype hashes unchanged. | PASS | Regresi dan audit file |
| 07A-Q18 | Tidak terdapat destructive migration. | PASS | Regresi dan audit file |
| 07A-R01 | Telegram bot identity terverifikasi. | BLOCKED | Identitas Telegram live memerlukan akun bot yang diotorisasi. |
| 07A-R02 | Telegram live pairing berhasil. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R03 | Telegram live /status menunjukkan tiga parameter. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R04 | Telegram live warning benar-benar diterima. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R05 | Telegram live recovery benar-benar diterima. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R06 | Android native push token valid. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R07 | Android installation terdaftar. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R08 | Provider dispatch berhasil. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R09 | Provider receipt diperiksa jika tersedia. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R10 | Actual Android device menerima warning. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R11 | Background notification teruji. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R12 | Cold-start notification routing teruji. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R13 | Actual Android device menerima recovery. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R14 | Repeated warning tidak spam. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R15 | Logout menghentikan unauthorized delivery. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |
| 07A-R16 | Tidak terdapat live light warning baru. | BLOCKED | Memerlukan akses Telegram live, Expo/FCM atau perangkat fisik |

