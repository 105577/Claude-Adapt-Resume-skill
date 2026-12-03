#!/usr/bin/env python3
"""Turn a folder into the person's CV workspace (copies skeleton/; never overwrites a file).

    python3 <skill>/scripts/new_workspace.py              # the current folder (the one opened in Cowork)
    python3 <skill>/scripts/new_workspace.py "<folder>"
"""
import pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKEL = ROOT / "skeleton"
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
if ws == ROOT or ws.is_relative_to(ROOT / "skeleton") or ws.is_relative_to(ROOT / "scripts"):
    sys.exit("refused: the workspace must be the person's own folder, not the skill folder")
made = []
for f in sorted(SKEL.rglob("*")):
    if f.name == ".gitkeep":          # only there so git keeps empty folders
        dest = ws / f.parent.relative_to(SKEL); dest.mkdir(parents=True, exist_ok=True); continue
    dest = ws / f.relative_to(SKEL)
    if f.is_dir():
        dest.mkdir(parents=True, exist_ok=True)
    elif not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dest)
        made.append(str(dest.relative_to(ws)))
print(f"workspace: {ws}\ncreated:\n  " + "\n  ".join(made) if made else f"workspace {ws} already exists — nothing changed")
