#!/usr/bin/env python3
"""
Build a one-page CV PDF from <workspace>/content/master.yaml + a profile (or an application variant).

Run from the person's CV folder (<skill> = this skill's folder):
    python3 <skill>/scripts/build.py profiles/growth-marketing.yaml
    python3 <skill>/scripts/build.py applications/2026-12-acme-growth-marketer/variant.yaml
    python3 <skill>/scripts/build.py <skill>/examples/demo/profiles/growth-marketing.yaml   # the demo person

The workspace is the nearest folder above the given file that holds content/master.yaml: the person's
own CV folder (anywhere on their computer), or the demo. Nothing is ever written into the skill folder.

Profile format (see examples/demo/profiles/*.yaml for full examples):
    extends: profiles/_common.yaml   # optional: start from another profile (path from the workspace), override keys
    template_name: Growth-Marketing  # name used for the PDF: CVs/<template_name>.pdf
    lang: en | fr | es | de
    headline: <headline id> | {text: "..."}
    summary:  <summary id>  | {text: "..."}
    location: ""                     # optional: override / hide the location in Contact
    experience:
      - id: parcelo                  # an experience id from master.yaml
        title: "Growth Marketer"     # optional, must be one of the role's titles in master (default: `default: true`)
        bullets: [scope, results#1, {text: "one-off custom bullet"}]
        #   topic        → first variant in the CV language
        #   topic#n      → variant n (0-based, as listed in master.yaml / OVERVIEW.md)
        #   topic#short  → the one-line version (variants marked `short: true`)
    other_roles: [...]               # same format, shown under "Other experience"
    other_experience: ["one-liner", ...]
    education: [{id: ..., details: [thesis], show_grade: true, show_specialization: false}]
    skills: [...]                    # labels from master `skills:` (the person's own words)
    tools: [{group: data, label: Data, items: [SQL, Looker]}]
    certifications: ["substring of a certification name or issuer", ...]
    interests: [...]
    style: {body_size: "8.8pt", header_h: "48mm", job_gap: "7pt", side_size: "8.8pt"}

Design: <workspace>/template/cv.typ — the person's own CV design, recreated in Typst during onboarding
(or a starter design copied from designs/). It reads the data described in references/data-contract.md.
    python3 <skill>/scripts/build.py profiles/x.yaml --design classic   # try a starter design (→ .build/, not CVs/)
    python3 <skill>/scripts/build.py profiles/x.yaml --check            # verify only (→ .build/check/, used by status.py)

Output: <workspace>/CVs/<template_name>.pdf, or for an application
<workspace>/CVs/Applications/<Company>/<template_name>_<Company>.pdf (+ note.txt from cover_note.md).
A PNG preview is written to .build/preview/<pdf name>.png (the path is printed). After the build, scripts/layout_check.py measures the
real PDF (wrapped bullets, widows, empty bottom, overflow, overlaps).
Every warning (⚠) is a defect: fix it before sending. Exit code 2 when there are warnings.
On a quick CV (no interview yet: content/progress.yaml has no confirmed.interview_done), "little content" is
only a note (ℹ): add more only if it's true and relevant, never pad. After the interview it is a warning.
"""
import sys; sys.dont_write_bytecode = True  # noqa: E702  (the skill folder may be read-only)
import utf8  # noqa: F401,E402  (Windows: UTF-8 mode)
import json, os, pathlib, re, shutil, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent   # the skill folder (engine): never written to
sys.path.insert(0, str(ROOT / "scripts"))
import layout_check, pdf  # noqa: E402
WARN = []
NOTES = []   # quick CVs only: "little content" findings, shown but never a defect (never pad or invent)
QUICK = [False]   # set in main(): True before the interview (the CV only knows what their old CV said)

MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "fr": ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin", "Juil.", "Août", "Sept.", "Oct.", "Nov.", "Déc."],
    "es": ["Ene.", "Feb.", "Mar.", "Abr.", "May.", "Jun.", "Jul.", "Ago.", "Sept.", "Oct.", "Nov.", "Dic."],
    "de": ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."],
}
LABELS = {
    "en": dict(contact="Contact", experience="Experience", other="Other experience", education="Education",
               skills="Skills", tools="Tools", certifications="Certifications", languages="Languages",
               interests="Interests", present="present"),
    "fr": dict(contact="Contact", experience="Expérience professionnelle", other="Autres expériences",
               education="Formation", skills="Compétences", tools="Outils", certifications="Certifications",
               languages="Langues", interests="Centres d'intérêt", present="présent"),
    "es": dict(contact="Contacto", experience="Experiencia", other="Otras experiencias", education="Formación",
               skills="Competencias", tools="Herramientas", certifications="Certificaciones", languages="Idiomas",
               interests="Intereses", present="actualidad"),
    "de": dict(contact="Kontakt", experience="Berufserfahrung", other="Weitere Erfahrung", education="Ausbildung",
               skills="Kompetenzen", tools="Tools", certifications="Zertifikate", languages="Sprachen",
               interests="Interessen", present="heute"),
}

