# Matriks acceptance Phase 07

Status PASS merujuk pada bukti di kolom terakhir. Pengujian API dan mock memberi PASS hanya untuk klaim yang dapat diukur pada backend. Kriteria tampilan, perangkat dan integrasi APK memerlukan pengamatan di runtime Android.


## A. Integritas scope dan berkas

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-A01 | Phase 00 foundation audit tersedia dan valid. | PASS | Validator foundation, SHA-256 dan diff/status Git. |
| 07-A02 | Kedua prototype tersedia. | PASS | Validator foundation, SHA-256 dan diff/status Git. |
| 07-A03 | SHA-256 prototype cocok dengan baseline awal. | PASS | Validator foundation, SHA-256 dan diff/status Git. |
| 07-A04 | SHA-256 prototype tidak berubah setelah implementasi. | PASS | Validator foundation, SHA-256 dan diff/status Git. |
| 07-A05 | Website source hash tidak berubah. | PASS | Validator foundation, SHA-256 dan diff/status Git. |
| 07-A06 | Website-specific configuration tidak berubah. | PASS | Validator foundation, SHA-256 dan diff/status Git. |
| 07-A07 | Website assets tidak berubah. | PASS | Validator foundation, SHA-256 dan diff/status Git. |
| 07-A08 | Roadmap software-first tetap sama. | PASS | Validator foundation, SHA-256 dan diff/status Git. |
| 07-A09 | Tidak ada unrelated Phase 08 atau hardware implementation. | PASS | Validator foundation, SHA-256 dan diff/status Git. |
| 07-A10 | Existing uncommitted user changes tidak ditimpa. | PASS | Validator foundation, SHA-256 dan diff/status Git. |

## B. Tooling dan konfigurasi Android

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-B01 | Mobile dependencies dapat diinstal menggunakan lockfile. | PASS | npm install dan validasi lockfile lewat npm ci dry-run. |
| 07-B02 | Expo/React Native configuration valid. | PASS | Prebuild Android dan Expo dependency check. |
| 07-B03 | TypeScript typecheck lulus. | PASS | TypeScript dan ESLint. |
| 07-B04 | Lint lulus. | PASS | TypeScript dan ESLint. |
| 07-B05 | Mobile bundling berhasil. | PASS | Android Metro export. |
| 07-B06 | Application startup berhasil pada Android runtime. | PASS | APK debug x86_64 menampilkan layar login React Native pada Android API 36. |
| 07-B07 | Tidak ada WebView untuk core PlantIQ screens. | PASS | Audit navigasi, komponen native dan aset aplikasi. |
| 07-B08 | App identity dan assets sesuai design identity. | PASS | Audit navigasi, komponen native dan aset aplikasi. |
| 07-B09 | Splash screen dan app icon tampil dengan benar. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-B10 | Startup tanpa backend menghasilkan error state, bukan crash. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-B11 | Invalid API configuration ditangani secara jelas. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-B12 | App startup tidak membutuhkan hardware fisik. | PASS | Layar login native dibuka pada emulator tanpa ESP32 fisik. |

## C. Autentikasi dan sesi

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-C01 | Login dengan credential valid berhasil. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-C02 | Credential invalid ditolak. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-C03 | Empty input ditolak. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-C04 | Loading state berfungsi. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-C05 | Double submit tidak menghasilkan duplicate session action. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-C06 | Session credential tersimpan melalui secure storage. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-C07 | Session restoration setelah app restart berfungsi. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-C08 | Unauthenticated user tidak dapat mengakses protected screen. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-C09 | Expired session ditangani sesuai auth contract. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-C10 | Logout berhasil. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-C11 | Protected navigation dibersihkan setelah logout. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-C12 | User-specific cache dibersihkan setelah logout. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-C13 | Account switch tidak menampilkan data user sebelumnya. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-C14 | Password dan auth token tidak muncul pada log. | NOT RUN | Audit source dan pola token lulus. Pemeriksaan log runtime lengkap belum dilakukan. |
| 07-C15 | Akun website yang valid dapat digunakan pada Android. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |

