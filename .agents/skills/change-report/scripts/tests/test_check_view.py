from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "check_view.py"
SPEC = importlib.util.spec_from_file_location("check_view", SCRIPT)
assert SPEC and SPEC.loader
check_view = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = check_view
SPEC.loader.exec_module(check_view)


VALID_PRODUCT = """---
change_id: chg-20261124-export
revision: 2
change_type: product
status: ready
confirmation_source: explicit_user_statement
aligned_at: 2026-11-24T10:00:00Z
verify_policy: blocking
---

## 已确认决策

| 编号 | 决策 |
| --- | --- |
| Q-001 | 默认导出当前筛选全部行 |
"""

VALID_EXAMPLE_MAP = """# 规则与例子 · chg-20261124-export

## 🟡 US-1 · 导出结果

### 🔵 R-1.1 · 导出范围
- 🟢 **AC-EXPORT-001** · 跨页筛选结果一次性导出
"""

VALID_VIEW = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta content='ready' name='change-status'>
  <meta name="change-revision" content="2">
  <meta name="change-stage" content="方案成型">
</head>
<body>
  <section>
    <h2>1. 需要你决定什么</h2>
    <p>已确认决策 Q-001，承诺验收例子 <sup>AC-EXPORT-001</sup>。</p>
    <p>灵感来源参考：<a href="https://linear.app/docs">Linear 文档</a></p>
  </section>
</body>
</html>
"""


class CheckViewTests(unittest.TestCase):
    def _run_check(self, product_md: str, view_html: str, example_md: str | None = None) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "product.md").write_text(product_md, encoding="utf-8")
            (d / "view.html").write_text(view_html, encoding="utf-8")
            if example_md is not None:
                (d / "ExampleMapping.md").write_text(example_md, encoding="utf-8")
            return check_view.check(d)

    def test_valid_view_with_example_mapping_ac_and_anchor_link(self):
        failures = self._run_check(VALID_PRODUCT, VALID_VIEW, VALID_EXAMPLE_MAP)
        self.assertEqual([], failures)

    def test_missing_ac_when_not_in_example_mapping_or_product_fails(self):
        failures = self._run_check(VALID_PRODUCT, VALID_VIEW, example_md=None)
        self.assertTrue(any("AC-EXPORT-001" in f for f in failures), failures)

    def test_missing_q_id_fails(self):
        html = VALID_VIEW.replace("Q-001", "Q-999")
        failures = self._run_check(VALID_PRODUCT, html, VALID_EXAMPLE_MAP)
        self.assertTrue(any("Q-999" in f for f in failures), failures)

    def test_external_stylesheet_and_script_are_rejected_while_anchor_is_allowed(self):
        html = VALID_VIEW.replace(
            "</head>",
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter">\n'
            '<script src="//cdn.example.com/app.js"></script></head>',
        )
        failures = self._run_check(VALID_PRODUCT, html, VALID_EXAMPLE_MAP)
        self.assertEqual(2, len([f for f in failures if f.startswith("[3]")]), failures)

    def test_unclosed_tag_and_wrong_first_section_are_reported(self):
        html = VALID_VIEW.replace("需要你决定什么", "项目背景").replace("</p>\n  </section>", "<div>\n  </section>")
        failures = self._run_check(VALID_PRODUCT, html, VALID_EXAMPLE_MAP)
        self.assertTrue(any(f.startswith("[4]") for f in failures), failures)
        self.assertTrue(any(f.startswith("[5]") for f in failures), failures)


if __name__ == "__main__":
    unittest.main()