# ---- readability budget (defaults; override in content/settings.yaml → budget:) ----
BUDGET = dict(
    max_bullet_chars=82,     # ≈ one line in the main column at 8.8pt
    max_bullets_per_job=3,   # 3 only for main roles; others 1–2
    max_summary_chars=300,   # ≈ 3 lines
    min_main_words=220,      # below this the page looks empty
    max_main_words=330,      # above this it looks crowded
    max_tools=26,
    min_sidebar_items=20,    # skills + tools + certifications + interests
    pages=1,
)
# Filler words recruiters skim past. Override/extend in content/settings.yaml → banned_words:
BANNED = ["leverage", "leveraged", "leveraging", "synergy", "synergies", "spearheaded", "results-driven",
          "results-oriented", "dynamic", "passionate", "proven track record", "go-getter", "detail-oriented",
          "team player", "hardworking", "hard-working", "utilize", "utilized", "cutting-edge", "best-in-class",
          "world-class", "seamless", "seamlessly", "robust", "innovative", "thought leader", "self-starter",
          "delve", "orchestrated", "impactful", "game-changer", "rockstar", "ninja"]


def find_workspace(path):
    p = pathlib.Path(path).resolve()
    for d in [p] + list(p.parents):
        if (d / "content" / "master.yaml").exists():
            return d
    sys.exit(f"No content/master.yaml found above {path}. Start with the onboarding step "
             f"(scripts/new_workspace.py in the person's CV folder), or try the demo: examples/demo/profiles/*.yaml")


def work(ws):
    """The workspace's hidden working folder (.build/): previews, checks, stress tests. Never shown as output."""
    d = ws / ".build"
    d.mkdir(exist_ok=True)
    return d


def shown(path, ws):
    path = pathlib.Path(path)
    return path.relative_to(ws) if path.is_relative_to(ws) else path


def inside(path, ws, what):
    """Paths read from a profile or master stay inside the workspace (they may come from a pack someone else made).
    Checked on the text first: resolving an absolute or network path (\\\\server\\share) would already open it."""
    s = str(path)
    if s.startswith(("/", "\\")) or pathlib.PureWindowsPath(s).drive or ".." in re.split(r"[\\/]", s):
        sys.exit(f"refused: {what} {s} must be a path inside the CV folder (like assets/photo.jpg)")
    path = (ws / s).resolve()
    if not path.is_relative_to(ws):
        sys.exit(f"refused: {what} {path} is outside the CV folder")
    return path


def safe_name(s):
    """A company or CV name as one file/folder name (no '/', '..' or characters Windows refuses)."""
    s = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "-", str(s)).strip(" .-")[:80] or "CV"
    return s + "_" if s.split(".")[0].upper() in WINDOWS_RESERVED else s


WINDOWS_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def load_profile(path, ws, seen=()):
    path = pathlib.Path(path).resolve()
    if path in seen:
        sys.exit(f"refused: 'extends' loops back to {shown(path, ws)}")
    p = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if "extends" in p:
        base = load_profile(inside(p.pop("extends"), ws, "extends:"), ws, seen + (path,))
        base.update(p)  # top-level keys override
        p = base
    return p


def fmt_date(d, lang):
    if d in (None, "present"):
        return LABELS[lang]["present"]
    s = str(d)
    m = re.match(r"(\d{4})-(\d{2})", s)
    return f"{MONTHS[lang][int(m.group(2)) - 1]} {m.group(1)}" if m else s


def dates(x, lang):
    if "start" not in x:
        return ""
    if re.match(r"^\d{4}$", str(x["start"])) and re.match(r"^\d{4}$", str(x.get("end", ""))):
        return f"{x['start']}-{x['end']}"
    return f"{fmt_date(x['start'], lang)} - {fmt_date(x.get('end'), lang)}"


