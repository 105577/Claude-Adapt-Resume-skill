# Step 5: Apply (tailor a CV to one offer)

Goal: in ~10 minutes, a one-page CV tailored to the offer, an honest analysis, and (if wanted) a short note,
all from master, in their design, without warnings.

Example: `examples/demo/applications/2026-12-fieldnote-growth-marketer/`.

## Workflow

1. **Save the offer**: `applications/<YYYY-MM>-<company>-<role>/job.md`: full text, URL, date fetched. If it's a
   link, fetch it; if the page can't be fetched, ask the person to paste it.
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
3. **Build**, fix every warning: `python3 scripts/build.py applications/<folder>/variant.yaml`
4. **Keywords**: `python3 scripts/ats_check.py CVs/Applications/<Company>/<Name>_<Company>.pdf --job applications/<folder>/job.md`
   - "in master, not CV": add them where they're true and relevant (bullet variant, tools, summary).
   - "nowhere": **ask the person** whether they have it. Never add it otherwise. Read the offer yourself too: the
     tool only knows words from their master and targets.
5. **Look** at `build/preview.png`: one page, nothing wrapped, the offer's top requirements visible in the top third.
6. **Write `analysis.md`** (the person reads this, so keep it short and plain):
   - the role in one line; fit (strong / good / stretch) and why;
   - a table: what they ask → evidence on the CV → ✅ / ⚠ / ❌;
   - what changed vs the base CV;
   - honest gaps and how to answer them in an interview;
   - questions for the person (anything unconfirmed).
7. **Short note** (only if wanted): `cover_note.md`. The person writes the core; you polish and keep their voice
   (see writing rules). `build.py` copies it as `note.txt` next to the PDF, ready to paste.
8. **Commit** (private repo) and tell the person where the PDF is: `CVs/Applications/<Company>/`.
9. When they've applied, add `Applied <date>` at the top of `analysis.md` (or in their own tracker, if they have one).

## Done when
- The PDF builds without warnings, `ats_check` passes, every "nowhere" keyword was asked about or left out.
- `analysis.md` is written; the person has seen the CV (and the note).
