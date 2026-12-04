#!/usr/bin/env python3
"""
Measure a person's existing CV (PDF) so its design can be recreated in Typst — measure, don't eyeball.

    python3 <skill>/scripts/extract_design.py sources/old_cv.pdf      # run in the person's folder → .build/extract/
    python3 <skill>/scripts/extract_design.py sources/old_cv.pdf --page 1

Prints and saves (.build/extract/design.json):
  - page size, margins (text extent), text columns
  - fonts used (and whether a matching font file is available to Typst)
  - text styles: font, size, weight/italic, colour — with sample text, so you can map them to roles
    (name, headline, section title, job title, body, sidebar…)
  - every line of text with its position (mm) and style
  - coloured shapes (panels, bands, rules) and images (photo position; the photo is extracted too)
  - an ATS reading of the original: if it is garbled or empty, the original CV is
    unreadable by ATS (text as outlines, split letters…) — tell the person; the recreation fixes it
Also renders .build/extract/original.png to compare against (scripts/compare.py).
"""
import sys; sys.dont_write_bytecode = True  # noqa: E702  (the skill folder may be read-only)
import utf8  # noqa: F401,E402  (Windows: UTF-8 mode)
import argparse, collections, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent   # the skill folder (read only)
sys.path.insert(0, str(ROOT / "scripts"))
import pdf as pdfu  # noqa: E402
MM = 25.4 / 72  # points → mm


def hexcol(c):
    if c is None:
        return None
    if isinstance(c, int):
        return f"#{c:06X}"
    return "#" + "".join(f"{round(v * 255):02X}" for v in c[:3])


