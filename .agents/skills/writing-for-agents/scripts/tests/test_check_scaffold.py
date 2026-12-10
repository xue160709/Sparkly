from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "check_scaffold.py"
SPEC = importlib.util.spec_from_file_location("check_scaffold", SCRIPT)
assert SPEC and SPEC.loader
check_scaffold = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = check_scaffold
SPEC.loader.exec_module(check_scaffold)


class CheckScaffoldTests(unittest.TestCase):
    def test_current_repository_passes(self):
        repo_root = Path(__file__).resolve().parents[5]
        self.assertEqual([], check_scaffold.check_scaffold(repo_root))

    def test_unquoted_colon_in_yaml_frontmatter_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for tree in (".agents", ".claude"):
                sdir = root / tree / "skills" / "demo-skill"
                sdir.mkdir(parents=True)
                (sdir / "SKILL.md").write_text(
                    "---\nname: demo-skill\ndescription: unquoted `verify_policy: blocking` breaks yaml\n---\n",
                    encoding="utf-8",
                )
            oy = root / ".agents/skills/demo-skill/agents"
            oy.mkdir(parents=True)
            (oy / "openai.yaml").write_text("policy:\n  allow_implicit_invocation: true\n", encoding="utf-8")
            errs = check_scaffold.check_scaffold(root)
            self.assertTrue(any("[2]" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
