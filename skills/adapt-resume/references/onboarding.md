# Onboarding: their story in depth (sources, master file, interview)

An improvement, never a prerequisite: do it when they want better CVs. If they came through the quick path,
the workspace and a first master already exist: skip 1.1–1.3 (check them) and go to the interview (1.4).

Goal: `content/master.yaml` holds **everything** the person has done, in every phrasing they've ever used, each
fact confirmed by them. This file is the reason the system works: every later CV picks from it. Plan for
30–60 minutes with the person. Don't rush the interview: that's where the quality comes from.

## 1.1 Setup (5 min)

1. **A folder.** Use the folder Cowork already has; if it has none, ask them to pick any folder (one sentence:
   "so your CV is still here next time"). In a plain chat there's no folder: see [chat.md](chat.md).
2. `python3 <skill>/scripts/setup.py` (prints READY), then, in that folder, `python3 <skill>/scripts/new_workspace.py`
   (it uses the folder if empty, else creates `CV/` inside it, and prints where).
3. Tell them in two sentences what's going to happen (a short chat about each role, to make every CV stronger)
   and that their data stays in this folder.
4. Show them where this is going: the demo CV `<skill>/examples/demo/CVs/Growth-Marketing.pdf` (a made-up person).

## 1.2 Collect sources

Ask for everything. They can drop the files into the `sources` folder, or attach them in the conversation: then
save each attachment into `sources/` yourself. These files are a read-only reference; never edit them.

- **Their current CV as a PDF**: the one whose design they want to keep. Also older CVs, other languages,
  versions sent to different companies (each holds phrasings worth keeping).
- **LinkedIn**: profile → More → Save to PDF, or paste the About and Experience text.
- Optional: cover letters, performance reviews, portfolio, project write-ups, certificates.
- **Photo** (if they use one): the highest resolution they have, into `assets/`.

If a CV is Word/Pages/Google Docs/Canva, ask them to export it as PDF too (File → Download/Export → PDF): the
design step needs a PDF. Keep the original file as well.

## 1.3 Extract into master (you, alone)

Write `content/master.yaml` following the structure of `<skill>/examples/demo/content/master.yaml`:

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

Then run `python3 <skill>/scripts/overview.py` and use `content/OVERVIEW.md` to review with the person: it's a
plain-language view of everything (never ask them to read the YAML).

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

Write answers into master **as you go** (sources: `interview_<date>`), then re-run `overview.py`. What isn't for
the CV goes into `content/memory.md` as you go: what they look for, context, every "no, I don't have that".

## 1.5 Done when

- Every role has titles, dates and at least 2 confirmed bullet topics (or is marked `cv: false`).
- No unanswered `question:` on anything that will be printed; drafts are confirmed, corrected or `avoid`.
- The person has read `content/OVERVIEW.md` and said it's right.
- Their first preferences are written in `content/rules.md`, and their job search in `content/memory.md`
  (see [feedback.md](feedback.md)).
- Recorded, each right after the person said it (quote them):
  `python3 <skill>/scripts/status.py --confirm interview_done "…"`, then `--confirm overview_reviewed "…"`
  (the step's sign-off).
- `python3 <skill>/scripts/status.py` shows onboarding done.

