#!/usr/bin/env python3
"""Check that everything needed to build a CV is installed. Prints what to install if not."""
import importlib, shutil, sys

missing = []
for mod, pkg in [("typst", "typst"), ("yaml", "pyyaml"), ("PIL", "pillow"), ("pymupdf", "pymupdf")]:
    try:
        importlib.import_module(mod)
    except ImportError:
        missing.append(f"pip install {pkg}")
for tool in ["pdftotext", "pdfinfo", "pdffonts", "pdftoppm"]:
    if not shutil.which(tool):
        missing.append(f"{tool}: install poppler (macOS: brew install poppler · Debian/Ubuntu: sudo apt install poppler-utils"
                       " · Windows: use WSL, or conda install -c conda-forge poppler)")
        break
if missing:
    print("Missing:\n  " + "\n  ".join(missing)); sys.exit(1)
print("✓ all set: python3 scripts/build.py examples/demo/profiles/growth-marketing.yaml to try the demo")
