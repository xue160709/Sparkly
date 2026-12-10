#!/usr/bin/env python3
"""校验双树 Skills、Subagents 与治理文档的结构、YAML/TOML 语法与跨树隔离一致性。

检查项：
  1. 双树(.agents/skills 与 .claude/skills)技能目录集合对称
  2. 所有 SKILL.md 与 .claude/agents/*.md 的 YAML frontmatter 语法合法（拒绝未加引号的内嵌 `: `）
  3. 所有 .agents/agents/*.toml 语法合法，且显式声明 model 与 model_reasoning_effort
  4. 每个 .agents/skills/<name>/agents/openai.yaml 存在且显式声明 allow_implicit_invocation: true
  5. 零跨树污染（.agents 不含 .claude / Claude 模型名；.claude 不含 .agents / .codex / Codex 模型名或称谓）
  6. R-2 触发词纪律：独占口语样例不跨 Skill 重复，description 不含显式「排除：」或跨 Skill 跳转「走 `...`」

用法: check_scaffold.py [repo-root]
退出码: 0 全过；1 存在违规。
"""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path


FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)
UNQUOTED_COLON_SPACE_RE = re.compile(r":\s+")


def parse_simple_yaml_mapping(block: str, source: Path) -> dict[str, str]:
    """零第三方依赖解析单层 YAML frontmatter，并严格拦截未加引号的内嵌 `: ` 语法错误。"""
    try:
        import yaml  # type: ignore
    except ImportError:
        yaml = None

    if yaml is not None:
        try:
            loaded = yaml.safe_load(block)
        except Exception as exc:  # noqa: BLE001
            raise ValueError(f"{source}: YAML 语法错误: {exc}") from exc
        if not isinstance(loaded, dict):
            raise ValueError(f"{source}: frontmatter 不是键值映射")
        return {str(k): str(v) for k, v in loaded.items()}

    result: dict[str, str] = {}
    for lineno, raw in enumerate(block.splitlines(), 2):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"{source}:{lineno}: 非法 YAML 行: {raw}")
        key, _, val = line.partition(":")
        val = val.strip()
        if val and val[0] in ('"', "'"):
            if len(val) < 2 or val[-1] != val[0]:
                raise ValueError(f"{source}:{lineno}: 引号未闭合")
            val = val[1:-1]
        elif UNQUOTED_COLON_SPACE_RE.search(val):
            raise ValueError(f"{source}:{lineno}: 未加引号的值中包含 ': '，会导致标准 YAML 解析失败")
        result[key.strip()] = val
    return result


