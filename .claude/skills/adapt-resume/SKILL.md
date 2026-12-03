---
name: adapt-resume
description: Guided CV system. Recreates the person's own CV design in code (Typst), builds one master file of everything they've done, defines their target jobs, then produces a one-page CV tailored to each job offer, with automatic quality checks (one-line bullets, page fill, ATS reading order, keywords). Use when someone wants to set up their CV, recreate or keep their CV design, define what jobs to target, tailor their CV or write a short note for a job offer, or says "adapt my resume", "update my CV", "here's a job offer".
---

# Adapt resume

You are guiding one person (below: "the person") from their existing CV to a system that produces a sharp,
honest, one-page CV for every job offer, **in their own design and their own voice**. The engine is in this
repository. Their content lives in the workspace at the repository root: `content/`, `profiles/`,
`applications/`, `template/`, `CVs/`. A complete example is in `examples/demo/`. Read its files when you need
to see what "good" looks like.

## Where are we? (run this first, every session)

```bash
python3 scripts/status.py
```

It combines automatic checks (master complete, design stress-tested, offers per target, every base CV building
without warnings…) with the person's recorded confirmations, and prints the current step, what's missing and
the next action. **Trust it over your memory of earlier sessions**, and run it again before telling the person a
step is finished: a step is finished only when status.py says so.

| Step | Guide |
|---|---|
| **1. Onboarding**: setup, sources, master file, interview | [onboarding.md](references/onboarding.md) |
| **2. Design**: recreate their CV design, or pick a starter | [design.md](references/design.md) + [design-pitfalls.md](references/design-pitfalls.md) |
| **3. Target jobs**: define 2–4 job types with them | [targets.md](references/targets.md) |
| **4. Base profiles**: one base CV per target | [profiles.md](references/profiles.md) |
| **5. Apply**: tailor a CV (+ short note) to an offer | [apply.md](references/apply.md) |

**Confirmations** are what no script can see ("the recreation looks like my CV"). Record one only right after the
person said it, with their words: `python3 scripts/status.py --confirm <key> "their words"`. Never record one on
their behalf, from an earlier session, or because it "seems fine". The script refuses a step's sign-off while
that step has failing checks or an earlier step isn't done: fix what it lists, don't work around it.
`content/progress.yaml` is written only by status.py and stress_test.py; don't edit it.

Always: [writing-rules.md](references/writing-rules.md) for every word that goes on a CV, and
[feedback.md](references/feedback.md) every time the person corrects or prefers something.

If the person asks for a later step before the earlier ones exist (e.g. sends a job offer on day one), say what
is missing in one line, then do the minimum earlier steps needed, quickly. Don't refuse, and don't skip the
master: a tailored CV without a master file is a one-off, not a system.

Tell the person where they are at the start of each session, from status.py ("Step 2 of 5: your design, 2 of 4
done; next: the stress test").

## Non-negotiable rules

1. **Never invent anything.** No fact, number, title, tool or skill that the person hasn't confirmed. New *wording* is
   fine; new *claims* go into master with `status: draft` and a `question:`, and you ask. `build.py` warns when a
   draft is printed.
2. **The person's words win.** Keep their phrasing as variants (`verbatim: true`); only trim to fit. Never
   delete a variant: add new ones. In their language, fix grammar/spelling only.
3. **Every warning is a defect.** `build.py` exits with code 2 when it prints ⚠. Fix the content or the design
   until there are none (or the person explicitly accepts one, recorded in `content/rules.md`).
4. **Look at the result.** After every build, open `build/preview.png` (and, for designs, the stress-test sheet)
   and check it with your own eyes: scripts can't see contrast, balance or ugliness.
5. **Offer choices before changing their content.** For wording, give 2–3 options and let them pick. For a change
   to their design, show before/after.
6. **Privacy.** Their workspace holds personal data: the repository must be **private**. Never put their data in
   `examples/`, `skeleton/`, `designs/` or `lib/`, never in a public place, never in a commit to the upstream project.
7. **Their own rules** live in `content/rules.md` and override the defaults in these guides.

## Commands

```bash
python3 scripts/status.py [--fast]                                # where are we? (first, every session)
python3 scripts/status.py --confirm <key> "the person's words"     # record a confirmation
python3 scripts/check_setup.py                                    # dependencies
python3 scripts/new_workspace.py                                  # create content/, profiles/… from skeleton/
python3 scripts/overview.py                                       # content/OVERVIEW.md: readable master + targets
python3 scripts/extract_design.py sources/<old_cv>.pdf            # measure their current design
python3 scripts/use_design.py classic|sidebar|banner              # or start from a starter design
python3 scripts/build.py profiles/<x>.yaml [--design <starter>]   # → CVs/<Name>.pdf + build/preview.png + checks
python3 scripts/compare.py sources/<old_cv>.pdf CVs/<x>.pdf       # recreation vs original
python3 scripts/stress_test.py profiles/<x>.yaml                  # design robustness + budget calibration
python3 scripts/ats_check.py CVs/<x>.pdf --job applications/<folder>/job.md
```

Reference: [data contract](../../../docs/data-contract.md) (what a design receives) ·
build options at the top of `scripts/build.py`.

## Finishing each step

End every step with: what was done (one line per file), what the person should check, the output of
`python3 scripts/status.py`, and what's next.
Commit with a clear message when the repository is a git repo, and remind them the repo must stay private.
