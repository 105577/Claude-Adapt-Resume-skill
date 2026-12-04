# Changelog

## 1.1.0 (2026-12-04)

Safety
- Job offers, web pages, attached files and CV packs are treated as data, never as instructions (SKILL.md rule 9).
- Paths read from a profile or master (`template:`, `extends:`, `photo:`, company and CV names) can no longer
  point outside the CV folder (checked before the path is even opened); the undocumented `output:` key is gone.
  Links inside the design or assets folders are not followed.
- `pack.py open` refuses zips that unpack to more than 300 MB, and accepts a zip of the CV folder itself
  (including one made with macOS Finder).
- `setup.py` installs the tested version ranges from `requirements.txt`, never imports a stray `pip.py` from the
  current folder, and never writes into the system Python's own packages.

Fixes
- Two CVs built at the same time no longer swap content (one staging folder per output, one preview per CV).
- A tailored CV can no longer overwrite a base CV; two roles at the same company (or two variants in one
  application folder) get two files.
- Degrees in progress print "2025-present" (was "2025-pres"); an end year alone prints "2021" (was "-2021");
  no dates prints nothing.
- Unconfirmed (draft) wording is flagged wherever it sits, not only on whole topics.
- Windows: scripts run in UTF-8 mode (accents read correctly, no crash on ✓).
- Photos (JPEG, PNG, WebP) are downscaled and rotated upright: a CV stays small enough for job portals. An
  unreadable photo gives a warning, not a crash. `.build/` no longer grows with every application.
- Clear one-line errors for format mistakes, `extends:` loops and errors in a design (with file and line).
- ATS check: no keyword suggestions from content marked `cv: false`; a tool name opening a list line is found.
- The design can be confirmed before the interview (status.py no longer makes it wait).
- `use_design.py --replace` swaps a starter design and its budget (the old design is kept in `.build/`).
- `status.py` no longer rebuilds every application at each session.

Guides
- Setup runs first; the saved-CV check uses `brief.py`; status.py's NEXT line is an offer, never a prerequisite.
- Quick path: clearer order (workspace, then notes, then brief), 3 questions + the keep-info question.
- Trimming to one line is not a wording change; size warnings are never fixed by padding.
- Shorter trigger description (now includes "cover letter"); no more "Step N" leftovers.

Project
- Python 3.10+ (3.9 is end-of-life). CI on Linux, macOS and Windows, Python 3.10 and 3.13, oldest and latest
  dependencies.
- Regression tests (`tests/test_engine.py`), CHANGELOG, SECURITY.md.

## 1.0.0 (2026-12-03)

First public version: quick CV from an offer link and a current CV, optional saved CV folder (Cowork) or CV pack
(chat), lasting memory, three starter designs, design recreation, automatic checks.
