# UI/UX Obsidian & Champagne

Web dan Android Phase 07A menampilkan kelembapan tanah, suhu dan RH. Panel cahaya di prototype frozen adalah referensi historis. Pengurangan kartu, grafik, filter, threshold dan CSV mengikuti [migrasi dua sensor](TWO_SENSOR_MIGRATION.md).

## Telegram Phase 06

Menu Telegram Bot mempertahankan panel telepon dan kartu konfigurasi pada layout existing. Kartu membedakan kesiapan transport, binding, opt-in, dan hasil uji. Pairing membuka dialog dengan masa berlaku kode. Setelah akun terhubung, pengguna dapat mengubah preferensi, menjadwalkan uji, dan memutuskan akun melalui konfirmasi. Status uji mock ditandai sebagai uji lokal. [Bukti browser](evidence/phase06/)

## Prediksi, penyiraman dan notifikasi Phase 05

Panel gelap mengikuti prototype. Data sumber, target WIB dan label SIMULASI berasal dari forecast server. Halaman Prediksi menambahkan titik forecast pada grafik terukur serta riwayat notifikasi dalam tata letak existing. Alert tanaman tampil di area rekomendasi. Dialog siram meminta penyimpanan eksplisit, dan tab Penyiraman menampilkan bukti verifikasi serta riwayat. Pending mempertahankan warning. Kondisi invalid dan offline ditandai. Tidak ada tab baru. [Bukti visual Phase 05](evidence/phase05/)

## Pengaturan Phase 04

Halaman mempertahankan dua panel tanaman/threshold dan perangkat, beserta navigasi, tipografi, warna, field min/maks dan toggle dari prototype. Nama tanaman dan perangkat memiliki aksi simpan terpisah. Data perangkat mencakup ID, jenis, asosiasi, mode, koneksi, komunikasi terakhir dan pengukuran valid terakhir. Preferensi Telegram tetap belum aktif.

Field invalid mendapat pesan di bawah input. Selama penyimpanan, aksi dinonaktifkan. Kegagalan menahan draft. Konflik versi menawarkan muat ulang dengan konfirmasi penggantian draft. Reset memiliki dialog konfirmasi. Polling memperbarui konfigurasi yang bersih dan mempertahankan draft. Ringkasan menunjukkan batas dan status server, termasuk batas nonaktif dan status tidak diketahui.

Website lokal tersedia di `/app/`. Sidebar menjadi navigasi horizontal yang dapat digeser pada layar sempit. Urutan dan ikon keenam menu mengikuti prototype. Tabel dapat digeser dalam panelnya. Ringkasan menempatkan pemilih tanaman/perangkat pada area skenario demo referensi. Warna pilihan sensor, panel prediksi gelap, tipografi, dan susunan kartu dipertahankan. Login, tombol keluar, label sumber dan kontrol filter mendukung sesi dan data backend aktual.

Tampilan memuat, kosong, gagal, invalid, stale dan offline mempunyai teks tersendiri. Tombol coba lagi tersedia saat pengambilan telemetri gagal. Panel prediksi, dialog siram dan konfigurasi bot menampilkan status ketersediaannya. [Pasangan screenshot Ringkasan](evidence/phase03/) · [Perbandingan Pengaturan](evidence/phase04/comparison.png)

Website Phase 03 mengikuti `prototypes/PlantIQ_Obsidian_Champagne(2).html`. Android Phase 07 mengikuti `prototypes/PlantIQ_APK_Prototype(2).html`. Pertahankan layout, ikon, hierarki, spacing, tipografi, dan peran warna CSS dari sumber masing-masing. Warna referensi mencakup Obsidian #332F2B, Espresso #504638, Champagne #EAD5A5, Ivory #F5F3EF dan White #FFFFFF. SHA-256 diverifikasi terhadap manifest. Source produksi berada di `apps/web` dan `apps/mobile`.

- Web memakai navigasi Ringkasan, Riwayat sensor, Prediksi AI, Penyiraman, Telegram Bot, dan Pengaturan. Uji layout desktop dan responsif.
- Android native React Native + Expo memakai lima tab tetap Beranda, Data, Prediksi, Bot, Setelan. Pusat notifikasi dibuka melalui ikon lonceng, penyiraman/riwayat dari Beranda atau Setelan. Pertahankan safe area, target sentuh, fokus dan label aksesibilitas.
- Tambahkan detail rekomendasi, pencatatan dan verifikasi dengan adaptasi visual minimal. Pusat notifikasi menampilkan peringatan aktif dan menyimpan riwayat setelah warning selesai.

## Data, mode dan interaksi

| Keadaan | Perilaku |
|---|---|
| SIMULASI | Label SIMULASI yang terlihat di layar, forecast, CSV dan pesan. Sumbernya instance backend simulasi yang sama. |
| REAL | Tampilkan pembacaan sensor, empat satuan, timestamp WIB, freshness, versi konfigurasi, dan prediksi bila tersedia. |
| Loading | Tunjukkan pemuatan, terutama saat fetch terbaru atau submit. |
| Empty | Jelaskan data belum tersedia dan tampilkan rentang/filter yang dipilih. Phase 03 menampilkan prediksi dan penyiraman sebagai belum tersedia sebelum Phase 05. |
| Error | Tampilkan pesan dan aksi ulang yang sesuai; cegah submit berulang untuk log siram. |
| Offline/stale | Tunjukkan status dan waktu pengukuran valid terakhir. Tampilkan data lama dengan tanda stale, dan alasan saat prediksi unavailable. |

Catat siram melalui form/bottom sheet dengan waktu tindakan, volume opsional positif dan catatan. Simpan melalui API, lalu tampilkan “Menunggu pembacaan sensor terbaru”. Pembacaan lama, invalid, stale atau forecast hilang tidak menyelesaikan verifikasi. Reading baru valid setelah waktu tindakan dan forecast terkait harus sama-sama di atas threshold terbaru. Masih rendah/early mempertahankan warning dan mencatat hasil verifikasi. Perubahan threshold saja tidak menyelesaikan pending. Dengan dua nilai yang pulih, tampilkan recovery dan tambahkan satu event ke history. Skenario dapat diulang melalui runner Phase 02/05 yang mengirim data melalui API.

Telegram Phase 06 menampilkan backend state serta pesan warning/recovery berlabel sesuai sumber. Pairing melalui /start dan kode sekali pakai. Perintah /siram memerlukan konfirmasi. Preferensi Telegram dan push independen dari warning lokal. Pesan yang pernah tampil di Telegram/tray OS tetap merupakan riwayat kanal. Phase 07 menguji izin dan push foreground/background jika dikonfigurasi. Phase 08 membandingkan state lintas kanal. Lihat [acceptance](ACCEPTANCE.md) dan [kontrak API](API_CONTRACT.md).
