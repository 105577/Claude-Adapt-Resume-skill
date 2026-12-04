"""Windows: re-run the script in Python's UTF-8 mode. Without it, accents in the person's files are misread and
printing ✓ crashes (Windows defaults to a legacy code page). Imported first by every script; no-op elsewhere."""
import subprocess, sys

if sys.platform == "win32" and not sys.flags.utf8_mode and sys.argv[0].endswith(".py"):   # scripts, not imports by tests
    sys.exit(subprocess.call([sys.executable, "-X", "utf8", *getattr(sys, "orig_argv", [None, *sys.argv])[1:]]))
