"""
PDF reading helpers (PyMuPDF only: nothing to install besides `pip install pymupdf`).
Used by build, layout_check, ats_check, stress_test, extract_design, compare.
"""
import pathlib
import pymupdf

TOL = 1.5  # pt: words whose vertical centres are this close sit on the same line


def page_count(pdf):
    with pymupdf.open(str(pdf)) as doc:
        return doc.page_count


def raw_text(pdf, first=None, last=None):
    """Text in content-stream order: the order a parser (ATS) reads it in."""
    out = []
    with pymupdf.open(str(pdf)) as doc:
        for i, page in enumerate(doc, 1):
            if (first and i < first) or (last and i > last):
                continue
            out.append(page.get_text("text", sort=False))
    return "\n".join(out)


def fonts(pdf):
    """→ [(name, embedded: bool)] for every font of the document."""
    seen = {}
    with pymupdf.open(str(pdf)) as doc:
        for page in doc:
            for xref, ext, _type, base, *_ in page.get_fonts(full=False):
                seen[base or str(xref)] = ext not in ("n/a", "")
    return sorted(seen.items())


def png(pdf, dest, dpi=70, page=1):
    """Render one page to `dest` (a .png path). → the path."""
    dest = pathlib.Path(dest)
    if dest.suffix != ".png":
        dest = dest.with_suffix(".png")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(str(pdf)) as doc:
        doc[page - 1].get_pixmap(dpi=dpi).save(str(dest))
    return dest


def read_layout(pdf):
    """→ pages: [{w, h, lines: [{text, x0, y0, x1, y1, block, words: [(text, x0, y0, x1, y1)]}]}]
    A line = words of one text block that sit on the same visual line (stream order kept)."""
    pages = []
    with pymupdf.open(str(pdf)) as doc:
        for page in doc:
            p = {"w": page.rect.width, "h": page.rect.height, "lines": []}
            cur = None
            for x0, y0, x1, y1, text, block, line, _ in page.get_text("words", sort=False):
                if not text.strip():
                    continue
                w = (text, x0, y0, x1, y1)
                mid = (y0 + y1) / 2
                if (cur and cur["block"] == block and abs(cur["mid"] - mid) <= TOL
                        and cur["x1"] - 1 <= x0 <= cur["x1"] + 1.5 * (y1 - y0)):   # a wide gap = separate text (e.g. a date on the right)
                    cur["words"].append(w)
                    cur["x1"] = max(cur["x1"], x1); cur["y0"] = min(cur["y0"], y0); cur["y1"] = max(cur["y1"], y1)
                    continue
                cur = {"block": block, "mid": mid, "words": [w], "x0": x0, "y0": y0, "x1": x1, "y1": y1}
                p["lines"].append(cur)
            for l in p["lines"]:
                l["text"] = " ".join(w[0] for w in l["words"])
                l.pop("mid")
            pages.append(p)
    return pages
