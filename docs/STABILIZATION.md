# PGR build infrastructure — stabilization candidate

Baseline: build_update + quality_update + optional_pdf_fix. Overlay only changed files. No automatic Git commit or version change. Existing venv is reused; new venv needs no pip. PDF uses a small standard-library writer; Unicode is represented by escaped code points, not native glyphs. Raw logs remain authoritative. Tool version comparisons are advisory; GTK4 OK in TOOLS.txt is not an exact version. Historical reports use stored inventory when present; old sessions lack it. Verify requires an approved baseline and existing artifacts, rebuilds selected targets and checks again; GUI runs remain manual. Source tests are not executable-specific tests.

## Windows acceptance
1. Review diff and version files (`git diff`, `git log`); RC.33 vs RC.35 requires owner decision.
2. `main.bat test`, `main.bat doctor all`, `main.bat build all`, `main.bat run all` (close each window).
3. Review changes, then `main.bat baseline`, `main.bat verify all`, `main.bat run all`, `main.bat status all`, `main.bat report`.
4. In a disposable copy, run negative tests below; never refresh baseline during a corruption test.

| Test | Injection | Expected |
|---|---|---|
| N01 | main.bat invalid | exit 1 |
| N02 | nonnumeric RC.txt | exit 2 on build |
| N03 | unavailable compiler | exit 3 |
| N04 | append #error TEST to main.cpp | exit 4; previous EXE SHA256 unchanged |
| N05 | undefined referenced symbol | exit 5; previous EXE unchanged |
| N06 | failing assertion in unit test | exit 7 |
| N07 | edit source after baseline | check exit 10 |
| N08 | modify EXE bytes in copy | run exit 10, no launch |
| N09 | disconnect network | test/build/report without downloads |
| N10 | compare PATH before/after | unchanged |

## Evidence
Linux: fresh venv without pip, C++ unit program and Python tests, baseline, PDF parser pdfinfo, invalid argument and unavailable native toolchain. Windows regression tests not run here. Existing Windows positive evidence applies to prior revision only. Gate HOLD until Windows acceptance. PDF Unicode glyphs, richer tables, strict tool version enforcement, automated negative tests and full project KД integration remain open.
