#!/usr/bin/env python3
"""
Where are we? The person's progress through the 5 steps. Run it at the start of EVERY session,
and before telling the person a step is finished.

    python3 <skill>/scripts/status.py                  # the current folder (the person's CV folder)
    python3 <skill>/scripts/status.py "<folder>"       # another workspace (e.g. <skill>/examples/demo)
    python3 <skill>/scripts/status.py --fast           # skip the builds (faster, less certain)
    python3 <skill>/scripts/status.py --confirm <key> "what the person said, in their words"

A step is done when its automatic checks pass AND the person's confirmations are recorded.
Confirmations are things no script can see ("the recreation looks like my CV"). Record one ONLY
right after the person said it, quoting them. Sign-offs (the last confirmation of a step) are
refused while that step still has failing checks, or while an earlier step isn't done (the design
step needs none: it can be confirmed before the interview).

State lives in <workspace>/content/progress.yaml (written by this script and by stress_test.py).
"""
import sys; sys.dont_write_bytecode = True  # noqa: E702  (the skill folder may be read-only)
import utf8  # noqa: F401,E402  (Windows: UTF-8 mode)
import datetime, hashlib, pathlib, re, subprocess, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
GUIDES = "references/"
S = "python3 <skill>/scripts/"
STEPS = [("onboarding", "1. Onboarding", "onboarding.md"), ("design", "2. Design", "design.md"),
         ("targets", "3. Target jobs", "targets.md"), ("profiles", "4. Base CVs", "profiles.md"),
         ("apply", "5. Applications", "apply.md")]
# confirmations the person gives: key → (step, what it means). The last one of each step is its sign-off.
MANUAL = {
    "interview_done": ("onboarding", "interview done with the person, role by role (scope, numbers, own words, tools)"),
    "overview_reviewed": ("onboarding", "the person read content/OVERVIEW.md and said it's right"),
    "design_confirmed": ("design", "the person confirmed the design (the recreation looks like their CV, or they chose the starter)"),
    "targets_validated": ("targets", "the person validated each target (job, must-prove, gaps, keywords)"),
    "profiles_approved": ("profiles", "the person approved every base CV"),
}
NEEDS = {"design": []}   # steps that don't wait for earlier ones: a design can be confirmed before the interview
SIGNOFF = {"onboarding": "overview_reviewed", "design": "design_confirmed",
           "targets": "targets_validated", "profiles": "profiles_approved"}


# ---------------------------------------------------------------- progress file
def progress_path(ws):
    return ws / "content" / "progress.yaml"


def load_progress(ws):
    f = progress_path(ws)
    return (yaml.safe_load(f.read_text()) or {}) if f.exists() else {}


def save_progress(ws, prog):
    f = progress_path(ws)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("# Progress of this workspace. Written by scripts/status.py (--confirm) and scripts/stress_test.py.\n"
                 "# Don't edit by hand: confirmations must come from the person.\n"
                 + yaml.safe_dump(prog, allow_unicode=True, sort_keys=False))


def design_sha(ws):
    """Fingerprint of the design: any change to it (or to the shared helpers) requires a new stress test."""
    h = hashlib.sha256()
    for f in [ws / "template" / "cv.typ", ROOT / "lib" / "cv.typ"]:
        h.update(f.read_bytes().replace(b"\r\n", b"\n") if f.exists() else b"")   # same on Windows checkouts
    return h.hexdigest()[:16]


def record_stress_test(ws, profile):
    prog = load_progress(ws)
    prog.setdefault("checks", {})["stress_test"] = {
        "date": str(datetime.date.today()), "design": design_sha(ws), "profile": str(profile)}
    save_progress(ws, prog)


# ---------------------------------------------------------------- checks
def item(text, ok, fix="", kind="hard"):
    """kind: hard (always gates), soft (gates until the step's sign-off), manual (a --confirm key),
    info (shown, never gates: e.g. an unconfirmed draft is fine as long as it isn't printed)."""
    return {"text": text, "ok": bool(ok), "fix": fix, "kind": kind}


