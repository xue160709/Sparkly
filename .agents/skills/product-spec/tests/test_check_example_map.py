from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "check_example_map.py"
SPEC = importlib.util.spec_from_file_location("check_example_map", SCRIPT)
assert SPEC and SPEC.loader
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


PRODUCT = """\
---
change_id: chg-test
verify_policy: none
---

# 测试 change

## 已确认决策

| 编号 | 决议 | 轮次 |
| --- | --- | --- |
| Q-001 | 已答 | 一 |
| Q-004 | **[ASSUMED]** 默认答案 | 二 |

## 未决问题

| 编号 | 未决问题 | 提出处 | 说明 |
| --- | --- | --- | --- |
| Q-002 | 还没答 | 一 | |
"""


def run(example: str, product: str = PRODUCT):
    return CHECK.check_text(example, product)


class RedCardGateTests(unittest.TestCase):
    def test_clean_map_passes(self):
        errors, warnings, ac = run(
            "## 🟡 US-1 · 事\n\n### 🔵 R-1.1 · 规则\n- 🟢 **E-1.1.a** · 例子\n\n🔴 待定：无\n"
        )
        self.assertEqual([], errors)
        self.assertEqual([], warnings)
        self.assertEqual([], ac)

    def test_open_red_card_is_error(self):
        errors, _, _ = run("## 🟡 US-1 · 事\n\n🔴 待定：Q-002（未答）\n")
        self.assertTrue(any("未答红卡 Q-002" in e for e in errors))

    def test_answered_red_card_passes(self):
        errors, _, _ = run("## 🟡 US-1 · 事\n\n🔴 待定：Q-001（已裁决）\n")
        self.assertEqual([], errors)

    def test_assumed_row_counts_as_answered(self):
        errors, _, _ = run("## 🟡 US-1 · 事\n\n🔴 待定：Q-004\n")
        self.assertEqual([], errors)

    def test_dangling_red_card_is_error(self):
        errors, _, _ = run("🔴 待定：Q-099\n")
        self.assertTrue(any("悬空红卡 Q-099" in e for e in errors))

    def test_unregistered_red_card_is_error(self):
        errors, _, _ = run("🔴 待定：这里有个没编号的问题\n")
        self.assertTrue(any("未登记编号" in e for e in errors))


class QuantityWarningTests(unittest.TestCase):
    def test_too_many_rules_is_warning_not_error(self):
        rules = "\n".join(
            f"### 🔵 R-1.{i} · 规则\n- 🟢 **E-1.{i}.a** · 例子" for i in range(1, 9)
        )
        errors, warnings, _ = run(f"## 🟡 US-1 · 事\n\n{rules}\n")
        self.assertEqual([], errors)
        self.assertTrue(any("[②]" in w and "US-1" in w for w in warnings))

    def test_too_many_examples_is_warning_not_error(self):
        examples = "\n".join(f"- 🟢 **E-1.1.{c}** · 例子" for c in "abcdefg")
        errors, warnings, _ = run(f"## 🟡 US-1 · 事\n\n### 🔵 R-1.1 · 规则\n{examples}\n")
        self.assertEqual([], errors)
        self.assertTrue(any("[③]" in w and "R-1.1" in w for w in warnings))


class StructureWarningTests(unittest.TestCase):
    def test_example_outside_rule_is_warning(self):
        errors, warnings, _ = run("## 🟡 US-1 · 事\n\n- 🟢 **E-0** · 游离例子\n")
        self.assertEqual([], errors)
        self.assertTrue(any("[④]" in w and "例子未挂" in w for w in warnings))

    def test_rule_outside_story_is_warning(self):
        errors, warnings, _ = run("### 🔵 R-0.1 · 游离规则\n")
        self.assertEqual([], errors)
        self.assertTrue(any("[④]" in w and "R-0.1" in w for w in warnings))


class AcEnumerationTests(unittest.TestCase):
    def test_ac_only_counted_at_green_line_start(self):
        text = (
            "## 🟡 US-1 · 事\n\n### 🔵 R-1.1 · 规则\n"
            "- 🟢 **AC-TEST-001** · 正式场景\n\n"
            "正文提到 AC-TEST-999 不算数。\n"
        )
        _, _, ac = run(text)
        self.assertEqual(["AC-TEST-001"], ac)

    def test_none_policy_with_ac_is_warning(self):
        text = "## 🟡 US-1 · 事\n\n### 🔵 R-1.1 · 规则\n- 🟢 **AC-TEST-001** · 场景\n"
        errors, warnings, _ = run(text)
        self.assertEqual([], errors)
        self.assertTrue(any("[⑤]" in w for w in warnings))


if __name__ == "__main__":
    unittest.main()
