# PROMPT UTAMA — CODEX VS CODE | PLANTIQ PHASE 00

Gunakan prompt ini untuk acceptance formal Phase 00 jika pengguna meminta. Baca checkpoint PROGRESS.md, gunakan hasil yang tercatat dalam scope-nya, dan lanjutkan dari gate yang masih perlu diterima. 

---

Bertindak sebagai senior software engineer, IoT engineer, ML engineer, dan QA engineer yang teliti. Kerjakan **FINAL ACCEPTANCE Phase 00 — Project Foundation** PlantIQ sesuai gate yang masih perlu diterima.

### A. Baca spesifikasi terlebih dahulu
Baca AGENTS.md, README.md, TASKS.md, PROGRESS.md, CHANGELOG.md, SECURITY.md, docs/FINAL_SPEC.md, docs/ROADMAP.md, docs/HARDWARE_WIRING.md, docs/DATASET.md, docs/AI_PLAN.md, docs/API_CONTRACT.md, docs/UI_UX.md, docs/DEPLOYMENT.md, docs/ACCEPTANCE.md, dan manifest prototypes. Pahami dua prototype final:
- prototypes/PlantIQ_Obsidian_Champagne(2).html
- prototypes/PlantIQ_APK_Prototype(2).html

Jangan mengubah kedua prototype; verifikasi SHA-256 sebelum dan sesudah. Desain final Obsidian & Champagne. APK native React Native + Expo direncanakan pada Phase 07. Website tidak didesain ulang. Alur penyiraman manual dan notifikasi mengikuti spesifikasi, tanpa pompa.

### B. Audit environment dan struktur
1. Pastikan terminal berada pada root dengan AGENTS.md. Cek file yang ada, Python (3.12 direkomendasikan, catat versi yang benar-benar dipakai), Git, Node.js (dibutuhkan nanti, tidak menghalangi health API), VS Code; catat versi sebenarnya. Jangan klaim tools terpasang tanpa uji.
2. Periksa status Git bila repo sudah diinisialisasi. Jika belum, laporkan; jangan membuat commit, push, remote, atau mengubah repo lain. Minta izin sebelum git init jika belum diberikan.
3. Pastikan konfigurasi dan dokumen selaras, tidak ada secret asli, tidak ada folder/data dari project lain.
4. Jalankan validator foundation dan cek integritas file. Jika ada kekurangan yang masih terkait gate Phase 00, tangani dalam scope yang disetujui.

### C. Setup lokal minimal
- Gunakan Python virtual environment `.venv`; jangan memasang dependency global.
- Jika Windows, gunakan `py -3.12 -m venv .venv` atau interpreter yang sudah tersedia, lalu `.\.venv\Scripts\python.exe -m pip install -r apps/backend/requirements-dev.txt`.
- Jika network/install memerlukan izin, minta izin atau catat BLOCKED; jangan mengarang PASS.
- Jalankan:
  - `python scripts/check_foundation.py` (atau interpreter .venv)
  - `python -m unittest discover -s tests -v` menggunakan interpreter .venv
  - `python -m uvicorn plantiq_api.main:app --app-dir apps/backend --host 127.0.0.1 --port 8000`
- Lakukan HTTP GET /health nyata (PowerShell Invoke-RestMethod atau curl) dan cek payload: project PlantIQ, status ok, phase 00, mode foundation. Buka docs jika browser tersedia. Hentikan server setelah tes.
- Jalankan `python scripts/serve_prototypes.py`, cek kedua HTML melalui HTTP GET, dan buka di browser jika tersedia. Jika browser/perangkat tidak tersedia, catat NOT RUN pada verifikasi visual; jangan mengklaim sudah melihat tampilan. Hentikan server setelah tes.
- Jika port digunakan, pilih port alternatif, jangan menghentikan proses yang bukan milik PlantIQ.
- Validasi ulang hash dan dokumen. Jangan mulai database aplikasi, model ML, firmware fisik, React Native, web production, Telegram, Docker, atau deployment pada Phase 00.

### D. Acceptance dan dokumentasi
Bandingkan hasil dengan gate Phase 00 di docs/ACCEPTANCE.md. Hanya tandai lulus jika semua gate wajib benar-benar terpenuhi. Gunakan PASS / FAIL / BLOCKED / NOT RUN. Pengujian visual yang tidak tersedia dan fitur phase berikutnya harus disebutkan apa adanya. Jika tes wajib gagal atau dependency belum tersedia, phase belum PASS.
Perbarui TASKS.md, PROGRESS.md, dan CHANGELOG.md dengan:
- timestamp, environment, perubahan file;
- command yang dijalankan dan hasil nyata;
- jumlah tes PASS/FAIL/skip;
- integritas kedua prototype;
- blocker, keterbatasan, keputusan teknis;
- Phase 01 — Backend, Database & Authentication setelah gate Phase 00 diterima dan disetujui pengguna.

### E. Output terminal/final
Berikan ringkasan Phase 00 yang ringkas dengan tabel acceptance, status keseluruhan, daftar file diubah, status Git tanpa commit/push, serta cara menjalankan ulang. Berhenti. Gunakan roadmap software-first baru saat Phase 01 kelak disetujui. Hentikan pekerjaan pada gate Phase 00.
Jika kredit/context hampir habis, tulis checkpoint dan langkah pertama kelanjutan ke PROGRESS.md, lalu berhenti dengan status jujur. Pada sesi lanjutan, lanjut dari checkpoint setelah audit, bukan mengulang semuanya.

---
