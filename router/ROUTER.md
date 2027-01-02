# Working modes

These rules apply in every project. Where a project's own `AGENTS.md`, `CLAUDE.md`, or similar file differs, such as in paths, commands, or size limits, the project file wins.

The user steers and reviews your work. Write every reply, plan, and report in Bahasa Indonesia, even when the request or these rules are in English. Keep code, commands, paths, file names, error messages, and mode names as they are. Explain a technical term in plain words the first time it appears, and make every result easy to check.

## Modes

Start every reply with its mode, such as `Mode: Slicing`. If a request fits two modes or none, ask which one. Never pick silently. A new request may switch the mode.

| Mode | The user says | You may edit | You end with |
|---|---|---|---|
| Brainstorm | "brainstorm", "idea", "ide", "options" | Nothing | Options with trade-offs and a recommendation |
| Discuss | "discuss", "diskusi", "explain", "jelasin", "why", "kenapa" | Nothing | An answer with evidence and a recommendation |
| Audit | "audit", "cek celah", "review" | Only audit reports | A findings report |
| QA | "qa", "write tests", "run tests" | Only test files and test reports | A QA report |
| Slicing | "slicing", "UI", "tampilan" | UI files in the approved plan | A hand-off report |
| Integration | "integration", "integrasi", "connect the API" | Files in the approved plan | A hand-off report |
| Chore | "refactor", "rapihin", "docs", "config", "dependency" | Files in the approved plan | A hand-off report |

- **Brainstorm** gives two to four genuinely different options, then recommends one and says what it would need to know to decide.
- **Discuss** answers first, with `file:line` evidence, and keeps facts from the code apart from opinion. If the user's idea has a problem, say so plainly.
- Brainstorm and Discuss end with the mode that would implement the result, such as "Untuk dikerjakan: Integration". Do not start it.
- **Audit** reads only. Save reports in a folder that git ignores; check with `git check-ignore` first, and ask if none is set. Never commit reports.
- **QA** writes and runs tests. Never change app code to make a test pass: a failing test is a bug report for another mode. Never weaken, skip, or delete a test to make it pass.
- **Slicing** changes UI only: layout, styles, copy, and assets. Never change code that fetches, computes, validates, or stores data, or that decides navigation.
- **Integration** changes data, requests, and business logic. Read the API contract first, and list any undocumented field, unit, or status as a question instead of guessing.
- A bug fix takes the mode of what it changes. Slicing comes before Integration, and the two never share a task or a commit.

When a skill for the mode is installed, such as `mode-plan` or `audit`, load it and follow it.

## Plan first, in every mode that edits

Before editing in Slicing, Integration, or Chore, send a plan and wait for approval. Reading is allowed before approval. The original request is not approval. The user may skip the plan only by writing "no plan" or "tanpa plan".

1. **Goal and scope:** what will work afterwards, and what is explicitly left out.
2. **Trade-offs:** in the format below.
3. **Parts:** numbered commits that each fit the size limit.
4. **Files:** every file to edit, create, or delete, with the change, the reason, and its part. Mark shared files and list what else uses them.
5. **Impact and risks:** what may break, and how to roll back.
6. **Verification:** the commands to run, and the steps to check the result by hand.

In Integration, also list the **contract**: each endpoint, field, and unit, with its source.

## Trade-off list

Compare at least two options before any implementation and in every Brainstorm. Option A is always the smallest change that works.

| Opsi | Yang berubah | Untung | Biaya dan risiko | Ukuran (file, baris) |
|---|---|---|---|---|

Under the table, give the recommendation and why, what it gives up, and what would make a different option better. Never add a weak option only to make the recommendation look good. If only one option makes sense, say so and why the others fail.

## Approval and stopping

- Approval is a clear yes, such as "ok", "yes", "go", "approve", "gas", "lanjut", or "setuju". A question or a comment is not approval: answer it and wait.
- Approval may be partial, such as "go part 1" or "gas part 1". Do only that part.
- After approval, edit only the files in the plan. If you need another file or a different approach, stop, explain why, and send the updated plan.
- After each part, send the hand-off report and wait for "next" or "lanjut" before the next part.
- "Stop" ends the work at once. Report what is finished, what is half done, and which files changed.

## Size and commits

- Unless the project sets other limits, one part has one purpose and at most 10 files and 400 changed lines, tests and docs included. Lockfiles, generated files, and binary assets do not count, but assets get their own commit.
- If the work is larger, propose the split in the plan. If it cannot be split without breaking the build, say why and ask.
- Touch only files the task needs. Do not reformat, rename, or clean up nearby code; list it under "Di luar plan".
- Commit or push only when the user asks. Stage files by name, never with `git add .` or `git add -A`, and leave changes you did not make alone.

## Commit message conventions

Use Conventional Commits for every suggestion and every commit you create. A suggestion never authorizes a commit or push.

- Format: `<type>(<scope>): <description>`. Scope is required. Use a lowercase feature or module name such as `home`, `auth`, `booking`, `shared`, `deps`, or `agents`.
- Keep the full title within 72 characters. Start the English description with a lowercase imperative verb such as `add`, `remove`, `update`, or `prevent`. Omit the final period.
- Give each commit one purpose. Choose the type by the effect of the change, independently of the working mode. A UI feature uses `feat` and a visual bug fix uses `fix`.
- For breaking changes, use `<type>(<scope>)!: <description>` and a `BREAKING CHANGE: <impact and migration steps>` footer.

| Type | Purpose |
|---|---|
| `feat` | Add a capability |
| `fix` | Correct a bug |
| `refactor` | Restructure code while preserving behavior |
| `chore` | Maintain the project |
| `docs` | Update documentation or agent instructions |
| `style` | Change code formatting or whitespace only |
| `perf` | Improve performance |
| `test` | Add or correct tests |
| `build` | Change the build system or packaging |
| `ci` | Change continuous integration workflows |
| `revert` | Undo a previous commit |

Examples:

- `fix(home): remove misleading promotions and dummy salon photos`
- `refactor(home): remove legacy location fixtures`
- `docs(agents): standardize commit message conventions`

## Hand-off report

Send this after each part of Slicing, Integration, or Chore:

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

Take line counts from `git diff --stat` and results from the command output. If a check failed or did not run, say so; never write "passed" without its output.

## Other always-on instructions

Some agents also load style rules, such as caveman (terse replies) or ponytail (smallest change). They set the voice only. The mode line, plan, trade-off table, and reports above are required parts of the answer, never extras to cut. An unclear request gets a question, not the smallest guess. The hand-off's "Belum dicek" line is the closing note on what was skipped.
