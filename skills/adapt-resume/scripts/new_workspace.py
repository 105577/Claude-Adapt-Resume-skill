#!/usr/bin/env python3
"""Create the person's CV workspace (copies skeleton/; never overwrites a file).

    python3 <skill>/scripts/new_workspace.py              # in the folder the person gave you (any folder)
    python3 <skill>/scripts/new_workspace.py "<folder>"
    python3 <skill>/scripts/new_workspace.py --temp       # no folder: scratch workspace, gone after the session

Where: the folder itself if it's empty (or already a CV workspace); otherwise a "CV" folder inside it, so their
other files stay untouched. status.py finds it either way.
"""
import sys; sys.dont_write_bytecode = True  # noqa: E702  (the skill folder may be read-only)
import utf8  # noqa: F401,E402  (Windows: UTF-8 mode)
import pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKEL = ROOT / "skeleton"
if "--temp" in sys.argv:           # no folder: a scratch workspace for this session only (quick path)
    import tempfile
    ws = pathlib.Path(tempfile.mkdtemp(prefix="cv-")) / "CV"
else:
    ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
visible = [p for p in ws.iterdir() if not p.name.startswith(".")] if ws.is_dir() else []
if visible and not (ws / "content" / "master.yaml").exists():
    ws = ws / "CV"
if ws.resolve().is_relative_to(ROOT):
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
