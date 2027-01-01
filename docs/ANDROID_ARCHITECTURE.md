# Arsitektur Android Phase 07

Phase 07A memakai tiga parameter aktif. Grafik, riwayat, setelan dan CSV Android mengikuti pembacaan kelembapan tanah, suhu dan RH.

Aplikasi native memakai React Navigation dengan lima tab Beranda, Data, Prediksi, Bot dan Setelan. Layar Perangkat, Penyiraman dan Pusat Notifikasi berada pada stack utama. React Native menggambar grafik melalui `react-native-svg` dan membuka Android Sharesheet untuk CSV dalam cache aplikasi.

- Acuan visual adalah `prototypes/PlantIQ_APK_Prototype(2).html`. Aplikasi memakai warna Obsidian & Champagne, kartu rekomendasi gelap, baris sensor dan tab dengan ikon garis.
- `state.tsx` menangani sesi di SecureStore, validasi `/auth/me`, pembatalan query dan pengosongan cache saat akun berganti. Cache data backend berada di memori. Android, web dan Telegram memperoleh data dari SQLite melalui backend yang sama.
- `api.ts` mengirim bearer sesi, timeout 10 detik dan pembatalan permintaan. `ui.tsx` memusatkan query interval dari backend. Interval layar mengikuti fokus dan React Query mengikuti foreground aplikasi. Data lama disertai status kesegaran/error.
- Status rekomendasi, episode peringatan, threshold, verifikasi penyiraman dan source berasal dari backend. Grafik mempertahankan nol yang valid serta celah pembacaan kosong atau invalid. Prediksi memakai seri dan label terpisah.
- Pencatatan penyiraman Android memakai service Phase 05 dan tabel provenance terpisah. Website menggunakan rute dan kontrak yang sama seperti Phase 06, dengan nilai `recorded_via: ANDROID` tambahan untuk log baru dari Android.
- Push memakai ledger pengiriman per instalasi. Inbox memisahkan status baca dari episode. Tap menerima ID numerik dan source saja, kemudian mengambil detail dari backend pada sesi aktif. Rute tujuan ditentukan dari tipe event backend.

## Validasi mode

Backend mendefinisikan source `SIMULASI` atau `REAL` dengan database terpisah. Query diberi scope akun, source dan tanaman. Data yang tampil di grafik, riwayat, ekspor dan detail dibatasi pada source backend. SIMULASI memerlukan izin server dan opt-in instalasi untuk remote push.