def year_range(x, lang):
    s = str(x.get("start") or "")[:4]
    e = str(x["end"])[:4] if x.get("end") not in (None, "present") else (LABELS[lang]["present"] if s else "")
    return "-".join(dict.fromkeys(p for p in (s, e) if p))   # "2021-2023", "2025-present", "2021" (same year or end only)


def pick_variant(variants, sel, lang, where):
    v = _pick_variant(variants, sel, lang, where)
    if v.get("status") == "draft":
        WARN.append(f"{where}: DRAFT wording printed ({v.get('text', '')[:40]}…) — confirm it with the person first")
    return v


def _pick_variant(variants, sel, lang, where):
    """sel: None (first in lang) or int index."""
    if sel is not None:
        if sel >= len(variants):
            WARN.append(f"{where}: variant #{sel} does not exist")
            return variants[0]
        v = variants[sel]
        if v.get("lang", "en") != lang:
            WARN.append(f"{where}#{sel}: variant is '{v.get('lang', 'en')}' but CV is '{lang}'")
        return v
    for v in variants:
        if v.get("lang", "en") == lang:
            return v
    WARN.append(f"{where}: no '{lang}' variant, falling back to the first one")
    return variants[0]


def check_text(text, where):
    low = text.lower()
    for w in BANNED:
        if re.search(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])", low):
            WARN.append(f"{where}: filler word '{w}' — say what was done instead")


def resolve_bullets(entry, sels, lang):
    topics = {b["topic"]: b for b in entry.get("bullets", [])}
    out = []
    for s in sels or []:
        if isinstance(s, dict):
            out.append(s["text"]); continue
        topic, _, idx = str(s).partition("#")
        b = topics.get(topic)
        if not b:
            WARN.append(f"{entry['id']}: unknown bullet topic '{topic}' (have: {', '.join(topics)})"); continue
        if b.get("status") == "avoid":
            WARN.append(f"{entry['id']}.{topic}: marked 'avoid' — remove it")
        if b.get("status") == "draft":
            WARN.append(f"{entry['id']}.{topic}: DRAFT content printed — confirm it with the person first")
        if idx == "short":
            sv = [v for v in b["variants"] if v.get("short") and v.get("lang", "en") == lang]
            if not sv:
                WARN.append(f"{entry['id']}.{topic}: no short variant, using default")
            out.append(pick_variant(sv or b["variants"], None, lang, f"{entry['id']}.{topic}")["text"])
            continue
        out.append(pick_variant(b["variants"], int(idx) if idx else None, lang, f"{entry['id']}.{topic}")["text"])
    return out


def resolve_title(entry, wanted, lang):
    titles = entry.get("titles", [])
    if wanted:
        if titles and wanted not in [t["text"] for t in titles]:
            WARN.append(f"{entry['id']}: title '{wanted}' is not in master — add it there first (only titles the person used)")
        return wanted
    for t in titles:
        if t.get("lang", "en") == lang and (t.get("default") or lang != "en"):
            return t["text"]
    return next((t["text"] for t in titles if t.get("default")), titles[0]["text"] if titles else "")


def by_id(items, i, kind):
    for x in items:
        if x["id"] == i:
            if x.get("cv") is False:
                WARN.append(f"{kind} '{i}' is marked cv: false but was requested")
            return x
    sys.exit(f"unknown {kind} id '{i}' (have: {', '.join(x['id'] for x in items)})")


def text_or_id(sel, items, lang, kind):
    if isinstance(sel, dict):
        return sel["text"]
    x = by_id(items, sel, kind)
    if x.get("lang", "en") != lang:
        WARN.append(f"{kind} '{sel}' is '{x.get('lang', 'en')}' but CV is '{lang}'")
    if x.get("status") == "draft":
        WARN.append(f"{kind} '{sel}' is a DRAFT — confirm it with the person first")
    if x.get("status") == "avoid":
        WARN.append(f"{kind} '{sel}' is marked 'avoid' — pick another one")
    return x["text"]


