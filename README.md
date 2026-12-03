# Adapt Resume: send a job offer link, get a CV tailored to it, in your own design

A plugin for [Claude](https://claude.ai). Keep **your CV's design**. Claude learns everything you've done once,
then turns any job offer into a sharp one-page CV, in your own words. No technical skills needed.

| `classic` | `sidebar` | `banner` |
|---|---|---|
| ![classic](skills/adapt-resume/designs/classic/preview.png) | ![sidebar](skills/adapt-resume/designs/sidebar/preview.png) | ![banner](skills/adapt-resume/designs/banner/preview.png) |

*Three starter designs, shown with a made-up person. Claude picks the closest to your CV, or recreates yours exactly if you want.*

## Install

In Claude (desktop app or claude.ai): **Customize → Plugins → Add marketplace**, enter
`105577/Claude-Adapt-Resume-skill`, then install **Adapt Resume**. It works in Cowork and in chat.

In Claude Code: `/plugin install adapt-resume --marketplace 105577/claude-adapt-resume-skill`

## Use

Send a job offer link (or paste the offer) and your current CV, in Cowork or in chat. A few minutes later you
get a one-page CV tailored to that offer, and a few lines on how well you fit. Claude may ask up to four quick
questions first (you can skip them), including whether to keep your info for next time: yes or no.

- **No**: nothing is kept. Next time, send your CV again.
- **Yes**: next time, just send a link. In Cowork your info is saved in a folder on your computer (any folder you
  pick); in chat Claude gives you a **CV pack** (one file) to keep, for example in a claude.ai Project.

Whenever you want better CVs, ask Claude to go further: a short chat about each role (real numbers, your own
words), your own CV design recreated exactly, or base CVs for the kinds of job you target. All optional.

What you tell Claude (what you're looking for, what you have and haven't done, your preferences) is written
down in your saved info as soon as you say it, and read again before every CV: nothing gets lost in a long
conversation, and you're never asked the same thing twice.

Claude never invents anything: a new fact only goes on your CV once you've told it. Every CV is checked
automatically (one line per bullet, a full but uncrowded page, readable by the software recruiters use).

## Privacy

If you say no to keeping your info, nothing is kept. If you say yes, it stays in your folder (or your CV pack). The plugin itself contains no personal data.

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
