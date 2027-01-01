# Phase 08A — Audit awal

Audit 2 Januari 2027 WIB. Repository `D:/PlantIQ_Phase_00_Foundation`, cabang `main`, HEAD `e63c666`. Working tree sudah berisi perubahan Phase 07–08. Histori serta artefak lama dipakai sebagai baseline. adb tidak menampilkan perangkat fisik. Skema aktif 0006. [Checkpoint Phase 08](PHASE_08_CONTINUATION.md)

| Item | Baseline |
| --- | --- |
| Phase 08 asli | 360 ID, 318 PASS, 0 FAIL, 20 BLOCKED, 22 NOT RUN |
| Overlay Phase 07A | 290 PASS, 0 FAIL, 16 BLOCKED, 15 NOT RUN |
| Database pengguna | SHA-256 `1575e79fc988fdc80fa54525daca649f5814958f8f49ea9225a1012f7f639ef6` |
| APK debug x86_64 | `a195d88b845979a7fa55e07521d959359264d16e94bcb2945c7dc2f6e73fa8bb` |
| APK standalone x86_64 | `00a1f48acbd7d03dfd6198d665f8a195f99ce6f2bec2ce7b00471ee926cb0155` |
| Dependensi awal | Expo SDK 54, React Native 0.81.5, Metro 0.83.3, image-size 2.0.3 melalui patch aset yang sudah ada |
| Kinerja histori | p50/p95 ingest 222,90/579,39 ms pada run bersama proses lain. p95 latest 255,14 ms dari soak historis. |

Foundation verifier lulus. SHA-256 website prototype `21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0`, APK prototype `5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa` dan manifest `0fe7d8c98f52151779eccb93720dc4b4d8bd5f71946e072ceebcc234e0fd4f6d`. Backend, SQLite test, browser dan emulator diuji dengan fixture khusus.

