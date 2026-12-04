#!/usr/bin/env python3
"""Copy a starter design into the workspace as its own design (never overwrites).

    python3 <skill>/scripts/use_design.py classic             # → template/cv.typ in the current folder
    python3 <skill>/scripts/use_design.py sidebar "<folder>"
    python3 <skill>/scripts/use_design.py banner --replace   # swap the starter in place (design and its budget)

Preview the starter designs with the person's content first:
    python3 <skill>/scripts/build.py profiles/<x>.yaml --design classic   (→ .build/designs/classic.pdf)
"""
import sys; sys.dont_write_bytecode = True  # noqa: E702  (the skill folder may be read-only)
import utf8  # noqa: F401,E402  (Windows: UTF-8 mode)
import pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
replace = "--replace" in sys.argv
args = [a for a in sys.argv[1:] if a != "--replace"]
if not args:
    sys.exit(__doc__)
src = ROOT / "designs" / args[0] / "cv.typ"
if not src.exists():
    sys.exit(f"no design '{args[0]}' (have: {', '.join(d.name for d in (ROOT / 'designs').iterdir() if d.is_dir())})")
from brief import find_ws  # noqa: E402
ws = find_ws(args[1] if len(args) > 1 else ".")
dest = ws / "template" / "cv.typ"
if dest.exists() and not replace:
    sys.exit("template/cv.typ already exists. To swap it for this starter (their own edits to it are lost): --replace")
dest.parent.mkdir(parents=True, exist_ok=True)
if dest.exists():   # --replace: keep the old design (it may be a recreation that took hours)
    import time
    keep = ws / ".build" / f"cv_replaced_{time.strftime('%Y%m%d-%H%M%S')}.typ"
    keep.parent.mkdir(exist_ok=True)
    shutil.copy(dest, keep)
    print(f"  (old design kept in {keep.relative_to(ws)})")
shutil.copy(src, dest)
print(f"✓ template/cv.typ (from the starter '{args[0]}') — it is now this workspace's own design: edit freely")

# a starter is already calibrated: give the workspace its budget (bullet length, word range) unless it has one
budget_f, settings_f = src.parent / "budget.yaml", ws / "content" / "settings.yaml"
if budget_f.exists() and settings_f.exists():
    import yaml
    s = settings_f.read_text()
    if replace or not (yaml.safe_load(s) or {}).get("budget"):
        values = {k: v for k, v in (yaml.safe_load(budget_f.read_text()) or {}).items()}
        block = "budget:                    # from the starter design's calibration\n" + "".join(
            f"  {k}: {v}\n" for k, v in values.items())
        lines, skip = [], False
        for l in s.splitlines(keepends=True):     # drop the old budget: block (its line and its indented keys)
            if l.startswith("#"):                 # comments stay, and don't end the block
                lines.append(l); continue
            skip = l.startswith("budget:") or (skip and l[:1] in (" ", "\t", "\n"))
            if not skip:
                lines.append(l)
        settings_f.write_text("".join(lines).rstrip("\n") + "\n" + block)
        print("✓ budget set in content/settings.yaml: " + ", ".join(f"{k} {v}" for k, v in values.items()))
