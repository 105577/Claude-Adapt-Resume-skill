#!/usr/bin/env python3
"""
Stress-test a design: does it still look right when the content changes?

    python3 <skill>/scripts/stress_test.py profiles/growth-marketing.yaml             # the workspace's own design
    python3 <skill>/scripts/stress_test.py profiles/growth-marketing.yaml --design classic

A recreated design is first built around ONE content (the person's old CV). Applications change the
content every time, so the design must cope with: little or a lot of text, long names, no photo,
missing contact fields, another language, other colours. This renders each case, runs the layout
checks, and writes:
  .build/stress/<case>.pdf + .build/stress/sheet.png   (contact sheet: LOOK AT IT)
  a calibration of the design: longest one-line bullet, word capacity → suggested budget
    for content/settings.yaml (budget: max_bullet_chars, min_main_words, max_main_words)
"""
import copy, pathlib, sys
sys.dont_write_bytecode = True
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build  # noqa: E402
import layout_check, pdf  # noqa: E402

WORDS = ("Built the partner program with sales and finance teams across three markets while cutting "
         "costs and improving reporting quality for every weekly review meeting").split()


def sentence(n_chars):
    out = ""
    for w in WORDS * 4:
        if len(out) + len(w) + 1 > n_chars:
            break
        out = (out + " " + w).strip()
    return out + "."


def words(data):
    n = len(data["summary"].split())
    for j in data["experience"] + data["other_roles"]:
        n += len(" ".join([j["title"]] + j["bullets"]).split())
    n += len(" ".join(data["other"]).split())
    for e in data["education"]:
        n += len(" ".join([e["degree"]] + e["details"]).split())
    return n


def cases(base):
    c = {"as-is": base}
    d = copy.deepcopy(base)
    d["experience"] = [dict(j, bullets=j["bullets"][:1]) for j in d["experience"][:2]]
    d["other"], d["other_roles"], d["education"] = [], [], d["education"][:1]
    c["minimal"] = d
    d = copy.deepcopy(base)
    long = dict(copy.deepcopy(base["experience"][0]), title="Senior International Business Development Manager",
                company="International Logistics & Supply Chain Consulting Group",
                bullets=[sentence(80), sentence(78), sentence(76)])
    d["experience"] = [dict(j, bullets=(j["bullets"] + [sentence(75)] * 3)[:3]) for j in d["experience"]] + [long]
    d["other"] = (d["other"] + [sentence(60)] * 3)[:3]
    d["tools"] = d["tools"] + [{"label": "Other", "items": ["Notion", "Slack", "Jira", "Confluence", "Airtable"]}]
    c["maximal"] = d
    d = copy.deepcopy(base); d["photo"] = None; c["no-photo"] = d
    d = copy.deepcopy(base)
    d["contact"] = [d["contact"][0]]
    d["contact_fields"] = {k: (v if k == "email" else None) for k, v in d["contact_fields"].items()}
    d["experience"] = [dict(j, contract=None, meta=[m for m in j["meta"] if m != j.get("contract")]) for j in d["experience"]]
    c["sparse-contact"] = d
    d = copy.deepcopy(base)
    d["contact"] = ["firstname.lastname-family@longdomain.com", "+33 6 00 00 00 00",       # long but realistic
                    "linkedin.com/in/firstname-lastname-1a2b3c4d", "www.firstname-lastname.com",
                    "Saint-Rémy-de-Provence, France"]
    d["links"] = {d["contact"][2]: d["contact"][2], d["contact"][3]: d["contact"][3]}
    c["long-contact"] = d
    d = copy.deepcopy(base); d["lang"] = "fr"; d["labels"] = build.LABELS["fr"]
    d["experience"] = [dict(j, title=j["title"] + " (Responsable)") for j in d["experience"]]
    c["french"] = d
    d = copy.deepcopy(base)
    d["theme"] = dict(d["theme"], **{k: "#1D2733" for k in ("sidebar", "band", "header")}, accent="#F2A541")
    c["dark-colours"] = d
    return c


def wraps(pdf, text):
    pages = layout_check.read_layout(pdf)
    used = layout_check.locate(text, [l for p in pages for l in p["lines"]])
    return None if used is None else len(used) > 1