def build_data(p, master, ws, settings):
    lang = p.get("lang", settings.get("lang", "en"))
    if lang not in LABELS:
        sys.exit(f"lang '{lang}' not supported (have: {', '.join(LABELS)})")
    missing = [k for k in ("headline", "summary") if k not in p]
    if missing:
        sys.exit(f"the profile has no {' / '.join(missing)} — add one (an id from master, or {{text: \"...\"}})")
    idn = master["identity"]
    labels = dict(LABELS[lang], **(settings.get("labels", {}).get(lang, {})))
    photo = idn.get("photo_header") or idn.get("photo")
    if photo:
        photo = inside(photo, ws, "photo:")
        if not photo.is_file():
            WARN.append(f"photo '{shown(photo, ws)}' not found — building without photo")
            photo = None
    contact = [idn.get(k) for k in ("email", "phone", "linkedin", "website")]
    loc = p.get("location", idn.get("location"))
    data = {
        "lang": lang, "labels": labels, "name": idn["name"],
        "headline": text_or_id(p["headline"], master.get("headlines", []), lang, "headline"),
        "summary": text_or_id(p["summary"], master.get("summaries", []), lang, "summary"),
        "contact": [c for c in contact + [loc] if c],
        "contact_fields": {k: idn.get(k) for k in ("email", "phone", "linkedin", "website")} | {"location": loc or None},
        "links": {c: c for c in [idn.get("linkedin"), idn.get("website")] if c},
        "photo": "/photo.jpg" if photo else None,   # path inside the build: render() writes it there
        "_photo_src": str(photo) if photo else None,
        "experience": [], "other": [], "other_roles": [], "education": [], "skills": [], "tools": [],
        "certifications": [], "languages": [], "interests": [],
        "style": p.get("style", {}),
        "theme": settings.get("theme", {}),
    }
    pool = {x["id"]: x for x in master.get("experience", []) + master.get("volunteering", [])}

    def role(e):
        x = pool.get(e["id"])
        if x is None:
            sys.exit(f"unknown experience id '{e['id']}' (have: {', '.join(pool)})")
        if x.get("cv") is False:
            WARN.append(f"'{x['id']}' is marked cv: false but was requested")
        contract = x.get(f"contract_{lang}", x.get("contract")) if lang != "en" else x.get("contract")
        c = e.get("contract", contract) if e.get("show_contract", True) else None
        dt = e.get("dates") or dates(x, lang)
        return {
            "title": resolve_title(x, e.get("title"), lang),
            "company": e.get("company", x.get("company") or x.get("org")),
            "contract": c or None,
            "dates": dt or None,
            "location": x.get("location") if e.get("show_location") else None,
            "meta": [m for m in [c, dt] if m],
            "bullets": resolve_bullets(x, e.get("bullets"), lang),
        }

    data["experience"] = [role(e) for e in p.get("experience", [])]
    data["other_roles"] = [role(e) for e in p.get("other_roles", [])]
    data["other"] = [o["text"] if isinstance(o, dict) else o for o in p.get("other_experience", [])]
    for e in p.get("education", []):
        x = by_id(master.get("education", []), e["id"], "education")
        deg = e.get("degree", x.get(f"degree_{lang}", x["degree"]))
        meta = [x["school"], e.get("dates") or year_range(x, lang)]
        spec = x.get(f"specialization_{lang}") or (x.get("specialization") if lang == "en" else None)
        if e.get("show_specialization", True) and spec:
            meta.append(spec)
        details = []
        if e.get("show_grade") and x.get("grade"):
            details.append(x.get(f"grade_{lang}", x["grade"]))
        dmap = {d["topic"]: d for d in x.get("details", [])}
        for s in e.get("details", []):
            if isinstance(s, dict):
                details.append(s["text"]); continue
            topic, _, idx = str(s).partition("#")
            if topic not in dmap:
                WARN.append(f"{x['id']}: unknown detail '{topic}'"); continue
            details.append(pick_variant(dmap[topic]["variants"], int(idx) if idx else None, lang, f"{x['id']}.{topic}")["text"])
        data["education"].append({"degree": deg, "school": x["school"], "dates": meta[1], "meta": meta, "details": details})

    own_skills = {s["text"].lower() for s in master.get("skills", []) + master.get(f"skills_{lang}", [])}
    for s in p.get("skills", []):
        if s.lower() not in own_skills:
            WARN.append(f"skill '{s}' is not in master skills — use the person's own labels (add it to master if they confirm it)")
        data["skills"].append(s)

    tools = master.get("tools", {})
    for g in p.get("tools", []):
        gid, items = (g, None) if isinstance(g, str) else (g["group"], g.get("items"))
        if gid not in tools:
            sys.exit(f"unknown tool group '{gid}' (have: {', '.join(tools)})")
        grp = tools[gid]
        names = items or [i["name"] for i in grp["items"]]
        all_known = {i["name"].lower() for gg in tools.values() for i in gg["items"]}
        for n in names:
            if n.lower() not in all_known and re.sub(r"\s*\(.*\)", "", n).lower() not in {re.sub(r"\s*\(.*\)", "", k).lower() for k in all_known}:
                WARN.append(f"tool '{n}' is not in master tools — only list tools the person confirmed")
        banned = {i["name"] for i in grp["items"] if i.get("cv") is False}
        for n in [n for n in names if n in banned]:
            WARN.append(f"tool '{n}' is marked cv: false — removed")
        names = [n for n in names if n not in banned]
        data["tools"].append({"label": g.get("label", grp["label"]) if isinstance(g, dict) else grp["label"], "items": names})

    for c in p.get("certifications", []):
        if isinstance(c, dict):
            data["certifications"].append(c["text"]); continue
        hit = [x for x in master.get("certifications", []) if c.lower() in x["name"].lower() or c.lower() in x["issuer"].lower()]
        if len(hit) != 1:
            WARN.append(f"certification '{c}' matched {len(hit)} entries"); continue
        x = hit[0]
        if not x.get("active", True):
            WARN.append(f"certification '{x['name']}' is expired")
        data["certifications"].append(f"{x['name']} | {x['issuer']}")

    for l in master.get("languages", []):
        data["languages"].append(l.get(lang) or f"{l['lang']} - {l['level']}")
    interests = {i["text"]: i for i in master.get("interests", [])}
    for i in p.get("interests", []):
        data["interests"].append(interests[i].get(lang, i) if i in interests else i)

    readability_checks(data)
    return data


