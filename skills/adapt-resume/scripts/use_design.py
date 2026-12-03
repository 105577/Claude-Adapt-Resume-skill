#!/usr/bin/env python3
"""Copy a starter design into the workspace as its own design (never overwrites).

    python3 <skill>/scripts/use_design.py classic             # → template/cv.typ in the current folder
    python3 <skill>/scripts/use_design.py sidebar "<folder>"

Preview the starter designs with the person's content first:
    python3 <skill>/scripts/build.py profiles/<x>.yaml --design classic   (→ .build/designs/classic.pdf)
"""
import pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
if len(sys.argv) < 2:
    sys.exit(__doc__)
src = ROOT / "designs" / sys.argv[1] / "cv.typ"
if not src.exists():
    sys.exit(f"no design '{sys.argv[1]}' (have: {', '.join(d.name for d in (ROOT / 'designs').iterdir() if d.is_dir())})")
ws = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else ".").resolve()
if not (ws / "content" / "master.yaml").exists():
    sys.exit(f"{ws} is not a CV workspace (no content/master.yaml): run new_workspace.py there first")
dest = ws / "template" / "cv.typ"
if dest.exists():
    sys.exit("template/cv.typ already exists — remove it first if you really want to replace the design")
dest.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(src, dest)
print(f"✓ template/cv.typ (from the starter '{sys.argv[1]}') — it is now this workspace's own design: edit freely")