def calibrate(base, template, ws):
    out = build.work(ws) / "stress" / "calib.pdf"
    # longest bullet that stays on one line (in the first experience)
    longest = None
    for n in range(40, 140, 4):
        d = copy.deepcopy(base)
        d["experience"][0]["bullets"] = [sentence(n)]
        build.render(d, template, out, ws, tag="calib")
        w = wraps(out, d["experience"][0]["bullets"][0])
        if w is None:
            break
        if w:
            break
        longest = len(d["experience"][0]["bullets"][0])
    # word capacity: add 3-bullet roles until the CV spills onto a 2nd page
    capacity = None
    d = copy.deepcopy(base)
    filler = dict(copy.deepcopy(base["experience"][-1]), bullets=[sentence(longest or 70)] * 3)
    for _ in range(12):
        if build.render(d, template, out, ws, tag="calib") > 1:
            capacity = words(d)
            break
        d["experience"].append(copy.deepcopy(filler))
    return longest, capacity


def pdf_png(path, dest):
    return pdf.png(path, dest, dpi=40)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    design = sys.argv[sys.argv.index("--design") + 1] if "--design" in sys.argv else None
    if design:
        args.remove(design)
    if not args:
        sys.exit(__doc__)
    src = pathlib.Path(args[0]).resolve()
    ws = build.find_workspace(src)
    master = yaml.safe_load((ws / "content/master.yaml").read_text())
    sf = ws / "content/settings.yaml"
    settings = (yaml.safe_load(sf.read_text()) or {}) if sf.exists() else {}
    p = build.load_profile(src, ws)
    base = build.build_data(p, master, ws, settings)
    base.pop("_stats", None)
    template = build.find_template(ws, p, design)
    sd = build.work(ws) / "stress"; sd.mkdir(parents=True, exist_ok=True)

    failed, shots = 0, []
    print(f"design: {build.shown(template, ws) if template.is_relative_to(ws) else 'starter ' + template.parent.name}")
    for name, d in cases(base).items():
        pdf = sd / f"{name}.pdf"
        try:
            pages = build.render(d, template, pdf, ws, tag=f"stress-{name}")
        except Exception as e:  # a design that does not compile with some content is a defect
            print(f"  ✗ {name:15} does not compile: {e}"); failed += 1; continue
        warns, _ = layout_check.check(pdf, d, settings)
        if name in ("maximal", "minimal"):   # expected: too much / too little text; only breakage counts
            warns = [w for w in warns if "overlapping" in w or "page edge" in w]
        if name == "maximal":
            warns = [w for w in warns if not w.startswith("page 2")]
        bad = warns or (pages != 1 and name != "maximal")
        failed += bool(bad)
        print(f"  {'✗' if bad else '✓'} {name:15} {pages} page(s), {words(d)} words" + "".join(f"\n      ⚠ {w}" for w in warns))
        shots.append((name, pdf_png(pdf, sd / f"{name}.png")))

    from PIL import Image, ImageDraw
    ims = [(n, Image.open(f)) for n, f in shots if f.exists()]
    if ims:
        w, h = ims[0][1].size
        cols = 4
        sheet = Image.new("RGB", (cols * (w + 10) + 10, ((len(ims) + cols - 1) // cols) * (h + 30) + 10), "white")
        dr = ImageDraw.Draw(sheet)
        for i, (n, im) in enumerate(ims):
            x, y = 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 30)
            dr.text((x, y), n, fill="black")
            sheet.paste(im, (x, y + 16))
        sheet.save(sd / "sheet.png")
        print(f"contact sheet: {sd / 'sheet.png'}  ← look at every case")

    longest, capacity = calibrate(base, template, ws)
    print("\nCALIBRATION (put in content/settings.yaml → budget:, after checking the previews with the person)")
    if longest:
        print(f"  max_bullet_chars: {longest - 4}     # longest one-line bullet measured: {longest} chars, minus a margin")
    if capacity:
        print(f"  max_main_words: {int(capacity * 0.85)}     # the page overflows at ~{capacity} words")
        print(f"  min_main_words: {int(capacity * 0.6)}      # below ~60% of capacity the page looks empty")
    print(f"\n{'PASS' if not failed else f'{failed} case(s) to fix'}")
    if not failed and not design:   # the workspace's own design passed: record it (status.py checks the fingerprint)
        import status
        status.record_stress_test(ws, src.relative_to(ws))
        print("recorded in content/progress.yaml (a later change to template/cv.typ needs a new stress test)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
