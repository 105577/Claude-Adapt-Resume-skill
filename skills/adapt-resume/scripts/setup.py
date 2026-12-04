#!/usr/bin/env python3
"""Get everything ready to build CVs, then prove it works. Run it once per session, before any other script.

    python3 <skill>/scripts/setup.py

Installs the missing Python packages (typst, pyyaml, pillow, pymupdf) with pip, then builds the demo CV
into a temporary folder. Prints "READY" when everything works, otherwise what went wrong in plain words.
Nothing else is needed: no system tools, no terminal for the person.
"""
import sys; sys.dont_write_bytecode = True  # noqa: E702  (the skill folder may be read-only)
import utf8  # noqa: F401,E402  (Windows: UTF-8 mode)
import importlib, pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
REQS = [l.split("#")[0].strip() for l in (ROOT / "requirements.txt").read_text().splitlines() if l.split("#")[0].strip()]


def ver(s):
    return tuple(int(x) for x in re.findall(r"\d+", s)[:3])


def missing():
    """Requirements not installed, or installed in a version outside the tested range."""
    import importlib.metadata as md
    out = []
    for req in REQS:
        name, spec = re.match(r"([\w-]+)(.*)", req).groups()
        try:
            have = ver(md.version(name))
        except md.PackageNotFoundError:
            out.append(req); continue
        for op, v in re.findall(r"(>=|<)([\d.]+)", spec):
            if (have < ver(v)) if op == ">=" else (have >= ver(v)):
                out.append(req); break
    return out


def pip(pkgs):
    # -I: never import a pip.py lying in the current folder (it may be the person's Downloads); run from a temp dir too
    base = [sys.executable, "-I", "-m", "pip", "install", "--quiet", "--disable-pip-version-check"]
    for extra in ([], ["--user"], ["--user", "--break-system-packages"]):   # never touch the system Python's own packages
        r = subprocess.run(base + extra + pkgs, capture_output=True, text=True, cwd=tempfile.gettempdir())
        if r.returncode == 0:
            return None
    return (r.stderr or r.stdout).strip().splitlines()[-1:] or ["pip failed"]


def main():
    if sys.version_info < (3, 10):
        sys.exit(f"Python {sys.version.split()[0]} is too old (3.10+ needed).")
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


if __name__ == "__main__":
    main()