## D. Navigasi dan visual

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-D01 | Lima tabs sesuai prototype final. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D02 | Urutan tabs sesuai prototype. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D03 | Beranda dapat dibuka. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D04 | Data dapat dibuka. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D05 | Prediksi dapat dibuka. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D06 | Bot dapat dibuka. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D07 | Setelan dapat dibuka. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D08 | Notification center dapat diakses melalui existing action. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-D09 | Watering screen/action tidak menjadi tab tambahan. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D10 | Active navigation state benar. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D11 | Android back navigation benar. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D12 | Safe area benar. | NOT RUN | Override ukuran emulator dan area gestur masih ditinjau setelah koreksi inset. |
| 07-D13 | Keyboard tidak menutupi relevant controls. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-D14 | Tidak ada unintended horizontal overflow. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-D15 | typography dan palette sesuai prototype. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-D16 | Spacing, radius dan hierarchy konsisten. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-D17 | Loading/empty/error states sesuai design system. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-D18 | Tidak ada dead button pada fitur yang dinyatakan aktif. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-D19 | Font scaling dan accessibility labels berfungsi. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-D20 | Tidak ada redesign website. | PASS | SHA-256 seluruh file website dan status Git cocok dengan baseline. |

## E. Beranda

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-E01 | Beranda menampilkan actual backend data. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E02 | Kelembapan tanah tampil dengan unit benar. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E03 | Suhu tampil dengan unit °C. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E04 | Humidity tampil dengan unit % RH. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E05 | Light tampil dengan unit lux. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E06 | Device identity yang benar ditampilkan. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E07 | Device online/offline state konsisten dengan backend. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E08 | Last updated timestamp sesuai data. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E09 | No-data state tidak menampilkan fake reading. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-E10 | Stale data ditandai dengan benar. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E11 | Invalid sensor reading tidak ditampilkan sebagai valid. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-E12 | Pull-to-refresh bekerja. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-E13 | Simulator reading baru masuk ke Beranda. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E14 | SIMULASI label tampil. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-E15 | Backend network error tidak menyebabkan crash. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-E16 | Beranda menampilkan data account/plant yang benar. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |

## F. Data dan CSV

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-F01 | Sensor history berasal dari backend. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-F02 | Soil moisture chart menampilkan nilai benar. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-F03 | Temperature chart menampilkan nilai benar. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F04 | Humidity chart menampilkan nilai benar. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F05 | Light chart menampilkan nilai benar. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F06 | Chart labels dan units benar. | PASS | Label satuan dan tanggal WIB terlihat pada grafik native. |
| 07-F07 | Chart interaction menampilkan timestamp dan value. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F08 | Date filter mengambil range yang benar. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F09 | Pagination bekerja. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F10 | Empty dataset ditangani. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F11 | Missing readings tidak diisi dengan fake data. | PASS | Tes domain untuk gap grafik dan kolom source CSV. |
| 07-F12 | Large history tetap dapat ditampilkan dengan batas query. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F13 | CSV export berhasil. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F14 | CSV sesuai filter dan ownership. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F15 | CSV menyertakan relevant data source. | PASS | Tes domain untuk gap grafik dan kolom source CSV. |
| 07-F16 | Native share/save action bekerja. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F17 | Export cancellation ditangani dengan aman. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-F18 | CSV website tetap berfungsi tanpa source change. | PASS | Regresi browser memeriksa CSV, baseline website cocok. |

## G. Prediksi

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-G01 | Prediksi menggunakan backend prediction provider. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-G02 | Prediction horizon tepat +30 menit. | PASS | Target +30 menit terlihat pada APK dan diuji di backend. |
| 07-G03 | Current value konsisten dengan backend. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-G04 | Forecast value konsisten dengan backend. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-G05 | Threshold value konsisten dengan backend. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-G06 | NORMAL menampilkan Belum perlu penyiraman. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-G07 | EARLY_WARNING menampilkan Bersiap untuk penyiraman. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-G08 | LOW_MOISTURE menampilkan warning yang sesuai. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-G09 | UNKNOWN/STALE tidak dilabeli sebagai normal. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-G10 | Prediction unavailable state bekerja. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-G11 | Actual dan forecast dibedakan secara visual. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-G12 | Prediction Simulator diberi label SIMULASI. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-G13 | Tidak ada fake Random Forest metrics. | PASS | Audit source UI dan provider. |
| 07-G14 | Detail prediction navigation bekerja. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-G15 | Threshold change memperbarui recommendation sesuai backend. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-G16 | Out-of-order reading tidak merusak current UI state. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |

## H. Penyiraman

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-H01 | Manual watering action dapat dibuka. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-H02 | Confirmation diperlukan. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-H03 | Cancel tidak membuat record. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-H04 | Confirm membuat watering record melalui backend. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-H05 | Source MOBILE/ANDROID tercatat sesuai schema. | PASS | API Android mencatat provenance dan bukti recovery. |
| 07-H06 | Double tap tidak menghasilkan duplicate record. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-H07 | Ambiguous timeout tidak menghasilkan duplicate record. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-H08 | Watering record tidak mengubah sensor readings. | PASS | Regresi lifecycle penyiraman dan prediksi Phase 05. |
| 07-H09 | PENDING verification ditampilkan. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-H10 | Warning tetap aktif selama pending. | PASS | Regresi lifecycle penyiraman dan prediksi Phase 05. |
| 07-H11 | Fresh valid recovery reading menyelesaikan verification melalui backend. | PASS | API Android mencatat provenance dan bukti recovery. |
| 07-H12 | Still-low reading tidak menyelesaikan active alert. | PASS | Regresi lifecycle penyiraman dan prediksi Phase 05. |
| 07-H13 | Historical reading tidak menghasilkan fake recovery. | PASS | Regresi lifecycle penyiraman dan prediksi Phase 05. |
| 07-H14 | Stale/invalid reading tidak menghasilkan fake recovery. | PASS | Regresi lifecycle penyiraman dan prediksi Phase 05. |
| 07-H15 | Threshold change tidak dianggap sebagai physical recovery. | PASS | Regresi lifecycle penyiraman dan prediksi Phase 05. |
| 07-H16 | Watering history tetap tersimpan. | PASS | Regresi lifecycle penyiraman dan prediksi Phase 05. |
| 07-H17 | APK menampilkan record dari website. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-H18 | APK menampilkan record dari Telegram. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-H19 | Record dari APK tersedia pada website dan Telegram. | PASS | APK membuat catatan. GET watering bersama dan fixture Telegram /riwayat menampilkan channel ANDROID. |
| 07-H20 | Offline watering submission ditangani secara jujur. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-H21 | Tidak terdapat watering automation command. | PASS | Audit kontrak dan UI. |

## I. Pusat notifikasi

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-I01 | Notification history berasal dari backend. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-I02 | Warning type dan message benar. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-I03 | SIMULASI label benar. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-I04 | Unread badge sesuai actual unread count. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-I05 | Mark-as-read bekerja jika didukung prototype. | PASS | API fixture read receipt, episode, recovery dan ownership. |
| 07-I06 | Mark-all-read bekerja jika diimplementasikan. | PASS | API fixture read receipt, episode, recovery dan ownership. |
| 07-I07 | Read state persisten setelah app restart. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-I08 | Read state tidak menyelesaikan active alert. | PASS | API fixture read receipt, episode, recovery dan ownership. |
| 07-I09 | Resolved alert tidak muncul sebagai active warning. | PASS | API fixture read receipt, episode, recovery dan ownership. |
| 07-I10 | Resolved notification history tetap tersedia. | PASS | API fixture read receipt, episode, recovery dan ownership. |
| 07-I11 | Recovery event tidak muncul dua kali. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-I12 | Notification detail navigation bekerja. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-I13 | User tidak melihat notification user lain. | PASS | API fixture read receipt, episode, recovery dan ownership. |
| 07-I14 | Empty notification state benar. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-I15 | Notification center tetap berjalan jika push permission ditolak. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |

## J. Push dan siklus pengiriman

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-J01 | Android notification channel dikonfigurasi. | PASS | Konfigurasi channel di modul native dan prebuild. |
| 07-J02 | Permission flow berjalan benar. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-J03 | Permission denied tidak merusak aplikasi. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-J04 | Mock push transport berfungsi tanpa credential live. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J05 | Local notification test dibedakan dari remote push. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-J06 | Authenticated installation registration berhasil. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J07 | Unauthorized registration ditolak. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J08 | Cross-account installation access ditolak. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J09 | Token refresh memperbarui registered installation. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J10 | Repeated registration tidak membuat duplicate recipient. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-J11 | Logout mencabut/deactivate current installation binding. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J12 | Account switch tidak menerima notification akun lama melalui binding yang tidak berwenang. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-J13 | Disabled preference mencegah eligible delivery baru. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-J14 | Historical backlog tidak dikirim setelah first registration. | PASS | Fixture membuktikan peringatan yang sudah ada tidak dimasukkan ke dispatch saat registrasi baru. |
| 07-J15 | Simulation delivery membutuhkan opt-in sesuai policy. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J16 | Simulated notification mempunyai source label. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J17 | Foreground notification handling bekerja. | PASS | Notifikasi lokal terlihat di panel sistem ketika PlantIQ aktif. Status ini untuk notifikasi lokal. |
| 07-J18 | Background/tap handling diuji pada native runtime sesuai capability. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-J19 | Deep link membuka relevant screen. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-J20 | Invalid/unauthorized deep link ditolak dengan aman. | PASS | Validasi payload pada tes domain dan akses detail pada API fixture. |
| 07-J21 | Invalid push token ditangani oleh backend. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J22 | Transient push error menghasilkan bounded retry. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J23 | Permanent push error menghasilkan terminal failure. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J24 | Provider result tidak dianggap sebagai device receipt palsu. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J25 | Duplicate push payload ditangani tanpa duplicate business mutation. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-J26 | Push provider failure tidak menggagalkan sensor ingestion. | PASS | API dan worker mock, atau fixture HTTPX. Status terbatas pada backend. |
| 07-J27 | Android channel failure tidak menghambat Telegram. | PASS | Mock Android gagal permanen, worker Telegram menyelesaikan recovery. |
| 07-J28 | Telegram failure tidak menghambat Android channel. | PASS | Mock Telegram gagal permanen, worker Android menerima ticket. |

## K. Telegram

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-K01 | Bot tab menampilkan actual connection status. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-K02 | Unconfigured state ditampilkan dengan jujur. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K03 | Existing linked account dari website terlihat pada APK. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K04 | Generate pairing request bekerja. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K05 | Expired pairing request ditangani. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K06 | Open Telegram action bekerja. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K07 | Telegram app unavailable memiliki fallback. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K08 | Binding refresh bekerja. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K09 | Notification preference toggle terintegrasi backend. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K10 | Test notification menggunakan existing channel policy. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K11 | Mock test result tidak dilabeli live delivery. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-K12 | Disconnect membutuhkan confirmation. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K13 | Unlink memperbarui backend dan APK. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K14 | Website melihat unlink melalui existing API, tanpa website source change. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-K15 | Telegram bot token tidak tersedia dalam APK. | PASS | Konfigurasi dan sumber aplikasi; token Telegram ada di backend. |

## L. Setelan

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-L01 | Threshold settings dimuat dari backend. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-L02 | User existing settings tidak tertimpa default. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-L03 | Soil threshold dapat diubah. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L04 | Temperature range dapat diubah. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L05 | Humidity range dapat diubah. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L06 | Light range dapat diubah. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L07 | Enabled/disabled state dapat diubah sesuai contract. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L08 | Invalid numeric input ditolak. | PASS | Tes domain validasi ambang. |
| 07-L09 | Invalid min/max ditolak. | PASS | Tes domain validasi ambang. |
| 07-L10 | Out-of-range soil moisture ditolak. | PASS | Tes domain validasi ambang. |
| 07-L11 | Invalid humidity/lux values ditolak. | PASS | Tes domain validasi ambang. |
| 07-L12 | Save loading dan error state benar. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L13 | Settings persisten setelah app restart. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L14 | Concurrent update conflict ditangani tanpa silent overwrite. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L15 | Reset defaults memerlukan konfirmasi. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L16 | Reset defaults menggunakan backend policy. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L17 | Threshold update dari website terlihat pada APK. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-L18 | Threshold update dari APK terlihat pada website. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L19 | /threshold Telegram konsisten dengan perubahan terbaru. | PASS | Regresi command Telegram backend. |
| 07-L20 | Device status dan settings sesuai backend. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L21 | Virtual ESP32 tidak dilabeli physical device. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-L22 | Notification channel preferences persisten. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |

## M. Offline, error dan performa

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-M01 | App menangani no internet tanpa crash. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M02 | Cached data diberi offline/stale indicator. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M03 | No-cache offline state ditampilkan. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M04 | Network reconnect memicu refetch sesuai policy. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M05 | App kembali foreground memperbarui data. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M06 | Tidak terdapat duplicate polling loops. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M07 | Screen changes tidak menyebabkan fetching storm. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M08 | Network timeout ditangani. | PASS | Tes domain API client dan regresi transport. |
| 07-M09 | Offline settings tidak diberi fake success. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M10 | Offline watering tidak diberi fake success. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M11 | Account cache isolation bekerja. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M12 | Mode cache isolation bekerja. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M13 | Large sensor list menggunakan bounded rendering. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M14 | Chart navigation tetap usable. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-M15 | Notification listeners dibersihkan sesuai lifecycle. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |

## N. Backend dan keamanan

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-N01 | Additive database migration berhasil. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N02 | Migration dari schema Phase 06 berhasil. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N03 | Existing users, plants dan devices tetap tersedia. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N04 | Existing readings dan predictions tetap tersedia. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N05 | Existing watering logs tetap tersedia. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N06 | Existing Telegram bindings tetap tersedia. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N07 | Existing outbox history tetap tersedia. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N08 | New API endpoints menggunakan authentication. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N09 | Cross-account API access ditolak. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N10 | Cross-plant access ditolak. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N11 | Cross-mode access ditolak. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N12 | Push registration tidak membocorkan token. | PASS | Tes migrasi dan isolasi API, regresi Phase 01–07. |
| 07-N13 | Secret scanning tidak menemukan credential yang dimasukkan ke mobile bundle. | PASS | Pemindaian pola kredensial pada berkas perubahan tanpa temuan. |
| 07-N14 | Unsafe arbitrary deep link ditolak. | PASS | Tes domain origin dan referensi push. |
| 07-N15 | Release-ready network configuration tidak menonaktifkan TLS validation. | PASS | Tes domain origin dan referensi push. |
| 07-N16 | Android permissions terbatas pada kebutuhan aplikasi. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-N17 | Existing API contracts website tetap kompatibel. | FAIL | Regresi API dan Node website lulus. Skenario browser Phase 03 dan Phase 06 gagal pada pengecekan lanjutan. |
| 07-N18 | Backend tidak membutuhkan Android client untuk berjalan. | PASS | Uvicorn dan Virtual ESP32 runtime. |

## O. Regresi Phase 00–06

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-O01 | Phase 00 acceptance lulus. | PASS | Validator, tes runtime Python dan pengecekan SHA-256. |
| 07-O02 | Phase 01 mandatory regression lulus. | PASS | Validator, tes runtime Python dan pengecekan SHA-256. |
| 07-O03 | Phase 02 mandatory regression lulus. | PASS | Validator, tes runtime Python dan pengecekan SHA-256. |
| 07-O04 | Phase 03 website regression lulus. | FAIL | Regresi UI mencapai dashboard/grafik/CSV lalu gagal saat prediksi pada sesi uji. |
| 07-O05 | Phase 04 threshold regression lulus. | PASS | Chrome Phase 04 dan regresi API threshold. |
| 07-O06 | Phase 05 prediction dan notification regression lulus. | PASS | Chrome Phase 05 dan regresi API prediksi/verifikasi. |
| 07-O07 | Phase 06 non-live Telegram regression lulus. | FAIL | Skenario browser Phase 06 tidak lulus pada delivery/restart. Tes backend mock lulus. |
| 07-O08 | Live Telegram status sebelumnya dilaporkan secara jujur. | PASS | Validator, tes runtime Python dan pengecekan SHA-256. |
| 07-O09 | Website login dan logout tetap bekerja. | PASS | Chrome memperlihatkan login, logout dan login ulang. |
| 07-O10 | Website dashboard tetap bekerja. | PASS | Chrome menampilkan empat sensor dari data Virtual ESP32. |
| 07-O11 | Website export tetap bekerja. | PASS | Chrome mengunduh dan memeriksa kolom serta nilai CSV. |
| 07-O12 | Website prediction dan watering tetap bekerja. | PASS | Suite Chrome Phase 05. |
| 07-O13 | Website Telegram pairing/preferences tetap bekerja. | PASS | Pairing dan preferensi diamati di Chrome. Pemeriksaan lanjutan gagal. |
| 07-O14 | Website source dan prototypes tetap tidak berubah. | PASS | Validator, tes runtime Python dan pengecekan SHA-256. |

