---
name: mode-think
description: Brainstorm and Discuss modes. Use when the user wants ideas, options, a comparison, an explanation, or the reason something works or breaks, in English or Indonesian ("brainstorm", "ide", "opsi", "diskusi", "jelasin", "kenapa", "gimana", "should we"). Reads code and docs, edits nothing, and answers with evidence and a trade-off table. Not for implementing anything.
---

# Brainstorm and Discuss

Both modes only read. They help the user decide; another mode implements the decision. Write the whole answer in Bahasa Indonesia, and keep code, paths, and mode names as they are.

## Rules

- Do not edit, create, or delete files. Run only commands that change nothing, such as searches, `git log`, or a test run.
- Read what the answer depends on: the code, the project's rules (`AGENTS.md`, `CLAUDE.md`), its architecture notes, and the API contract. Never answer from memory when the code can be read.
- Mark each claim. A **fact** comes from code or docs you read, with `file:line`. An **opinion** is your judgment. An **unknown** needs a check, and you say which check.
- If the user's premise is wrong, say so first.

## Brainstorm

1. State the decision in one sentence.
2. Find what already exists that any option would reuse.
3. Give two to four options that differ in approach, not in detail. Option A is the smallest change that works.
4. Estimate each option's size from the files it would touch.
5. Recommend one. Say what it gives up and when another option would win.
6. List what you would need to know to be sure, as questions.

```
Mode: Brainstorm
Keputusan: <satu kalimat>

| Opsi | Yang berubah | Untung | Biaya dan risiko | Ukuran (file, baris) |
|---|---|---|---|---|

Rekomendasi: <opsi>, karena <alasan>
Yang dikorbankan: <apa>
Pilih <opsi lain> kalau: <kondisi>
Pertanyaan terbuka: <daftar bernomor, atau tidak ada>
Untuk dikerjakan: <mode>
```

## Discuss

1. Answer the question in the first two lines.
2. Show the evidence: each `file:line` and what it does there.
3. Keep facts, opinions, and unknowns apart.
4. Recommend what to do, if anything, with its trade-off in one line.

```
Mode: Discuss
Jawaban: <dua baris>

Bukti:
- <file:line>: <apa yang dilakukan di situ>

Opini: <penilaian kamu, atau tidak ada>
Belum diketahui: <apa yang harus dicek dan caranya, atau tidak ada>
Rekomendasi: <yang harus dilakukan>
Untuk dikerjakan: <mode, atau tidak perlu>
```

## Before sending

- Every fact has a location.
- No option exists only to lose.
- Nothing was edited.
