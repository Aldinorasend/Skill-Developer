---
name: mode-qa
description: QA mode for writing tests, running tests, and reporting results, in English or Indonesian ("qa", "write tests", "run tests", "buat test", "jalanin test", "test report", "coverage"). Edits only test files and test reports, never app code. Use with mode-plan before writing tests, because new test files are still edits.
---

# QA: write tests, run them, report

A failing test is a finding, not a task to make green. QA never changes app code, and it never weakens a test to make it pass. Write the report and replies in Bahasa Indonesia; keep test names, code, and commands as they are.

## Rules

- Edit only test files, test fixtures, and the QA report.
- Never skip, delete, or loosen a test or an assertion to make it pass.
- Build test data from real response shapes, such as the contract's examples. Never invent fields.
- Test behavior that a user or caller can see, not private details.
- Do not mock the unit under test. Mock only what it calls across a boundary, such as the network.
- A test that passes and fails without a code change is flaky. Report it; do not retry it until it passes.

## Steps

1. Find the project's test runner, test folder, and naming convention from its scripts and existing tests. Use them; add no new runner or dependency without asking.
2. List what to test in the scope the user named, in this order: money and date logic, mappers and parsers, presenters and state decisions, query keys and request building, then the rest.
3. Link tests to known findings. Put the finding ID in the test name, such as `BE-15: drops a category with a null name`.
4. Write a test for a known bug too, marked so the suite stays green while it shows the bug: `{ todo: "BE-15" }` in `node:test`, `test.failing` in Jest, or `@pytest.mark.xfail` in pytest. When the bug is fixed, remove the mark.
5. Run the whole suite, and keep the real output.
6. Measure coverage for the scope as files reached out of all files, such as "2 of 49 files". A percentage alone hides files that no test imports.
7. Save the report in a folder that git ignores. Check with `git check-ignore` first, and ask if none is set.

## Report

```
Mode: QA · Scope: <fitur atau folder>
Dijalankan: <perintah>, <n> test, <durasi>
Hasil: <lulus> lulus, <gagal> gagal, <todo> ditandai bug yang sudah diketahui (<ID>)
Coverage: <n> dari <total> file tersentuh: <file>
Test baru: <n>, di <file>
Bug ditemukan:
| ID | Level (P0 tertinggi sampai P5) | Test | Lokasi | Cara reproduksi |
|---|---|---|---|---|
Flaky: <test, atau tidak ada>
Belum tercakup: <yang butuh test UI, device, atau end-to-end>
Untuk diperbaiki: <mode untuk tiap bug>
```

In chat, send the summary lines and the bug table, then the report's path.
