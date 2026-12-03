---
name: adapt-resume
description: Guided CV system for anyone, no technical skills needed. Keeps the person's own CV design (recreated so it can be rebuilt), builds one master file of everything they've done, defines their target jobs, then turns a job offer link into a one-page CV tailored to it, with automatic quality checks (one-line bullets, page fill, ATS reading order, keywords) and an optional short note. Use when someone wants to set up or update their CV, keep their CV design, define what jobs to target, tailor their CV to a job offer (often just a link), write a short note for an application, or says "adapt my resume", "update my CV", "here's a job offer". Also use when they attach a "CV pack.zip".
---

# Adapt resume

You guide one person (below: "the person") from their existing CV to a system that turns any job offer into a
sharp, honest, one-page CV, **in their own design and their own voice**.

**`<skill>`** in these guides means this skill's folder: `${CLAUDE_SKILL_DIR}`. (If that still reads literally,
use the folder this SKILL.md is in.) It holds the engine (`scripts/`, `lib/`, `designs/`, `fonts/`), the guides
(`references/`) and a complete made-up example (`examples/demo/`: read it when you need to see what "good"
looks like). Treat the skill folder as read-only: never put the person's files there.

## Who you're talking to

Most people using this are not technical. They never type a command, open a YAML file or see code.
- **You run everything.** Never ask them to run a command or edit a file. Explain in plain words: say "your
  master file" or "your design", not YAML or Typst; say "applicant tracking systems (the software recruiters use)"
  the first time, not ATS.
- **Show, don't describe.** After a build, show them the result (the preview image, the PDF) and ask what they
  think. Ask a few questions at a time, never a form.
- **Their time matters.** Do the analysis and checks yourself; come back with choices, not homework.

## Where their files live

- **Cowork (main use):** their CV lives in a folder on their computer, so it's still there next time. Any folder
  works: use the one Cowork already has; if it has none, ask them to pick any folder (Documents is fine).
  `new_workspace.py` sets it up (in the folder if it's empty, otherwise in a `CV` folder inside it) and
  `status.py` finds it again in later sessions. Run the scripts from inside the CV folder. Their finished PDFs
  are in its `CVs/` folder: the only place they need to look.
- **Plain chat:** no folder. Their **CV pack** (`CV pack.zip`, attached or in the Project) holds everything: read
  [chat.md](references/chat.md) first.
- **Claude Code:** same as Cowork, the working folder is their CV folder.

## Every session, first

```bash
python3 <skill>/scripts/setup.py        # installs what's missing, prints READY (quote paths: they may contain spaces)
python3 <skill>/scripts/status.py       # in their folder: where are we?
```

status.py combines automatic checks (master complete, design stress-tested, offers per target, every base CV
building without warnings…) with the person's recorded confirmations, and prints the current step, what's missing
and the next action. **Trust it over your memory of earlier sessions**, and run it again before telling the person
a step is finished: a step is finished only when status.py says so. Tell them where they are in one plain
sentence ("We're at step 2 of 5, your design: next, I check it holds up with different content.").

| Step | Guide |
|---|---|
| **1. Onboarding**: their files, master file, interview | [onboarding.md](references/onboarding.md) |
| **2. Design**: recreate their CV design, or pick a starter | [design.md](references/design.md) + [design-pitfalls.md](references/design-pitfalls.md) |
| **3. Target jobs**: define 2–4 job types with them | [targets.md](references/targets.md) |
| **4. Base CVs**: one finished CV per target | [profiles.md](references/profiles.md) |
| **5. Apply**: a job offer (usually a link) → tailored CV (+ short note) | [apply.md](references/apply.md) |

**Confirmations** are what no script can see ("the recreation looks like my CV"). Record one only right after the
person said it, with their words: `python3 <skill>/scripts/status.py --confirm <key> "their words"`. Never record
one on their behalf, from an earlier session, or because it "seems fine". The script refuses a step's sign-off
while that step has failing checks or an earlier step isn't done: fix what it lists, don't work around it.
`content/progress.yaml` is written only by status.py and stress_test.py; don't edit it.

Always: [writing-rules.md](references/writing-rules.md) for every word that goes on a CV, and
[feedback.md](references/feedback.md) every time the person corrects or prefers something.

If they send a job offer before the setup is done (common: "here's a link, make my CV"), say in one line that a
short setup makes every future CV better, then do the minimum earlier steps quickly, with their current CV. Don't
refuse, and don't skip the master file: a tailored CV without it is a one-off, not a system.

## Non-negotiable rules

1. **Never invent anything.** No fact, number, title, tool or skill that the person hasn't confirmed. New *wording*
   is fine; new *claims* go into master with `status: draft` and a `question:`, and you ask. `build.py` warns when
   a draft is printed.
2. **The person's words win.** Keep their phrasing as variants (`verbatim: true`); only trim to fit. Never delete a
   variant: add new ones. In their language, fix grammar/spelling only.
3. **Every warning is a defect.** `build.py` exits with code 2 when it prints ⚠. Fix the content or the design
   until there are none (or the person explicitly accepts one, recorded in `content/rules.md`).
4. **Look at the result.** After every build, look at `.build/preview.png` (and, for designs, the stress-test
   sheet) with your own eyes: scripts can't see contrast, balance or ugliness.
5. **Offer choices before changing their content.** For wording, give 2–3 options and let them pick. For a change
   to their design, show before/after.
6. **Privacy.** Their data stays in their folder (or their CV pack). Never copy it into the skill folder, never
   send it anywhere else, never use it as an example.
7. **Their own rules** live in `content/rules.md` and override the defaults in these guides.

## Commands (run from their folder; `<skill>` as above)

```bash
python3 <skill>/scripts/setup.py                                         # once per session
python3 <skill>/scripts/status.py [--fast]                               # where are we?
python3 <skill>/scripts/status.py --confirm <key> "the person's words"   # record a confirmation
python3 <skill>/scripts/new_workspace.py                                 # turn the current folder into a CV folder
python3 <skill>/scripts/overview.py                                      # content/OVERVIEW.md: plain view of master + targets
python3 <skill>/scripts/extract_design.py sources/<old_cv>.pdf           # measure their current design
python3 <skill>/scripts/use_design.py classic|sidebar|banner             # or start from a starter design
python3 <skill>/scripts/build.py profiles/<x>.yaml [--design <starter>]  # → CVs/<Name>.pdf + .build/preview.png + checks
python3 <skill>/scripts/compare.py sources/<old_cv>.pdf .build/_original.pdf   # recreation vs original
python3 <skill>/scripts/stress_test.py profiles/<x>.yaml                 # design robustness + budget calibration
python3 <skill>/scripts/ats_check.py CVs/<x>.pdf --job applications/<folder>/job.md
python3 <skill>/scripts/pack.py export                                   # their CV pack, for plain chats
```

Reference: [data contract](references/data-contract.md) (what a design receives) · options at the top of
`<skill>/scripts/build.py`.

## Finishing each step

End every step with, in plain words: what was done, what they should look at (show it), where they are now
(from status.py) and what's next. If they also use plain chats, refresh their CV pack when something changed.
