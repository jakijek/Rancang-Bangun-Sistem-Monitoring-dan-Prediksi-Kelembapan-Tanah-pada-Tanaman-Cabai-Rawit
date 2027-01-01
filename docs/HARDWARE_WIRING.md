# Hardware, BOM, wiring, dan SOP
Tidak ada jaminan bebas korslet tanpa inspeksi modul fisik. Jangan mengaktifkan daya sampai pinout dan tegangan diverifikasi; panduan hanya untuk rangkaian USB low-voltage. Jangan membuka adaptor listrik AC.

Phase 01–08 memakai Virtual ESP32. Phase 09 memverifikasi BOM, persediaan dan modul fisik (termasuk 3.3 V serta pinout) sebelum pemberian daya. Phase 10 menguji wiring, kalibrasi, firmware dan ingest REAL yang terisolasi. Angka BOM adalah estimasi perencanaan.

## Estimasi BOM Phase 09 (rupiah, belum cek penjual/ongkir)
| Barang (jumlah 1 kecuali komponen pasif/jumper) | Estimasi (ribu) |
|---|---:|
| ESP32 DevKit V1 30 Pin Type-C CP2102, ESP32-WROOM-32 | 45–70 |
| Capacitive Soil Moisture V1.2, support 3.3 V eksplisit | 15–25 |
| DHT22/AM2302 modul tiga pin | Sudah dimiliki menurut pengguna |
| Breadboard 400 titik | 15–25 |
| Jumper Male-to-Female dan Male-to-Male | 10–25 |
| Resistor 10 kΩ dan 15 kΩ 1/4 W 1%, kapasitor keramik 100 nF | 3–10 |
| Adaptor USB 5 V berstandar + kabel data USB Type-C | 25–45 |
| Box elektronik | 15–35 |
| Cabai pot, media tanam | 25–45 |
| Multimeter | 35–60 |
| Tambahan penahan kabel, label, dll. | 10–20 |
| Subtotal estimasi item lain | 198–360 |
Batas 500 ribu. Subtotal mengecualikan DHT22 karena harga pembeliannya tidak tercatat. ESP32 dan DHT22 sudah ada menurut pengguna. Sensor tanah masih ditunggu. Periksa label dan regulator pada unit yang sebenarnya.

## Wiring (berdasarkan pin label, bukan urutan kaki)
| Modul | Pin | ESP32 |
|---|---|---|
| Soil V1.2 | VCC | 3V3 |
| Soil V1.2 | GND | GND |
| Soil V1.2 | AO | pembagi resistif → GPIO34 ADC1 |
| DHT22/AM2302 | VCC/+ | 3V3 setelah kompatibilitas modul dikonfirmasi |
| DHT22/AM2302 | DATA/S | GPIO21 |
| DHT22/AM2302 | GND/− | GND |

DHT22 memakai satu jalur data digital pada GPIO21. GPIO22 tidak diperlukan. Ikuti label PCB, periksa pull-up onboard dan ukur tegangan jalur data sebelum menyambungkannya ke ESP32. Jika modul belum memiliki pull-up, gunakan resistor ke 3V3 sesuai datasheet modul. Rangkaian referensi AM2302 menggunakan 5,1 kΩ. Tunggu lebih dari dua detik setelah daya masuk, beri jarak setidaknya dua detik antar pembacaan DHT22, dan pertahankan pengiriman nominal lima menit. [Datasheet Aosong AM2302](https://aosong.com/uploadfiles/2025/04/20250417105409216.pdf)
```
AO soil ---- R1 10k ----+---- GPIO34
                       |
                      R2 15k
                       |
                      GND
Node GPIO34 ---- C 100 nF ---- GND
```
Pada AO <=3.3 V, node sekitar 0.6 x AO (maks 1.98 V). Resistor bukan izin menyambungkan 5 V. C nonpolar; gunakan ground bersama. Konfigurasikan ADC attenuation sesuai rentang node dan core yang tersedia; periksa millivolts dengan multimeter. Median pembacaan beberapa sample dan tunggu stabil. Jangan menggunakan asumsi tegangan supply atau pin posisi clone.

## SOP wiring dan pengujian Phase 10
1. Cabut USB/semua daya. Cek board, kabel, pinout produk, kompatibilitas 3.3 V, tidak ada logam terbuka. Cek rail 3V3-GND resistansi/kontinuitas saat tidak diberi daya; bunyi singkat kapasitor bukan otomatis short, cek ohm stabil. Jika ragu berhenti.
2. Gunakan satu sumber daya USB saja; jangan beri 5 V/VIN dan 3V3 external bersama USB. Cek 3.3 V rail dan arus/kemampuan regulator sesuai spesifikasi board. Jangan ukur resistansi rangkaian berdaya.
3. Pasang satu sensor per tes. Selalu matikan sebelum mengubah kabel. Cek tegangan output analog sebelum menghubungkan GPIO34; supply/sinyal tidak boleh melampaui rating. Jika panas, bau, brownout atau pembacaan aneh, cabut daya.
4. Uji DHT22 terpisah, lalu soil ADC, lalu kedua sensor bersamaan saat seluruh modul tersedia. Catat tegangan dan hasil pembacaan. Periksa konektor dan isolasi.
5. Soil probe hanya bagian sensing yang masuk media, elektronik atas kering. Tempatkan DHT22 di lokasi berventilasi, terlindung dari air dan panas matahari langsung. ESP32 pada box terpisah, kabel dengan strain relief. Adaptor dan perangkat listrik jauh dari pot/air.

## Kalibrasi sederhana Phase 10
Kalibrasi setelah divider final terpasang. Gunakan pot/media yang sama dengan kedalaman konsisten. Catat median ADC kering dan basah pada sampel media representatif tanpa merendam bagian elektronik. Ulangi beberapa kali, periksa pemisahan hasil, dan sesuaikan rumus bila ADC meningkat dengan basah. Untuk arah inverse gunakan M=100*(ADC_kering-ADC_now)/(ADC_kering-ADC_basah), dibatasi pada 0–100. Denominator nol atau kalibrasi tidak stabil berarti hasil invalid. Simpan raw, titik referensi, versi kalibrasi dan tanggal. Angka ini adalah indeks relatif. Bandingkan DHT22 dengan alat pembanding bila tersedia dan catat kondisi pengukuran.

Referensi: docs/REFERENCES.md. Spesifikasi final membeli breakout yang cocok, bukan merek DFRobot wajib; datasheet DFRobot hanya referensi prinsip dan model berbeda.
