# Apply: tailor a CV to one offer, from their saved CV

Goal: in a few minutes, a one-page CV tailored to the offer, a short honest analysis, and (if wanted) a short
note, all from their saved info, in their design, without warnings. No saved CV yet? Use [quick.md](quick.md).

Example: `<skill>/examples/demo/applications/2026-12-fieldnote-growth-marketer/`.

The person usually just sends a link. Do everything below without asking them anything, except the questions in
step 4 and anything unconfirmed. In a plain chat (no folder), first read [chat.md](chat.md).

## Workflow

0. **Brief**: `python3 <skill>/scripts/brief.py`, and read all of it (rule 8 in SKILL.md): their job search,
   what not to claim, their rules, open questions, earlier applications (same company before? say so).
   If the offer conflicts with their job search (a deal-breaker, the wrong city), say it in one line before
   building, and build anyway if they want.
1. **Save the offer**: `applications/<YYYY-MM>-<company>-<role>/job.md`: full text, URL, date fetched. Fetch the
   link with your web tool. Some job sites block it (LinkedIn often does): then ask them to paste the offer's text,
   or to send the company's own careers-page link. Never tailor from the job title alone.
2. **Pick the closest target** (`content/targets.yaml`) and write `variant.yaml`:
   ```yaml
   extends: profiles/<target>.yaml
   company: <Company>            # used in the PDF name
   ```
   Override only what the offer needs:
   - `headline`: the job title, or close, **if** it's an honest description (must exist in master; add it there).
   - `summary`: pick, or write 2 options in their voice for them to choose (into master).
   - `experience`: reorder bullets, swap topics/variants to put the offer's requirements first.
   - `skills` / `tools`: reorder so the offer's words come first; drop irrelevant ones.
   - `lang: fr` (etc.) when the offer is in another language: every printed text needs a variant in that language
     (build warns otherwise); write missing ones as `draft` and have the person confirm them.
3. **Build**, fix every warning: `python3 <skill>/scripts/build.py applications/<folder>/variant.yaml`
4. **Keywords**: `python3 <skill>/scripts/ats_check.py CVs/Applications/<Company>/<Name>_<Company>.pdf --job applications/<folder>/job.md`
   - "in master, not CV": add them where they're true and relevant (bullet variant, tools, summary).
   - "nowhere": **ask the person** whether they have it. Never add it otherwise. Read the offer yourself too: the
     tool only knows words from their master and targets.
5. **Look** at the preview `build.py` prints (`.build/preview/<pdf name>.png`): one page, nothing wrapped, the offer's top requirements visible in the top third.
6. **Write `analysis.md`** (kept with the application; tell them the gist in 3–5 lines rather than sending them to it):
   - the role in one line; fit (strong / good / stretch) and why;
   - a table: what they ask → evidence on the CV → ✅ / ⚠ / ❌;
   - what changed vs the base CV;
   - honest gaps and how to answer them in an interview;
   - questions for the person (anything unconfirmed).
7. **Short note** (only if wanted): `cover_note.md`. The person writes the core; you polish and keep their voice
   (see writing rules). Then build the variant again: that writes the plain-text `note.txt` next to the PDF. `build.py` copies it as `note.txt` next to the PDF, ready to paste.
8. **Hand it over**: the PDF (`CVs/Applications/<Company>/…`) and the note, in plain words: fit in one line, the
   2–3 things you changed, any question. Show the preview image if you can. Keep `analysis.md` for whoever wants detail.
9. When they've applied, set the first line of `analysis.md` to `**Status:** Applied <date>` (brief.py and status.py
   read it), even if they also keep their own tracker.

## Done when
- The PDF builds without warnings, `ats_check` passes, every "nowhere" keyword was asked about or left out.
- `analysis.md` is written; the person has seen the CV (and the note).
