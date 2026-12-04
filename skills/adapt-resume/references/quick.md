# Quick CV (the default): a job offer → a tailored CV in a few minutes

Use this whenever the person wants a CV and has no saved CV yet. No setup, no folder needed. Everything else
in these guides is an optional improvement.

## 1. Two inputs, nothing more

- **The offer**: fetch the link with your web tool. If the site blocks it (LinkedIn often does), ask them to
  paste the text. Never tailor from a job title alone.
- **Their current CV**: any format (PDF, Word, pasted text, a LinkedIn "Save to PDF"). If they haven't given
  it, ask for it: that's the only thing you need before starting.

Meanwhile, silently: `python3 <skill>/scripts/setup.py` (READY).

## 2. One message of questions (optional for them)

Read both, then ask, in one message, **at most 3 short questions** whose answer changes the CV, plus always
the keep-info question:
- what the offer asks that the CV doesn't show ("The offer wants HubSpot: have you used it? Where?");
- a missing number on the result that matters most for this offer;
- the language, only if unclear (offer in French → CV in French?);
- and always: **"Do you want me to keep your info so your next CVs are faster and better? (yes / no)"**
  (in Cowork: saved in a folder on your computer; in chat: one file you keep).

Say they can skip any question. If they don't answer, go on with what you have: never block. No answer to the
keep-info question means no.

As soon as they answer (or don't), create the workspace (3.1), then write down what you learned before anything
else (rule 8 in SKILL.md): what they're looking
for (the offer itself says a lot: role, level, place, language) → `content/memory.md`, "Job search"; a "no, I
haven't used it" → "Not to claim"; facts → master. Even when nothing is kept after the session, the files are
what you work from, not the conversation.

## 3. Build it

1. **Where to work.**
   - Saving, in Cowork: `python3 <skill>/scripts/new_workspace.py` in the folder Cowork has (no folder? ask
     them for access to any folder). It prints where it set up.
   - Not saving, or in chat: `python3 <skill>/scripts/new_workspace.py --temp` (prints a scratch folder).
   Run everything below from that folder.
2. **Their content** → `content/master.yaml` (structure: onboarding.md 1.3 and the demo). Only what their CV and
   their answers say, in their wording (`verbatim: true`); answers get `src: [answers_<date>]`. Their CV goes in
   `sources/`. If their CV has a photo, `python3 <skill>/scripts/extract_design.py sources/<cv>.pdf` extracts it:
   copy it to `assets/photo.jpg` and set `identity.photo`.
3. **Design**: the starter closest to their CV's look: one column → `classic`, a side column → `sidebar`, a
   coloured header band → `banner`. `python3 <skill>/scripts/use_design.py <name>` (it also sets the right
   budget). If their CV has an obvious main colour, put it in `content/settings.yaml → theme: accent`.
4. **The CV for this offer**: `applications/<YYYY-MM>-<company>-<role>/job.md` (offer text, URL, date) and
   `variant.yaml`: a complete profile (format at the top of `<skill>/scripts/build.py`; no `extends:` needed),
   with `template_name: <First>-<Last>` and `company: <Company>`. Before writing it, run
   `python3 <skill>/scripts/brief.py` and follow it. Pick and order content for this offer (apply.md step 2,
   writing-rules.md).
5. `python3 <skill>/scripts/build.py applications/<folder>/variant.yaml`, then
   `python3 <skill>/scripts/ats_check.py CVs/Applications/<Company>/<file>.pdf --job applications/<folder>/job.md`.
   Fix every ⚠ from build.py. On a quick CV, "little content" is only a note (ℹ): never pad, never invent; if
   the page looks empty, ask once whether they have more to add. From ats_check: add "in master, not CV"
   keywords only where true and relevant; "nowhere" ones are gaps for the hand-over, never added without their
   yes. Read the offer yourself too.
6. Look at the preview `build.py` prints (`.build/preview/<pdf name>.png`) yourself before showing anything.

## 4. Hand it over

- The PDF: in Cowork with a folder, it's in `CVs/Applications/<Company>/`. In Cowork without saving, copy only
  the PDF (and the note) into their folder. In chat, put it where they can download it (chat.md, "Giving files
  back").
- **"Please check your dates, job titles and company names"**: they were read from your CV file and may be
  misread. Fix anything they point out in master, rebuild.
- In 3–5 lines: how well they fit, what you put forward, the honest gaps and how to answer them, at most one
  question. Then: "Want a short message to send with it? Tell me in a few words why this company, I'll shape it."
  (apply.md step 7: they write the core).

## 5. If they said yes to keeping their info

- Write the hand-over lines into the application's `analysis.md`, starting with `**Status:** CV ready, not sent`.
- Cowork: it's already in their folder. Chat: give them their CV pack (chat.md).
- One line: "Next time, just send a link."
- **After every quick CV, one line on the interview**, saying what it would change for them, e.g.: "This CV only
  uses what your old CV says. A 15-minute chat about each role (real numbers, what was yours vs the team's, the
  tools you'd defend in an interview) would make every next CV stronger. Want to do it now or later?"
  (onboarding 1.4; if they didn't save, it also needs a yes to keeping their info). Other improvements (their
  own design recreated exactly, base CVs per target) come after, one at a time.

If they said no: nothing is kept. If they change their mind before the session ends, copy the scratch folder
into a folder they choose (or make the pack).
