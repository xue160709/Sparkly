#!/usr/bin/env python3
"""检查 changes/<id>/ExampleMapping.md 的红卡硬闸与数量提示。

error（仅一条）：
  ① 未答红卡：ExampleMapping.md 引用的 Q-xxx 在 product.md「未决问题」表有行，
     或两张表都没有（悬空）。判据：行在未决表 = 未答、行在决策表 = 已答，
     匹配表格行首 `| Q-xxx |`。红卡 > 0 → 非零退出，阻断 aligned_at。

warning（不改退出码）：
  ② 单个 story 的 rule 数 > MAX_RULES_PER_STORY
  ③ 单条 rule 的 example 数 > MAX_EXAMPLES_PER_RULE
  ④ 结构：绿卡应挂在蓝卡之下、蓝卡应归属某个 story（模板示范，非要求）
  ⑤ verify_policy 为 none 时全表不应出现 AC-*（成熟度编号约定）

`AC-*` 枚举只匹配绿卡行首 `- 🟢 **AC-`，不全文找。
阈值只写在本脚本常量；改红卡硬规则须升 revision，改阈值不升。

用法: check_example_map.py <change-dir>
退出码: 0 通过或不适用（无 ExampleMapping.md）；1 有未答红卡；2 用法错误。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

MAX_RULES_PER_STORY = 6
MAX_EXAMPLES_PER_RULE = 5

STORY_RE = re.compile(r"^##\s+🟡\s+(\S+)")
RULE_RE = re.compile(r"^###\s+🔵\s+(\S+)")
EXAMPLE_RE = re.compile(r"^-\s+🟢")
AC_EXAMPLE_RE = re.compile(r"^-\s+🟢\s+\*\*(AC-[A-Z0-9]+-\d+)\*\*")
RED_LINE_RE = re.compile(r"^🔴")
Q_REF_RE = re.compile(r"\bQ-\d+\b")
TABLE_Q_ROW_RE = re.compile(r"^\|\s*(Q-\d+)\b")


def table_q_ids(product_text: str, heading: str) -> set[str]:
    """收集 product.md 指定二级标题下表格行首的 Q-xxx。"""
    ids: set[str] = set()
    in_section = False
    for line in product_text.splitlines():
        if line.startswith("## "):
            in_section = line[3:].strip().startswith(heading)
            continue
        if in_section:
            m = TABLE_Q_ROW_RE.match(line)
            if m:
                ids.add(m.group(1))
    return ids


def frontmatter_value(product_text: str, key: str) -> str:
    m = re.match(r"\A---\n(.*?)\n---\n", product_text, re.S)
    if not m:
        return ""
    for line in m.group(1).splitlines():
        if line.strip().startswith(f"{key}:"):
            return line.split(":", 1)[1].strip()
    return ""


def check_text(example_text: str, product_text: str) -> tuple[list[str], list[str], list[str]]:
    """返回 (errors, warnings, committed_ac_ids)。"""
    errors: list[str] = []
    warnings: list[str] = []
    ac_ids: list[str] = []

    open_ids = table_q_ids(product_text, "未决问题")
    decided_ids = table_q_ids(product_text, "已确认决策")

    # ① 红卡
    red_refs: set[str] = set()
    for line in example_text.splitlines():
        if RED_LINE_RE.match(line.strip()):
            refs = Q_REF_RE.findall(line)
            red_refs.update(refs)
            body = re.sub(r"^🔴[^：:]*[：:]", "", line.strip()).strip()
            if not refs and body not in ("无", "无。", ""):
                errors.append(f"[①] 红卡未登记编号（应回流 product.md 的 Q-xxx）：{line.strip()}")
    for q in sorted(red_refs):
        if q in open_ids:
            errors.append(f"[①] 未答红卡 {q}（在「未决问题」表）")
        elif q not in decided_ids:
            errors.append(f"[①] 悬空红卡 {q}（两张表都没有）")

    # ②③④⑤ 结构与数量
    story = None
    rule = None
    rules_per_story: dict[str, int] = {}
    examples_per_rule: dict[str, int] = {}
    for line in example_text.splitlines():
        sm = STORY_RE.match(line)
        if sm:
            story = sm.group(1)
            rule = None
            rules_per_story.setdefault(story, 0)
            continue
        rm = RULE_RE.match(line)
        if rm:
            rule = rm.group(1)
            examples_per_rule.setdefault(rule, 0)
            if story is None:
                warnings.append(f"[④] 规则 {rule} 不归属任何 story")
            else:
                rules_per_story[story] += 1
            continue
        if EXAMPLE_RE.match(line):
            am = AC_EXAMPLE_RE.match(line)
            if am:
                ac_ids.append(am.group(1))
            if rule is None:
                warnings.append(f"[④] 例子未挂在规则之下：{line.strip()[:60]}")
            else:
                examples_per_rule[rule] += 1

    for story_id, n in rules_per_story.items():
        if n > MAX_RULES_PER_STORY:
            warnings.append(f"[②] {story_id} 有 {n} 条规则（> {MAX_RULES_PER_STORY}），考虑切分；写一行理由即可继续")
    for rule_id, n in examples_per_rule.items():
        if n > MAX_EXAMPLES_PER_RULE:
            warnings.append(f"[③] {rule_id} 有 {n} 个例子（> {MAX_EXAMPLES_PER_RULE}），考虑拆规则；写一行理由即可继续")

    policy = frontmatter_value(product_text, "verify_policy")
    if policy == "none" and ac_ids:
        warnings.append(f"[⑤] verify_policy 为 none，但出现 {len(ac_ids)} 条 AC-* 绿卡（none 档例子应停在切分态）")

    return errors, warnings, ac_ids


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    change_dir = Path(sys.argv[1])
    example = change_dir / "ExampleMapping.md"
    product = change_dir / "product.md"
    if not example.is_file():
        print("check_example_map: 不适用（无 ExampleMapping.md）")
        return 0
    if not product.is_file():
        print("check_example_map: 缺 product.md", file=sys.stderr)
        return 2

    errors, warnings, ac_ids = check_text(
        example.read_text(encoding="utf-8"), product.read_text(encoding="utf-8")
    )
    for w in warnings:
        print(f"warning {w}")
    if ac_ids:
        print(f"已承诺可执行契约（绿卡行首 AC-*）：{len(ac_ids)} 条")
    if errors:
        print("check_example_map: FAIL（红卡硬闸，阻断 aligned_at）")
        for e in errors:
            print(f"  {e}")
        return 1
    print(f"check_example_map: OK（红卡 0；warning {len(warnings)} 条）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
