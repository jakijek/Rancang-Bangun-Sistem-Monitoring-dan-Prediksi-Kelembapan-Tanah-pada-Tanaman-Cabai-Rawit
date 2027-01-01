# Phase 08A — Profil dan kinerja

## Metode

Phase 08 melaporkan p95 ingest 579,39 ms saat workload lain juga berjalan. Pengukuran Phase 08A mengirim payload tiga parameter melalui HTTP nyata ke Uvicorn dan database SQLite sementara, dengan 12 warm-up, satu klien dan timestamp historis lima menit. Per run, benchmark menguji replay, jumlah ID unik, jumlah prediksi dan 40 permintaan latest. [Fixture benchmark](../../scripts/phase08a_benchmark.py)

## Profil dan optimasi

Profil sebelum perubahan mengukur 120 ingest lokal. Waktu kumulatif ingest 4,429 detik, pemrosesan job 2,143 detik, dan commit SQLite 0,864 detik. Tercatat 2.040 eksekusi SQL termasuk batas transaksi. Angka kumulatif saling mencakup sehingga tidak dijumlahkan.

Pada jalur sukses, versi lama menulis lalu menghapus job pada transaksi yang sama. Sekarang pembacaan dan hasil keputusan tetap atomik, sementara job retry ditulis ketika savepoint pemrosesan gagal. Worker retry tetap memakai batas dan backoff lama. Tidak ada perubahan API, index, constraint, autentikasi, atau sinkronisasi SQLite.

## Pengukuran 288 pembacaan

| Run | p50 ingest ms | p95 ingest ms | p95 latest ms | Duplikat |
| --- | ---: | ---: | ---: | ---: |
| Phase 08 historis | 222,90 | 579,39 | 255,14 dari soak terpisah | 0 |
| 08A sebelum 1 | 27,56 | 42,23 | 15,11 | 0 |
| 08A sebelum 2 | 31,68 | 79,25 | 22,55 | 0 |
| 08A sebelum 3 | 40,61 | 91,06 | 33,74 | 0 |
| 08A sesudah 1 | 118,42 | 253,77 | 116,12 | 0 |
| 08A sesudah 2 | 106,77 | 231,51 | 107,30 | 0 |
| 08A sesudah 3 | 110,72 | 241,13 | 70,47 | 0 |

Pengujian sesudah perubahan berjalan saat emulator cold boot dan beban host lebih tinggi. Satu dari tiga run melewati 250 ms. Angka ini tidak membuktikan perbaikan latensi sebelum/sesudah. Bukti pengurangan kerja berasal dari jumlah eksekusi SQL serta regresi kegagalan dan retry. [Benchmark sebelum](../evidence/phase08a/benchmark-before.json) · [Benchmark sesudah](../evidence/phase08a/benchmark-after.json)

Sesudah perubahan, profil mencatat 1.800 statement untuk 120 ingest, turun 240. Database 7 hari menyimpan 2.016 pembacaan terukur dan 12 warm-up, dengan 0 gagal, 0 duplikat dan p50/p95 ingest 81,01/192,10 ms. p95 latest 67,08 ms. [Profil sesudah](../evidence/phase08a/profile-after.txt) · [Benchmark 7 hari](../evidence/phase08a/benchmark-7d.json)

