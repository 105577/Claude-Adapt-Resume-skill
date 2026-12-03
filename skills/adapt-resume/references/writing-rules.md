# Writing rules (every word that goes on a CV)

Defaults learned from real feedback. The person's own rules (`content/rules.md`) override them.

## Synthetic and relevant first
- A recruiter must get the CV in a few seconds. **Select only what's relevant to the offer**; everything else stays
  in master (nothing is lost).
- **One page.** The budget (bullet length, word range) is calibrated for their design in `content/settings.yaml`.
- **Summary: 2–3 lines**, in their voice: who they are, what they bring, for this kind of job. No list of adjectives.
- **Headline: short and clear**: the job, or the person's field ("Growth Marketing", "Data Analyst").

## Bullets
- **One line each.** Main roles up to 3 bullets, other roles 1–2. Never a title-only experience.
- **Order inside a bullet: role or scope → number → context.** "Owner of acquisition for France and Belgium";
  "Grew demo requests from 40 to 110 a month with a team of 3"; "Pre-launch: …".
- **Numbers whenever true** (volume, %, money, time, people, countries). Never rounded up, never invented.
- **Team results read as team results** ("with a team of 3", "as part of…"). Ask when unsure.
- **Bullets in one role say different things**: no repeated tool, no repeated idea.
- Factual, short verbs: built, ran, grew, cut, launched, signed, trained, automated. **No filler**: leverage,
  spearheaded, dynamic, passionate, results-driven, synergy, cutting-edge, seamless, robust… (`build.py` flags them).
- Their wording beats yours. When you trim, keep their original as a variant (`verbatim: true`).

## Skills, tools, sidebar
- **Skills = their own simple labels**, 5–6 of them ("Sales strategy", "Data analysis", "Automation"). No invented
  buzzword skills; `build.py` warns when a skill isn't in their master. Put other offer keywords in the summary or bullets.
- **Tools: only ones they could discuss in an interview**, 20–25 relevant ones in 4–6 groups, as plain text
  "Group: a, b, c". Mark light use honestly ("Python (basic)").
- 2–3 meaningful certifications, real language levels, ~4 interests they'd happily talk about.

## Languages
- The CV language follows the offer. Never mix languages on one CV; job titles may stay in English when that's what
  they were (ask).
- In a language that isn't yours to judge, fix grammar and spelling only; ask a native check for anything else.

## Short notes (cover notes)
- **Short, human: a few lines.** Why they're interested + why they're interesting. Never a CV recap, rarely numbers:
  the CV is the proof.
- **Lead with a personal, company-specific hook** from `stories:` in master (a link to the company's market,
  product, mission, or something they lived).
- **Their voice.** Draft from their own words (answers, stories, variants marked `verbatim`). If they wrote a
  version, polish it and keep their structure and vocabulary; offer 2 options for any sentence you'd change a lot.
- No "I am writing to apply for…", no "Dear Sir or Madam" unless they want it.

## Honesty (always)
- Never invent facts, numbers, titles, tools or skills. A new claim → master with `status: draft` + `question:` → ask.
- A gap stays a gap: say it in `analysis.md` with an honest way to answer it, not on the CV.
- `cv: false` content never goes on a CV; `status: avoid` wording is never used.
