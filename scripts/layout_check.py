#!/usr/bin/env python3
"""
Layout check: measure the real PDF (word positions), whatever the design.

    python3 scripts/layout_check.py CVs/Growth-Marketing.pdf            # uses build/data.json
    python3 scripts/layout_check.py <cv.pdf> --data build/data.json

Checks (every finding is a defect to fix before sending):
  - bullets that wrap onto a 2nd line (each bullet must be ONE line)
  - widows: a wrapped paragraph whose last line holds only 1–2 words (summary, bullets, details)
  - empty bottom: a column whose text stops far above the bottom of the page
  - text running off the page edge
  - overlapping text
Thresholds: content/settings.yaml → layout: {max_bottom_gap_mm, widow_words, edge_mm}
build.py runs this automatically after every build.
"""
import argparse, json, pathlib, re, subprocess, sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
PT_PER_MM = 72 / 25.4
DEFAULTS = dict(max_bottom_gap_mm=25, widow_words=2, edge_mm=2.5, one_line_bullets=True, min_font_pt=6.5)
TRANS = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", " ": " ", " ": " "})


def read_layout(pdf):
    """→ pages: [{w, h, lines: [{text, x0, y0, x1, y1, block, words: [(text, x0, y0, x1, y1)]}]}]"""
    xml = subprocess.run(["pdftotext", "-bbox-layout", str(pdf), "-"], capture_output=True, text=True).stdout
    xml = re.sub(r"<!DOCTYPE[^>]*>", "", re.sub(r'\sxmlns="[^"]+"', "", xml, count=1))
    root = ET.fromstring(xml)
    pages, bid = [], 0
    for pg in root.iter("page"):
        page = {"w": float(pg.get("width")), "h": float(pg.get("height")), "lines": []}
        for block in pg.iter("block"):
            bid += 1
            for ln in block.iter("line"):
                words = [((w.text or ""), *(float(w.get(k)) for k in ("xMin", "yMin", "xMax", "yMax"))) for w in ln.iter("word")]
                words = [w for w in words if w[0].strip()]
                if not words:
                    continue
                page["lines"].append({
                    "text": " ".join(w[0] for w in words), "block": bid, "words": words,
                    "x0": min(w[1] for w in words), "y0": min(w[2] for w in words),
                    "x1": max(w[3] for w in words), "y1": max(w[4] for w in words)})
        pages.append(page)
    return pages


def ns(s):
    return re.sub(r"\s+", "", s.translate(TRANS)).lstrip("•·-–▪◦")


def locate(target, lines):
    """Find the consecutive lines that spell `target`. → list of lines, or None."""
    t = ns(target)
    if len(t) < 8:
        return None
    clean = [(l, ns(l["text"])) for l in lines]
    clean = [(l, s) for l, s in clean if s]          # drop marker-only lines ("•")
    for i, (l, s) in enumerate(clean):
        if not s or not t.startswith(s[: max(8, min(len(s), 30))]):
            continue
        acc, used = "", []
        for l2, s2 in clean[i:]:
            if not t.startswith(acc + s2):
                break
            acc += s2; used.append(l2)
            if acc == t:
                return used
    return None


def columns(lines, merge_mm=14, min_share=0.12):
    """Group lines into text columns by where they start (x0). Small groups (centred titles…) are ignored."""
    xs = sorted(l["x0"] for l in lines)
    groups, cur = [], [xs[0]] if xs else []
    for x in xs[1:]:
        if x - cur[-1] > merge_mm * PT_PER_MM:
            groups.append(cur); cur = [x]
        else:
            cur.append(x)
    if cur:
        groups.append(cur)
    out = []
    for g in groups:
        if len(g) >= min_share * len(lines):
            out.append([l for l in lines if g[0] <= l["x0"] <= g[-1]])
    return out


def core(w):
    """(x0, x1, y0, y1) of the middle 40% of a word's box height."""
    h = w[4] - w[2]
    return (w[1], w[3], w[2] + 0.3 * h, w[4] - 0.3 * h)


