from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).parents[1] / "proposal_tool.py"
SPEC = importlib.util.spec_from_file_location("proposal_tool", MODULE_PATH)
assert SPEC and SPEC.loader
TOOL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TOOL)


def valid_brief():
    return {
        "kind": "exploration", "change_id": "chg-1", "change_revision": 1,
        "candidate_id": "A", "goal": "compare", "sources": ["user"],
        "hard_boundaries": ["no writes"], "orthogonal_constraint": "minimal change",
        "evidence_rules": "separate fact and inference",
        "peers": [{"candidate_id": "B", "exchange": ["方案卡"]}],
        "eval": {"deliverable_contract": ["假设"], "fork_point_format": "输入 X 时…",
                 "evidence_rules": ["模拟恒为假设"], "completion_conditions": ["无新事实"]},
        "escalation_stop": ["scope change"], "completion_stop": ["eval complete"],
        "report": ["fork_points", "stop_reason"],
    }


class BriefTests(unittest.TestCase):
    def test_valid(self):
        TOOL.validate(valid_brief())

    def test_missing_field(self):
        brief = valid_brief()
        del brief["eval"]
        with self.assertRaises(TOOL.BriefError):
            TOOL.validate(brief)

    def test_duplicate_peer(self):
        brief = valid_brief()
        brief["peers"].append(brief["peers"][0].copy())
        with self.assertRaises(TOOL.BriefError):
            TOOL.validate(brief)


if __name__ == "__main__":
    unittest.main()
