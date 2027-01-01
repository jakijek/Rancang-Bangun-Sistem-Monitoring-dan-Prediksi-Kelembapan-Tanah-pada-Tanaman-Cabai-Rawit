# Phase 08 — Audit keamanan dependensi

## Ringkasan pemeriksaan

| Scope | Sebelum | Sesudah | Basis |
| --- | --- | --- | --- |
| Mobile, npm | 0 critical, 4 high, 18 moderate | 0 critical, 0 high, 0 moderate pada lockfile baru | npm audit JSON, versi dan path dari package-lock |
| Python | 6 ID advisori unik pada pip 25.2 | 0 diketahui dari 27 paket setelah pip 26.3.1 | pip-audit 2.10.1 memindai .venv proyek dari venv audit terpisah |
| Website | Chart.js 4.5.1 vendored | OSV tidak mengembalikan advisori untuk versi tersebut | Query npm Chart.js 4.5.1 ke OSV, tanpa lockfile web |

Severity npm menghitung entri paket induk dan paket yang membawa advisori. Detail 22 entri, termasuk ID, path serta versi sebelum dan setelah perubahan, tersedia sebagai [evidence audit](../evidence/phase08/security/dependency-audit.json).

## Temuan tingkat tinggi

| Paket | Path relevan | Remediasi lockfile |
| --- | --- | --- |
| `css-select` | `react-native-svg`, JavaScript runtime | 7.0.0 dengan `css-what` 8.1.0 dan `domutils` 4.1.2 |
| `domutils` | `css-select` dari `react-native-svg`, JavaScript runtime | 4.1.2 |
| `image-size` | Metro, pemeriksaan aset pada bundler | 2.0.3 dengan adapter yang mengirim byte aset, sesuai API parser v2. Script postinstall dibatasi pada Metro 0.83.3 dan image-size 2.0.3. |
| `tar` | Toolchain Expo prebuild/CLI | 8.2.4. Node ≥22 mendukung versi ini. |

Temuan moderate terkait `glob` dan `minimatch` ditangani lewat versi 15.0.21 dan 11.0.33 pada rentang yang terdampak. Dependensi yang masih memerlukan API callback lama tetap memakai glob 7.2.3 dan minimatch 3.1.5. Metro 0.83.8 berhasil mengekspor bundle tetapi menghasilkan error event watcher saat dipakai Expo SDK 54. Versi Metro bawaan SDK 54 dipertahankan bersama parser v2. [Rilis Metro 0.83.8](https://github.com/react/metro/releases/tag/v0.83.8)

## Metode dan artefak

`npm audit`, `npm audit --omit=dev` dan `npm audit --package-lock-only` memakai database advisori registry npm. `pip-audit` memindai environment proyek dari environment tool yang terpisah. Pemindaian pola source mencatat nama file bila ada temuan. `.env`, SQLite pengembangan dan keystore debug berada di luar Git. [npm audit](https://docs.npmjs.com/cli/npm-audit/) · [pip-audit](https://github.com/pypa/pip-audit) · [OSV](https://osv.dev/)