def walk_open(x, path="master"):
    """Drafts and unanswered questions anywhere in master."""
    out = []
    if isinstance(x, dict):
        here = f"{path}.{x.get('id') or x.get('topic') or ''}".rstrip(".")
        if x.get("status") == "draft" or x.get("question"):
            out.append(here + (f" (question: {str(x['question'])[:60]})" if x.get("question") else " (draft)"))
        for k, v in x.items():
            if isinstance(v, (dict, list)):
                out += walk_open(v, here if k in ("bullets", "variants") else f"{here}.{k}" if k not in ("experience", "volunteering", "headlines", "summaries") else f"{path}.{k}")
    elif isinstance(x, list):
        for v in x:
            out += walk_open(v, path)
    return out


def check_onboarding(ws, prog):
    mf = ws / "content" / "master.yaml"
    if not mf.exists():
        return [item("workspace created", False, S + "new_workspace.py  (in the person's CV folder)")]
    m = yaml.safe_load(mf.read_text()) or {}
    idn = m.get("identity") or {}
    roles = [r for r in (m.get("experience") or []) if r.get("cv") is not False]
    vol = [r for r in (m.get("volunteering") or []) if r.get("cv") is not False]
    thin = [r.get("id", "?") for r in roles if not r.get("titles") or not r.get("start") or len(r.get("bullets") or []) < 2]
    thin += [r.get("id", "?") for r in vol if not r.get("titles") or not r.get("bullets")]
    open_ = walk_open({k: m.get(k) for k in ("headlines", "summaries", "experience", "volunteering", "education")})
    return [
        item("workspace created", True),
        item("identity: name and email", idn.get("name") and idn.get("email"), "fill identity in content/master.yaml"),
        item("experience extracted from the sources", roles, "extract roles from sources/ into master (onboarding 1.3)"),
        item("headline and summary in their words", m.get("headlines") and m.get("summaries"), "add from sources / interview", "soft"),
        item("every role has titles, dates and ≥2 bullet topics" + (f": missing for {', '.join(thin[:5])}" if thin else ""),
             not thin, "complete them in the interview (or mark cv: false)", "soft"),
        item("no drafts or open questions in master" + (f": {len(open_)} left, e.g. {'; '.join(open_[:3])}" if open_ else ""),
             not open_, "go through each with the person: confirm (status: used), correct, or status: avoid", "info"),
        item("5+ skills in their own words", len(m.get("skills") or []) >= 5, "ask which labels feel like them", "soft"),
        item("sources listed", m.get("sources"), "list every file in sources: (master)", "soft"),
        item("job search noted in content/memory.md", job_search_noted(ws),
             "write what they look for (role, level, where, language, deal-breakers) in memory.md → Job search", "soft"),
    ]


def job_search_noted(ws):
    import brief
    mem = ws / "content" / "memory.md"
    return mem.exists() and any(k.lower().startswith("job search") and v for k, v in brief.sections(mem.read_text()).items())


def check_design(ws, prog):
    st = (prog.get("checks") or {}).get("stress_test") or {}
    settings_f = ws / "content" / "settings.yaml"
    budget = ((yaml.safe_load(settings_f.read_text()) or {}) if settings_f.exists() else {}).get("budget") or {}
    t = ws / "template" / "cv.typ"
    return [
        item("design in template/cv.typ", t.exists(), "recreate their CV (design.md A) or " + S + "use_design.py <starter>"),
        item("stress test passed for the current design" + (" (the design changed since the last one)" if st and st.get("design") != design_sha(ws) else ""),
             st.get("design") == design_sha(ws), S + "stress_test.py <a profile or variant.yaml>  (fix the design until PASS)"),
        item("budget calibrated (max_bullet_chars, min/max_main_words)",
             all(k in budget for k in ("max_bullet_chars", "min_main_words", "max_main_words")),
             "copy the stress test's CALIBRATION into content/settings.yaml → budget:"),
    ]


