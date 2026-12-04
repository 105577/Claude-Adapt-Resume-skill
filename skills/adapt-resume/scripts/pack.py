#!/usr/bin/env python3
"""
The CV pack: the person's whole CV folder in one zip, to use Claude in a plain chat (there is no folder there).

    python3 <skill>/scripts/pack.py export                       # in the person's CV folder → "CV pack.zip" there
    python3 <skill>/scripts/pack.py export "<folder>" --out "<dir>"
    python3 <skill>/scripts/pack.py open <pack.zip> [dest]        # in chat: unpack into a working folder (default ./cv)

Everything except the outputs (CVs/), the working files (.build/) and the pack itself. In chat, the pack IS the
person's folder: unpack it, work in it, and when anything changed give them the new pack to keep (it replaces the
old one).
"""
import sys; sys.dont_write_bytecode = True  # noqa: E702  (the skill folder may be read-only)
import utf8  # noqa: F401,E402  (Windows: UTF-8 mode)
import pathlib, sys, zipfile

NAME = "CV pack.zip"
SKIP = {"CVs", ".build", NAME}
README = ("Your CV pack: your whole CV folder in one file.\n"
          "In a Claude chat with the adapt-resume plugin, attach it (or keep it in a Project) and send a job offer\n"
          "link: you get a tailored CV. When Claude gives you a new pack, it replaces this one.\n"
          "It holds your personal data: share it with no one.\n")


def export(ws, out_dir=None):
    from brief import find_ws
    ws = find_ws(ws)
    out = pathlib.Path(out_dir or ws).resolve() / NAME
    tmp = out.with_name(NAME + ".part")
    n = 0
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(ws.rglob("*")):
            rel = f.relative_to(ws)
            if (f.is_file() and rel.parts[0] not in SKIP and f.name != tmp.name and rel.as_posix() != "README.txt"
                    and not any(p.startswith(".") for p in rel.parts)):
                z.write(f, rel.as_posix())
                n += 1
        z.writestr("README.txt", README)
    tmp.replace(out)
    print(f"✓ {out}: {n} files, {out.stat().st_size // 1024} KB")


MAX_BYTES = 300_000_000   # a CV folder is a few MB: anything bigger unpacked is not a CV pack (or a zip bomb)


def open_pack(zpath, dest):
    dest = pathlib.Path(dest).resolve()
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        if sum(i.file_size for i in z.infolist()) > MAX_BYTES:
            sys.exit("refused: this zip unpacks to more than 300 MB, it is not a CV pack")
        for m in names:
            if not (dest / m).resolve().is_relative_to(dest):      # never write outside the destination
                sys.exit(f"refused: unsafe path in the pack: {m}")
        # a zip of the CV folder itself ("CV/content/master.yaml"): unpack its contents, not the wrapper folder
        names = [m for m in names if not m.startswith("__MACOSX/")]      # Finder's resource forks
        tops = {m.split("/", 1)[0] for m in names}
        strip = next(iter(tops)) + "/" if len(tops) == 1 and f"{next(iter(tops))}/content/master.yaml" in names else ""
        if not ("content/master.yaml" in names or strip):
            sys.exit("this zip is not a CV pack (no content/master.yaml inside)")
        for i in z.infolist():
            if i.filename.startswith(strip) and i.filename != strip and not i.filename.startswith("__MACOSX/"):
                i.filename = i.filename[len(strip):]
                if not (dest / i.filename).resolve().is_relative_to(dest):   # the name as written, links included
                    sys.exit(f"refused: unsafe path in the pack: {i.filename}")
                z.extract(i, dest)
    print(f"✓ workspace ready: {dest}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["export"]:
        o = a[a.index("--out") + 1] if "--out" in a and a.index("--out") + 1 < len(a) else None
        rest = [x for x in a[1:] if x not in ("--out", o)]
        export(rest[0] if rest else ".", o)
    elif a[:1] == ["open"] and len(a) > 1:
        open_pack(a[1], a[2] if len(a) > 2 else "cv")
    else:
        sys.exit(__doc__)
