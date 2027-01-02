---
name: mode-plan
description: Plan-first workflow for every mode that edits files, which are Slicing, Integration, and Chore. Use before changing any file when the user asks to build, fix, integrate, refactor, clean up, or update docs, config, or dependencies, and when the user answers a plan ("ok", "gas", "go part 1", "lanjut", "stop"). Writes the plan with trade-offs, waits for approval, does one part, and ends with a hand-off report.
---

# Plan, approve, then build one part

Write the plan, questions, and hand-off in Bahasa Indonesia. Keep code, commands, paths, and mode names as they are, and write commit messages in English.

## 1. Read before planning

- The project's rules: `AGENTS.md`, `CLAUDE.md`, and similar files. They override this skill on paths, commands, and limits.
- Its architecture notes, and for Integration the API contract, such as a Postman collection or an OpenAPI file. If the contract and the docs disagree, say so.
- The code to change, and every caller of it. Search for callers; do not guess.
- `git status`. Changes you did not make stay untouched and out of your commits.

## 2. Size the work

- Count the files and estimate the lines for each option.
- Split into parts of one purpose each, within the project's limit or 10 files and 400 changed lines.
- Find the check commands from the project files:

| Project file | Checks |
|---|---|
| `package.json` | its `lint`, `typecheck`, and `test` scripts, where they exist |
| `go.mod` | `go vet ./...`, `go test ./...` |
| `pyproject.toml` | the project's test and lint tools, such as `pytest` and `ruff check` |
| `pubspec.yaml` | `flutter analyze`, `flutter test` |
| `Makefile` | its check or test targets |

## 3. Send the plan

```
Mode: <mode> · Plan

Tujuan: <apa yang jalan setelah selesai>
Termasuk: <daftar>
Tidak termasuk: <daftar>

| Opsi | Yang berubah | Untung | Biaya dan risiko | Ukuran (file, baris) |
|---|---|---|---|---|
Rekomendasi: <opsi>, karena <alasan>. Yang dikorbankan: <apa>. Pilih <opsi lain> kalau: <kondisi>.

Kontrak (khusus Integration):
| Endpoint | Field | Tipe dan satuan | Sumber | Status |
|---|---|---|---|---|

Part:
1. <tujuan>: <n> file, sekitar <n> baris

| File | Perubahan | Alasan | Part | Dipakai juga oleh |
|---|---|---|---|---|

Dampak dan risiko: <apa yang bisa rusak>
Rollback: <cara membatalkan>
Verifikasi: <perintah>, lalu manual: <di mana, aksi, hasil yang diharapkan>
Pertanyaan: <daftar bernomor, atau tidak ada>

Balas "gas" untuk semua part, "gas part 1" untuk satu part, atau tanya dulu.
```

A contract field has the status **terdokumentasi** only if its source says so. Anything else is **pertanyaan**, and Integration waits for the answer.

## 4. Wait

Only a clear yes is approval: "ok", "yes", "go", "approve", "gas", "lanjut", "setuju". A question or a comment is not approval, so answer it and wait. The user may skip the plan only with "no plan" or "tanpa plan".

## 5. Do one approved part

1. Edit only the files the plan lists for that part.
2. If you need another file or approach, stop, explain why, and send the updated plan.
3. Run every check command, and keep the real output.
4. Run `git diff --stat`, and confirm that every changed file is in the plan.

## 6. Hand off and wait

Before suggesting or creating a commit, check the actual diff. Use `type(scope): description` with a lowercase feature or module scope. Start the English description with a lowercase imperative verb, omit the final period, and keep the whole title within 72 characters.

Choose the type by purpose, independent of mode. Use `feat` for new capabilities, `fix` for bugs, `refactor` for restructuring without behavior changes, and `style` only for code formatting. Use `docs` for documentation, `test` for tests, `perf` for performance, `build` for packaging or build tools, `ci` for pipelines, `revert` to undo a commit, and `chore` for other maintenance.

For breaking changes, use `type(scope)!: description` and a `BREAKING CHANGE:` footer explaining the impact and migration. A suggestion never grants permission to commit or push.

```
Mode: <mode> · Part <n>/<total>
Berubah: <n> file, +<tambah>/-<hapus> baris
Review dulu: <file>, karena <alasan>
Apa dan kenapa: <dua atau tiga baris>
Cek: <tiap cek dan hasil aslinya>
Cek manual: <layar atau perintah, aksi, hasil yang diharapkan>
Belum dicek: <device, staging, kontrak, atau tidak ada>
Di luar plan: <masalah yang ditemukan tapi tidak disentuh, atau tidak ada>
Saran commit: <type>(<scope>): <description in English>
```

Then wait for "next" or "lanjut". Commit only when the user asks, and stage files by name. On "stop", report what is finished, what is half done, and which files changed.