def check_targets(ws, prog):
    tf = ws / "content" / "targets.yaml"
    targets = ((yaml.safe_load(tf.read_text()) or {}) if tf.exists() else {}).get("targets") or []
    mf = ws / "content" / "master.yaml"
    m = (yaml.safe_load(mf.read_text()) or {}) if mf.exists() else {}
    heads = {h["id"] for h in m.get("headlines") or []}
    sums = {s["id"] for s in m.get("summaries") or []}
    items = [item(f"2–4 target jobs ({len(targets)})", 2 <= len(targets) <= 4,
                  "define them with the person (targets.md 3.1)")]
    for t in targets:
        tid = t.get("id", "?")
        kw = t.get("keywords") or {}
        miss = [k for k, ok in [("must_prove", len(t.get("must_prove") or []) >= 2), ("keywords.must", len(kw.get("must") or []) >= 3),
                                ("headline in master", t.get("headline") in heads), ("summary in master", t.get("summary") in sums),
                                ("profile", t.get("profile")), ("gaps", "gaps" in t)] if not ok]
        items.append(item(f"{tid}: complete" + (f" (missing: {', '.join(miss)})" if miss else ""), not miss,
                          "finish the analysis (targets.md 3.2)"))
        offers = [o for o in t.get("sample_offers") or [] if str(o).startswith("http") or (ws / str(o)).exists()]
        items.append(item(f"{tid}: ≥3 real offers ({len(offers)})", len(offers) >= 3,
                          "save real offers in applications/<YYYY-MM-company-role>/job.md and list them", "soft"))
    return items


def build_check(ws, path, fast):
    if fast:
        return None, "not checked (--fast)"
    r = subprocess.run([sys.executable, str(ROOT / "scripts/build.py"), str(path), "--check"], capture_output=True, text=True)
    warns = [l.strip() for l in r.stdout.splitlines() if l.strip().startswith("⚠")]
    if r.returncode not in (0, 2):
        return False, "does not build: " + (r.stderr or r.stdout).strip().splitlines()[-1][:100]
    if warns:
        return False, f"{len(warns)} warning(s), e.g. {warns[0][2:80]}"
    slug = pathlib.Path(path).resolve().relative_to(ws).as_posix().replace("/", "_").removesuffix(".yaml")   # as build.py
    a = subprocess.run([sys.executable, str(ROOT / "scripts/ats_check.py"), str(ws / ".build/check" / f"{slug}.pdf"),
                        "--workspace", str(ws)], capture_output=True, text=True)
    if a.returncode != 0:
        return False, "ATS check fails: " + " ".join(l.strip() for l in a.stdout.splitlines() if l.startswith("✗"))[:100]
    return True, "builds without warnings, ATS check passes"


def check_profiles(ws, prog, fast):
    tf = ws / "content" / "targets.yaml"
    targets = ((yaml.safe_load(tf.read_text()) or {}) if tf.exists() else {}).get("targets") or []
    items = []
    for t in targets:
        pf = ws / str(t.get("profile") or f"profiles/{t.get('id')}.yaml")
        if not pf.exists():
            items.append(item(f"{t.get('id')}: base profile {pf.relative_to(ws)}", False, "write it (profiles.md 4.2)")); continue
        ok, msg = build_check(ws, pf, fast)
        items.append(item(f"{pf.relative_to(ws)}: {msg}", ok is not False, f"{S}build.py {pf.relative_to(ws)} and fix every ⚠"))
    if not targets:
        items.append(item("base profiles (one per target)", False, "define targets first"))
    return items


def applications(ws):
    tf = ws / "content" / "targets.yaml"
    samples = {}
    for t in ((yaml.safe_load(tf.read_text()) or {}) if tf.exists() else {}).get("targets") or []:
        for o in t.get("sample_offers") or []:
            samples[pathlib.Path(str(o)).parent.name] = t.get("id")
    rows = []
    for d in sorted((ws / "applications").glob("*/")):
        if not (d / "job.md").exists():
            continue
        variants = sorted(d.glob("variant*.yaml"))
        if not variants:
            rows.append((d.name, f"sample offer for target {samples[d.name]}, no CV yet" if d.name in samples
                         else "offer saved, no CV yet")); continue
        for v in variants:
            ok, msg = None, "checked when it was built"   # rebuilding every application each session is slow
            an = d / "analysis.md"
            applied = an.exists() and re.search(r"\bapplied\b", an.read_text(), re.I)
            state = ("✓ " if ok is not False else "✗ ") + msg + ("" if an.exists() else " · analysis.md missing") + (" · applied" if applied else "")
            rows.append((f"{d.name}/{v.name}", state))
    return rows


