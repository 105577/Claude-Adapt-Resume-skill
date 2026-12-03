# Design pitfalls: checklist

Every item below happened while building real CVs with this system. Check each one when recreating or changing
a design. "Check" says how it's caught: automatically (build, stress test, ATS check) or only by **looking**.

## 1. Space and density

| # | Symptom | Fix | Check |
|---|---|---|---|
| 1 | Content packed at the top, empty band at the bottom: the CV looks unfinished. | Spread leftover space with `v(1fr)` between jobs and sections, in **every** column. Never fixed gaps only. | layout_check: column ends > 25 mm above the bottom |
| 2 | Too dense (≈450 words felt crowded) or too sparse (≈200 looked empty). | The right range depends on the design: measure the capacity (stress_test calibration) and keep content at ~60–85% of it. | build: `min/max_main_words` |
| 3 | Sidebar looks empty or its sections bunch at the top. | Minimum number of sidebar items; sidebar sections spread with `1fr`; the sidebar starts under the **measured** height of the block above it. | build: `min_sidebar_items` + look |
| 4 | Lines feel cramped. | Generous leading (≈0.6–0.65em) and spacing between list items. | look |

## 2. Lines and alignment

| # | Symptom | Fix | Check |
|---|---|---|---|
| 5 | Wide gaps between words in a paragraph. | Never justify (`par(justify: false)`); no hyphenation. | look |
| 6 | A bullet wraps onto a 2nd line, often with one lonely word. | One line per bullet: shorter variant (`topic#short`) or reword with the person. The character budget is only an estimate: the PDF measurement decides. | layout_check: wrapped bullets, widows |
| 7 | The summary's last line holds 1–2 words. | Reword (with the person: offer 2 options). | layout_check: widows |
| 8 | Email or LinkedIn URL wraps in a narrow column. | `fit-line()` keeps it on one line. If it gets too small, widen the column or shorten the display. | layout_check: text below 6.5 pt |
| 9 | A contact row wraps and leaves a dangling "·" or "\|" at a line end. | `contact-row()` packs whole items per row. | stress_test: long-contact + look |
| 10 | A job splits across a page or column. | `block(breakable: false)` around each job. | look |
| 11 | Summary not centred in its band / blocks misaligned with the original. | Measure positions (extract_design), compare (compare.py), fix from the top down. | compare.py offsets |
| 12 | Photo badly cropped (forehead cut, face off-centre). | Crop to the frame's exact ratio from a high-resolution original; `fit: "cover"`. | stress_test sheet + look |

## 3. ATS reading order and parsing

| # | Symptom | Fix | Check |
|---|---|---|---|
| 13 | A parser reads the sidebar first (common in Canva/two-column CVs), so the contact comes last. | Emit main content first; `place` the sidebar last; emit contact right after the header even if it's shown in the sidebar. | ats_check: name first, contact in first 12 lines; extract_design flags the original |
| 14 | Removing or renaming a section broke the "Skills" heading for ATS. | Keep standard headings from `d.labels` (Experience, Education, Skills…). | ats_check: section headings |
| 15 | Text in the background (initials, watermark, labels on a panel) comes **first** in the text stream. | The background holds shapes and images only. | ats_check: name in first lines |
| 16 | Icons from icon fonts (phone, mail, LinkedIn glyphs) come out as garbage characters. | Draw icons as SVG/PNG images, or use plain words. | ats_check: garbled characters |
| 17 | Skill bars, star ratings, charts carry no text. | Keep the visual if the person likes it, but put the label as real text. | look |
| 18 | Invisible characters (zero-width spaces to allow wrapping) inside an email/URL make it unrecognisable. | Never insert invisible characters in contact details. | ats_check: email/linkedin as plain text |
| 19 | Fonts not embedded; text pasted as shapes (Canva/Figma "outline text"). | Typst embeds fonts. If extract_design says the original is unreadable, tell the person: the recreation fixes it. | ats_check: fonts; extract_design: readable |

## 4. Content inside the design

| # | Symptom | Fix | Check |
|---|---|---|---|
| 20 | A title-only experience looks broken. | Give it bullets or leave it out. | build warning |
| 21 | A missing field (no location, no contract, no photo) leaves a gap, a stray "\| \|" or an empty heading. | `joined()` skips empty parts; test `none` everywhere. | stress_test: sparse-contact, no-photo |
| 22 | "Other experience" needs two formats: job blocks and one-liners. | Support `other_roles` and `other` (data contract). | stress_test: maximal |
| 23 | French (or German) labels, months and sentences are longer and overflow. | Labels from `d.labels`; budget checked per language. | stress_test: french |
| 24 | The design only worked with the original content: long company names, 3 bullets everywhere or 1 bullet only break it. | Design for any content, not the sample. | stress_test: minimal / maximal |
| 25 | Dark text on a dark panel after the person changed colours (theme keys mean different things in each design). | Text on any coloured block uses `readable-on(bg)`; document theme keys at the top of the design. | stress_test: dark-colours + **look** |
| 26 | Shrink-to-fit makes text unreadably small. | Fix the content or the column, not the size. | layout_check: text below 6.5 pt |

## 5. Recreation specifics

| # | Symptom | Fix | Check |
|---|---|---|---|
| 27 | The original font is commercial or unavailable (Canva fonts, Calibri, Helvetica). | Use the person's own font files if they have them (their `fonts/`), else the closest free font: show both, let them choose. | extract_design: fonts |
| 28 | Eyeballing positions gives a "close but off" copy. | Measure with extract_design; compare with compare.py (median offset < 1 mm). | compare.py |
| 29 | Word/Docs CVs built from tables and text boxes. | Rebuild the *intent* as normal flowing text. | look |
| 30 | A4 vs US Letter; 2-page CVs. | Page size from the original (`theme: paper`). For 2 pages: repeat the name on page 2 and never split a job. | extract_design: paper |
| 31 | Typst: naming a variable `top`, `left`, `bottom`, `right` or `center` shadows the alignment. `place(top + right)` then fails ("cannot add length and alignment"). | Name sizes `top-m`, `margin-l`… | build error |
| 32 | The original had accidents (uneven gaps, a wrapped bullet). | Recreate the intent, not the accident; list deliberate differences to the person. | look + person |
