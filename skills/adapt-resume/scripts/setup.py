#!/usr/bin/env python3
"""Get everything ready to build CVs, then prove it works. Run it once per session, before any other script.

    python3 <skill>/scripts/setup.py

Installs the missing Python packages (typst, pyyaml, pillow, pymupdf) with pip, then builds the demo CV
into a temporary folder. Prints "READY" when everything works, otherwise what went wrong in plain words.
Nothing else is needed: no system tools, no terminal for the person.
"""
import importlib, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PKGS = [("typst", "typst"), ("yaml", "pyyaml"), ("PIL", "pillow"), ("pymupdf", "pymupdf")]


def missing():
    out = []
    for mod, pkg in PKGS:
        try:
            importlib.import_module(mod)
        except ImportError:
            out.append(pkg)
    return out


def pip(pkgs):
    base = [sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check"]
    for extra in ([], ["--user"], ["--break-system-packages"], ["--user", "--break-system-packages"]):
        r = subprocess.run(base + extra + pkgs, capture_output=True, text=True)
        if r.returncode == 0:
            return None
    return (r.stderr or r.stdout).strip().splitlines()[-1:] or ["pip failed"]


if sys.version_info < (3, 9):
    sys.exit(f"Python {sys.version.split()[0]} is too old (3.9+ needed).")
need = missing()
if need:
    print(f"installing: {', '.join(need)} …")
    err = pip(need)
    importlib.invalidate_caches()
    if err or missing():
        sys.exit("NOT READY: could not install " + ", ".join(missing()) + f" ({err[0] if err else 'unknown error'}).\n"
                 "Most likely the sandbox has no internet access for package installs. Tell the person, in plain words,\n"
                 "to allow it in Claude's settings (code execution / network access: allow package installs), then retry.")

# smoke test: build the demo into a scratch copy (proves Typst, fonts and the PDF checks work here)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="cv-setup-"))
try:
    shutil.copytree(ROOT / "examples" / "demo", tmp / "demo", ignore=shutil.ignore_patterns(".build", "CVs"))
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py"), str(tmp / "demo/profiles/growth-marketing.yaml")],
                       capture_output=True, text=True)
    if r.returncode != 0 or not (tmp / "demo/CVs/Growth-Marketing.pdf").exists():
        sys.exit("NOT READY: the test build failed:\n" + (r.stderr or r.stdout)[-800:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("READY")
