# Phase 08 — Kinerja dan stabilitas

## Target uji lokal

- 288 pengukuran valid berjarak lima menit pada fixture dengan timestamp historis terkontrol. Replay satu sampel harus menyimpan satu identitas.
- API ingest lokal p95 di bawah 250 ms dan pembaruan Chrome dalam 5 detik pada interval polling uji 1 detik. Angka ini target pengujian workstation, tanpa SLA produksi.
- Stability run selama sedikitnya 900 detik bila layanan lokal dapat bertahan. Virtual ESP32 memakai interval uji 15 detik. Ukur durasi aktual, jumlah sampel, API, browser, worker dan kehadiran Android secara terpisah.

## Pengukuran

| Pengukuran | Hasil |
| --- | --- |
| Fixture 24 jam | 288 pengukuran disimpan, 0 kegagalan, 1 replay tanpa baris tambahan, 18 pemeriksaan layout |
| API ingest pada fixture 24 jam | p50 222,90 ms, p95 579,39 ms pada workstation yang juga menjalankan proses pengujian lain |
| Pembaruan Chrome setelah sampel terakhir | 4.077,11 ms |
| Runtime kontinu | 961,11 detik termasuk pemantauan dan shutdown. Virtual ESP32 exit 0 setelah 61 pembacaan dan 0 retry. |
| SQLite pada runtime kontinu | 61 prediksi dan 0 pembacaan duplikat. Satu event DEVICE_OFFLINE setelah simulator berhenti. Dua entri outbox PENDING karena fixture monitor tidak memiliki recipient aktif. |
| API latest pada runtime kontinu | 324 respons, p50 64,50 ms dan p95 255,14 ms |
| Sinkronisasi Chrome pada runtime kontinu | 60 pembaruan, p50 202,57 ms dan p95 1.157,28 ms, tanpa pageerror |
| Memori saat QA native | Empat sampel selama 76 detik. Android PSS 316.992–328.216 KiB dan backend working set 75,58–87,96 MiB. |

Target p95 ingest 250 ms belum tercapai pada run fixture. Target pembaruan Chrome tercapai. Runtime 15 menit mencakup backend, simulator, Chrome dan dua worker mock. Android tidak aktif pada soak itu. Sampel memori native diambil saat QA interaktif dan belum cukup untuk menilai pertumbuhan jangka panjang. Fixture 7/30 hari belum diuji. CSV website mengikuti halaman riwayat yang ditampilkan. API pagination digunakan untuk menghitung keseluruhan 288 pembacaan.

Jalankan `.\.venv\Scripts\python.exe apps/web/tests/browser_phase08.py` dengan `PLANTIQ_PERFORMANCE_RESULT` diarahkan ke file JSON evidence.

[Fixture 24 jam](../evidence/phase08/performance/historical-288.json) · [Hasil runtime kontinu](../evidence/phase08/performance/stability.json) · [Sampel memori](../evidence/phase08/performance/native-memory.json)
