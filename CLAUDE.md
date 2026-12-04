# Adapt Resume: notes for maintainers

This repository is a Claude **plugin marketplace** holding one plugin, `adapt-resume`, at the repository root
(`.claude-plugin/marketplace.json` → `"source": "./"`, `.claude-plugin/plugin.json`). Users add it in Claude
(Customize → Plugins → Add marketplace `105577/Claude-Adapt-Resume-skill`) and use it in **Cowork** (main) and in
**chat**. Users are mostly non-technical: they never run a command themselves.

To work on a real CV, don't use this repository: install the plugin and open your own CV folder in Cowork
(or in Claude Code: `claude --plugin-dir <this repo>` from your CV folder).

## Layout

| Path | What |
|---|---|
| `skills/adapt-resume/SKILL.md` | Entry point Claude loads; `references/*.md`: one guide per step + chat, writing, feedback, design pitfalls, data contract |
| `skills/adapt-resume/scripts/` | Engine. `setup.py` (pip install + smoke test), `status.py` (progress), `brief.py` (lasting memory, read before every CV), `build.py`, `layout_check.py`, `ats_check.py`, `stress_test.py`, `extract_design.py`, `compare.py`, `pack.py` (chat pack), `new_workspace.py`, `use_design.py`, `overview.py`, `pdf.py` (PyMuPDF helpers), `utf8.py` (Windows: re-run in UTF-8 mode; imported first by every script) |
| `skills/adapt-resume/lib/cv.typ`, `designs/`, `fonts/` | Shared Typst helpers, starter designs, OFL fonts |
| `skills/adapt-resume/skeleton/` | Empty workspace copied by `new_workspace.py` |
| `skills/adapt-resume/examples/demo/` | A complete made-up person (Camille Laurent): the reference for "what good looks like" |

## How the engine runs (keep it that way)

- **The skill folder is read-only** at runtime (chat copies it into a sandbox; Cowork may too). Scripts never
  write there: all output goes to the person's workspace (`CVs/`, hidden `.build/`). `sys.dont_write_bytecode`.
- **The workspace is anywhere**: the folder holding `content/master.yaml`, found from the paths given (or the
  current folder). Paths may contain spaces.
- **Python packages only** (`typst`, `pyyaml`, `pillow`, `pymupdf`), installed by `setup.py`. No system tools
  (no poppler): PDF reading and rendering go through `scripts/pdf.py`.
- **Typst root** = `<workspace>/.build/typst/<pdf name>/` (one per output: parallel builds never share files), staged by `build.render()` (lib, design folder, assets, photo,
  data). Designs import `"/lib/cv.typ"`.
- Guides call the skill folder `<skill>`; SKILL.md maps it to `${CLAUDE_SKILL_DIR}`.
- **Lasting memory lives in files, never in the conversation** (SKILL.md rule 8): `content/master.yaml` (facts),
  `content/memory.md` (job search, context, what not to claim, open questions), `content/rules.md` (preferences),
  `targets.yaml`, `applications/`. `brief.py` prints all of it and runs before every CV.
- "Little content" is a note (ℹ) on quick CVs (no `confirmed.interview_done`) and a warning (⚠) after the interview.

## Testing a change (all must pass)

```bash
python3 -m unittest discover tests        # engine regressions (outputs, paths, errors, pack, photo)
bash tests/e2e.sh                         # the whole flow, from a copy of the skill outside the repo (FRESH=1: fresh venv)
S=skills/adapt-resume
python3 $S/scripts/build.py $S/examples/demo/profiles/growth-marketing.yaml
python3 $S/scripts/build.py $S/examples/demo/profiles/marketing-ops.yaml
python3 $S/scripts/build.py $S/examples/demo/applications/2026-12-fieldnote-growth-marketer/variant.yaml
for d in classic sidebar banner; do python3 $S/scripts/stress_test.py $S/examples/demo/profiles/growth-marketing.yaml --design $d; done
python3 $S/scripts/stress_test.py $S/examples/demo/profiles/growth-marketing.yaml   # refreshes the demo's design fingerprint
python3 $S/scripts/status.py $S/examples/demo                                       # every step done
claude plugin validate . && claude plugin validate .claude-plugin/marketplace.json
```
Also test from a folder **outside** the repository, with the skill copied elsewhere (see `tests/e2e.sh`).
Regenerate a starter preview: build the demo with `--design <name>`, copy `.build/preview/<name>.png` (in the demo
folder) to `designs/<name>/preview.png`.

## Releasing

Bump `version` in `.claude-plugin/plugin.json` for every change users should get (users stay on a version until
it changes), and add a line to `CHANGELOG.md`. CI (`.github/workflows/test.yml`) must be green on Linux, macOS
and Windows. Dependency ranges live in `skills/adapt-resume/requirements.txt` (setup.py reads them); widen an
upper bound only after CI passes with the new version. A new lesson about layout goes into `references/design-pitfalls.md` (symptom → fix → check), and into
a check when it can be automated.

## Rules

- No personal data anywhere in this repository (the demo is fictional). The author is "105577".
- Never invent facts in examples; keep the demo consistent with its master file.
