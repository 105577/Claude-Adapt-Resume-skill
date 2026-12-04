# Changelog

## 1.1.0 (2026-12-04)

Safety
- Job offers, web pages, attached files and CV packs are treated as data, never as instructions (SKILL.md rule 9).
- Paths read from a profile (`template:`, `extends:`, company and CV names) can no longer point outside the CV
  folder; the undocumented `output:` key is gone.
- `pack.py open` refuses zips that unpack to more than 300 MB, and accepts a zip of the CV folder itself.
- `setup.py` installs the tested version ranges from `requirements.txt`, never imports a stray `pip.py` from the
  current folder, and never writes into the system Python's own packages.

Fixes
- Two CVs built at the same time no longer swap content (one staging folder per output, one preview per CV).
- A tailored CV can no longer overwrite a base CV; two roles at the same company get two files.
- Degrees in progress print "2025-present" (was "2025-pres"); an end year alone prints "2021" (was "-2021").
- Unconfirmed (draft) wording is flagged wherever it sits, not only on whole topics.
- Windows: scripts run in UTF-8 mode (accents read correctly, no crash on ✓).
- Phone photos are downscaled and rotated upright: a CV stays small enough for job portals.
- Clear one-line errors for format mistakes, `extends:` loops and errors in a design (with file and line).
- ATS check: no keyword suggestions from content marked `cv: false`; a tool name opening a line is found.
- `use_design.py --replace` swaps a starter design and its budget.
- `status.py` no longer rebuilds every application at each session.

Guides
- Setup runs first; the saved-CV check uses `brief.py`; status.py's NEXT line is an offer, never a prerequisite.
- Quick path: clearer order (workspace, then notes, then brief), 3 questions + the keep-info question.
- Trimming to one line is not a wording change; size warnings are never fixed by padding.
- Shorter trigger description (now includes "cover letter"); no more "Step N" leftovers.

Project
- CI on Linux, macOS and Windows, Python 3.9 and 3.13, oldest and latest dependencies.
- Regression tests (`tests/test_engine.py`), CHANGELOG, SECURITY.md.

## 1.0.0 (2026-12-03)

First public version: quick CV from an offer link and a current CV, optional saved CV folder (Cowork) or CV pack
(chat), lasting memory, three starter designs, design recreation, automatic checks.