def main_words(data):
    """Words in the main column (summary, roles, other experience, education): what the budget's word range counts."""
    n = len(data["summary"].split())
    for j in data["experience"] + data["other_roles"]:
        n += len(" ".join([j["title"]] + j["bullets"]).split())
    n += len(" ".join(data["other"]).split())
    for e in data["education"]:
        n += len(" ".join([e["degree"]] + e["details"]).split())
    return n


def readability_checks(data):
    B = BUDGET
    check_text(data["headline"], "headline")
    check_text(data["summary"], "summary")
    if len(data["summary"]) > B["max_summary_chars"]:
        WARN.append(f"summary is {len(data['summary'])} chars (max {B['max_summary_chars']})")
    for j in data["experience"] + data["other_roles"]:
        if not j["bullets"]:
            WARN.append(f"{j['company']}: experience with no description — give it bullets or leave it out")
        if len(j["bullets"]) > B["max_bullets_per_job"]:
            WARN.append(f"{j['company']}: {len(j['bullets'])} bullets (max {B['max_bullets_per_job']})")
        for b in j["bullets"]:
            check_text(b, j["company"])
            if len(b) > B["max_bullet_chars"]:   # an estimate: confirmed (or dropped) by the real PDF measurement
                data.setdefault("_long_bullets", []).append(
                    (b, f"{j['company']}: bullet is {len(b)} chars (max {B['max_bullet_chars']}): {b[:50]}…"))
    words = main_words(data)
    if words < B["min_main_words"]:
        if QUICK[0]:
            NOTES.append(f"main column has {words} words (this design looks full from ~{B['min_main_words']}): if the "
                         "person has more true, relevant content, add it; never pad")
        else:
            WARN.append(f"main column has {words} words (min {B['min_main_words']}) — page will look empty, add relevant content")
    if words > B["max_main_words"]:
        WARN.append(f"main column has {words} words (max {B['max_main_words']}) — cut the least relevant content")
    n_tools = sum(len(g["items"]) for g in data["tools"])
    if n_tools > B["max_tools"]:
        WARN.append(f"{n_tools} tools listed (max {B['max_tools']}) — keep only those relevant to the offer")
    side = len(data["skills"]) + n_tools + len(data["certifications"]) + len(data["interests"])
    if side < B["min_sidebar_items"]:
        if QUICK[0]:
            NOTES.append(f"sidebar has {side} items (looks full from ~{B['min_sidebar_items']}): add more only if true and relevant")
        else:
            WARN.append(f"sidebar has {side} items (min {B['min_sidebar_items']}) — it will look empty")
    data["_stats"] = {"main_words": words, "tools": n_tools}


