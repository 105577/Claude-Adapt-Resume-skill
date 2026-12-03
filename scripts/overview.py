#!/usr/bin/env python3
"""Render <workspace>/content/master.yaml (+ targets.yaml) into content/OVERVIEW.md, a readable view for review.

    python3 scripts/overview.py                 # workspace = current folder (or the repo root)
    python3 scripts/overview.py examples/demo
"""
import pathlib, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
ws = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (
    pathlib.Path.cwd() if (pathlib.Path.cwd() / "content/master.yaml").exists() else ROOT)
d = yaml.safe_load((ws / "content/master.yaml").read_text())
o = []
w = o.append
MARK = {"used": "", "draft": " 🟡 *draft — confirm*", "to_fill": " 🔴 *to fill*", "avoid": " ⛔ *avoid*"}


def dates(x):
    s, e = x.get("start"), x.get("end", "present")
    return f"{s} → {e}" if s else ""


def src(v):
    flag = f" [{v['lang']}]" if v.get("lang", "en") != "en" else ""
    tags = (" ✍️ *own words*" if v.get("verbatim") else "") + (" ↔ *short*" if v.get("short") else "")
    return flag + tags + (f" <sub>[{', '.join(v.get('src', []))}]</sub>" if v.get("src") else "")


def roles(items, name_key):
    for x in items:
        titles = " / ".join((("**" + t["text"] + "**") if t.get("default") else t["text"]) for t in x.get("titles", []))
        w(f"### {x.get(name_key)} — {titles}" + (" ⛔ *not on CV*" if x.get("cv") is False else ""))
        w(" · ".join(m for m in [dates(x), x.get("location", ""), x.get("contract", "")] if m) + "\n")
        for b in x.get("bullets", []):
            w(f"- **{b['topic']}** `{', '.join(b.get('tags', []))}`{MARK.get(b.get('status', ''), '')}")
            for i, v in enumerate(b["variants"]):
                w(f"  - `#{i}` {v['text']}{src(v)}")
            if b.get("question"):
                w(f"  - ❓ {b['question']}")
        if x.get("note"):
            w(f"- _{x['note']}_")
        w("")


idn = d["identity"]
w(f"# {idn['name']} — master content overview\n")
w("_Generated from `content/master.yaml` by `scripts/overview.py`. Do not edit by hand._\n")
w(" · ".join(str(idn[k]) for k in ("email", "phone", "linkedin", "website", "location") if idn.get(k)) + "\n")
tf = ws / "content/targets.yaml"
if tf.exists():
    tg = (yaml.safe_load(tf.read_text()) or {}).get("targets", [])
    if tg:
        w("## Target jobs\n")
        for t in tg:
            w(f"- **{t['name']}** (`{t['id']}`) → profile `{t.get('profile', '?')}`: {t.get('must_prove', [''])[0] if t.get('must_prove') else ''}")
        w("")
w("## Headlines\n" + "\n".join(f"- `{h['id']}` {h['text']}{src(h)}{MARK.get(h.get('status', ''), '')}" for h in d.get("headlines", [])) + "\n")
w("## Summaries\n")
for s in d.get("summaries", []):
    w(f"- **{s['id']}**{src(s)}{MARK.get(s.get('status', ''), '')}: {s['text']}")
w("\n## Experience\n"); roles(d.get("experience", []), "company")
if d.get("volunteering"):
    w("## Volunteering & associations\n"); roles(d["volunteering"], "org")
if d.get("other_experience_lines"):
    w("## Other experience one-liners\n" + "\n".join(f"- {l['text']}" for l in d["other_experience_lines"]) + "\n")
w("## Education\n")
for e in d.get("education", []):
    extra = " · ".join(str(x) for x in [e.get("specialization"), e.get("grade")] if x)
    w(f"### {e['school']} — {e['degree']}\n{dates(e)} · {e.get('location', '')}" + (f" · {extra}" if extra else "") + "\n")
    for det in e.get("details", []):
        for v in det["variants"]:
            w(f"- {v['text']}{src(v)}")
    w("")
w("## Skills (own labels)\n" + ", ".join(s["text"] for s in d.get("skills", [])) + "\n")
w("## Tools\n")
for gid, g in (d.get("tools") or {}).items():
    w(f"- **{g['label']}** (`{gid}`): " + ", ".join(i["name"] + (" ⛔" if i.get("cv") is False else "") for i in g["items"]))
w("\n## Certifications\n")
for c in d.get("certifications", []):
    w(f"- {c['name']} — {c['issuer']} ({c.get('date', '')})" + ("" if c.get("active", True) else " · expired"))
w("\n## Languages\n" + ", ".join(f"{l['lang']} ({l['level']})" for l in d.get("languages", [])) + "\n")
w("## Interests\n" + ", ".join(i["text"] for i in d.get("interests", [])) + "\n")
if d.get("stories"):
    w("## Stories (for cover notes)\n" + "\n".join(f"- **{s['id']}**: {s['text']}" for s in d["stories"]) + "\n")
if d.get("sources"):
    w("## Sources\n" + "\n".join(f"- `{k}`: {v}" for k, v in d["sources"].items()))
(ws / "content/OVERVIEW.md").write_text("\n".join(o) + "\n")
print(f"wrote {(ws / 'content/OVERVIEW.md').relative_to(ROOT) if (ws / 'content').is_relative_to(ROOT) else ws / 'content/OVERVIEW.md'}")
