# Step 4: Base profiles (one base CV per target)

An improvement, never a prerequisite: needs target jobs (targets.md).

Goal: for each target in `content/targets.yaml`, a profile `profiles/<target-id>.yaml` that builds a finished,
warning-free one-page CV in their design. Applications start from these and change only what an offer needs.

Example: `<skill>/examples/demo/profiles/` (`_common.yaml` + one file per target).

## 4.1 Shared defaults

`profiles/_common.yaml`: what every CV shares: language, education (which details), other-experience one-liners,
certifications, interests. Each target profile starts with `extends: profiles/_common.yaml`.

## 4.2 One profile per target

From the target's `must_prove`, `evidence`, `framing`, `headline`, `summary`:

- `template_name`: the PDF name (`CVs/<template_name>.pdf`), e.g. `Growth-Marketing`.
- `headline`, `summary`: ids from master.
- `experience`: roles in date order; for each, the 1–3 bullet topics that prove the target. **Main roles up to 3
  bullets, others 1–2.** Bullets in a role say different things (no repeated tool or idea). A role that proves
  nothing for this target: one line of context, or leave it out (`other_roles:` / `other_experience:` for side roles).
- `skills`: 5–6 of their own labels, the target's first.
- `tools`: 20–25 relevant ones in 4–6 groups, most relevant group first, most relevant tool first.
- Order inside each section = order of relevance to the target.

Build and fix until **no warning**:
```bash
python3 <skill>/scripts/build.py profiles/<target-id>.yaml
```
Common fixes: a bullet wraps → `topic#short` or a shorter variant agreed with the person; too few words → add a
relevant bullet from master; too many → cut the least relevant; a skill not in master → ask, then add it.

Then **open `.build/preview.png`** and check it reads in a few seconds: headline + summary + first bullets of the
first role should already answer "can this person do the job?".

## 4.3 Review with the person

Show each base CV (the PDF in `CVs/`, and the preview image in the conversation). Ask what they'd change. Apply
changes in master/profile (never by editing a PDF), record any preference in `content/rules.md`, rebuild.
If they'll also use Claude in a plain chat, make their CV pack at the end of this step (see [chat.md](chat.md)).

## Done when
- Every target has a profile that builds without warnings and that the person approved.
- `ats_check.py CVs/<name>.pdf` passes for each (status.py rebuilds and checks them all).
- `python3 <skill>/scripts/status.py --confirm profiles_approved "…"` after the person approved every base CV, then
  `status.py` shows step 4 done.

Next: Step 5, tailoring to an offer.