def render(data, template, out, ws, tag="data"):
    """Compile `template` with `data` into `out` (PDF). → page count. Shared with stress_test.py.
    Typst only reads files under one root folder, so everything the design needs is staged into
    <workspace>/.build/typst/<pdf name>/ (one per output, so builds can run in parallel): lib/cv.typ (from the skill), the design's folder, the workspace's assets/,
    the photo and the data. A design imports "/lib/cv.typ" and reads paths from the data as given."""
    import typst
    stage = work(ws) / "typst" / out.stem      # one per output: builds may run in parallel
    for sub in ("data", "lib"):
        (stage / sub).mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "lib" / "cv.typ", stage / "lib" / "cv.typ")
    tdir = stage / "template"
    if tdir.exists():
        shutil.rmtree(tdir)
    def skip(d, names):   # hidden files, old previews, and links (they could point anywhere on the computer)
        return [n for n in names if n.startswith(".") or n == "preview.png" or os.path.islink(os.path.join(d, n))]
    shutil.copytree(template.parent, tdir, ignore=skip)
    if (ws / "assets").is_dir():
        shutil.copytree(ws / "assets", stage / "assets", dirs_exist_ok=True, ignore=skip)
    if data.get("_photo_src") and data.get("photo"):
        from PIL import Image, ImageOps
        try:
            with Image.open(data["_photo_src"], formats=["JPEG", "PNG", "WEBP"]) as im:   # a phone photo: 10 MB CV
                im.draft("RGB", (1800, 1800))            # JPEG: decode at reduced size
                im = ImageOps.exif_transpose(im)
                im.thumbnail((900, 900))
                im.convert("RGB").save(stage / "photo.jpg", "JPEG", quality=88)
        except (OSError, ValueError, Image.DecompressionBombError) as e:
            WARN.append(f"photo could not be read ({type(e).__name__}): use a JPEG or PNG — building without photo")
            data["photo"] = None
    (stage / "data" / f"{tag}.json").write_text(
        json.dumps({k: v for k, v in data.items() if not k.startswith("_")}, ensure_ascii=False, indent=1))
    out.parent.mkdir(parents=True, exist_ok=True)
    fonts = [str(ROOT / "fonts")] + ([str(ws / "fonts")] if (ws / "fonts").exists() else [])
    try:
        typst.compile(str(tdir / template.name), output=str(out), root=str(stage), font_paths=fonts,
                      sys_inputs={"data": f"/data/{tag}.json"})
    except (getattr(typst, "TypstError", RuntimeError), RuntimeError) as e:   # typst < 0.14 raises RuntimeError
        sys.exit(f"the design has an error: {getattr(e, 'diagnostic', None) or e}"
                 f"\n(in {shown(template, ws)}; line numbers refer to that file)")
    for d in ("template", "assets"):            # the PDF is made: don't let .build grow with every application
        shutil.rmtree(stage / d, ignore_errors=True)
    (stage / "photo.jpg").unlink(missing_ok=True)
    return pdf.page_count(out)


def find_template(ws, p, design=None):
    if design:
        t = ROOT / "designs" / design / "cv.typ"
        if not t.exists():
            sys.exit(f"no starter design '{design}' (have: {', '.join(x.name for x in (ROOT / 'designs').iterdir() if x.is_dir())})")
        return t
    t = inside(p.get("template", "template/cv.typ"), ws, "template:")
    if t.suffix != ".typ":
        sys.exit(f"refused: template: must be a .typ design file, not {shown(t, ws)}")
    if not t.exists():
        sys.exit(f"No design yet: {shown(t, ws)} is missing.\n"
                 "Recreate the person's own CV design (skill step 'design'), or start from a starter design:\n"
                 "  python3 <skill>/scripts/use_design.py classic|sidebar|banner")
    return t


def company_of(variant):
    """The company an application is for: its `company:`, else the folder name (YYYY-MM-company-role)."""
    try:
        c = (yaml.safe_load(variant.read_text(encoding="utf-8")) or {}).get("company")
    except (OSError, yaml.YAMLError):
        c = None
    parts = variant.parent.name.split("-")
    return c or (parts[2].capitalize() if len(parts) > 2 else variant.parent.name)


