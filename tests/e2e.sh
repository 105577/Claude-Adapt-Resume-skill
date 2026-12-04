#!/usr/bin/env bash
# End-to-end test, the way users run it: the skill copied somewhere else (as Cowork/chat do), the person's
# folder elsewhere, paths with spaces, no poppler, nothing written into the skill folder.
#   bash tests/e2e.sh            # with the current python3
#   FRESH=1 bash tests/e2e.sh    # in a fresh virtualenv: proves setup.py installs everything
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)/e2e test"; mkdir -p "$T/skills dir" "$T/Documents" "$T/fakebin" "$T/chat/work"
cp -r "$REPO/skills/adapt-resume" "$T/skills dir/"; SK="$T/skills dir/adapt-resume"; rm -rf "$SK/examples/demo/.build"
PY=${PY:-python3}
if [ "${FRESH:-}" = 1 ]; then python3 -m venv "$T/venv"; PY="$T/venv/bin/python"; fi
for t in pdftotext pdfinfo pdffonts pdftoppm; do printf '#!/bin/sh\necho "poppler called: $0" >&2; exit 99\n' > "$T/fakebin/$t"; chmod +x "$T/fakebin/$t"; done
export PATH="$T/fakebin:$PATH"
touch "$T/marker"; sleep 1
ok() { echo "✓ $*"; }; fail() { echo "✗ $*"; exit 1; }
run() { "$PY" "$SK/scripts/$@"; }

# --- quick path (the default): no folder, a scratch workspace, a starter design, one complete variant
cd "$T"
out=$(run setup.py); grep -q READY <<<"$out" && ok "setup.py: READY" || { echo "$out"; fail setup; }
Q=$(run new_workspace.py --temp | sed -n 's/^workspace: //p'); [ -f "$Q/content/master.yaml" ] && ok "quick: scratch workspace" || fail "quick: scratch workspace"
cd "$Q"; D="$SK/examples/demo"
cp "$D/content/master.yaml" content/; cp "$D/assets/photo.jpg" assets/
run use_design.py classic | grep -q "budget set" && ok "quick: starter design + its budget" || fail "quick: starter budget"
mkdir -p applications/2026-12-lumen-ops
cp "$D/applications/2026-12-lumen-marketing-ops-specialist/job.md" applications/2026-12-lumen-ops/
"$PY" - "$D" <<'PYEOF'
import sys, yaml, pathlib
d = pathlib.Path(sys.argv[1]) / "profiles"
v = {**yaml.safe_load((d / "_common.yaml").read_text()), **yaml.safe_load((d / "marketing-ops.yaml").read_text())}
v.pop("extends", None); v.update(template_name="Camille-Laurent", company="Lumen")
pathlib.Path("applications/2026-12-lumen-ops/variant.yaml").write_text(yaml.safe_dump(v, allow_unicode=True, sort_keys=False))
PYEOF
run build.py applications/2026-12-lumen-ops/variant.yaml >/dev/null && [ -f CVs/Applications/Lumen/Camille-Laurent_Lumen.pdf ] && ok "quick: tailored CV, no warnings" || { run build.py applications/2026-12-lumen-ops/variant.yaml; fail "quick build"; }
run ats_check.py CVs/Applications/Lumen/Camille-Laurent_Lumen.pdf --job applications/2026-12-lumen-ops/job.md >/dev/null && ok "quick: ATS check" || fail "quick: ATS"
out=$(run brief.py); grep -q "job search not noted" <<<"$out" && ok "brief: flags an empty job search" || { echo "$out"; fail "brief: empty job search"; }
"$PY" - <<'PYEOF'
import pathlib
m = pathlib.Path("content/memory.md"); s = m.read_text()
m.write_text(s.replace("## Job search\n", "## Job search\n- Looking for Marketing Ops roles, Paris (2026-12-03)\n", 1))
PYEOF
out=$(run brief.py); grep -q "Marketing Ops roles, Paris" <<<"$out" && ! grep -q "job search not noted" <<<"$out" && grep -q "Stage: quick" <<<"$out" && ok "brief: memory shown, quick stage" || { echo "$out"; fail "brief: memory"; }
"$PY" - <<'PYEOF'
import yaml, pathlib
v = yaml.safe_load(pathlib.Path("applications/2026-12-lumen-ops/variant.yaml").read_text())
v["experience"] = v["experience"][:1]; v["other_roles"] = []; v["company"] = "Thin"
pathlib.Path("applications/2026-12-thin.yaml").write_text(yaml.safe_dump(v, allow_unicode=True, sort_keys=False))
PYEOF
out=$(run build.py applications/2026-12-thin.yaml) && grep -q "ℹ main column" <<<"$out" && ok "quick: little content is a note" || { echo "$out"; fail "quick: little-content note"; }
cp applications/2026-12-thin.yaml "$T/thin.yaml"
rm -rf "$(dirname "$Q")"

