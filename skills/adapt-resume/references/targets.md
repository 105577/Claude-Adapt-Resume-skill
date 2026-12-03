# Step 3: Target jobs

An improvement, never a prerequisite: useful when they apply to many similar jobs.

Goal: `content/targets.yaml` defines **2–4 job types** the person will apply to, each grounded in real offers.
Every base CV (step 4) is built from one target. A CV that tries to fit everything proves nothing; a target says
what the CV must prove in the 6 seconds a recruiter gives it.

Example: `<skill>/examples/demo/content/targets.yaml`.

## 3.1 Conversation (with the person)

1. "What jobs do you want next? Give me the titles you'd search for." List them all, then group the ones that
   need the same proof into one target. Aim for 2–3 targets; 4 is the maximum. If they list 6 unrelated jobs,
   say so and help them choose.
2. For each target, ask:
   - **Why this job?** In their words (`why:`). It feeds the summary and cover notes.
   - **Level**: years, individual contributor or manager, first hire or big team.
   - **Where**: city / remote / countries, and the **language** of the offers (→ the CV language).
   - **Company types**: stage, size, sector.
   Start from `content/memory.md` (Job search): don't ask again what's already there; add what's new to it.
3. **Real offers.** Ask for 3–5 real offers per target (links or pasted text). Without them a target is a guess.
   If they have none, search job boards with them, or ask them to save a few. Save each into
   `applications/<YYYY-MM>-<company>-<role>/job.md` (offer text + URL + date). These folders become applications later.

## 3.2 Analysis (you)

For each target, read its offers and extract:
- **Recurring requirements**: what appears in most offers, and what appears once.
- **Keywords**: the exact words offers use (tools, methods, domain terms). `must` = in most offers, `nice` = in some.
  They feed `ats_check.py`.
- **What the CV must prove** (`must_prove`): 2–4 short statements a recruiter must get at a glance
  ("Brings pipeline, not just traffic").
- **Evidence**: for each proof, the master topics that show it (`evidence: {role_id: [topics]}`). If a proof has no
  evidence, that's a gap.
- **Gaps**: what the offers ask that the person can't show. For each one, an honest answer they'd give in an
  interview (`gaps:`). **Never** fill a gap by inventing.
- **Framing**: which bullet topics to favour. Name topics by framing in master (e.g. `growth_*` vs `ops_*`) when the
  same job must be told two ways, and write the missing framings with the person (status `draft` until confirmed).
- **Headline** (short, the target's name or close to it) and **summary**: from master, or write 2–3 options
  *in their voice* for them to pick.

## 3.3 Validate with the person

Show a short table per target: titles · must prove · evidence · gaps · keywords. Ask:
- "Is this the job you want? Anything missing?"
- "Are these gaps fair? How would you answer them?" → write their answers.

Write `content/targets.yaml` (one entry per target, schema as in the demo), run `python3 <skill>/scripts/overview.py`.

## Done when
- 2–4 targets, each with ≥ 3 real offers saved, must-prove points with evidence, keywords, honest gaps, headline and
  summary chosen by the person, and the profile name it will use.
- `python3 <skill>/scripts/status.py --confirm targets_validated "…"` after the person validated each target, then
  `status.py` shows step 3 done.

Next: Step 4, base profiles.
