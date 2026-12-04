# Data contract: what a design receives

`scripts/build.py` turns `master.yaml` + a profile into **one JSON file** (the build data) and compiles the
workspace's design (`template/cv.typ`) with it. A design never reads YAML; it only reads this JSON.
That's why any recreated design works with any content.

How a design is compiled: Typst reads files under one root folder only, so `build.py` stages everything into the
workspace's hidden `.build/typst/<pdf name>/` folder (one per output): `lib/cv.typ` (shared helpers, from the skill), the design's own folder
(copied to `/template/`), the workspace's `assets/` (→ `/assets/`), the photo and the JSON. So a design:
imports `"/lib/cv.typ"`; reads its own extra files (logos, icons) relative to itself or from `/assets/`; never uses
a path outside that folder. Fonts come from the skill's `fonts/` and the workspace's `fonts/` (add a person's own
font files there).

```typst
#import "/lib/cv.typ": *
#let d = load-data()
```

All text values are plain strings, already chosen and translated for this CV. A design only lays them out.

| Field | Type | Notes |
|---|---|---|
| `lang` | `"en"`, `"fr"`, `"es"`, `"de"` | Use it in `set text(lang: d.lang)`. |
| `labels` | dict | Section titles in the CV language: `contact, experience, other, education, skills, tools, certifications, languages, interests, present`. **Always use these, never hard-code a heading** (ATS look for standard headings, and the language changes). |
| `name` | string | |
| `headline` | string | The short line under the name. |
| `summary` | string | 2–3 lines. |
| `contact` | list of strings | Email, phone, LinkedIn, website, location, in this order. Only the ones that exist. |
| `contact_fields` | dict | The same values by key (`email, phone, linkedin, website, location`, `none` when missing), for designs that put them in different places. |
| `links` | dict | Contact values that are links (LinkedIn, website): `contact-item(d, c)` makes them clickable. |
| `photo` | string or `none` | Path for `image()` (inside the staged build, e.g. `/assets/photo.jpg`). **Every design must work without a photo.** |
| `experience` | list of jobs | See below. |
| `other_roles` | list of jobs | "Other experience" shown in the job format. |
| `other` | list of strings | "Other experience" one-liners. |
| `education` | list | `{degree, school, dates, meta: [school, dates, specialization?], details: [strings]}` |
| `skills` | list of strings | The person's own labels. |
| `tools` | list | `{label, items: [strings]}`; render as `Label: a, b, c` (plain text, ATS-safe). |
| `certifications`, `languages`, `interests` | lists of strings | |
| `style` | dict | Per-profile sizing overrides as strings (`"8.8pt"`): read with `style(d, "key", default)`. |
| `theme` | dict | Per-person colours/fonts from `content/settings.yaml → theme:`: read with `theme-color(d, "key", "#hex")` and `theme(d, "key", default)`. Each design documents its keys at the top. |

**Job** (`experience`, `other_roles`):

| Field | Type | Notes |
|---|---|---|
| `title` | string | |
| `company` | string | |
| `contract` | string or `none` | e.g. "Full-time", "Internship". |
| `dates` | string or `none` | Already formatted ("Mar 2025 - present"). |
| `location` | string or `none` | Only when the profile asks for it (`show_location: true`). |
| `meta` | list of strings | `[contract, dates]` without the missing ones: `joined((j.company,) + j.meta)` gives "Company \| Full-time \| Mar 2025 - present". |
| `bullets` | list of strings | 0–3. A job with no bullets never reaches the design (build.py warns). |

Any field can be empty: `none`, `""` or `[]`. A design must handle each case without leaving a gap, a stray
separator ("a |  | b") or an empty heading. `scripts/stress_test.py` checks this.

## Helpers in `lib/cv.typ`

| Helper | Use |
|---|---|
| `load-data()` | The data above. |
| `style(d, key, default)` | Size from the profile's `style:`. |
| `theme-color(d, key, "#hex")`, `theme(d, key, default)` | Colours and other per-person theme values. |
| `is-dark(bg)`, `readable-on(bg)` | Text colour that stays readable on a coloured block (auto-contrast). |
| `joined(parts, sep: " \| ")` | Join and skip empty parts. |
| `fit-line(body, maxw)` | Keep one line (email, URL) on one line, shrinking only if needed. |
| `contact-item(d, c)` | A contact value, clickable when it's a link. |
| `contact-row(d, sep: " · ", maxw)` | Contacts on a row, packed by item: never a dangling separator, never a broken email. |

## Rules every design follows

1. **Reading order = what ATS read.** Emit name → headline → (summary) → contact → experience → education →
   the rest. In a two-column design, the sidebar is `place`d last, and contact is emitted early even when it's shown in
   the sidebar. Check with `scripts/ats_check.py`.
2. **Decoration lives in the page `background`** (panels, bands, photo, icons as images): never text there, because
   background text comes first in the ATS stream.
3. **No justification, no hyphenation** (`par(justify: false)`, `text(hyphenate: false)`).
4. **A job never splits** across a page or column (`block(breakable: false)`).
5. **Fill the page**: spread leftover space with fractional spacing (`v(1fr)`) between jobs and sections,
   in every column, so the page never looks packed at the top.
6. **Contact details stay intact**: no invisible characters, no line break inside an email or URL.
7. **Text on colour uses `readable-on()`**: the colours change per person.
