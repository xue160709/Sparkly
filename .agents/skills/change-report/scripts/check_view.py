#!/usr/bin/env python3
"""校验 changes/{active,deferred}/<id>/view.html 与 product.md / ExampleMapping.md 的事实一致性。

五项检查（不校验叙述与图示）：
  1. meta change-status / change-revision / change-stage 与 product.md frontmatter 一致
  2. 页面引用的每个 Q-xxx 在 product.md 中存在；每个 AC-xxx 在 ExampleMapping.md 或 product.md 中存在
  3. 零外部网络资源依赖（资源加载标签的 src/href/srcset/data/poster 及 CSS url()/@import 不得指向网络地址；普通 <a href="https://..."> 参考链接放行）
  4. HTML 结构有效（可解析、关键标签配对）
  5. 首个 <section> 是决策节（标题含「需要你决定」）

用法: check_view.py <change-dir>
退出码: 0 全过；1 有失败；2 用法/文件缺失。
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

STAGE_BY_STATUS = {
    "exploring": {"刚开始", "探索中"},
    "draft": {"方案成型"},
    "ready": {"方案成型"},
    "implementing": {"实施中"},
    "delivered": {"实施中", "完成"},
    "verified": {"完成"},
    "blocked": {"探索中", "方案成型", "实施中"},
}

VOID_TAGS = {
    "meta", "link", "br", "hr", "img", "input", "source",
    "wbr", "col", "embed", "area", "base", "track", "param",
}

RESOURCE_TAG_ATTRS = {
    "script": ("src",),
    "link": ("href",),
    "img": ("src", "srcset"),
    "iframe": ("src",),
    "source": ("src", "srcset"),
    "video": ("src", "poster"),
    "audio": ("src",),
    "embed": ("src",),
    "object": ("data",),
    "image": ("href", "xlink:href"),
    "use": ("href", "xlink:href"),
}

EXTERNAL_URL_RE = re.compile(r"^\s*(?:https?:)?//", re.I)


def parse_frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    out: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.lstrip().startswith("#"):
            k, _, v = line.partition(":")
            out[k.strip()] = v.strip()
    return out


def _has_external_url(attr_name: str, value: str) -> str | None:
    if attr_name == "srcset":
        for item in value.split(","):
            candidate = item.strip().split()[0] if item.strip() else ""
            if candidate and EXTERNAL_URL_RE.match(candidate):
                return candidate
        return None
    if EXTERNAL_URL_RE.match(value):
        return value.strip()
    return None


class StructureChecker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.errors: list[str] = []
        self.sections: list[str] = []
        self.metas: dict[str, str] = {}
        self.external_resources: list[str] = []
        self._current_h2: int | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]):
        tag_lower = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if tag_lower == "meta":
            name = attr_map.get("name", "").strip()
            if name.startswith("change-") and "content" in attr_map:
                self.metas[name] = attr_map["content"].strip()

        watched_attrs = RESOURCE_TAG_ATTRS.get(tag_lower, ())
        for attr_name in watched_attrs:
            val = attr_map.get(attr_name, "")
            ext = _has_external_url(attr_name, val)
            if ext:
                self.external_resources.append(f"<{tag_lower} {attr_name}={ext}>")

        if "style" in attr_map:
            for url in re.findall(r"url\(\s*[\"']?((?:https?:)?//[^\"')\s]+)", attr_map["style"], re.I):
                self.external_resources.append(f"style url({url})")

        if tag_lower in VOID_TAGS:
            return
        self.stack.append(tag_lower)
        if tag_lower == "section":
            self.sections.append("")
        if tag_lower == "h2" and self.sections and self.sections[-1] == "":
            self._current_h2 = len(self.sections) - 1

    def handle_endtag(self, tag: str):
        tag_lower = tag.lower()
        if tag_lower in VOID_TAGS:
            return
        if tag_lower == "h2":
            self._current_h2 = None
        if not self.stack:
            self.errors.append(f"多余的闭合标签 </{tag_lower}>")
            return
        if self.stack[-1] == tag_lower:
            self.stack.pop()
            return
        if tag_lower in self.stack:
            while self.stack and self.stack[-1] != tag_lower:
                self.errors.append(f"未闭合的标签 <{self.stack.pop()}>")
            self.stack.pop()
        else:
            self.errors.append(f"多余的闭合标签 </{tag_lower}>")

    def handle_data(self, data: str):
        if self._current_h2 is not None:
            self.sections[self._current_h2] += data


def check(change_dir: Path) -> list[str]:
    failures: list[str] = []
    product = change_dir / "product.md"
    view = change_dir / "view.html"
    example_map = change_dir / "ExampleMapping.md"
    if not product.is_file() or not view.is_file():
        print(
            f"缺文件: {'product.md ' if not product.is_file() else ''}{'view.html' if not view.is_file() else ''}",
            file=sys.stderr,
        )
        sys.exit(2)

    product_text = product.read_text(encoding="utf-8")
    view_text = view.read_text(encoding="utf-8")
    example_text = example_map.read_text(encoding="utf-8") if example_map.is_file() else ""
    fm = parse_frontmatter(product_text)

    checker = StructureChecker()
    checker.feed(view_text)
    checker.close()

    # 1. meta 与 frontmatter 一致
    for key, fm_key in (("change-status", "status"), ("change-revision", "revision")):
        got, want = checker.metas.get(key), fm.get(fm_key)
        if got is None:
            failures.append(f'[1] 缺 <meta name="{key}">')
        elif got != want:
            failures.append(f"[1] {key}={got!r} 与 product.md {fm_key}={want!r} 不一致")
    stage = checker.metas.get("change-stage")
    allowed = STAGE_BY_STATUS.get(fm.get("status", ""), set())
    if stage is None:
        failures.append('[1] 缺 <meta name="change-stage">')
    elif allowed and stage not in allowed:
        failures.append(
            f"[1] change-stage={stage!r} 与 status={fm.get('status')!r} 不匹配（允许: {sorted(allowed)}）"
        )

    # 2. 引用的 Q- 在 product.md 中存在；引用的 AC- 在 ExampleMapping.md 或 product.md 中存在
    q_in_view = set(re.findall(r"\bQ-\d+\b", view_text))
    q_in_product = set(re.findall(r"\bQ-\d+\b", product_text))
    for missing_q in sorted(q_in_view - q_in_product):
        failures.append(f"[2] 页面引用 {missing_q}，但 product.md 中不存在")

    ac_in_view = set(re.findall(r"\bAC-[A-Z0-9]+-\d+\b", view_text))
    ac_known = set(re.findall(r"\bAC-[A-Z0-9]+-\d+\b", example_text)) | set(
        re.findall(r"\bAC-[A-Z0-9]+-\d+\b", product_text)
    )
    for missing_ac in sorted(ac_in_view - ac_known):
        failures.append(
            f"[2] 页面引用 {missing_ac}，但 ExampleMapping.md 与 product.md 中均不存在"
        )

    # 3. 零外部网络资源依赖（普通 <a href="https://..."> 链接放行）
    for ext in checker.external_resources:
        failures.append(f"[3] 外部依赖 {ext}")
    for url in re.findall(r"url\(\s*[\"']?((?:https?:)?//[^\"')\s]+)", view_text, re.I):
        msg = f"[3] 外部依赖 url({url})"
        if msg not in failures:
            failures.append(msg)
    if re.search(r"@import\s+(?:url\(\s*)?[\"']?(?:https?:)?//", view_text, re.I):
        failures.append("[3] 外部依赖 @import")

    # 4. 结构有效
    for leftover in checker.stack:
        if leftover not in ("html", "body", "head"):
            checker.errors.append(f"未闭合的标签 <{leftover}>")
    failures += [f"[4] {e}" for e in checker.errors[:10]]

    # 5. 首节为决策节
    if not checker.sections:
        failures.append("[5] 页面没有 <section>")
    elif "需要你决定" not in checker.sections[0]:
        failures.append(
            f"[5] 首个 <section> 标题为 {checker.sections[0].strip()!r}，不是决策节"
        )

    return failures


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    failures = check(Path(sys.argv[1]))
    if failures:
        print("check_view: FAIL")
        for f in failures:
            print(f"  {f}")
        sys.exit(1)
    print("check_view: OK（5/5）")


if __name__ == "__main__":
    main()
