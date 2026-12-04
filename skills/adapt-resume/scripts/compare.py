#!/usr/bin/env python3
"""
Compare a recreated CV with the original, to iterate until they match.

    python3 <skill>/scripts/compare.py sources/old_cv.pdf .build/_original.pdf     # → .build/compare/

Build the recreation with the ORIGINAL content (same text as the old CV), then compare:
  - side_by_side.png : original | recreation          (look at it)
  - overlay.png      : original in red, recreation in blue; aligned ink looks dark/neutral
  - a line-by-line report: for every line of text found in both PDFs, how far (mm) the recreation
    is from the original (x, y) and whether size / colour / font differ. Fix the biggest offsets first;
    a constant offset in y usually means one wrong margin or spacing above it.
  - a similarity score (share of the page where both images agree)
"""
import sys; sys.dont_write_bytecode = True  # noqa: E702  (the skill folder may be read-only)
import utf8  # noqa: F401,E402  (Windows: UTF-8 mode)
import argparse, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pdf as pdfu  # noqa: E402
MM = 25.4 / 72


def lines(pdf):
    import pymupdf
    out = {}
    with pymupdf.open(pdf) as doc:
        for b in doc[0].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                spans = [s for s in l["spans"] if s["text"].strip()]
                if not spans:
                    continue
                t = re.sub(r"\s+", " ", "".join(s["text"] for s in spans)).strip()
                s0 = max(spans, key=lambda s: len(s["text"]))
                out.setdefault(t, {"x": l["bbox"][0] * MM, "y": l["bbox"][1] * MM, "size": s0["size"],
                                   "color": f"#{s0['color']:06X}", "font": s0["font"].split("+")[-1]})
    return out


def render(pdf, dest, dpi=80):
    from PIL import Image
    return Image.open(pdfu.png(pdf, f"{dest}.png", dpi=dpi)).convert("L")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original")
    ap.add_argument("recreation")
    ap.add_argument("--out", default=".build/compare")
    a = ap.parse_args()
    from PIL import Image, ImageChops, ImageOps
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    o = render(a.original, out / "original")
    n = render(a.recreation, out / "recreation").resize(o.size)
    w, h = o.size
    side = Image.new("L", (w * 2 + 10, h), 255); side.paste(o, (0, 0)); side.paste(n, (w + 10, 0))
    side.save(out / "side_by_side.png")
    overlay = Image.merge("RGB", (ImageOps.autocontrast(n), ImageOps.autocontrast(o), ImageOps.autocontrast(o)))
    overlay.save(out / "overlay.png")
    diff = ImageChops.difference(o, n).point(lambda v: 255 if v > 60 else 0)
    ink = ImageChops.darker(o, n).point(lambda v: 255 if v < 200 else 0)
    agree = 1 - (sum(diff.histogram()[255:]) / max(1, sum(ink.histogram()[255:])))
    print(f"similarity (ink that matches): {max(0, agree) * 100:.0f}%   images: {out / 'side_by_side.png'}, "
          f"{out / 'overlay.png'} (red = only in original, cyan = only in recreation)")

    lo, ln = lines(a.original), lines(a.recreation)
    common = [t for t in lo if t in ln]
    print(f"\nlines of text found in both: {len(common)} / {len(lo)} in the original")
    if not common:
        print("  none — build the recreation with the original's exact text first"); return
    rows = []
    for t in common:
        A, B = lo[t], ln[t]
        dx, dy = B["x"] - A["x"], B["y"] - A["y"]
        notes = []
        if abs(A["size"] - B["size"]) > 0.25:
            notes.append(f"size {A['size']:.1f}→{B['size']:.1f}pt")
        if A["color"] != B["color"]:
            notes.append(f"colour {A['color']}→{B['color']}")
        if A["font"].split("-")[0] != B["font"].split("-")[0]:
            notes.append(f"font {A['font']}→{B['font']}")
        rows.append((abs(dx) + abs(dy), dx, dy, t, notes))
    dys = sorted(r[2] for r in rows)
    print(f"median offset: x {sorted(r[1] for r in rows)[len(rows) // 2]:+.1f} mm, y {dys[len(dys) // 2]:+.1f} mm")
    print("largest differences (fix from the top of the page down: an error high up shifts everything below):")
    for d, dx, dy, t, notes in sorted(rows, key=lambda r: -r[0])[:15]:
        if d < 0.5 and not notes:
            continue
        print(f"  dx {dx:+5.1f}  dy {dy:+5.1f} mm  {t[:45]!r:48} {'; '.join(notes)}")
    missing = [t for t in lo if t not in ln][:8]
    if missing:
        print("in the original but not found in the recreation (wrapped differently, or missing):")
        for t in missing:
            print(f"  {t[:70]!r}")


if __name__ == "__main__":
    main()