# ---------------------------------------------------------------- report
def evaluate(ws, fast=False):
    prog = load_progress(ws)
    conf = prog.get("confirmed") or {}
    checks = {"onboarding": check_onboarding(ws, prog), "design": check_design(ws, prog),
              "targets": check_targets(ws, prog), "profiles": check_profiles(ws, prog, fast)}
    for key, (step, text) in MANUAL.items():
        c = conf.get(key)
        checks[step].append(item(f"{text}" + (f" ({c['date']}: \"{c['note']}\")" if c else ""), c,
                                 f'ask the person, then: {S}status.py --confirm {key} "their words"', "manual"))
    done = {}
    for step, items in checks.items():
        signed = SIGNOFF[step] in conf
        done[step] = all(i["ok"] for i in items if i["kind"] in ("hard", "manual") or (i["kind"] == "soft" and not signed))
    return checks, done, conf


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    fast = "--fast" in sys.argv
    if "--confirm" in sys.argv:
        i = sys.argv.index("--confirm")
        key, note = (sys.argv[i + 1:i + 3] + [""])[:2]
        args = [a for a in args if a not in (key, note)]
    ws = pathlib.Path(args[0] if args else ".").resolve()
    for d in [ws] + list(ws.parents) + [ws / "CV"]:   # inside the workspace, or the folder holding it
        if (d / "content" / "master.yaml").exists():
            ws = d
            break
    if "--confirm" in sys.argv:
        if key not in MANUAL:
            sys.exit(f"unknown confirmation '{key}' (have: {', '.join(MANUAL)})")
        if not note.strip():
            sys.exit("add what the person said, in their words: --confirm <key> \"...\"")
        step = MANUAL[key][0]
        checks, done, _ = evaluate(ws, fast=True)
        order = [s for s, _, _ in STEPS]
        earlier = [s for s in NEEDS.get(step, order[:order.index(step)]) if not done.get(s, True)]
        if earlier:
            sys.exit(f"refused: finish step '{earlier[0]}' first ({S}status.py)")
        if SIGNOFF.get(step) == key:
            checks, _, _ = evaluate(ws, fast=fast)
            failing = [i for i in checks[step] if not i["ok"] and i["kind"] in ("hard", "soft")]
            other_manual = [i for i in checks[step] if not i["ok"] and i["kind"] == "manual" and key not in i["fix"]]
            if failing or other_manual:
                sys.exit("refused: this step still has open items:\n" + "\n".join(f"  ✗ {i['text']}" for i in failing + other_manual))
        prog = load_progress(ws)
        prog.setdefault("confirmed", {})[key] = {"date": str(datetime.date.today()), "note": note.strip()}
        save_progress(ws, prog)
        print(f"✓ recorded {key}: \"{note.strip()}\"")
        return

    checks, done, conf = evaluate(ws, fast)
    where = ws
    print(f"ADAPT RESUME: progress ({where})\n")
    current = None
    for step, title, guide in STEPS:
        if step == "apply":
            continue
        items = checks[step]
        n_ok = sum(i["ok"] for i in items)
        if done[step]:
            print(f"✓ {title:16} done")
            for i in items:
                if not i["ok"]:   # soft check broken after sign-off: worth fixing, doesn't block
                    print(f"    ⚠ {i['text']}  → {i['fix']}")
            continue
        mark = "▶" if current is None else "·"
        current = current or step
        print(f"{mark} {title:16} {n_ok}/{len(items)}" + ("" if mark == "▶" else "  (any time)" if step in NEEDS
                                                          else "  (after the current step)"))
        if mark == "▶":
            for i in items:
                mark_i = "✓" if i["ok"] else ("⚠" if i["kind"] == "info" else "✗")
                print(f"    {mark_i} {i['text']}" + ("" if i["ok"] else f"\n        → {i['fix']}"))
    apps = applications(ws) if (ws / "applications").exists() else []
    if current is None:
        print(f"▶ 5. Applications  ongoing: {len([a for a in apps if 'no CV yet' not in a[1]])} CV(s)")
    else:
        print("· 5. Applications  (after step 4)")
    for name, state in apps:
        print(f"    {name}: {state}")
    print()
    if current:
        title, guide = next((t, g) for s, t, g in STEPS if s == current)
        first = next(i for i in checks[current] if not i["ok"] and i["kind"] != "info")
        print(f"NEXT ({title}, guide: {GUIDES}{guide}):\n  {first['text']}\n  → {first['fix']}")
    else:
        print(f"NEXT: send a job offer to tailor a CV (guide: {GUIDES}apply.md).")
    sys.exit(0)


if __name__ == "__main__":
    main()
