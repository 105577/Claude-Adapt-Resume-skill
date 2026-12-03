#!/usr/bin/env python3
"""Copy a starter design into a workspace as its own template (never overwrites).

    python3 scripts/use_design.py classic                  # → template/cv.typ (your workspace, repo root)
    python3 scripts/use_design.py sidebar examples/demo    # → examples/demo/template/cv.typ

Preview all starter designs with your content first:
    python3 scripts/build.py profiles/<x>.yaml --design classic   (→ build/designs/classic.pdf)
"""
import pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
if len(sys.argv) < 2:
    sys.exit(__doc__)
src = ROOT / "designs" / sys.argv[1] / "cv.typ"
if not src.exists():
    sys.exit(f"no design '{sys.argv[1]}' (have: {', '.join(d.name for d in (ROOT / 'designs').iterdir() if d.is_dir())})")
ws = pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT
dest = ws / "template" / "cv.typ"
if dest.exists():
    sys.exit(f"{dest.relative_to(ROOT)} already exists — remove it first if you really want to replace the design")
dest.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(src, dest)
print(f"✓ {dest.relative_to(ROOT)} (from designs/{sys.argv[1]}) — it is now this workspace's own design: edit freely")
