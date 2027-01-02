# Skill Developer

[Bahasa Indonesia](README.md) · English. Keep both files in step when you change one.

One way of working for every AI coding agent you use. Each agent replies in Bahasa Indonesia, names its mode, sends a plan with trade-offs before it edits anything, works in small parts, and ends each part with the same report. You steer it with a few words and review one small part at a time.

## What is inside

| Path | What it is | Status |
|---|---|---|
| `router/ROUTER.md` | The always-on rules: modes, plan first, trade-offs, approval, size limits, hand-off report | Ready |
| `sync.ps1` | Installs the router and the skills into every agent it finds | Ready |
| `skills/mode-think` | Brainstorm and Discuss: options, evidence, recommendation | Ready |
| `skills/mode-plan` | The plan, approval, one part at a time, and the hand-off report | Ready |
| `skills/mode-slicing` | UI-only work: what may and may not change | Ready |
| `skills/mode-qa` | Writing and running tests, known-bug marks, and the QA report | Ready |
| `skills/audit` | One audit skill for mobile, web, backend, and integration, with P0–P5 levels, per-platform checklists in `references/`, and a scanner in `scripts/scan.py` (needs Python 3) | Ready |
| `router/ROUTER-short.md` | A short router for apps with a text limit, such as ChatGPT | Ready |
| `pack.ps1` | Builds `dist/<skill>.zip` to upload to apps that cannot read folders. `dist/` is not in git | Ready |

The router is always loaded, so its rules apply even when no skill matches the request. Skills hold the longer checklists and load only when a mode needs them.

## Install

```powershell
git clone https://github.com/Aldinorasend/Skill-Developer.git
cd Skill-Developer
powershell -ExecutionPolicy Bypass -File .\sync.ps1
```

On macOS or Linux, run `pwsh ./sync.ps1`. Restart each agent afterwards, because most read their instruction file only when a session starts.

The script writes the router between two markers, `<!-- skill-developer:router:begin -->` and `<!-- skill-developer:router:end -->`. Anything else in the file stays, such as another tool's block. Before it changes a file that has content, it copies the file to `~/.agents/backup/<date-time>/`. It skips agents whose folder does not exist.

Skills are copied whole into `~/.agents/skills/` and `~/.claude/skills/`. Each copy gets a `.skill-developer` file, so the script knows which copies it owns. It refuses to overwrite a skill of the same name that it did not install, and it backs up a copy before replacing it.

| Agent | File the script writes |
|---|---|
| Claude Code (also inside T3 Code) | `~/.claude/CLAUDE.md` |
| Codex | `~/.codex/AGENTS.md` |
| Gemini CLI | `~/.gemini/GEMINI.md` |
| OpenCode | `~/.config/opencode/AGENTS.md` |
| GitHub Copilot CLI | `~/.copilot/copilot-instructions.md` |

| Skill folder | Read by |
|---|---|
| `~/.agents/skills/` | Codex, Cursor, Gemini CLI, Copilot CLI, OpenCode |
| `~/.claude/skills/` | Claude Code. Cursor and OpenCode read it too, so they may list each skill twice |

### Apps that cannot read folders

Claude Desktop, claude.ai, and ChatGPT take skills as zip files. Build them first:

```powershell
powershell -ExecutionPolicy Bypass -File .\pack.ps1
```

Each skill gets one zip in `dist/`. Upload each zip in the app's skill settings. ChatGPT offers skills only on some plans. When a skill changes, run `pack.ps1` again and upload it again.

Paste the router into the app's settings by hand:

| App | Paste this file | Where |
|---|---|---|
| Cursor | `router/ROUTER.md` | Settings, Rules, User Rules |
| Claude Desktop and claude.ai | `router/ROUTER.md` | Settings, Profile, personal preferences |
| ChatGPT | `router/ROUTER-short.md` | Settings, Personalization, custom instructions, the field about how ChatGPT should respond |

When `ROUTER.md` changes, change `ROUTER-short.md` to match.

## Check that it works

```powershell
powershell -ExecutionPolicy Bypass -File .\sync.ps1 -Check
```

Each line says `ok`, `outdated`, or `skip`, and the script exits with code 1 if anything is outdated.

Then open a new session in an agent and send `fix this typo`. It should start with `Mode: Chore` and send a plan in Bahasa Indonesia instead of editing. To see the skills, run `/skills` in Claude Code, or `/skills list` in Gemini CLI and Copilot CLI.

## How to steer

| You write | The agent |
|---|---|
| `brainstorm ways to show promos` | Compares options in a table and recommends one. Edits nothing |
| `explain why the home screen goes blank` | Answers with `file:line` evidence. Edits nothing |
| `audit the home feature` | Reports findings. Edits nothing except the report |
| `write tests for the deal mapper` | QA: writes and runs tests, never app code |
| `slicing the promo card from this design` | Sends a plan for UI-only changes |
| `integrate the promo section with the API` | Sends a plan with the API contract and open questions |
| `refactor the duplicated mapper` | Sends a plan for the clean-up |

| Reply | Meaning |
|---|---|
| `ok`, `go`, `gas` | Approve the whole plan |
| `go part 1`, `gas part 1` | Approve only part 1 |
| `next`, `lanjut` | Start the next part |
| `why option B?` | A question, not approval. The agent answers and waits |
| `no plan`, `tanpa plan` | Skip the plan for this request |
| `stop` | Stop now and report what is done and what is half done |

Indonesian and English words both work.

## Commit suggestions

Agents use the Conventional Commits format `type(scope): description` for suggestions and authorized commits. A lowercase feature or module scope is required. Keep the entire title within 72 characters. Start the English description with a lowercase imperative verb and omit the final period.

```text
feat(search): add category filters
fix(profile): handle missing photos
refactor(shared): simplify date formatting
docs(agents): standardize commit message conventions
```

Choose the type by purpose. Use `feat` for new features, `fix` for bugs, `refactor` for restructuring without behavior changes, and `style` only for code formatting. Other types include `docs`, `test`, `perf`, `build`, `ci`, `revert`, and `chore`. See the [guide to each type](router/ROUTER.md#commit-message-conventions).

For breaking changes, use `type(scope)!: description` and explain the impact and migration steps in a `BREAKING CHANGE:` footer. A suggestion never authorizes a commit or push.

## Change the rules

1. Edit `router/ROUTER.md` or a `SKILL.md` in `skills/`. Keep instructions in English and the output templates in Bahasa Indonesia.
2. Run `.\sync.ps1`, then `.\sync.ps1 -Check`.
3. Run `.\pack.ps1`, upload the changed zips again, and paste the new router text into the apps in the manual table.
4. Commit and push, so other machines get the same version.

Never edit the copies in each agent's file, because the next sync replaces them.

## Which rules win

1. The project's own `AGENTS.md`, `CLAUDE.md`, or similar file, for its paths, commands, and limits.
2. This router.
3. Style rules such as caveman or ponytail, which set only the voice.

## Remove it

Delete everything between the two markers, markers included, in each file from the install table. Delete each skill folder that holds a `.skill-developer` file. Older versions of each file are in `~/.agents/backup/`.
