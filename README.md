# Adapt resume: a Claude skill for tailored CVs, in your own design

Keep **your CV's design**. Claude recreates it in code, then builds a sharp one-page version of it for every job
offer, from one file that holds everything you've done, in your own words.

| `classic` | `sidebar` | `banner` |
|---|---|---|
| ![classic](designs/classic/preview.png) | ![sidebar](designs/sidebar/preview.png) | ![banner](designs/banner/preview.png) |

*The three starter designs, with the made-up demo person. If you already have a CV you like, Claude recreates that one instead.*

## How it works

You open this repository in [Claude Code](https://claude.com/claude-code) and say "help me set up my CV". The
`adapt-resume` skill guides you through five steps:

1. **Onboarding.** Give Claude your CVs and LinkedIn. It extracts everything into one master file, then interviews you
   role by role: scope, real numbers, team vs personal results, the tools you could really discuss. It keeps your own wording.
2. **Design.** Claude measures your current CV (fonts, sizes, colours, positions) and recreates it in
   [Typst](https://typst.app), compares it with the original until they match, and stress-tests it (long names,
   no photo, French, more or less text). No CV you like? Pick a starter design, or show one you like.
3. **Target jobs.** Together you define the 2–4 kinds of job you want, from real offers: what the CV must prove,
   the keywords, your honest gaps.
4. **Base CVs.** One finished CV per target.
5. **Applications.** Paste a job offer: you get a tailored CV, a keyword check, a short analysis (fit,
   requirement → evidence, gaps) and, if you want, a polished short note in your voice.

Claude keeps track of where you are: `python3 scripts/status.py` shows each step's checklist, and a step only
counts as done when its checks pass and you've confirmed it (your confirmations are recorded with your words).
Come back a week later and it picks up where you left off.

Every build is checked automatically: each bullet fits on one line, no lonely words at the end of a paragraph, the page is filled
(not packed at the top), the text is readable, and the order an applicant tracking system (ATS) reads it in is right. Your corrections are
written down once (`content/rules.md`) and applied to every future CV.

## Get started

1. **Make your own private copy**: on GitHub, "Use this template" → **Private**. (It will hold your personal data.)
2. Clone it, then install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
   You also need poppler (`brew install poppler` on macOS, `sudo apt install poppler-utils` on Debian/Ubuntu).
3. Check the setup and try the demo:
   ```bash
   python3 scripts/check_setup.py
   python3 scripts/build.py examples/demo/profiles/growth-marketing.yaml
   ```
4. Open the folder in Claude Code and say: **"Help me set up my CV"** (or `/adapt-resume`).

## What's inside

| Path | What |
|---|---|
| `.claude/skills/adapt-resume/` | The skill: the step-by-step guides Claude follows |
| `scripts/` | Progress status, build, layout check, ATS check, design extraction, comparison, stress test |
| `designs/` | Starter designs · `lib/cv.typ`: shared helpers · `docs/data-contract.md`: what a design receives |
| `examples/demo/` | A complete made-up person: master file, target jobs, base CVs, one application |
| `content/`, `profiles/`, `applications/`, `template/`, `CVs/` | **Your** workspace (created during onboarding) |

## Updating

Your data lives in folders this project never touches, so you can pull improvements safely:
```bash
git remote add upstream <this repository's URL>
git pull upstream main
```

## License

MIT (see `LICENSE`): free to use, modify and share, including commercially, as long as the copyright notice is kept.

Starter designs use Poppins, Inter and Source Serif 4, each under its own SIL Open Font License (`fonts/*/OFL.txt`).
When your design uses your own fonts, they stay in your private copy.
