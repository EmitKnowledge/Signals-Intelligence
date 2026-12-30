"""Regression checks for release validation and copying into a new application."""

from pathlib import Path
import runpy
import shutil
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parent
DIST = SCRIPTS.parent / "dist"
VALIDATE = runpy.run_path(str(SCRIPTS / "validate-dist.py"))["validate_package"]
BOOTSTRAP = runpy.run_path(str(
    DIST / ".agents/skills/signals-bootstrap-project/scripts/bootstrap_from_boilerplate.py"
))


class DistributionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.package = shutil.copytree(DIST, self.root / "package")

    def test_rejects_project_knowledge_and_skips_it_in_new_target(self):
        marker = Path(".signals/project/overrides/PROJECT-RULES.md")
        original = self.package / marker
        original.parent.mkdir(parents=True)
        original.write_text("local rules")
        self.assertTrue(VALIDATE(self.package).errors)
        staging = self.root / "staging"
        staging.mkdir()
        BOOTSTRAP["copy_knowledge_package"](self.package, staging)
        self.assertFalse((staging / ".signals/project").exists())
        self.assertTrue((staging / ".signals/docs/frontend/workflow.md").is_file())
        self.assertEqual(original.read_text(), "local rules")

    def test_existing_target_keeps_its_own_notes(self):
        note = self.package / ".signals/project/frontend/OVERVIEW.md"
        note.parent.mkdir(parents=True)
        note.write_text("existing")
        staging = self.root / "staging"
        staging.mkdir()
        (staging / "example.txt").write_text("new")
        self.assertTrue(BOOTSTRAP["validate_target"](self.package))
        BOOTSTRAP["merge_staging"](staging, self.package, True)
        self.assertEqual(note.read_text(), "existing")

    def test_empty_documentation(self):
        for relative in (
            ".signals/docs/frontend/state-management.md",
            ".signals/docs/frontend/ui-design.md",
            ".signals/docs/frontend/ui-consistency.md",
            ".agents/skills/signals-frontend-ui-design/references/data-intensive-interfaces.md",
            ".agents/skills/signals-frontend-ui-design/references/complex-user-journeys.md",
            ".agents/skills/signals-frontend-ui-design/references/layout-and-visual-hierarchy.md",
            ".agents/skills/signals-frontend-ui-design/references/design-handoff.md",
            ".agents/skills/signals-frontend-ui-design/references/interactions.md",
            ".signals/docs/frontend/verification.md",
            ".agents/skills/signals-frontend-verification/references/scenarios.md",
            ".agents/skills/signals-frontend-api-consumption/references/outcomes-and-tests.md",
        ):
            with self.subTest(path=relative):
                path = self.package / relative
                original = path.read_bytes()
                path.write_text("\ufeff  \n\t", encoding="utf-8")
                self.assertTrue(any(path.name in e for e in VALIDATE(self.package).errors))
                path.write_bytes(original)
        self.assertFalse(VALIDATE(self.package).errors)
