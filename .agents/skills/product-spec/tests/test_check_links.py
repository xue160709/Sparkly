from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "check_links.py"
SPEC = importlib.util.spec_from_file_location("check_links", SCRIPT)
assert SPEC and SPEC.loader
check_links = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = check_links
SPEC.loader.exec_module(check_links)
FIXTURES = Path(__file__).parent / "fixtures"


class CheckLinksTests(unittest.TestCase):
    def defects(self, fixture: str):
        return check_links.check_repository(FIXTURES / fixture)

    def test_existing_target_and_anchor_are_clean(self):
        self.assertEqual([], self.defects("clean"))

    def test_yaml_path_value_is_scanned(self):
        self.assertEqual([], self.defects("config_path"))

    def test_missing_target_is_reported(self):
        defects = self.defects("missing_target")
        self.assertEqual(1, len(defects))
        self.assertIn("does not exist", defects[0].reason)
        self.assertEqual("missing.md", defects[0].target)

    def test_missing_explicit_repository_path_is_reported(self):
        defects = self.defects("missing_explicit")
        self.assertEqual(1, len(defects))
        self.assertEqual("docs/missing.md", defects[0].target)

    def test_markdown_image_target_is_scanned(self):
        defects = self.defects("missing_image")
        self.assertEqual(1, len(defects))
        self.assertEqual("assets/missing.png", defects[0].target)

    def test_wrong_anchor_is_reported(self):
        defects = self.defects("wrong_anchor")
        self.assertEqual(1, len(defects))
        self.assertIn("anchor", defects[0].reason)
        self.assertEqual("target.md#absent", defects[0].target)

    def test_markdown_line_suffix_is_accepted(self):
        self.assertEqual([], self.defects("line_suffix"))

    def test_url_is_ignored(self):
        self.assertEqual([], self.defects("url"))

    def test_placeholder_is_ignored(self):
        self.assertEqual([], self.defects("placeholder"))

    def test_historical_archive_is_ignored(self):
        self.assertEqual([], self.defects("historical_archive"))

    def test_migration_documents_are_ignored(self):
        self.assertEqual([], self.defects("migration_documents"))

    def test_absent_optional_artifact_roots_are_ignored(self):
        self.assertEqual([], self.defects("optional_artifacts"))

    def test_missing_agents_target_remains_a_defect(self):
        defects = self.defects("missing_agents")
        self.assertEqual(1, len(defects))
        self.assertEqual(".agents/missing/file.md", defects[0].target)

    def test_cli_exit_codes_and_diagnostics(self):
        clean = subprocess.run(
            [sys.executable, str(SCRIPT), str(FIXTURES / "clean")],
            text=True,
            capture_output=True,
            check=False,
        )
        broken = subprocess.run(
            [sys.executable, str(SCRIPT), str(FIXTURES / "missing_target")],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(0, clean.returncode, clean.stdout + clean.stderr)
        self.assertEqual(1, broken.returncode)
        self.assertIn("source.md:1", broken.stdout)
        self.assertIn("missing.md", broken.stdout)


if __name__ == "__main__":
    unittest.main()
