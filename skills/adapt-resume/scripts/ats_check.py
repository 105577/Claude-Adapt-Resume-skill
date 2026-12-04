#!/usr/bin/env python3
"""
ATS check: read a CV PDF the way a parser does and report problems.

    python3 <skill>/scripts/ats_check.py CVs/Growth-Marketing.pdf
    python3 <skill>/scripts/ats_check.py <cv.pdf> --job applications/<folder>/job.md   # + keyword coverage

Checks: page count, embedded fonts, text order (name first, contact early), standard section
headings, contact details as plain text, garbled characters, and (with --job) which keywords of
the offer are in the CV, in master but not on this CV, or nowhere.

Keyword vocabulary = the person's tools + skills (master.yaml) + every keyword in
content/targets.yaml + `extra_keywords:` in content/settings.yaml + a small generic list.
"""
import sys; sys.dont_write_bytecode = True  # noqa: E702  (the skill folder may be read-only)
import utf8  # noqa: F401,E402  (Windows: UTF-8 mode)
import argparse, pathlib, re, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pdf  # noqa: E402

OK, BAD, WARN = "✓", "✗", "⚠"
SECTIONS = {
    "en": ["experience", "education", "skills"],
    "fr": ["expérience", "formation", "compétences"],
    "es": ["experiencia", "formación", "competencias"],
    "de": ["berufserfahrung", "ausbildung", "kompetenzen"],
}
GENERIC = ["B2B", "B2C", "SaaS", "CRM", "KPI", "OKR", "SQL", "Python", "Excel", "dashboard", "automation",
           "stakeholders", "project management", "analytics", "reporting", "budget", "English", "French",
           "Spanish", "German", "AI", "LLM", "startup", "scale-up"]
# common words that are also tool names: match only with exact case
CASE_SENSITIVE = {"Make", "Clay", "Segment", "Notion", "Slack", "Stripe", "Figma", "Canva", "Retool", "Cursor", "AI"}


def norm(s):
    return re.sub(r"\s+", " ", s.lower())


def find_workspace(start):
    p = pathlib.Path(start).resolve()
    for d in [p] + list(p.parents):
        if (d / "content" / "master.yaml").exists():
            return d
    return None


def vocab(ws, master):
    terms = set(GENERIC)
    for g in (master.get("tools") or {}).values():
        for i in g["items"]:
            n = i["name"]
            terms.add(re.sub(r"\s*\(.*\)", "", n).strip())
            for inner in re.findall(r"\(([^)]*)\)", n):
                terms.update(t.strip() for t in re.split(r"[,&]", inner) if len(t.strip()) > 1)
    for s in master.get("skills", []):
        terms.add(s["text"])
    tf = ws / "content/targets.yaml"
    if tf.exists():
        for t in (yaml.safe_load(tf.read_text()) or {}).get("targets", []):
            kw = t.get("keywords", {})
            for k in (kw.get("must", []) + kw.get("nice", []) if isinstance(kw, dict) else kw):
                terms.add(str(k))
    sf = ws / "content/settings.yaml"
    if sf.exists():
        terms.update((yaml.safe_load(sf.read_text()) or {}).get("extra_keywords", []))
    uniq = {}
    for t in sorted(terms):                  # sorted: the same spelling wins every run
        if len(t) > 1:
            uniq.setdefault(t.lower(), t)   # one entry per term, whatever the case
    return set(uniq.values())


def printable(x):
    """master without what must never be printed (cv: false)."""
    if isinstance(x, dict):
        return {} if x.get("cv") is False else {k: printable(v) for k, v in x.items()}
    return [printable(v) for v in x if not (isinstance(v, dict) and v.get("cv") is False)] if isinstance(x, list) else x


