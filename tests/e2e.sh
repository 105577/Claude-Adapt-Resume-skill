#!/usr/bin/env bash
# End-to-end test, the way users run it: the skill copied somewhere else (as Cowork/chat do), the person's
# folder elsewhere, paths with spaces, no poppler, nothing written into the skill folder.
#   bash tests/e2e.sh            # with the current python3
#   FRESH=1 bash tests/e2e.sh    # in a fresh virtualenv: proves setup.py installs everything
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)/e2e test"; mkdir -p "$T/skills dir" "$T/Documents" "$T/fakebin" "$T/chat/work"
cp -r "$REPO/skills/adapt-resume" "$T/skills dir/"; SK="$T/skills dir/adapt-resume"; rm -rf "$SK/examples/demo/.build"
PY=python3
if [ "${FRESH:-}" = 1 ]; then python3 -m venv "$T/venv"; PY="$T/venv/bin/python"; fi
for t in pdftotext pdfinfo pdffonts pdftoppm; do printf '#!/bin/sh\necho "poppler called: $0" >&2; exit 99\n' > "$T/fakebin/$t"; chmod +x "$T/fakebin/$t"; done
export PATH="$T/fakebin:$PATH"
touch "$T/marker"; sleep 1
ok() { echo "✓ $*"; }; fail() { echo "✗ $*"; exit 1; }
run() { "$PY" "$SK/scripts/$@"; }

cd "$T/Documents"; echo "not a CV" > "other file.txt"      # any folder, already holding other things
out=$(run setup.py); grep -q READY <<<"$out" && ok "setup.py: READY" || { echo "$out"; fail setup; }
run new_workspace.py >/dev/null && [ -f CV/content/master.yaml ] && [ ! -e CV/applications/.gitkeep ] && ok "new workspace (in CV/, other files untouched)" || fail "new workspace"
out=$(run status.py --fast); grep -q "Documents/CV" <<<"$out" && ok "status finds CV/ from the folder above" || { echo "$out"; fail "status from parent"; }
cd CV
D="$SK/examples/demo"
cp "$D/content/"{master,targets,settings}.yaml "$D/content/rules.md" content/; cp "$D/profiles/"*.yaml profiles/
cp "$D/assets/photo.jpg" assets/; cp "$D/CVs/Growth-Marketing.pdf" "sources/old cv.pdf"
cp -r "$D/applications/"* applications/; rm -f applications/*/analysis.md
run overview.py >/dev/null && ok "overview" || fail "overview"
run extract_design.py "sources/old cv.pdf" >/dev/null && [ -f .build/extract/design.json ] && ok "extract_design" || fail "extract_design"
run build.py profiles/growth-marketing.yaml >/dev/null 2>&1 && fail "build without a design should fail" || ok "no design → clear error"
run use_design.py sidebar >/dev/null && ok "use_design" || fail "use_design"
run build.py profiles/growth-marketing.yaml --design banner >/dev/null && [ -f .build/designs/banner.pdf ] && ok "starter preview" || fail "starter preview"
run build.py profiles/growth-marketing.yaml >/dev/null && run build.py profiles/marketing-ops.yaml >/dev/null && ok "base CVs build without warnings" || fail "base CVs build without warnings"
out=$(run compare.py "sources/old cv.pdf" CVs/Growth-Marketing.pdf); grep -q "similarity" <<<"$out" && ok "compare" || fail "compare"
run ats_check.py CVs/Growth-Marketing.pdf >/dev/null && ok "ATS check" || fail "ATS check"
run stress_test.py profiles/growth-marketing.yaml >/dev/null && ok "stress test (recorded)" || fail "stress test (recorded)"
for k in interview_done overview_reviewed design_confirmed targets_validated profiles_approved; do run status.py --confirm $k "e2e" >/dev/null; done
out=$(run status.py); grep -q "4. Base CVs      done" <<<"$out" && ok "status: steps 1–4 done" || { echo "$out"; fail "status"; }
run build.py applications/2026-12-fieldnote-growth-marketer/variant.yaml >/dev/null && [ -f CVs/Applications/Fieldnote/note.txt ] && ok "application + note" || fail "application + note"
run pack.py export >/dev/null && [ -f "CV pack.zip" ] && ok "pack export" || fail "pack export"

cd "$T/chat/work"                 # a plain chat: empty sandbox, the pack attached
run pack.py open "$T/Documents/CV/CV pack.zip" >/dev/null && ok "pack open" || fail "pack open"
A=cv/applications/2026-12-lumen-marketing-ops-specialist
printf 'extends: profiles/marketing-ops.yaml\ncompany: Lumen\n' > "$A/variant.yaml"
run build.py "$A/variant.yaml" >/dev/null && [ -f cv/CVs/Applications/Lumen/Marketing-Ops_Lumen.pdf ] && ok "chat: tailored CV from the pack" || fail "chat: tailored CV from the pack"
out=$(run status.py cv --fast); grep -q "4. Base CVs      done" <<<"$out" && ok "chat: progress kept in the pack" || { echo "$out"; fail "chat status"; }
mkdir -p out && run pack.py export cv --out out >/dev/null && [ -f "out/CV pack.zip" ] && ok "chat: updated pack" || fail "chat: updated pack"

[ -z "$(find "$SK" -newer "$T/marker")" ] && ok "nothing written into the skill folder" || { find "$SK" -newer "$T/marker"; fail "skill folder modified"; }
echo "ALL PASSED"
rm -rf "$(dirname "$T")"
