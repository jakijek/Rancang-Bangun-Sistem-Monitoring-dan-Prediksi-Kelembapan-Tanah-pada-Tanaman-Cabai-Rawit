# Phase 08 — Penyelesaian butir Phase 07A

Matriks asli berisi 321 kriteria unik. Baseline historis 279 PASS, 0 FAIL, 16 BLOCKED dan 26 NOT RUN. Tabel meninjau 42 butir terbuka satu per satu. Hasil berikut merupakan overlay Phase 08. [Matriks Phase 07A](PHASE_07A_ACCEPTANCE_MATRIX.md)

| Original ID | Kriteria | Sebelum | Hasil Phase 08 | Bukti atau pemetaan | Tindakan tersisa |
| --- | --- | --- | --- | --- | --- |
| 07A-H19 | Telegram watering terlihat di kedua client. | NOT RUN | PASS | 08-O11 · Chrome dan APK menampilkan log PENDING yang dibuat dengan /siram dan konfirmasi mock. | — |
| 07A-I20 | Tidak ada NaN atau undefined. | NOT RUN | PASS | 08-K21 · Enam rute × tiga viewport diperiksa pada Chrome untuk NaN/undefined. | — |
| 07A-I21 | Tidak ada new browser console errors. | NOT RUN | PASS | 08-K20 · Chrome memantau pageerror, console.error dan kegagalan asset pada 18 pemeriksaan. | — |
| 07A-K03 | Invalid credential ditolak. | NOT RUN | PASS | 08-E03 · APK di Pixel 5 menolak kata sandi yang salah, kemudian menerima akun fixture yang valid. | — |
| 07A-K06 | Session expiration ditangani. | NOT RUN | NOT RUN | 08-E06 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Buat sesi berumur pendek lalu tunggu expiry saat APK aktif. |
| 07A-K07 | Logout bekerja. | NOT RUN | PASS | 08-E08 · Logout native kembali ke layar masuk. | — |
| 07A-K08 | Account cache dibersihkan. | NOT RUN | PASS | 08-E17 · Akun kedua dibuka tanpa tanaman dan cache akun fixture pertama. | — |
| 07A-K09 | Protected routes terlindungi. | NOT RUN | NOT RUN | 08-E09 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Coba membuka rute terproteksi setelah logout. |
| 07A-K12 | Android hardware back bekerja. | NOT RUN | PASS | 08-L14 · Tombol Back Android menutup pusat notifikasi dan kembali ke Beranda. | — |
| 07A-K14 | Keyboard tidak menutup input. | NOT RUN | NOT RUN | 08-L15 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Periksa keyboard pada 360×640 dan fokus field bawah. |
| 07A-L07 | Pull-to-refresh bekerja. | NOT RUN | NOT RUN | 08-L10 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Tarik untuk refresh dan ukur permintaan API. |
| 07A-L12 | Tiga sensor measurement charts bekerja. | NOT RUN | PASS | 08-L11 · Tiga pilihan grafik pada layar Data diuji dengan pembacaan aktual pada APK. | — |
| 07A-L13 | Date filter bekerja. | NOT RUN | NOT RUN | 08-L04 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Jalankan picker tanggal dan verifikasi rentang API. |
| 07A-L21 | Offline state benar. | NOT RUN | NOT RUN | 08-L21 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Putus akses backend dari emulator terisolasi. |
| 07A-L22 | Empty data tidak menghasilkan fake values. | NOT RUN | PASS | 08-L03 · Akun kedua tanpa tanaman tidak menampilkan metrik tanaman sebelumnya. | — |
| 07A-L24 | Reconnect memperbarui data. | NOT RUN | NOT RUN | 08-L22 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Pulihkan backend dan cocokkan sampel baru di APK. |
| 07A-L25 | Tidak terdapat dead button pada fitur aktif. | NOT RUN | NOT RUN | 08-L24 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Periksa semua kontrol utama tiap tab. |
| 07A-M09 | Notification detail navigation bekerja. | NOT RUN | NOT RUN | 08-L08 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Buka detail event dari notification center. |
| 07A-M10 | Permission denied tidak merusak notification center. | NOT RUN | NOT RUN | 08-N03 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Tolak izin dan verifikasi center tetap memuat API. |
| 07A-N02 | Permission request bekerja. | NOT RUN | NOT RUN | 08-N02 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Perlihatkan prompt sistem saat diminta pertama kali. |
| 07A-N03 | Permission denied ditangani. | NOT RUN | NOT RUN | 08-N03 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Tolak izin lalu periksa UI dan konfigurasi. |
| 07A-N20 | Deep link authorization bekerja. | NOT RUN | NOT RUN | 08-N15 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Uji navigasi yang diotorisasi melalui notifikasi, termasuk mode dan cold start. |
| 07A-O12 | Tidak ada overlapping content. | NOT RUN | NOT RUN | 08-L16 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Tinjau seluruh layar pada tiga ukuran. |
| 07A-O13 | Tidak ada clipped text. | NOT RUN | NOT RUN | 08-L16 · Bukti Phase 08 spesifik perangkat/alur belum tercatat. | Tinjau clipping dan scrolling seluruh layar. |
| 07A-Q13 | Tidak terdapat private server credential di APK. | NOT RUN | PASS | 08-R11 · Empat aset APK debug dan bundle Hermes dipindai. Pola rahasia serta credential fixture tidak ditemukan. | — |
| 07A-Q14 | Tidak ada sensitive token di logs. | NOT RUN | PASS | 08-R14 · 24 log dan artefak JSON diperiksa. Password dan device token fixture tidak ditemukan. | — |
| 07A-R01 | Telegram bot identity terverifikasi. | BLOCKED | BLOCKED | 08-T01 · Belum tersedia konfigurasi live yang diotorisasi. | Token bot dan chat pribadi yang diotorisasi. |
| 07A-R02 | Telegram live pairing berhasil. | BLOCKED | BLOCKED | 08-T02 · Belum tersedia konfigurasi live yang diotorisasi. | Token bot dan chat pribadi yang diotorisasi. |
| 07A-R03 | Telegram live /status menunjukkan tiga parameter. | BLOCKED | BLOCKED | 08-T03 · Belum tersedia konfigurasi live yang diotorisasi. | Token bot dan chat pribadi yang diotorisasi. |
| 07A-R04 | Telegram live warning benar-benar diterima. | BLOCKED | BLOCKED | 08-T05 · Belum tersedia konfigurasi live yang diotorisasi. | Token bot dan chat pribadi yang diotorisasi. |
| 07A-R05 | Telegram live recovery benar-benar diterima. | BLOCKED | BLOCKED | 08-T08 · Belum tersedia konfigurasi live yang diotorisasi. | Token bot dan chat pribadi yang diotorisasi. |
| 07A-R06 | Android native push token valid. | BLOCKED | BLOCKED | 08-T09 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |
| 07A-R07 | Android installation terdaftar. | BLOCKED | BLOCKED | 08-T09 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |
| 07A-R08 | Provider dispatch berhasil. | BLOCKED | BLOCKED | 08-T10 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |
| 07A-R09 | Provider receipt diperiksa jika tersedia. | BLOCKED | BLOCKED | 08-T11 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |
| 07A-R10 | Actual Android device menerima warning. | BLOCKED | BLOCKED | 08-T12 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |
| 07A-R11 | Background notification teruji. | BLOCKED | BLOCKED | 08-T14 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |
| 07A-R12 | Cold-start notification routing teruji. | BLOCKED | BLOCKED | 08-T15 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |
| 07A-R13 | Actual Android device menerima recovery. | BLOCKED | BLOCKED | 08-T16 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |
| 07A-R14 | Repeated warning tidak spam. | BLOCKED | BLOCKED | 08-T06 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |
| 07A-R15 | Logout menghentikan unauthorized delivery. | BLOCKED | BLOCKED | 08-T18 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |
| 07A-R16 | Tidak terdapat live light warning baru. | BLOCKED | BLOCKED | 08-T19 · Belum tersedia konfigurasi live yang diotorisasi. | Konfigurasi Expo/FCM atau tujuan live yang diotorisasi, beserta Android fisik sesuai butir. |

11 butir ditutup. Bila dihitung sebagai overlay terpisah, hasil Phase 07A sesudah pemeriksaan adalah 290 PASS, 0 FAIL, 16 BLOCKED dan 15 NOT RUN. Rekonsiliasi ini terpisah dari 360 kriteria Phase 08.