def has(term, text, raw=None):
    if term in CASE_SENSITIVE and raw is not None:
        t = re.escape(term)    # capitalised mid-sentence, or opening a list line ("Notion, Slack"), not "Make a plan"
        return re.search(r"(?<![.!?]\s)(?<!^)(?<![\w-])" + t + r"(?![\w-])|^" + t + r"(?=\s*(,|$))", raw, re.M) is not None
    return re.search(r"(?<![\w-])" + re.escape(term.lower()) + r"s?(?![\w-])", text) is not None   # plural ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--job", help="job offer (txt/md) for keyword coverage")
    ap.add_argument("--workspace", help="folder holding content/master.yaml (default: found from the PDF path)")
    ap.add_argument("--lang", default=None)
    a = ap.parse_args()
    ws = pathlib.Path(a.workspace).resolve() if a.workspace else (find_workspace(a.pdf) or find_workspace("."))
    if not ws:
        sys.exit("no content/master.yaml found — pass --workspace")
    master = yaml.safe_load((ws / "content/master.yaml").read_text())
    issues = 0

    pages = pdf.page_count(a.pdf)
    print(f"{OK if pages == 1 else WARN} pages: {pages}")

    fonts = pdf.fonts(a.pdf)
    not_emb = [name for name, embedded in fonts if not embedded]
    print(f"{OK if not not_emb else BAD} fonts embedded ({len(fonts)} fonts)")
    issues += bool(not_emb)

    raw = pdf.raw_text(a.pdf)
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    low = norm(raw)
    idn = master["identity"]

    ok = idn["name"].lower() in " ".join(lines[:3]).lower()
    print(f"{OK if ok else BAD} name in first lines of text stream  → {lines[:3]}")
    issues += not ok

    for label in ("email", "phone", "linkedin", "website"):
        val = idn.get(label)
        if not val:
            continue
        flat = lambda s: s.lower().replace(" ", "")
        found = flat(val) in flat(raw)
        pos = next((i for i, l in enumerate(lines) if flat(val) in flat(l)), None)
        top = pos is not None and pos < 12
        print(f"{OK if found and top else (WARN if found else BAD)} {label} as plain text"
              + (f" (line {pos + 1})" if pos is not None else ""))
        issues += not found

    lang = a.lang or next((l for l, s in SECTIONS.items() if l != "en" and any(norm(x).startswith(s[0]) for x in lines)), "en")
    for s in SECTIONS[lang]:
        ok = any(norm(l).startswith(s) for l in lines)
        print(f"{OK if ok else BAD} section heading '{s}' found")
        issues += not ok

    weird = sorted({c for c in raw if ord(c) > 0x2FFF or c == "�"})
    print(f"{OK if not weird else WARN} no garbled characters" + (f": {weird}" if weird else ""))

    order = []
    for key in ["experience", "education", "skills", "tools", "certifications", "languages", "interests",
                "expérience professionnelle", "formation", "compétences", "outils", "langues",
                "experiencia", "formación", "competencias", "berufserfahrung", "ausbildung", "kompetenzen"]:
        i = next((n for n, l in enumerate(lines) if norm(l) == key), None)
        if i is not None:
            order.append((i, key))
    print("  reading order: name → " + " → ".join(k for _, k in sorted(order)))

    if a.job:
        job_raw = pathlib.Path(a.job).read_text()
        job = norm(job_raw)
        in_job = sorted({t for t in vocab(ws, printable(master)) if has(t, job, job_raw)}, key=str.lower)
        master_txt = norm(yaml.safe_dump(printable(master), allow_unicode=True))
        covered = [t for t in in_job if has(t, low, raw)]
        in_master = [t for t in in_job if t not in covered and has(t, master_txt)]
        missing = [t for t in in_job if t not in covered and t not in in_master]
        score = len(covered) / len(in_job) * 100 if in_job else 100
        print(f"\nKEYWORDS from job offer: {len(in_job)} recognised, {len(covered)} in CV ({score:.0f}%)")
        print(f"  {OK} in CV:            {', '.join(covered) or '-'}")
        print(f"  {WARN if in_master else OK} in master, not CV: {', '.join(in_master) or '-'}"
              + ("   ← add where true and relevant" if in_master else ""))
        print(f"  {BAD if missing else OK} nowhere:          {', '.join(missing) or '-'}"
              + ("   ← ask the person; never add without their yes" if missing else ""))
        print("  (vocabulary = your tools, skills and target keywords: unknown terms in the offer are not counted —"
              " read the offer yourself too)")

    print(f"\n{'PASS' if issues == 0 else f'{issues} issue(s)'}")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
