# Adapt resume: instructions for Claude

This repository is a CV system: it recreates a person's own CV design in Typst, keeps everything they've done
in one master file, and builds a one-page CV tailored to each job offer, with automatic quality checks.

**For any CV work, use the `adapt-resume` skill** (`.claude/skills/adapt-resume/SKILL.md`). It checks where the
person is (onboarding → design → target jobs → base profiles → applications) with `python3 scripts/status.py`
and loads the right guide.

## Layout

| Path | What | Who edits it |
|---|---|---|
| `content/`, `profiles/`, `applications/`, `template/`, `sources/`, `assets/`, `fonts/` (root) | **The person's workspace**: master, targets, settings, rules, base CVs, applications, their design | Claude, with the person |
| `CVs/` | Outputs only (PDFs + `note.txt`). Never put working files there. | build.py |
| `content/progress.yaml` | Step progress and the person's confirmations | `status.py --confirm`, `stress_test.py` only |
| `content/rules.md` | The person's own rules: **read it first; it overrides the defaults** | Claude, from their feedback |
| `scripts/` | Engine: build, layout/ATS checks, design extraction, comparison, stress test | maintainers |
| `lib/cv.typ`, `docs/data-contract.md` | What every design receives, and shared Typst helpers | maintainers |
| `designs/` | Starter designs (for people without a usable design) | maintainers |
| `examples/demo/` | A complete made-up person (Camille Laurent), the reference for "what good looks like" | maintainers |
| `skeleton/` | Empty workspace copied by `scripts/new_workspace.py` | maintainers |

The person's workspace is at the repository root; the engine never depends on it. Never copy their data into
`examples/`, `skeleton/`, `designs/`, `lib/` or `docs/`.

## Hard rules
- Never invent facts, numbers, titles, tools or skills. New claims → master with `status: draft` → ask.
- The person's wording wins; never delete a variant in master.
- Every ⚠ from `build.py` is a defect: fix it (exit code 2 means warnings). Then look at `build/preview.png`.
- The repository holds personal data: it must be **private**.
- Designs follow `docs/data-contract.md` (ATS reading order, background-only decoration, no justification,
  unbreakable jobs, fr spacing, intact contacts, auto-contrast).

## Commands
```bash
python3 scripts/status.py                                  # where are we? first, every session
python3 scripts/check_setup.py
python3 scripts/build.py profiles/<x>.yaml                 # or applications/<folder>/variant.yaml
python3 scripts/ats_check.py <pdf> [--job applications/<folder>/job.md]
python3 scripts/stress_test.py profiles/<x>.yaml           # after any design change
python3 scripts/overview.py                                # content/OVERVIEW.md
```
Try everything on the demo: `python3 scripts/build.py examples/demo/profiles/growth-marketing.yaml`.

## Maintaining the engine
- After changing `scripts/`, `lib/` or `designs/`: build all demo profiles and the demo application, and run
  `stress_test.py` on the demo with each starter design (`--design classic|sidebar|banner`). All must pass.
  Then `stress_test.py examples/demo/profiles/growth-marketing.yaml` (the demo's own design, to refresh its
  recorded fingerprint) and `status.py examples/demo`: every step must show done.
- Regenerate the starter previews: `python3 scripts/build.py examples/demo/profiles/growth-marketing.yaml --design <name>`,
  then copy `build/preview.png` to `designs/<name>/preview.png`.
- A new lesson about layout or design goes into `.claude/skills/adapt-resume/references/design-pitfalls.md`
  (symptom → fix → how it's checked), and into a check when it can be automated.