def r(x):
    return round(x * MM, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--page", type=int, default=1)
    ap.add_argument("--out", default=".build/extract")
    a = ap.parse_args()
    import pymupdf
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(a.pdf)
    page = doc[a.page - 1]
    W, H = page.rect.width, page.rect.height
    res = {"file": a.pdf, "pages": len(doc), "page_mm": [r(W), r(H)],
           "paper": "a4" if abs(r(W) - 210) < 2 else ("us-letter" if abs(r(W) - 215.9) < 2 else "custom")}

    # ---- text lines with style
    lines, styles = [], collections.OrderedDict()
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            spans = [s for s in l["spans"] if s["text"].strip()]
            if not spans:
                continue
            s0 = max(spans, key=lambda s: len(s["text"]))
            st = (s0["font"], round(s0["size"], 1), hexcol(s0["color"]), bool(s0["flags"] & 16), bool(s0["flags"] & 2))
            text = "".join(s["text"] for s in spans).strip()
            x0, y0, x1, y1 = l["bbox"]
            lines.append({"text": text, "x": r(x0), "y": r(y0), "w": r(x1 - x0), "h": r(y1 - y0),
                          "font": st[0], "size": st[1], "color": st[2], "bold": st[3], "italic": st[4]})
            k = styles.setdefault(st, {"font": st[0], "size": st[1], "color": st[2], "bold": st[3],
                                       "italic": st[4], "count": 0, "samples": []})
            k["count"] += 1
            if len(k["samples"]) < 3:
                k["samples"].append(text[:50])
    res["lines"] = sorted(lines, key=lambda l: (l["y"], l["x"]))
    res["styles"] = sorted(styles.values(), key=lambda s: -s["size"])
    if lines:
        res["text_extent_mm"] = {"left": min(l["x"] for l in lines), "top": min(l["y"] for l in lines),
                                 "right": round(r(W) - max(l["x"] + l["w"] for l in lines), 1),
                                 "bottom": round(r(H) - max(l["y"] + l["h"] for l in lines), 1)}
        starts = collections.Counter(round(l["x"]) for l in lines)
        res["column_starts_mm"] = [x for x, n in sorted(starts.items()) if n >= max(3, 0.08 * len(lines))]

    # ---- fonts and availability
    fonts = sorted({f[3] for f in page.get_fonts()})
    have = {p.stem.lower().replace("-", "").replace("_", "") for p in (ROOT / "fonts").rglob("*.[ot]tf")}
    res["fonts"] = [{"name": f, "base": f.split("+")[-1],
                     "file_available": any(f.split("+")[-1].split("-")[0].lower().replace(" ", "") in h for h in have)}
                    for f in fonts]

    # ---- shapes (fills ≥ 2 % of the page, or rules) and images
    shapes = []
    for dr in page.get_drawings():
        rect = dr["rect"]
        area = rect.width * rect.height / (W * H)
        if dr.get("fill") is not None and area >= 0.02:
            shapes.append({"kind": "panel", "fill": hexcol(dr["fill"]), "x": r(rect.x0), "y": r(rect.y0),
                           "w": r(rect.width), "h": r(rect.height)})
        elif dr.get("color") is not None and (rect.height < 2 or rect.width < 2) and max(rect.width, rect.height) > 30:
            shapes.append({"kind": "rule", "color": hexcol(dr["color"]), "x": r(rect.x0), "y": r(rect.y0),
                           "w": r(rect.width), "h": r(rect.height), "width_pt": round(dr.get("width") or 0, 2)})
    res["shapes"] = shapes
    imgs = []
    for i, info in enumerate(page.get_image_info(xrefs=True)):
        x0, y0, x1, y1 = info["bbox"]
        item = {"x": r(x0), "y": r(y0), "w": r(x1 - x0), "h": r(y1 - y0)}
        if info.get("xref"):
            try:
                img = doc.extract_image(info["xref"])
                f = out / f"image{i + 1}.{img['ext']}"
                f.write_bytes(img["image"]); item["file"] = str(f)
                item["pixels"] = [img["width"], img["height"]]
            except Exception:
                pass
        imgs.append(item)
    res["images"] = imgs

    # ---- what an ATS reads
    raw = pdfu.raw_text(a.pdf, a.page, a.page)
    first = [l.strip() for l in raw.splitlines() if l.strip()][:12]
    weird = sum(1 for c in raw if ord(c) > 0x2FFF or c == "�")
    biggest = max(lines, key=lambda l: l["size"])["text"] if lines else ""
    res["ats"] = {"first_lines": first, "chars": len(raw.strip()), "garbled_chars": weird,
                  "readable": len(raw.strip()) > 200 and weird < 5,
                  "name_first": any(biggest.lower() in l.lower() for l in first[:3])}

    pdfu.png(a.pdf, out / "original.png", dpi=100, page=a.page)
    (out / "design.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))

    # ---- summary
    print(f"page: {res['page_mm'][0]} × {res['page_mm'][1]} mm ({res['paper']}), {res['pages']} page(s)")
    if "text_extent_mm" in res:
        print(f"text extent (≈ margins, mm): {res['text_extent_mm']}   column starts (mm): {res['column_starts_mm']}")
    print("fonts:")
    for f in res["fonts"]:
        print(f"  {f['base']:40} {'✓ file available' if f['file_available'] else '✗ no file: ask the person for it, or pick the closest free font'}")
    print("text styles (largest first) — map each to a role:")
    for s in res["styles"]:
        flags = ("bold " if s["bold"] else "") + ("italic" if s["italic"] else "")
        print(f"  {s['size']:>5}pt {s['color']} {s['font'][:28]:28} {flags:12} ×{s['count']:<3} e.g. {s['samples'][0]!r}")
    if shapes:
        print("shapes:")
        for s in shapes:
            print(f"  {s['kind']:5} {s.get('fill') or s.get('color')} at ({s['x']}, {s['y']}) mm, {s['w']} × {s['h']} mm")
    for im in imgs:
        print(f"image at ({im['x']}, {im['y']}) mm, {im['w']} × {im['h']} mm" + (f" → {im['file']} {im.get('pixels')}" if im.get("file") else ""))
    ats = res["ats"]
    print(f"ATS reading: {'readable' if ats['readable'] else '✗ NOT READABLE — the current CV is invisible to ATS (text as shapes / garbled); say so'}")
    print("  first lines an ATS reads: " + " | ".join(ats["first_lines"][:6]))
    if ats["readable"] and not ats["name_first"]:
        print("  ✗ the name (largest text) is not first in the ATS reading order: a parser reads another block first"
              " (often the sidebar). The recreation must emit name → headline → contact → main content first.")
    print(f"\nsaved: {out / 'design.json'}, {out / 'original.png'}")


if __name__ == "__main__":
    main()
