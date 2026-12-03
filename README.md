# Adapt Resume: send a job offer link, get a CV tailored to it, in your own design

A plugin for [Claude](https://claude.ai). Keep **your CV's design**. Claude learns everything you've done once,
then turns any job offer into a sharp one-page CV, in your own words. No technical skills needed.

| `classic` | `sidebar` | `banner` |
|---|---|---|
| ![classic](skills/adapt-resume/designs/classic/preview.png) | ![sidebar](skills/adapt-resume/designs/sidebar/preview.png) | ![banner](skills/adapt-resume/designs/banner/preview.png) |

*Three starter designs, shown with a made-up person. If you already have a CV you like, Claude recreates that one instead.*

## Install (2 minutes)

1. In Claude (the desktop app or claude.ai), open **Customize → Plugins**.
2. Choose **Add marketplace** and enter `105577/Claude-Adapt-Resume-skill`.
3. Install **Adapt Resume**. It's saved to your account: it works in Cowork and in chat.

Tip: turn on **Sync automatically** for this marketplace to get improvements as they come out.

## First time: set up your CV (in Cowork, about an hour)

1. Create an empty folder on your computer, for example **My CV** in Documents.
2. Open it in **Cowork** and say: **"Help me set up my CV."**
3. Claude guides you through five steps and remembers where you are, even weeks later:
   1. **Your story.** Give Claude your current CV and your LinkedIn (Profile → More → Save to PDF). It gathers
      everything in one master file, then asks you questions role by role: what you did, real numbers, what was
      yours vs the team's. It keeps your own words.
   2. **Your design.** Claude recreates your CV's look, so it can rebuild it with different content. No CV you
      like? Pick one of the designs above.
   3. **The jobs you want.** Together you define 2–4 kinds of job, from real offers: what your CV must prove.
   4. **Your base CVs.** One finished CV for each kind of job.
   5. **Applications.** From then on, just send a link.

Everything stays in your folder. Your finished CVs are in its **CVs** folder.

## Every application after that

Send a job offer link (or paste the offer). You get:
- a one-page CV tailored to it, in your design: in **CVs → Applications → (Company)**;
- a short analysis: how well you fit, what the offer asks and where your CV shows it, honest gaps;
- if you want, a short note in your voice to send with it.

Every CV is checked automatically: each bullet fits on one line, the page is full but not crowded, the text is
readable, and applicant tracking systems (the software recruiters use) can read it in the right order. Claude
never invents anything: a new fact only goes on your CV once you've confirmed it.

## In chat

Chat can't keep a folder between conversations, so Claude gives you a **CV pack** (one file holding your CV
folder). Put it in a claude.ai **Project**, then send job offer links in that Project. When Claude gives you an
updated pack, replace the old one. You can also do the whole setup in chat this way, but Cowork is easier.

## Privacy

Your CV data stays in your folder (or your CV pack). The plugin itself contains no personal data.

## What's inside

| Path | What |
|---|---|
| `skills/adapt-resume/SKILL.md` + `references/` | The step-by-step guides Claude follows |
| `skills/adapt-resume/scripts/` | Build, layout and ATS checks, design recreation tools, stress test, progress tracking |
| `skills/adapt-resume/designs/`, `lib/`, `fonts/` | Starter designs, shared design helpers, free fonts |
| `skills/adapt-resume/examples/demo/` | A complete made-up person: master file, target jobs, base CVs, applications |

Developers: see `CLAUDE.md` for how the engine works and how to test changes.

## License

MIT (see `LICENSE`): free to use, modify and share, including commercially, as long as the copyright notice is kept.
The fonts (Poppins, Inter, Source Serif 4) are under the SIL Open Font License (`skills/adapt-resume/fonts/*/OFL.txt`).