def main():
    try:
        build()
    except FileNotFoundError as e:
        sys.exit(f"file not found: {e.filename}")
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, yaml.YAMLError) as e:
        import traceback
        where = "".join(f" (engine: {pathlib.Path(f.filename).name}:{f.lineno})" for f in traceback.extract_tb(e.__traceback__)[-1:])
        sys.exit(f"format problem in master.yaml, settings.yaml or the profile: {type(e).__name__}: {e}{where}\n"
                 "Compare with <skill>/examples/demo (same structure), fix it, build again. If the files match the demo's "
                 "structure, it's a bug in the engine: say so to the person.")


def build():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    design = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--design=")), None)
    if "--design" in sys.argv[1:]:
        design = sys.argv[sys.argv.index("--design") + 1]; args.remove(design)
    if not args:
        sys.exit(__doc__)
    src = pathlib.Path(args[0]).resolve()
    ws = find_workspace(src)
    master = yaml.safe_load((ws / "content/master.yaml").read_text())
    sf = ws / "content/settings.yaml"
    settings = (yaml.safe_load(sf.read_text()) or {}) if sf.exists() else {}
    BUDGET.update(settings.get("budget", {}))
    pf = ws / "content/progress.yaml"
    progress = (yaml.safe_load(pf.read_text()) or {}) if pf.exists() else {}
    QUICK[0] = not (progress.get("confirmed") or {}).get("interview_done")
    BANNED[:] = settings.get("banned_words", BANNED) + settings.get("extra_banned_words", [])
    p = load_profile(src, ws)
    data = build_data(p, master, ws, settings)
    template = find_template(ws, p, design)
    if design:
        data["theme"] = {}   # theme keys belong to one design: preview a starter in its own colours

    name = p.get("template_name", src.stem)
    note_src = None
    if design:
        out = work(ws) / "designs" / f"{design}.pdf"
    elif src.stem.startswith("_"):              # working profiles (_original…) never go to the clean CVs/ folder
        out = work(ws) / f"{src.stem}.pdf"
    elif src.name.startswith("variant") or src.parent.parent.name == "applications" or p.get("company"):
        folder = src.parent
        company = safe_name(p.get("company") or company_of(src))
        name = safe_name(name)
        same = [v for v in [*(ws / "applications").glob("*/variant*.yaml"), *(ws / "applications").glob("*.yaml")]
                if v.resolve() != src and safe_name(company_of(v)) == company]
        role = src.stem if src.parent.name == "applications" else folder.name.split("-", 3)[-1] + (
            "" if src.stem == "variant" else "_" + src.stem.removeprefix("variant").strip("_-"))
        tail = f"_{safe_name(role)}" if same else ""     # two roles at one company: two files, never one over the other
        out = ws / "CVs" / "Applications" / company / f"{name}_{company}{tail}.pdf"
        note_out = out.parent / (f"note{tail}.txt")
        note_src = folder / "cover_note.md" if src.name.startswith("variant") else None
    else:
        out = ws / "CVs" / f"{safe_name(name)}.pdf"
    if "--check" in sys.argv[1:]:   # verification only (status.py): never touches CVs/ or note.txt
        slug = src.relative_to(ws).as_posix().replace("/", "_").removesuffix(".yaml")
        out, note_src = work(ws) / "check" / f"{slug}.pdf", None
    out.parent.mkdir(parents=True, exist_ok=True)
    if note_src and note_src.exists():
        # plain-text note next to the PDF, ready to paste (markdown title lines dropped)
        body = [l for l in note_src.read_text(encoding="utf-8").split("\n") if not l.startswith("#")]
        note_out.write_text("\n".join(body).strip() + "\n", encoding="utf-8")

    pages = render(data, template, out, ws)
    if pages and pages != BUDGET["pages"]:
        WARN.append(f"CV is {pages} pages (target {BUDGET['pages']}) — trim content")
    lw, stats = layout_check.check(out, data, settings)
    WARN.extend(lw)
    for b, msg in data.get("_long_bullets", []):
        if b not in stats["one_line"]:      # the PDF could not confirm it fits on one line
            WARN.append(msg)
    (work(ws) / "preview").mkdir(exist_ok=True)
    preview = pdf.png(out, work(ws) / "preview" / f"{out.stem}.png", dpi=70)
    print(f"✓ {shown(out, ws)}  ({pages or '?'} page(s), {data['_stats']['main_words']} words, {data['_stats']['tools']} tools)"
          f"  preview: {preview}")
    for n in NOTES:
        print("  ℹ", n)
    for w in WARN:
        print("  ⚠", w)
    sys.exit(2 if WARN else 0)


if __name__ == "__main__":
    main()
