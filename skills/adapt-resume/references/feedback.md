# Feedback loop (how the system learns the person)

The quality of this system comes from accumulated feedback: every correction the person makes is written down
once and applied to every future CV. Do this **every time** they correct, prefer or reject something, in any step.

## Where each kind of feedback goes

| They say… | Write it in | How |
|---|---|---|
| "Say it like this" / they rewrite a bullet | `content/master.yaml` | New variant with `verbatim: true`, `src: [user_<date>]`. Keep the old variants. |
| "That's not right" (a fact) | `content/master.yaml` | Fix the fact; add a `note:` with the date and what changed. Rebuild every CV that uses it. |
| "Don't use that phrasing" | `content/master.yaml` | `status: avoid` on the topic, or remove that variant from profiles. |
| "Never show X" (a role, tool, fact) | `content/master.yaml` | `cv: false`. |
| A preference about style, length, tone, layout, language… | `content/rules.md` | One line, with the date and their words. These override the default guides. |
| "Too crowded" / "looks empty" | `content/settings.yaml → budget:` | Adjust the word range; note why. |
| A colour/font/spacing change to the design | `template/cv.typ` or `settings.yaml → theme:` | Then run `stress_test.py` again. |
| Something about the target jobs | `content/targets.yaml` | Update the target (gaps, keywords, why…). |

## Rules
- **Write it the moment it's said**, then apply it everywhere it matters (base profiles, open applications), and
  rebuild. Say in one line what you updated.
- **Their words, dated**: `- Prefer "Growth Marketing" over "Growth Hacker" in headlines (2026-12-01).`
- A rule that only applied to one application goes in that application's `analysis.md`, not in `rules.md`. Ask
  when unsure ("Is that for every CV, or just this one?").
- Never delete a variant or a fact: add, correct, or mark `avoid` / `cv: false`. Master is the history.
- Read `content/rules.md` at the start of every session before writing anything.
