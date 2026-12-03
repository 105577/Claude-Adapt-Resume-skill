# Step 1: Onboarding (setup, sources, master file, interview)

Goal: `content/master.yaml` holds **everything** the person has done, in every phrasing they've ever used, each
fact confirmed by them. This file is the reason the system works: every later CV picks from it. Plan for
30–60 minutes with the person. Don't rush the interview: that's where the quality comes from.

## 1.1 Setup (5 min)

1. `python3 scripts/check_setup.py`. If anything is missing, give the exact install command for their OS.
2. **Privacy check.** Run `git remote -v`. If the repository is on GitHub, ask: "Is this repository private?"
   If not, or they don't know, stop and help them make it private (GitHub → Settings → General → Danger zone →
   Change visibility) before any personal data is written. Their CVs, phone number and history go here.
3. `python3 scripts/new_workspace.py`: creates `content/`, `profiles/`, `applications/`, `sources/`, `assets/`.
4. Show them the demo once: `python3 scripts/build.py examples/demo/profiles/growth-marketing.yaml`, then open
   `examples/demo/CVs/Growth-Marketing.pdf` so they see where this is going.

## 1.2 Collect sources

Ask for everything, then put it in `sources/` (read-only reference; never edit these files):

- **Their current CV as a PDF**: the one whose design they want to keep. Also older CVs, other languages,
  versions sent to different companies (each holds phrasings worth keeping).
- **LinkedIn**: profile → More → Save to PDF, or paste the About and Experience text.
- Optional: cover letters, performance reviews, portfolio, project write-ups, certificates.
- **Photo** (if they use one): the highest resolution they have, into `assets/`.

If a CV is Word/Pages/Google Docs/Canva, ask for a PDF export (the design step needs a PDF). Keep the original file too.

## 1.3 Extract into master (you, alone)

Write `content/master.yaml` following the structure of `examples/demo/content/master.yaml`:

- `identity`: name, email, phone, linkedin, website, location, photo.
- `headlines`, `summaries`: every one found, with `src`.
- `experience` (most recent first) and `volunteering`: for each role, **all titles used** (`default: true` on one),
  exact dates (`YYYY-MM`), location, contract type. Group bullets by **topic** (one idea per topic); each topic keeps
  **every phrasing** found in any source as a `variant` with its `src`. Mark contradictions between sources
  (dates, titles, numbers) with a `note:` and ask about them.
- `education`, `skills` (their own labels only), `tools` (grouped), `certifications`, `languages`, `interests`.
- `stories`: personal anecdotes (why they chose a field, a crisis they handled…). They make cover notes human.
- `sources`: one line per file.
- Anything you **wrote** (not found in a source) gets `status: draft` and a `question:`.

Then run `python3 scripts/overview.py` and use `content/OVERVIEW.md` to review with the person.

## 1.4 The interview (with the person)

Go role by role, most recent first. Ask a few questions at a time, not a form. For each role:

1. **Scope**: "In one sentence, what were you responsible for, and who did you report to?"
2. **Numbers**: "What changed because you were there? Can you put a number on it: volume, revenue, %, time
   saved, people, budget, countries?" Then: "Is that your own result or the team's?" **Team results must read as
   team results** ("with a team of 3"); record the answer in a `note:` on the topic.
3. **Their words**: "How would you say it to a friend?" Save it as a variant with `verbatim: true`. Their phrasing
   beats yours.
4. **Tools, honestly**: for each tool, "Could you use it in an interview tomorrow?" If not, don't list it. If only
   lightly, say so (e.g. "Python (basic)").
5. **What never goes on a CV**: roles, tools or facts they don't want shown → `cv: false`.
6. **Drafts**: walk through each `status: draft` item: confirm (→ `used`, with their wording), correct, or mark `avoid`.

Also ask:
- How do they describe themselves in 2–3 lines? Write it down verbatim as a summary.
- Which skills labels feel like *them*? (5–8 simple words such as "Sales strategy", "Data analysis". No buzzwords.)
- Languages and real levels; interests they're happy to talk about in an interview.
- Stories: "Is there a moment you're proud of, or a reason you care about a type of company?"

Write answers into master **as you go** (sources: `interview_<date>`), then re-run `overview.py`.

## 1.5 Done when

- Every role has titles, dates and at least 2 confirmed bullet topics (or is marked `cv: false`).
- No unanswered `question:` on anything that will be printed; drafts are confirmed, corrected or `avoid`.
- The person has read `content/OVERVIEW.md` and said it's right.
- Their first preferences are written in `content/rules.md` (see [feedback.md](feedback.md)).
- Recorded, each right after the person said it (quote them):
  `python3 scripts/status.py --confirm private_repo "…"` (as soon as they confirm the repo is private),
  `--confirm interview_done "…"`, then `--confirm overview_reviewed "…"` (the step's sign-off).
- `python3 scripts/status.py` shows step 1 done.

Next: Step 2, design.