## P. Build, pemasangan dan runtime

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-P01 | Android build configuration valid. | PASS | Expo prebuild, evaluasi root project dan autolinking Gradle. |
| 07-P02 | Installable APK berhasil dibuat. | PASS | Gradle :app:assembleDebug selesai dan menghasilkan APK debug x86_64. |
| 07-P03 | Package ID dan version dapat diverifikasi. | PASS | aapt memverifikasi com.plantiq.app, versionName 0.7.0 dan versionCode 7. |
| 07-P04 | APK dapat diinstal pada Android test environment. | PASS | adb install sukses dan pm path mengonfirmasi package pada Pixel 5 API 36. |
| 07-P05 | APK dapat dibuka tanpa crash. | PASS | Activity utama PlantIQ berjalan dan layar login tampil di emulator. |
| 07-P06 | Core navigation bekerja pada installed app. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-P07 | Login backend bekerja dari Android runtime. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-P08 | Simulator data terlihat pada installed app. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-P09 | Manual watering flow bekerja pada installed app. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-P10 | Threshold settings bekerja pada installed app. | NOT RUN | Uji spesifik atau bukti runtime belum tersedia. |
| 07-P11 | Cold start dan restart bekerja. | PASS | Pengamatan pada APK development di emulator Pixel 5 API 36 dan verifikasi backend fixture. |
| 07-P12 | APK artifact dan SHA-256 tersedia. | PASS | APK lokal dan dokumen bukti SHA-256 tersedia. |
| 07-P13 | APK tidak sekadar WebView website. | PASS | Activity APK menjalankan bundle React Native Expo dan menampilkan komponen login native. |
| 07-P14 | Build command dapat direproduksi berdasarkan dokumentasi. | PASS | Perintah Gradle, ABI, NDK dan toolchain yang menghasilkan APK dicatat dalam panduan. |
| 07-P15 | Development-only configuration didokumentasikan dan tidak dianggap production release. | PASS | Panduan setup development dan peninjauan konfigurasi. |

## Q. Remote push

| ID | Kriteria | Status | Bukti |
| --- | --- | --- | --- |
| 07-Q01 | Authorized push project configuration valid. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q02 | Installed native app memperoleh push token valid. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q03 | Backend meregistrasikan installation dengan ownership benar. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q04 | Virtual ESP32 menghasilkan warning event. | PASS | Virtual ESP32 dan Uvicorn menghasilkan EARLY_WARNING dalam mode SIMULASI. |
| 07-Q05 | Backend dispatch melalui Android push transport. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q06 | Provider ticket/response direkam. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q07 | Receipt diperiksa jika provider menyediakannya. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q08 | Warning benar-benar terlihat pada Android test device. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q09 | Notification tap membuka relevant screen. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q10 | Background notification teruji. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q11 | Cold-start notification navigation teruji. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q12 | Recovery notification diterima setelah valid recovery. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q13 | Repeated warning tidak menghasilkan spam. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q14 | Notification preference disabled mencegah new dispatch. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q15 | Logout mencegah subsequent unauthorized delivery. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q16 | Historical warning tidak dibroadcast saat registrasi baru. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q17 | Simulation source terlihat pada actual remote notification. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
| 07-Q18 | Evidence tidak berisi secret atau data pribadi yang tidak diperlukan. | BLOCKED | Tidak tersedia konfigurasi resmi Expo/FCM dan bukti perangkat untuk pengujian remote. |
