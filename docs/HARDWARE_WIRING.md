# Hardware, BOM, wiring, dan SOP
Tidak ada jaminan bebas korslet tanpa inspeksi modul fisik. Jangan mengaktifkan daya sampai pinout dan tegangan diverifikasi; panduan hanya untuk rangkaian USB low-voltage. Jangan membuka adaptor listrik AC.

Phase 01–08 memakai Virtual ESP32. Phase 09 memverifikasi BOM, persediaan dan modul fisik (termasuk 3.3 V serta pinout) sebelum pemberian daya. Phase 10 menguji wiring, kalibrasi, firmware dan ingest REAL yang terisolasi. Angka BOM adalah estimasi perencanaan.

## Estimasi BOM Phase 09 (rupiah, belum cek penjual/ongkir)
| Barang (jumlah 1 kecuali komponen pasif/jumper) | Estimasi (ribu) |
|---|---:|
| ESP32 DevKit V1, ESP32-WROOM-32 | 45–70 |
| Capacitive Soil Moisture V1.2, support 3.3 V eksplisit | 15–25 |
| SHT31-D breakout 3.3 V | 30–55 |
| BH1750 GY-302 breakout 3.3 V | 15–30 |
| Breadboard | 15–25 |
| Jumper sesuai header | 10–25 |
| Resistor 10k + 15k, kapasitor 100nF | 3–10 |
| Adaptor USB 5 V berstandar + data cable | 25–45 |
| Box elektronik | 15–35 |
| Cabai pot, media tanam | 25–45 |
| Multimeter | 35–60 |
| Tambahan penahan kabel, label, dll. | 10–20 |
| Total estimasi | 243–445 |
Batas 500 ribu; sisa estimasi minimum 55 ribu sebelum ongkir. Tidak perlu aktuator, relay, pompa, LCD, sensor pH. Pilih board dengan label pin dan regulator jelas; clone punya variasi pinout, output, regulator. Jangan memilih modul 5 V only hanya karena murah.

## Wiring (berdasarkan pin label, bukan urutan kaki)
| Modul | Pin | ESP32 |
|---|---|---|
| Soil V1.2 | VCC | 3V3 |
| Soil V1.2 | GND | GND |
| Soil V1.2 | AO | pembagi resistif → GPIO34 ADC1 |
| SHT31-D | VIN/VCC, GND | 3V3, GND |
| SHT31-D | SDA, SCL | GPIO21, GPIO22 |
| BH1750 | VCC, GND | 3V3, GND |
| BH1750 | SDA, SCL | GPIO21, GPIO22 |
| BH1750 | ADDR (jika ada) | GND / low sesuai modul |

SHT31 umumnya 0x44 (alternatif 0x45); BH1750 ADDR low biasanya 0x23 (high 0x5C). Mulai I2C 100 kHz; scan alamat. Pull-up ke 3.3 V saja; periksa pull-up onboard dan total resistansi, jangan sembarang menambah paralel. GPIO34 input-only ADC1 cocok saat Wi-Fi aktif.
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
4. Uji SHT31 & BH1750 via scan I2C, lalu soil ADC, lalu ketiganya bersamaan. Catat tegangan, alamat, hasil/log, foto aktual. Periksa konektor dan isolasi.
5. Soil probe hanya bagian sensing yang masuk media, elektronik atas kering. SHT31 berventilasi tidak terpapar air/panas sinar langsung. BH1750 tidak terhalang. ESP32 pada box terpisah, kabel dengan strain relief. Adaptor dan perangkat listrik jauh dari pot/air.

## Kalibrasi sederhana Phase 10
Gunakan pot/media yang sama dengan kedalaman konsisten. Catat median ADC kering dan basah pada sampel media yang representatif (bukan merendam bagian elektronik). Ulangi beberapa kali, periksa hasil benar-benar terpisah; jika ADC meningkat dengan basah ubah rumus sesuai urutan titik. Untuk normal inverse: M=100*(ADC_kering-ADC_now)/(ADC_kering-ADC_basah), clamp 0–100; denominator nol/tidak stabil = invalid. Simpan raw, titik referensi, versi kalibrasi dan tanggal. Indeks relatif, bukan VWC/akurasi laboratorium. SHT31 dan BH1750 cek pembacaan lewat kondisi wajar dan alat pembanding bila tersedia; jangan mengklaim kalibrasi pabrik breakout clone tanpa bukti.

Referensi: docs/REFERENCES.md. Spesifikasi final membeli breakout yang cocok, bukan merek DFRobot wajib; datasheet DFRobot hanya referensi prinsip dan model berbeda.