def check_scaffold(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []

    codex_skills_dir = root / ".agents" / "skills"
    claude_skills_dir = root / ".claude" / "skills"
    if not codex_skills_dir.is_dir() or not claude_skills_dir.is_dir():
        return [f"缺少 .agents/skills 或 .claude/skills 目录: {root}"]

    codex_skills = {p.name for p in codex_skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()}
    claude_skills = {p.name for p in claude_skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()}

    # 1. 技能目录对称
    only_codex = sorted(codex_skills - claude_skills)
    only_claude = sorted(claude_skills - codex_skills)
    if only_codex:
        errors.append(f"[1] 仅存在于 .agents/skills: {only_codex}")
    if only_claude:
        errors.append(f"[1] 仅存在于 .claude/skills: {only_claude}")

    # 2 & 6. SKILL.md frontmatter 与 R-2 纪律
    oral_quotes: dict[str, list[str]] = {}
    for tree_name, base_dir in ((".agents", codex_skills_dir), (".claude", claude_skills_dir)):
        for sdir in sorted(base_dir.iterdir()):
            sm = sdir / "SKILL.md"
            if not sdir.is_dir() or not sm.is_file():
                continue
            text = sm.read_text(encoding="utf-8")
            m = FRONTMATTER_RE.match(text)
            if not m:
                errors.append(f"[2] {sm.relative_to(root)}: 缺少 YAML frontmatter")
                continue
            try:
                fm = parse_simple_yaml_mapping(m.group(1), sm.relative_to(root))
            except ValueError as exc:
                errors.append(f"[2] {exc}")
                continue

            if fm.get("name") != sdir.name:
                errors.append(f"[2] {sm.relative_to(root)}: name={fm.get('name')!r} 与目录名 {sdir.name!r} 不一致")
            desc = fm.get("description", "")
            if not desc:
                errors.append(f"[2] {sm.relative_to(root)}: 缺少 description")
            if "排除：" in desc or "排除:" in desc or re.search(r"走\s*`[a-z0-9-]+`", desc):
                errors.append(f"[6] {sm.relative_to(root)}: description 含排除或跨 Skill 跳转条款（违反 R-2）")

            if tree_name == ".agents":
                for q in re.findall(r"「([^」]+)」", desc):
                    oral_quotes.setdefault(q, []).append(sdir.name)

    for q, owners in sorted(oral_quotes.items()):
        if len(owners) > 1:
            errors.append(f"[6] 独占口语样例重复 「{q}」: {owners}")

    # 2b. .claude/agents/*.md frontmatter
    claude_agents_dir = root / ".claude" / "agents"
    if claude_agents_dir.is_dir():
        for md_agent in sorted(claude_agents_dir.glob("*.md")):
            m = FRONTMATTER_RE.match(md_agent.read_text(encoding="utf-8"))
            if not m:
                errors.append(f"[2] {md_agent.relative_to(root)}: 缺少 frontmatter")
                continue
            try:
                fm = parse_simple_yaml_mapping(m.group(1), md_agent.relative_to(root))
            except ValueError as exc:
                errors.append(f"[2] {exc}")
                continue
            if not fm.get("model"):
                errors.append(f"[2] {md_agent.relative_to(root)}: 未显式声明 model")

    # 3. .agents/agents/*.toml
    codex_agents_dir = root / ".agents" / "agents"
    if codex_agents_dir.is_dir():
        for toml_agent in sorted(codex_agents_dir.glob("*.toml")):
            try:
                data = tomllib.loads(toml_agent.read_text(encoding="utf-8"))
            except Exception as exc:  # noqa: BLE001
                errors.append(f"[3] {toml_agent.relative_to(root)}: TOML 解析失败: {exc}")
                continue
            if not data.get("model") or not data.get("model_reasoning_effort"):
                errors.append(
                    f"[3] {toml_agent.relative_to(root)}: 必须显式声明 model 与 model_reasoning_effort"
                )

    # 4. .agents openai.yaml
    for sname in sorted(codex_skills):
        oy = codex_skills_dir / sname / "agents" / "openai.yaml"
        if not oy.is_file():
            errors.append(f"[4] 缺少 {oy.relative_to(root)}")
            continue
        oy_text = oy.read_text(encoding="utf-8")
        if not re.search(r"allow_implicit_invocation:\s*true\b", oy_text):
            errors.append(f"[4] {oy.relative_to(root)}: 未显式声明 allow_implicit_invocation: true")

    # 5. 跨树污染检查
    codex_forbidden = re.compile(r"(?:\.claude/|\b(?:opus|sonnet|haiku)\b)", re.I)
    claude_forbidden = re.compile(r"(?:\.agents/|\.codex/|\b(?:terra|sol|luna|Codex)\b|openai\.yaml)")

    for path in sorted((root / ".agents").rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or "fixtures" in path.parts:
            continue
        if path.name == "check_scaffold.py" or path.name == "test_check_scaffold.py":
            continue
        if path.suffix.lower() not in {".md", ".toml", ".yaml"}:
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if codex_forbidden.search(line):
                errors.append(f"[5] 跨树污染 {path.relative_to(root)}:{lineno}: {line.strip()[:100]}")

    for path in sorted((root / ".claude").rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or "fixtures" in path.parts:
            continue
        if path.name == "check_scaffold.py" or path.name == "test_check_scaffold.py":
            continue
        if path.suffix.lower() not in {".md", ".toml", ".yaml"}:
            continue
        if path.parts[-2:] == ("agents", "openai.yaml"):
            errors.append(f"[5] .claude 树不应包含 Codex 专属元数据: {path.relative_to(root)}")
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if claude_forbidden.search(line):
                errors.append(f"[5] 跨树污染 {path.relative_to(root)}:{lineno}: {line.strip()[:100]}")

    return errors


def main(argv: list[str] | None = None) -> int:
    target = Path(argv[1]) if argv and len(argv) > 1 else Path(__file__).resolve().parents[4]
    errors = check_scaffold(target)
    if errors:
        print(f"check_scaffold: FAIL ({len(errors)} 项问题)")
        for err in errors:
            print(f"  {err}")
        return 1
    print(f"check_scaffold: OK ({target.resolve()})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
