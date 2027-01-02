# Skill Developer

Bahasa Indonesia · [English](README.en.md). Kalau mengubah satu file, ubah juga yang lain supaya isinya tetap sama.

Satu cara kerja yang sama untuk semua AI coding agent yang kamu pakai. Setiap agent membalas dalam Bahasa Indonesia dan menyebut mode-nya di awal. Sebelum mengedit apa pun, agent mengirim plan beserta trade-off (perbandingan untung-rugi tiap opsi). Pekerjaan dibagi jadi part kecil, dan setiap part ditutup dengan laporan yang formatnya selalu sama. Kamu cukup mengarahkan dengan beberapa kata, lalu mereview satu part kecil setiap kali.

## Isi repo

| Path | Isinya | Status |
|---|---|---|
| `router/ROUTER.md` | Aturan yang selalu aktif: mode, plan dulu, trade-off, approval, batas ukuran, dan laporan hand-off | Siap |
| `sync.ps1` | Memasang router dan skills ke setiap agent yang ditemukan | Siap |
| `skills/mode-think` | Brainstorm dan Discuss: opsi, bukti, rekomendasi | Siap |
| `skills/mode-plan` | Plan, approval, kerja satu part setiap kali, dan laporan hand-off | Siap |
| `skills/mode-slicing` | Kerja khusus UI: apa yang boleh dan tidak boleh diubah | Siap |
| `skills/mode-qa` | Menulis dan menjalankan test, menandai bug yang sudah diketahui, dan laporan QA | Siap |
| `skills/audit` | Satu skill audit untuk mobile, web, backend, dan integrasi. Pakai level P0–P5, checklist per platform di `references/`, dan scanner di `scripts/scan.py` (butuh Python 3) | Siap |
| `router/ROUTER-short.md` | Router versi pendek untuk aplikasi dengan batas panjang teks, seperti ChatGPT | Siap |
| `pack.ps1` | Membuat `dist/<skill>.zip` untuk diupload ke aplikasi yang tidak bisa membaca folder. `dist/` tidak masuk git | Siap |

Router selalu dimuat, jadi aturannya tetap berlaku walaupun tidak ada skill yang cocok dengan permintaan. Skills berisi checklist yang lebih panjang, dan hanya dimuat saat sebuah mode membutuhkannya.

## Cara pasang

```powershell
git clone https://github.com/Aldinorasend/Skill-Developer.git
cd Skill-Developer
powershell -ExecutionPolicy Bypass -File .\sync.ps1
```

Di macOS atau Linux, jalankan `pwsh ./sync.ps1`. Setelah itu restart setiap agent, karena kebanyakan agent hanya membaca file instruksinya saat sesi dimulai.

Script menulis router di antara dua marker (penanda), `<!-- skill-developer:router:begin -->` dan `<!-- skill-developer:router:end -->`. Isi lain di file itu tidak disentuh, misalnya blok milik tool lain.
- Sebelum mengubah file yang sudah berisi, script menyalinnya dulu ke `~/.agents/backup/<tanggal-jam>/`.
- Agent yang folder-nya tidak ada akan dilewati.

Skills disalin utuh ke `~/.agents/skills/` dan `~/.claude/skills/`. Setiap salinan diberi file `.skill-developer`, supaya script tahu salinan mana yang ia pasang.
- Script menolak menimpa skill bernama sama yang tidak ia pasang.
- Sebelum mengganti salinan, script membuat backup-nya dulu.

| Agent | File yang ditulis script |
|---|---|
| Claude Code (termasuk di dalam T3 Code) | `~/.claude/CLAUDE.md` |
| Codex | `~/.codex/AGENTS.md` |
| Gemini CLI | `~/.gemini/GEMINI.md` |
| OpenCode | `~/.config/opencode/AGENTS.md` |
| GitHub Copilot CLI | `~/.copilot/copilot-instructions.md` |

| Folder skill | Dibaca oleh |
|---|---|
| `~/.agents/skills/` | Codex, Cursor, Gemini CLI, Copilot CLI, OpenCode |
| `~/.claude/skills/` | Claude Code. Cursor dan OpenCode juga membacanya, jadi setiap skill bisa muncul dua kali |

### Aplikasi yang tidak bisa membaca folder

Claude Desktop, claude.ai, dan ChatGPT menerima skill sebagai file zip. Buat zip-nya dulu:

```powershell
powershell -ExecutionPolicy Bypass -File .\pack.ps1
```

Hasilnya ada di `dist/`, satu zip untuk setiap skill. Upload setiap zip lewat pengaturan skill di aplikasinya. Di ChatGPT, skills hanya tersedia di paket tertentu. Setiap kali skill berubah, jalankan `pack.ps1` lagi lalu upload ulang.

Router juga harus kamu tempel manual di pengaturan aplikasi:

| Aplikasi | Tempel file ini | Di |
|---|---|---|
| Cursor | `router/ROUTER.md` | Settings, Rules, User Rules |
| Claude Desktop dan claude.ai | `router/ROUTER.md` | Settings, Profile, personal preferences |
| ChatGPT | `router/ROUTER-short.md` | Settings, Personalization, custom instructions, kolom tentang cara ChatGPT merespons |

Kalau `ROUTER.md` berubah, ubah juga `ROUTER-short.md` supaya isinya tetap sama.

## Cek apakah sudah jalan

```powershell
powershell -ExecutionPolicy Bypass -File .\sync.ps1 -Check
```

Setiap baris berisi `ok`, `outdated`, atau `skip`. Kalau ada yang `outdated` (versinya sudah lama), script keluar dengan kode 1.

Lalu buka sesi baru di salah satu agent dan kirim `fix this typo`. Agent harus membalas diawali `Mode: Chore` dan mengirim plan dalam Bahasa Indonesia, tanpa langsung mengedit.

Untuk melihat daftar skills:
- Claude Code: jalankan `/skills`.
- Gemini CLI dan Copilot CLI: jalankan `/skills list`.

## Cara mengarahkan agent

| Kamu tulis | Yang dilakukan agent |
|---|---|
| `brainstorm ways to show promos` | Membandingkan opsi dalam tabel dan merekomendasikan satu. Tidak mengedit apa pun |
| `explain why the home screen goes blank` | Menjawab dengan bukti `file:line`. Tidak mengedit apa pun |
| `audit the home feature` | Melaporkan temuan. Tidak mengedit apa pun selain file laporan |
| `write tests for the deal mapper` | QA: menulis dan menjalankan test, tidak pernah mengubah kode app |
| `slicing the promo card from this design` | Mengirim plan untuk perubahan khusus UI |
| `integrate the promo section with the API` | Mengirim plan berisi kontrak API dan pertanyaan yang belum terjawab |
| `refactor the duplicated mapper` | Mengirim plan untuk merapikan kode |

| Balasan | Artinya |
|---|---|
| `ok`, `go`, `gas` | Setujui seluruh plan |
| `go part 1`, `gas part 1` | Setujui part 1 saja |
| `next`, `lanjut` | Mulai part berikutnya |
| `why option B?` | Ini pertanyaan, bukan approval. Agent menjawab lalu menunggu |
| `no plan`, `tanpa plan` | Lewati plan untuk permintaan ini |
| `stop` | Berhenti sekarang, lalu laporkan apa yang sudah selesai dan apa yang baru setengah jalan |

Kata dalam Bahasa Indonesia maupun bahasa Inggris sama-sama bisa dipakai.

## Saran commit

Agent memakai format Conventional Commits `type(scope): description` untuk saran dan commit yang kamu izinkan. Scope wajib diisi nama fitur atau modul dengan huruf kecil. Judul maksimal 72 karakter. Awali deskripsi bahasa Inggris dengan kata kerja perintah berhuruf kecil dan hilangkan titik di akhir.

```text
feat(search): add category filters
fix(profile): handle missing photos
refactor(shared): simplify date formatting
docs(agents): standardize commit message conventions
```

Pilih tipe berdasarkan tujuan perubahan. Gunakan `feat` untuk fitur baru, `fix` untuk perbaikan bug, `refactor` untuk penataan kode tanpa perubahan perilaku, dan `style` khusus format kode. Tipe lain meliputi `docs`, `test`, `perf`, `build`, `ci`, `revert`, dan `chore`. Lihat [panduan tiap tipe](router/ROUTER.md#commit-message-conventions).

Jika perubahan memutus kompatibilitas, gunakan `type(scope)!: description` dan jelaskan dampak serta langkah migrasi di bagian akhir pesan dengan penanda `BREAKING CHANGE:`. Saran commit tidak memberi izin untuk commit atau push.

## Mengubah aturan

1. Edit `router/ROUTER.md` atau `SKILL.md` di `skills/`. Tulis instruksinya dalam bahasa Inggris, dan template output-nya dalam Bahasa Indonesia.
2. Jalankan `.\sync.ps1`, lalu `.\sync.ps1 -Check`.
3. Jalankan `.\pack.ps1`, upload ulang zip yang berubah, lalu tempel teks router baru ke aplikasi di tabel tempel manual.
4. Commit dan push, supaya komputer lain mendapat versi yang sama.
5. Kalau isi README berubah, ubah juga `README.en.md`.

Jangan edit salinan di file masing-masing agent, karena sync berikutnya akan menimpanya.

## Aturan mana yang menang

1. `AGENTS.md`, `CLAUDE.md`, atau file sejenis milik proyek, untuk path, perintah, dan batas ukuran proyek itu.
2. Router ini.
3. Aturan gaya seperti caveman atau ponytail, yang hanya mengatur gaya bahasa.

## Menghapus

1. Di setiap file pada tabel pemasangan, hapus semua isi di antara kedua marker, termasuk marker-nya.
2. Hapus setiap folder skill yang berisi file `.skill-developer`.

Versi lama setiap file ada di `~/.agents/backup/`.
