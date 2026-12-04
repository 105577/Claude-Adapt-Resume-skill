"""Regression tests for the engine (stdlib only): python3 -m unittest discover tests
Each test works on a fresh copy of the demo workspace in a temp folder."""
import concurrent.futures, pathlib, shutil, subprocess, sys, tempfile, unittest, zipfile
import yaml
sys.dont_write_bytecode = True   # tests import scripts from the skill folder, which stays clean
import pymupdf

SK = pathlib.Path(__file__).resolve().parent.parent / "skills" / "adapt-resume"
DEMO = SK / "examples" / "demo"


def run(script, *args, cwd):
    r = subprocess.run([sys.executable, str(SK / "scripts" / script), *map(str, args)], cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def text(p):
    return "".join(pg.get_text() for pg in pymupdf.open(p))


class Engine(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.ws = self.tmp / "Documents" / "CV"
        shutil.copytree(DEMO, self.ws, ignore=shutil.ignore_patterns(".build", "CVs"))
        self.addCleanup(shutil.rmtree, self.tmp)

    def write(self, rel, data):
        f = self.ws / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(yaml.safe_dump(data, allow_unicode=True) if isinstance(data, dict) else data, encoding="utf-8")
        return f

    def build(self, rel):
        return run("build.py", rel, cwd=self.ws)

    # --- outputs land where they should
    def test_parallel_builds_keep_their_own_content(self):
        for _ in range(5):    # the race showed up in about half the runs before the fix
            with concurrent.futures.ThreadPoolExecutor(2) as ex:
                for f in [ex.submit(self.build, p) for p in ("profiles/growth-marketing.yaml", "profiles/marketing-ops.yaml")]:
                    self.assertEqual(f.result()[0], 0, f.result()[1])
            self.assertIn("Marketing Ops", text(self.ws / "CVs/Marketing-Ops.pdf").split("\n")[1])
            self.assertIn("Growth Marketing", text(self.ws / "CVs/Growth-Marketing.pdf").split("\n")[1])

    def test_flat_variant_with_company_never_overwrites_a_base_cv(self):
        self.assertEqual(self.build("profiles/growth-marketing.yaml")[0], 0)
        before = (self.ws / "CVs/Growth-Marketing.pdf").read_bytes()
        self.write("applications/2026-12-acme.yaml", {"extends": "profiles/growth-marketing.yaml", "company": "Acme"})
        rc, out = self.build("applications/2026-12-acme.yaml")
        self.assertEqual(rc, 0, out)
        self.assertEqual((self.ws / "CVs/Growth-Marketing.pdf").read_bytes(), before)
        self.assertTrue((self.ws / "CVs/Applications/Acme/Growth-Marketing_Acme.pdf").exists())

    def test_two_roles_at_one_company_get_two_files(self):
        for role in ("growth-marketer", "crm-lead"):
            self.write(f"applications/2026-12-acme-{role}/variant.yaml", {"extends": "profiles/growth-marketing.yaml", "company": "Acme"})
            self.write(f"applications/2026-12-acme-{role}/cover_note.md", f"note for {role}\n")
        for role in ("growth-marketer", "crm-lead"):
            self.assertEqual(self.build(f"applications/2026-12-acme-{role}/variant.yaml")[0], 0)
        files = sorted(p.name for p in (self.ws / "CVs/Applications/Acme").iterdir())
        self.assertEqual(len([f for f in files if f.endswith(".pdf")]), 2, files)
        notes = [(self.ws / "CVs/Applications/Acme" / f).read_text() for f in files if f.endswith(".txt")]
        self.assertEqual(sorted(notes), ["note for crm-lead\n", "note for growth-marketer\n"])

    # --- what is printed
    def test_education_dates_in_progress_and_end_only(self):
        m = yaml.safe_load((self.ws / "content/master.yaml").read_text(encoding="utf-8"))
        m["education"][0].pop("end"); m["education"][0]["start"] = "2025-09"
        m["education"][1].pop("start")
        m["education"].append({"id": "nodates", "school": "Undated School", "degree": "Certificate"})
        p = yaml.safe_load((self.ws / "profiles/_common.yaml").read_text(encoding="utf-8"))
        p["education"].append({"id": "nodates"})
        self.write("profiles/_common.yaml", p)
        self.write("content/master.yaml", m)
        rc, out = self.build("profiles/growth-marketing.yaml")
        t = text(self.ws / "CVs/Growth-Marketing.pdf")
        self.assertIn("2025-present", t.replace("–", "-").replace(" ", ""))
        self.assertNotIn("pres\n", t)
        self.assertNotIn("| -2021", t)
        self.assertIn("Undated School\n", t)        # no dates: nothing printed, never "present"

    def test_a_draft_variant_is_flagged_when_printed(self):
        m = yaml.safe_load((self.ws / "content/master.yaml").read_text(encoding="utf-8"))
        m["experience"][0]["bullets"][1]["variants"].insert(0, {"text": "Grew revenue 900%.", "status": "draft"})
        self.write("content/master.yaml", m)
        rc, out = self.build("profiles/growth-marketing.yaml")
        self.assertEqual(rc, 2, out)
        self.assertIn("draft", out.lower())

    # --- untrusted profile values stay inside the workspace
    def test_template_outside_the_workspace_is_refused(self):
        (self.tmp / "Documents" / "secret.txt").write_text("SECRET-4242")
        for t in ("../secret.txt", str(self.tmp / "Documents" / "secret.txt"), "content/master.yaml"):
            self.write("applications/2026-12-x/variant.yaml", {"extends": "profiles/growth-marketing.yaml", "company": "X", "template": t})
            rc, out = self.build("applications/2026-12-x/variant.yaml")
            self.assertNotEqual(rc, 0, t)
            self.assertNotIn("Traceback", out)
        self.assertFalse(list(self.ws.rglob("secret.txt")))

    def test_company_and_names_cannot_escape_or_nest(self):
        for co in ("../../../escape", "AC/DC"):
            self.write("applications/2026-12-x/variant.yaml", {"extends": "profiles/growth-marketing.yaml", "company": co})
            rc, out = self.build("applications/2026-12-x/variant.yaml")
            self.assertEqual(rc, 0, out)
        for p in self.tmp.rglob("*.pdf"):
            self.assertTrue(p.is_relative_to(self.ws), p)
        apps = self.ws / "CVs/Applications"
        self.assertTrue(all(len(p.relative_to(apps).parts) == 2 for p in apps.rglob("*.pdf")))

    def test_output_and_extends_outside_are_refused(self):
        self.write("applications/2026-12-x/variant.yaml", {"extends": "profiles/growth-marketing.yaml", "output": "../../x.pdf"})
        rc, out = self.build("applications/2026-12-x/variant.yaml")
        self.assertFalse((self.tmp / "x.pdf").exists())
        (self.tmp / "evil.yaml").write_text("headline: x\n")      # exists, one level above Documents/
        self.write("applications/2026-12-y/variant.yaml", {"extends": "../../evil.yaml"})
        rc, out = self.build("applications/2026-12-y/variant.yaml")
        self.assertNotEqual(rc, 0); self.assertNotIn("Traceback", out)

    # --- clear one-line errors instead of tracebacks
    def test_format_mistakes_give_one_line_reasons(self):
        self.write("profiles/a.yaml", {"extends": "profiles/b.yaml"}); self.write("profiles/b.yaml", {"extends": "profiles/a.yaml"})
        rc, out = self.build("profiles/a.yaml")
        self.assertNotEqual(rc, 0); self.assertNotIn("Traceback", out)
        m = yaml.safe_load((self.ws / "content/master.yaml").read_text(encoding="utf-8"))
        del m["certifications"][0]["issuer"]
        self.write("content/master.yaml", m)
        rc, out = self.build("profiles/growth-marketing.yaml")
        self.assertNotIn("Traceback", out)

    def test_typst_errors_say_where(self):
        t = self.ws / "template/cv.typ"
        t.write_text(t.read_text(encoding="utf-8") + "\n#let broken = (\n", encoding="utf-8")
        rc, out = self.build("profiles/growth-marketing.yaml")
        self.assertNotEqual(rc, 0); self.assertNotIn("Traceback", out); self.assertIn("cv.typ", out)

    def test_large_photo_is_downscaled(self):
        from PIL import Image
        Image.effect_noise((4000, 3000), 80).convert("RGB").save(self.ws / "assets/photo.jpg", quality=95)
        self.assertEqual(self.build("profiles/growth-marketing.yaml")[0], 0)
        self.assertLess((self.ws / "CVs/Growth-Marketing.pdf").stat().st_size, 1_500_000)

    def test_photo_png_anywhere_inside_is_downscaled_and_outside_is_refused(self):
        from PIL import Image
        Image.effect_noise((3000, 3000), 80).convert("RGB").save(self.ws / "sources_me.png")
        m = yaml.safe_load((self.ws / "content/master.yaml").read_text(encoding="utf-8"))
        m["identity"]["photo"] = "sources_me.png"
        self.write("content/master.yaml", m)
        rc, out = self.build("profiles/growth-marketing.yaml")
        self.assertEqual(rc, 0, out)
        self.assertLess((self.ws / "CVs/Growth-Marketing.pdf").stat().st_size, 1_500_000)
        victim = self.tmp / "victim.jpg"
        Image.effect_noise((1200, 1200), 80).convert("RGB").save(victim)
        before = victim.read_bytes()
        for ph in (str(victim), "../../victim.jpg"):
            m["identity"]["photo"] = ph
            self.write("content/master.yaml", m)
            rc, out = self.build("profiles/growth-marketing.yaml")
            self.assertNotEqual(rc, 0, ph); self.assertNotIn("Traceback", out)
        self.assertEqual(victim.read_bytes(), before)

    def test_two_variants_in_one_application_folder_get_two_files(self):
        d = "applications/2026-12-fieldnote-growth-marketer"
        self.write(f"{d}/variant_b.yaml", {"extends": "profiles/growth-marketing.yaml", "company": "Fieldnote"})
        for v in ("variant.yaml", "variant_b.yaml"):
            self.assertEqual(self.build(f"{d}/{v}")[0], 0)
        self.assertEqual(len(list((self.ws / "CVs/Applications/Fieldnote").glob("*.pdf"))), 2)
        for f in ("a", "b"):                      # flat files, same company
            self.write(f"applications/2026-12-beta-{f}.yaml", {"extends": "profiles/growth-marketing.yaml", "company": "Beta"})
            self.assertEqual(self.build(f"applications/2026-12-beta-{f}.yaml")[0], 0)
        self.assertEqual(len(list((self.ws / "CVs/Applications/Beta").glob("*.pdf"))), 2)

    def test_use_design_replace_keeps_settings_valid_and_the_old_design(self):
        s = (self.ws / "content/settings.yaml").read_text(encoding="utf-8")
        self.write("content/settings.yaml", s.replace("  max_bullet_chars: 72", "# a comment inside the block\n  max_bullet_chars: 72"))
        old = (self.ws / "template/cv.typ").read_text(encoding="utf-8")
        rc, out = run("use_design.py", "classic", "--replace", cwd=self.ws)
        self.assertEqual(rc, 0, out)
        settings = yaml.safe_load((self.ws / "content/settings.yaml").read_text(encoding="utf-8"))
        self.assertEqual(settings["budget"], yaml.safe_load((SK / "designs/classic/budget.yaml").read_text()))
        self.assertEqual([p.read_text(encoding="utf-8") for p in (self.ws / ".build").glob("cv_replaced_*.typ")], [old])
        rc, out = self.build("profiles/growth-marketing.yaml")     # 2 is fine: the demo is lighter than classic's budget
        self.assertIn(rc, (0, 2), out); self.assertNotIn("Traceback", out)

    def test_setup_version_ranges(self):
        sys.path.insert(0, str(SK / "scripts"))
        import setup
        self.assertEqual(setup.ver("13.0.0.post1"), (13, 0, 0))
        self.assertEqual(setup.ver("1.24"), (1, 24))
        self.assertLess(setup.ver("1.24.2"), setup.ver("1.24.3"))
        self.assertEqual(setup.missing(), [])                 # the versions installed here are in range

    def test_a_draft_short_variant_is_flagged(self):
        m = yaml.safe_load((self.ws / "content/master.yaml").read_text(encoding="utf-8"))
        m["experience"][0]["bullets"][1]["variants"].insert(0, {"text": "Grew revenue 900%.", "short": True, "status": "draft"})
        self.write("content/master.yaml", m)
        p = yaml.safe_load((self.ws / "profiles/growth-marketing.yaml").read_text(encoding="utf-8"))
        p["experience"][0]["bullets"][0] = "growth_1#short"
        self.write("profiles/growth-marketing.yaml", p)
        rc, out = self.build("profiles/growth-marketing.yaml")
        self.assertEqual(rc, 2, out); self.assertIn("draft", out.lower())

    def test_ats_never_suggests_hidden_content(self):
        m = yaml.safe_load((self.ws / "content/master.yaml").read_text(encoding="utf-8"))
        m["tools"]["crm_automation"]["items"].append({"name": "Canva", "cv": False})
        self.write("content/master.yaml", m)
        self.build("profiles/growth-marketing.yaml")
        self.write("job.md", "We use Canva and HubSpot.")
        rc, out = run("ats_check.py", "CVs/Growth-Marketing.pdf", "--job", "job.md", cwd=self.ws)
        self.assertNotIn("Canva", out)

    def test_design_can_be_confirmed_before_the_interview(self):
        prog = yaml.safe_load((self.ws / "content/progress.yaml").read_text(encoding="utf-8"))
        prog["confirmed"] = {}
        self.write("content/progress.yaml", prog)
        rc, out = run("status.py", "--confirm", "design_confirmed", "looks like my CV", cwd=self.ws)
        self.assertEqual(rc, 0, out)
        rc, out = run("status.py", "--confirm", "targets_validated", "ok", cwd=self.ws)
        self.assertIn("refused", out)

    # --- workspace and pack
    def test_new_workspace_refuses_the_skill_folder(self):
        rc, out = run("new_workspace.py", SK, cwd=self.tmp)
        self.assertNotEqual(rc, 0)
        self.assertFalse((SK / "CV").exists())

    def test_pack_open_accepts_a_zipped_cv_folder_and_refuses_bombs(self):
        z = self.tmp / "mine.zip"
        with zipfile.ZipFile(z, "w") as zf:
            for f in self.ws.rglob("*"):
                if f.is_file():
                    zf.write(f, "CV/" + f.relative_to(self.ws).as_posix())
        rc, out = run("pack.py", "open", z, "out", cwd=self.tmp)
        self.assertEqual(rc, 0, out)
        self.assertTrue((self.tmp / "out/content/master.yaml").exists())
        mac = self.tmp / "mac.zip"     # Finder adds __MACOSX/ next to the folder
        with zipfile.ZipFile(z) as src, zipfile.ZipFile(mac, "w") as zf:
            for i in src.infolist():
                zf.writestr(i, src.read(i))
            zf.writestr("__MACOSX/CV/._master.yaml", "x")
        rc, out = run("pack.py", "open", mac, "mac", cwd=self.tmp)
        self.assertEqual(rc, 0, out)
        self.assertFalse((self.tmp / "mac/__MACOSX").exists())
        (self.tmp / "elsewhere").mkdir(); (self.tmp / "d2").mkdir()
        (self.tmp / "d2/content").symlink_to(self.tmp / "elsewhere")
        run("pack.py", "open", z, "d2", cwd=self.tmp)
        self.assertFalse(list((self.tmp / "elsewhere").iterdir()))
        bomb = self.tmp / "bomb.zip"
        with zipfile.ZipFile(bomb, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("content/master.yaml", "x")
            zf.writestr("big.bin", b"\0" * 600_000_000)
        rc, out = run("pack.py", "open", bomb, "b", cwd=self.tmp)
        self.assertNotEqual(rc, 0)
        self.assertFalse((self.tmp / "b/big.bin").exists())

    def test_ats_finds_a_tool_at_the_start_of_a_line(self):
        sys.path.insert(0, str(SK / "scripts"))
        import ats_check
        raw = "Tools\nNotion, Slack, Figma\nMake a plan"
        self.assertTrue(ats_check.has("Notion", raw.lower(), raw))
        self.assertFalse(ats_check.has("Make", raw.lower(), raw))
        self.assertFalse(ats_check.has("Go", "we are going"))


if __name__ == "__main__":
    unittest.main()
