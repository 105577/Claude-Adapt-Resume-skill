# Design: their own CV recreated exactly, or a starter

An improvement, never a prerequisite: quick CVs use the closest starter design. Do this when they want their
own design kept exactly.

Goal: `template/cv.typ` is **their** CV design, written in Typst, that reads the build data
([data contract](data-contract.md)) and passes every check with any content. From then on,
only the content changes per application; the design stays theirs.

Keep [design-pitfalls.md](design-pitfalls.md) open the whole time: every item in it has happened before.

## Which path?

Ask: "Do you want to keep the look of your current CV?"

| Situation | Path |
|---|---|
| They have a CV (PDF) whose look they like | **A. Recreate it** |
| Their CV is broken (Word text boxes, unreadable by ATS, they dislike it), or they have none | **B. Starter design**, or **C. a CV they like** |
| They show a CV/template they like (screenshot, PDF, link) | **C. Recreate that one** (same as A, from their example; only recreate a template they're allowed to use, i.e. bought, free or their own, and say so) |

## A / C. Recreate a design

### 1. Measure, don't eyeball
```bash
python3 <skill>/scripts/extract_design.py sources/<cv>.pdf
```
Read the whole output and `.build/extract/design.json`:
- **page**: size (A4 / US Letter), text extent (≈ margins), column starts.
- **fonts**: if a font has no file, ask the person for the font files (OTF/TTF they own → `fonts/` in their workspace).
  If they have none (Canva fonts, Calibri…), propose the closest free font (Google Fonts, OFL) and **show a sample
  of both before choosing**. Never ship a commercial font in a public place.
- **styles**: map each style (size + weight + colour) to a role: name, headline, section title, job title,
  company/dates line, body, sidebar title, sidebar body. Note exact sizes and hex colours.
- **shapes**: panels/bands (with exact position and colour), rules (thickness), images (photo frame position; the
  photo is extracted to `.build/extract/`, and if it's better than the one they gave you, use it).
- **ATS reading**: if it says *not readable* or *name not first*, tell the person plainly: "Today, an ATS reads
  your CV as … . The recreation will look the same but read correctly." That's often the biggest win.

Open `.build/extract/original.png` and look at it next to the numbers.

### 2. Write `template/cv.typ`
- Start from the starter design whose structure is closest (`designs/*/cv.typ`): they already follow every rule.
  Copy it with `python3 <skill>/scripts/use_design.py <name>`, then change it to match. Or write it from scratch with the same rules.
- Put all measured values as named constants at the top (sizes, colours, widths, margins), with a comment saying
  where each comes from. Expose colours as `theme-color(d, "<key>", "#hex")` and document the keys in the header comment.
- Follow the rules in the data contract (reading order, background-only decoration, no justification,
  unbreakable jobs, fr spacing, intact contacts, auto-contrast).
- Reproduce what the design *means*, not the accidents of the original: if the original had uneven gaps or a
  wrapped bullet, the recreation should have the intended regular spacing.

### 3. Build with the ORIGINAL content, then compare
Write `profiles/_original.yaml` that reproduces the old CV's content exactly (custom text allowed:
`{text: "..."}`), so the two can be compared line by line:
```bash
python3 <skill>/scripts/build.py profiles/_original.yaml          # profiles named _* build to .build/, not CVs/
python3 <skill>/scripts/compare.py sources/<cv>.pdf .build/_original.pdf
```
Fix from the top of the page down (an error high up shifts everything below). Iterate until:
- the median offset is under ~1 mm and no line is more than ~2 mm off,
- sizes, colours and fonts match (or the agreed replacement font),
- `side_by_side.png` looks the same to you at a glance.

Then show the person `.build/compare/side_by_side.png` and ask: "Does this look like your CV?" List any deliberate
differences (fixed reading order, substituted font, regularised spacing).

### 4. Make it robust
```bash
python3 <skill>/scripts/stress_test.py profiles/_original.yaml
```
Every case must pass (minimal, maximal, no photo, sparse/long contact, French, dark colours). **Open
`.build/stress/sheet.png` and look at every case** for anything scripts can't see (contrast, balance, a section
that floats, a photo badly cropped). Fix the design, not the test.

### 5. Calibrate the budget
`stress_test.py` ends with a measured budget for this design (longest one-line bullet, word capacity). Write it
into `content/settings.yaml → budget:` with a comment ("calibrated for template/cv.typ, <date>"). Adjust the word
range with the person after they see a full and a light version.

## B. Starter design

```bash
python3 <skill>/scripts/build.py <any profile or variant.yaml> --design classic    # → .build/designs/classic.pdf
python3 <skill>/scripts/build.py <any profile or variant.yaml> --design sidebar
python3 <skill>/scripts/build.py <any profile or variant.yaml> --design banner
```
Show the three previews with **their** content (`.build/designs/*.pdf`, or the PNG each build prints). When they
pick one: `python3 <skill>/scripts/use_design.py <name>` (add `--replace` if a starter is already in place, e.g.
from a quick CV: it swaps the design and its budget; the old design is kept in `.build/`), then adjust colours/fonts in `content/settings.yaml → theme:`
(keys at the top of the design file). Run steps 4 and 5 above.

## Done when
- `template/cv.typ` exists, builds without warnings, `ats_check.py` passes.
- Recreation: the person confirmed it looks like their CV. Starter: they chose it and its colours.
- `stress_test.py` passes and the sheet looks right; the budget is in `content/settings.yaml`.
- Anything the person said about the look is in `content/rules.md`.
- `python3 <skill>/scripts/status.py --confirm design_confirmed "…"` right after the person approves it, then
  `status.py` shows the design done. Any later edit to `template/cv.typ` reopens the step until `stress_test.py`
  passes again (status.py compares the design's fingerprint).

