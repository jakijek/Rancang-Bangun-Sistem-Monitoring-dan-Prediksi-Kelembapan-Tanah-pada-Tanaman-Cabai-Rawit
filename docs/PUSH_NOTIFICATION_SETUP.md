# Notifikasi Android PlantIQ

Phase 08A menyiapkan APK internal ARM64. Penerimaan remote tetap membutuhkan proyek Expo/FCM dan perangkat yang diotorisasi. Rekam provider dispatch, status receipt, serta notifikasi yang benar-benar tampil di HP sebagai bukti terpisah. [Panduan Android fisik](ANDROID_PHYSICAL_TEST_GUIDE.md)

Phase 07A tetap mengirim warning aktif kelembapan tanah, suhu, RH serta peristiwa perangkat dan penyiraman yang memenuhi kebijakan. Event cahaya lama tidak dikirim ulang.

## Tiga jenis bukti

| Jenis | Cara verifikasi |
| --- | --- |
| Mock | Worker fixture dan SQLite uji membuktikan antrean, payload minimal, retry, status ticket/receipt dan pencabutan token. |
| Lokal | Setelan → Uji notifikasi lokal meminta izin Android dan menampilkan pesan berlabel UJI LOKAL. |
| Remote | APK berkredensial menjalankan token registration, Expo menerima message, FCM meneruskan, dan notifikasi terlihat pada perangkat Android. Tiket dan receipt dicatat tersendiri. |

## Konfigurasi remote

Gunakan proyek Expo dan Firebase yang sudah diotorisasi bagi `com.plantiq.app`. Simpan `google-services.json` lokal dan set `PLANTIQ_GOOGLE_SERVICES_FILE` ke path tersebut saat prebuild. Set `EXPO_PUBLIC_EXPO_PROJECT_ID` ke UUID proyek Expo. FCM HTTP v1 service account untuk pengiriman disimpan di kredensial proyek Expo. Server access token Expo digunakan dari backend apabila fitur enhanced push security diaktifkan.

Rujuk panduan [konfigurasi push Expo](https://docs.expo.dev/push-notifications/push-notifications-setup/), [kredensial FCM v1](https://docs.expo.dev/push-notifications/fcm-credentials/), [Expo Notifications SDK 54](https://docs.expo.dev/versions/v54.0.0/sdk/notifications/) dan [send API, ticket serta receipt](https://docs.expo.dev/push-notifications/sending-notifications/).

Set variabel berikut pada **backend uji** setelah konfigurasi proyek disetujui dan lakukan prebuild/pemasangan APK dengan konfigurasi yang sesuai.

```dotenv
ANDROID_PUSH_ENABLED=true
ANDROID_PUSH_TRANSPORT=expo
ANDROID_PUSH_ALLOW_SIMULATION=true
ANDROID_PUSH_ACCESS_TOKEN=
```

Jalankan `python -m plantiq_api.manage android-push` dengan environment dan database yang sama dengan API. Dari Setelan aktifkan push, beri izin Android, dan aktifkan opt-in SIMULASI untuk uji Virtual ESP32. Threshold tanaman dan preferensi pengiriman tanaman masih berlaku.

Gunakan event baru setelah registrasi. Catat state provider dan observasi perangkat untuk foreground, background serta peluncuran setelah aplikasi ditutup. Periksa navigasi tap dengan sesi valid dan sesi yang memerlukan login. Android dapat membatasi pengiriman setelah force-stop. Mode `mock` hanya menguji antrean.

## Penanganan pengiriman

Worker memisahkan pengiriman dari ingest dan verifikasi penyiraman. Penyimpanan klaim memastikan satu worker memproses satu baris pada satu waktu. Penerimaan dengan hasil ambigu masuk `UNCERTAIN`. Cache ticket memungkinkan receipt diperiksa tanpa mengirim push ulang. `DeviceNotRegistered` mencabut registrasi yang masih cocok dengan generasi token tersebut. Kredensial dan token dikeluarkan dari payload serta respons API. Push menunjukkan judul dengan source dan ID event untuk validasi owner setelah tap.
