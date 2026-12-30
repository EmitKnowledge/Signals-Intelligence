"""Exercise onboarding boundaries in a disposable mixed-host application."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


GUARD = (Path(__file__).resolve().parents[1] / "dist" / ".agents" / "skills"
         / "signals-project-onboarding" / "scripts" / "application_tree_guard.py")


class OnboardingGuardTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.app = self.root / "app"
        self.host = self.app / "host"
        self.notes = self.host / ".signals" / "project"
        self.snapshot = self.root / "before.json"
        self.override = self.notes / "overrides" / "PROJECT-RULES.md"
        self.override.parent.mkdir(parents=True)
        self.override.write_text("manual")
        self.widget = self.app / "widget.js"
        self.widget.write_text("original")

    def guard(self, *args, expected=0):
        result = subprocess.run([sys.executable, "-B", GUARD, *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout

    def capture(self, *args):
        self.guard("snapshot", "--project-root", self.app, "--signals-root", self.host,
                   "--output", self.snapshot, *args)

    def test_frontend_only(self):
        self.capture("--scope", "frontend")
        frontend = self.notes / "frontend"
        frontend.mkdir()
        (frontend / "OVERVIEW.md").write_text("host and widget")
        self.assertIn("Changes outside .signals/project/frontend: 0",
                      self.guard("verify", "--snapshot", self.snapshot))
        self.override.write_text("changed")
        (self.notes / "PROJECT.md").write_text("unexpected")
        self.widget.unlink()
        report = self.guard("verify", "--snapshot", self.snapshot, expected=1)
        self.assertIn("MODIFIED: host/.signals/project/overrides/PROJECT-RULES.md", report)
        self.assertIn("ADDED: host/.signals/project/PROJECT.md", report)
        self.assertIn("DELETED: widget.js", report)

    def test_specialists_protect_each_others_notes(self):
        backend = self.notes / "backend" / "OVERVIEW.md"
        frontend = self.notes / "frontend" / "OVERVIEW.md"
        for note in (backend, frontend):
            note.parent.mkdir()
            note.write_text("existing")
        for own, sibling in ((backend, frontend), (frontend, backend)):
            scope = own.parent.name
            with self.subTest(scope=scope):
                self.snapshot = self.root / f"{scope}.json"
                self.capture("--scope", scope)
                own.write_text("refresh")
                self.guard("verify", "--snapshot", self.snapshot)
                sibling.write_text("unexpected edit")
                report = self.guard("verify", "--snapshot", self.snapshot, expected=1)
                self.assertIn(f"MODIFIED: {sibling.relative_to(self.app).as_posix()}", report)

    def test_full_initialization_preserves_scoped_notes(self):
        for scope in ("backend", "frontend"):
            folder = self.notes / scope
            folder.mkdir()
            (folder / "OVERVIEW.md").write_text(scope)
        (self.host / "AGENTS.md").write_text("instructions")
        skill = self.host / ".agents" / "skills" / "signals-project-onboarding"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("project onboarding")
        self.capture()
        subprocess.run([sys.executable, "-B", GUARD.with_name("initialize_project_intelligence.py"),
                        "--project-root", self.app, "--signals-root", self.host],
                       stdout=subprocess.PIPE, check=True)
        self.assertTrue((self.notes / "PROJECT.yaml").is_file())
        self.assertEqual(self.override.read_text(), "manual")
        for scope in ("backend", "frontend"):
            self.assertEqual((self.notes / scope / "OVERVIEW.md").read_text(), scope)
        self.guard("verify", "--snapshot", self.snapshot)
        (self.notes / "onboarding" / "CERTIFICATION.md").write_text("certified")
        self.assertIn("CERTIFICATION.md", self.guard("verify", "--snapshot", self.snapshot, expected=1))

    def test_project_protects_existing_human_records(self):
        certification = self.notes / "onboarding" / "CERTIFICATION.md"
        certification.parent.mkdir()
        certification.write_text("human review")
        nested = self.notes / "overrides" / "team" / "custom.md"
        nested.parent.mkdir()
        nested.write_text("custom")
        self.capture()
        self.override.write_text("edited")
        nested.unlink()
        certification.unlink()
        report = self.guard("verify", "--snapshot", self.snapshot, expected=1)
        self.assertIn("MODIFIED: host/.signals/project/overrides/PROJECT-RULES.md", report)
        self.assertIn("DELETED: host/.signals/project/overrides/team/custom.md", report)
        self.assertIn("DELETED: host/.signals/project/onboarding/CERTIFICATION.md", report)

    def test_project_rejects_unexpected_override_creation(self):
        self.capture()
        (self.notes / "overrides" / "extra.md").write_text("unexpected")
        self.assertIn("extra.md", self.guard("verify", "--snapshot", self.snapshot, expected=1))

    def test_default_and_legacy_project_snapshots(self):
        self.capture()
        (self.notes / "PROJECT.md").write_text("project")
        self.guard("verify", "--snapshot", self.snapshot)
        payload = json.loads(self.snapshot.read_text(encoding="utf-8"))
        self.assertEqual(payload.pop("scope"), "project")
        payload.pop("protected", None)
        self.snapshot.write_text(json.dumps(payload), encoding="utf-8")
        report = self.guard("verify", "--snapshot", self.snapshot)
        self.assertIn("LIMITED", report)
        self.assertNotIn("PASS", report)
        self.widget.write_text("changed")
        self.assertIn("MODIFIED: widget.js",
                      self.guard("verify", "--snapshot", self.snapshot, expected=1))


if __name__ == "__main__":
    unittest.main()
