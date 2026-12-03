# Adapt Resume: send a job offer link, get a CV tailored to it, in your own design

A plugin for [Claude](https://claude.ai). Keep **your CV's design**. Claude learns everything you've done once,
then turns any job offer into a sharp one-page CV, in your own words. No technical skills needed.

| `classic` | `sidebar` | `banner` |
|---|---|---|
| ![classic](skills/adapt-resume/designs/classic/preview.png) | ![sidebar](skills/adapt-resume/designs/sidebar/preview.png) | ![banner](skills/adapt-resume/designs/banner/preview.png) |

*Three starter designs, shown with a made-up person. If you already have a CV you like, Claude recreates that one instead.*

## Install

In Claude (desktop app or claude.ai): **Customize → Plugins → Add marketplace**, enter
`105577/Claude-Adapt-Resume-skill`, then install **Adapt Resume**. It works in Cowork and in chat.

## Use

In **Cowork**, say **"Help me with my CV"**, or just send a job offer link. Claude takes it from there:
- **The first time**, it asks for your current CV and LinkedIn, asks you a few questions about each role, and
  keeps your design (or lets you pick one above). It saves all this in a folder on your computer (any folder
  you like) so you only do it once, and it remembers where you stopped.
- **Then, for every job offer**, you get a one-page CV tailored to it, in your design, plus a short note on how
  well you fit and, if you want, a short message to send with it.

Claude never invents anything: a new fact only goes on your CV once you've confirmed it. Every CV is checked
automatically (one line per bullet, a full but uncrowded page, readable by the software recruiters use).

**In chat**, it works the same, but chat can't keep a folder, so Claude gives you a **CV pack** (one file
holding your CV data). Keep it in a claude.ai Project and send job offer links there.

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