def check(pdf, data, settings=None):
    cfg = dict(DEFAULTS, **((settings or {}).get("layout", {})))
    pages = read_layout(pdf)
    warns, stats = [], {"located": 0, "missing": 0, "one_line": set()}
    if not pages:
        return ["could not read the PDF text (pdftotext)"], stats
    lines = [l for p in pages for l in p["lines"]]

    def widow(name, used):
        last = used[-1]["text"].split()
        if len(used) > 1 and len(last) <= cfg["widow_words"]:
            warns.append(f"{name}: last line holds only '{' '.join(last)}' — reword so it ends on a fuller line")

    bullets = []
    for j in data.get("experience", []) + data.get("other_roles", []):
        bullets += [(f"{j.get('company') or j.get('title')} bullet", b) for b in j.get("bullets", [])]
    bullets += [("other experience", o) for o in data.get("other", [])]
    for name, b in bullets:
        used = locate(b, lines)
        if not used:
            stats["missing"] += 1; continue
        stats["located"] += 1
        if len(used) == 1:
            stats["one_line"].add(b)
        if cfg["one_line_bullets"] and len(used) > 1:
            warns.append(f"{name} wraps onto {len(used)} lines: \"{b[:60]}…\" — shorten it (or pick a short variant)")
            widow(name, used)
    for name, txt in [("summary", data.get("summary", ""))] + [
            ("education detail", x) for e in data.get("education", []) for x in e.get("details", [])]:
        used = locate(txt, lines)
        if used:
            stats["located"] += 1; widow(name, used)
        elif txt:
            stats["missing"] += 1

    for n, p in enumerate(pages, 1):
        W, H = p["w"], p["h"]
        words = [w for l in p["lines"] for w in l["words"]]
        if not words:
            continue
        edge = cfg["edge_mm"] * PT_PER_MM
        off = [w[0] for w in words if w[1] < edge or w[3] > W - edge or w[4] > H - edge]
        if off:
            warns.append(f"page {n}: text at the page edge (cut when printed): {', '.join(off[:5])}")
        # empty bottom, per text column (columns = groups of lines starting at the same x)
        if n == len(pages):
            for col in columns(p["lines"]):
                gap_mm = (H - max(l["y1"] for l in col)) / PT_PER_MM
                if gap_mm > cfg["max_bottom_gap_mm"]:
                    x_mm = min(l["x0"] for l in col) / PT_PER_MM
                    warns.append(f"page {n}: the column starting {x_mm:.0f} mm from the left ends {gap_mm:.0f} mm above "
                                 f"the bottom (max {cfg['max_bottom_gap_mm']}) — the page looks unfinished: add content or spread it")
        # overlapping words (different lines)
        found = 0
        for i, a in enumerate(p["lines"]):
            for b in p["lines"][i + 1:]:
                if found >= 3 or b["y0"] > a["y1"] + 2:
                    continue
                if a["x1"] <= b["x0"] or b["x1"] <= a["x0"] or a["y1"] <= b["y0"] or b["y1"] <= a["y0"]:
                    continue
                for wa in a["words"]:
                    for wb in b["words"]:
                        # compare the core of each word (font boxes include ascender/descender room,
                        # so tightly set lines touch without any visible overlap)
                        ca, cb = core(wa), core(wb)
                        ix = min(ca[1], cb[1]) - max(ca[0], cb[0])
                        iy = min(ca[3], cb[3]) - max(ca[2], cb[2])
                        small = min((wa[3] - wa[1]) * (wa[4] - wa[2]), (wb[3] - wb[1]) * (wb[4] - wb[2])) or 1
                        if ix > 0 and iy > 0 and ix * iy > 0.25 * small:
                            warns.append(f"page {n}: overlapping text: '{wa[0]}' / '{wb[0]}'")
                            found += 1
                            break
                    else:
                        continue
                    break
    # text too small to read (shrink-to-fit gone too far, tiny footers…)
    try:
        import pymupdf
        small = set()
        with pymupdf.open(str(pdf)) as doc:
            for page in doc:
                for b in page.get_text("dict")["blocks"]:
                    for l in b.get("lines", []):
                        for s in l["spans"]:
                            if s["text"].strip() and s["size"] < cfg["min_font_pt"]:
                                small.add(f"{s['text'].strip()[:30]} ({s['size']:.1f}pt)")
        if small:
            warns.append(f"text below {cfg['min_font_pt']}pt (hard to read): " + "; ".join(sorted(small)[:4]))
    except ImportError:
        pass
    return warns, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--data", default=str(ROOT / "build/data.json"))
    a = ap.parse_args()
    data = json.loads(pathlib.Path(a.data).read_text())
    warns, stats = check(a.pdf, data)
    print(f"located {stats['located']} text blocks in the PDF ({stats['missing']} not found)")
    for w in warns:
        print("  ⚠", w)
    print("PASS" if not warns else f"{len(warns)} layout issue(s)")
    sys.exit(1 if warns else 0)


if __name__ == "__main__":
    main()
