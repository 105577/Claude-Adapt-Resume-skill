# Using the skill in a plain chat (no folder)

In Cowork, the person's folder keeps everything between sessions. A plain chat has no folder: its sandbox is
empty at the start and wiped at the end. The **CV pack** (`CV pack.zip`) replaces the folder: the person's whole
CV folder in one file, which they keep and bring back.

## At the start of every chat

1. `python3 <skill>/scripts/setup.py` (prints READY). If it can't install packages, tell the person in plain words
   that Claude needs to be allowed to install packages (in their Claude settings, code execution / network
   access), then retry.
2. **Find the pack.** Look at the files they attached in this chat, then at the Project's files if the chat is in a
   Project. Unpack it into a writable working folder:
   `python3 <skill>/scripts/pack.py open "<path to CV pack.zip>" cv`, then work inside `cv/` exactly as in a
   Cowork folder. Run `python3 <skill>/scripts/status.py cv` to see where they are, and
   `python3 <skill>/scripts/brief.py cv` for what to keep in mind (their memory travels in the pack).
3. **No pack?** Use the quick path ([quick.md](quick.md)): their current CV + the offer. If they mention having
   a pack, ask them to attach it. If they say yes to keeping their info, give them their pack at the end.

## Tailoring from a link

Follow [apply.md](apply.md) inside `cv/`. Fetch the link with your web tool; if the site blocks it, ask them to
paste the offer's text.

## Giving files back

The person can only get files you put where this chat offers downloads (for example `/mnt/user-data/outputs/`
when it exists; otherwise wherever this environment lets you share files). Copy there:
- the PDF (`cv/CVs/Applications/<Company>/…pdf`) and the note (`note.txt`), and link them in your answer;
- **a new pack whenever anything in their data changed** (new wording they confirmed, a new application, a
  preference in `rules.md`, a line in `memory.md`, a step finished):
  `python3 <skill>/scripts/pack.py export cv --out <downloads folder>`. Say in one line: "Here's your updated CV
  pack: replace the old one (in your Project too, if you keep it there)." If nothing changed, don't send a pack.

Never put the pack or their data anywhere else. Remind them once that the pack holds their personal data.
