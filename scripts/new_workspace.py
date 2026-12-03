#!/usr/bin/env python3
"""Create your own CV workspace at the repository root from skeleton/ (never overwrites a file).

    python3 scripts/new_workspace.py
"""
import pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKEL = ROOT / "skeleton"
made = []
for f in sorted(SKEL.rglob("*")):
    dest = ROOT / f.relative_to(SKEL)
    if f.is_dir():
        dest.mkdir(parents=True, exist_ok=True)
    elif not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dest)
        made.append(str(dest.relative_to(ROOT)))
print("created:\n  " + "\n  ".join(made) if made else "workspace already exists — nothing changed")