# --- saved CV, full improvements (any folder that already holds other files)
cd "$T/Documents"; echo "not a CV" > "other file.txt"
run new_workspace.py >/dev/null && [ -f CV/content/master.yaml ] && [ -f CV/content/memory.md ] && [ ! -e CV/applications/.gitkeep ] && ok "new workspace (in CV/, other files untouched)" || fail "new workspace"
out=$(run status.py --fast); grep -qE "Documents[/\\\\]CV" <<<"$out" && ok "status finds CV/ from the folder above" || { echo "$out"; fail "status from parent"; }
cd CV
D="$SK/examples/demo"
cp "$D/content/"{master,targets,settings}.yaml "$D/content/"{rules,memory}.md content/; cp "$D/profiles/"*.yaml profiles/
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
cp "$T/thin.yaml" applications/2026-12-thin.yaml
rc=0; out=$(run build.py applications/2026-12-thin.yaml) || rc=$?; [ $rc -eq 2 ] && grep -q "⚠ main column" <<<"$out" && ok "after the interview, little content is a warning" || { echo "$out"; fail "little-content warning"; }
rm -rf applications/2026-12-thin.yaml CVs/Applications/Thin
out=$(run brief.py); grep -q "Stage: interviewed" <<<"$out" && grep -q "No Salesforce" <<<"$out" && grep -q "Never list Canva" <<<"$out" && grep -q "Fieldnote" <<<"$out" && ! grep -q "^⚠" <<<"$out" && ok "brief: memory, rules, applications" || { echo "$out"; fail "brief"; }
run pack.py export >/dev/null && [ -f "CV pack.zip" ] && ok "pack export" || fail "pack export"

cd "$T/chat/work"                 # a plain chat: empty sandbox, the pack attached
run pack.py open "$T/Documents/CV/CV pack.zip" >/dev/null && ok "pack open" || fail "pack open"
A=cv/applications/2026-12-lumen-marketing-ops-specialist
printf 'extends: profiles/marketing-ops.yaml\ncompany: Lumen\n' > "$A/variant.yaml"
run build.py "$A/variant.yaml" >/dev/null && [ -f cv/CVs/Applications/Lumen/Marketing-Ops_Lumen.pdf ] && ok "chat: tailored CV from the pack" || fail "chat: tailored CV from the pack"
out=$(run status.py cv --fast); grep -q "4. Base CVs      done" <<<"$out" && ok "chat: progress kept in the pack" || { echo "$out"; fail "chat status"; }
out=$(run brief.py cv); grep -q "No Salesforce" <<<"$out" && ok "chat: memory kept in the pack" || { echo "$out"; fail "chat memory"; }
mkdir -p out && run pack.py export cv --out out >/dev/null && [ -f "out/CV pack.zip" ] && ok "chat: updated pack" || fail "chat: updated pack"

[ -z "$(find "$SK" -newer "$T/marker")" ] && ok "nothing written into the skill folder" || { find "$SK" -newer "$T/marker"; fail "skill folder modified"; }
echo "ALL PASSED"
rm -rf "$(dirname "$T")"
