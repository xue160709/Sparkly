#!/usr/bin/env python3
"""Validate a CodeNow Demo Pack and optionally compare it with current files."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from demo_manifest_policy import SENSITIVE_RE


REQUIRED = {
    "schemaVersion",
    "generatedAt",
    "demoRoot",
    "status",
    "mode",
    "files",
    "pages",
    "assets",
    "mocks",
    "planning",
    "visualFingerprint",
    "designSystem",
    "changes",
    "warnings",
    "blockingIssues",
    "unknowns",
}
MARKERS = ["CODENOW:01:START", "CODENOW:01:END", "CODENOW:02:START", "CODENOW:02:END"]


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def load(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"无法读取 manifest：{exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("manifest 顶层必须是对象。")
    return data


def validate_markers(prd: Path) -> list[str]:
    if not prd.exists():
        return []
    text = prd.read_text(encoding="utf-8")
    present = [marker for marker in MARKERS if marker in text]
    if not present:
        return []
    failures = []
    for start, end in [(MARKERS[0], MARKERS[1]), (MARKERS[2], MARKERS[3])]:
        if (start in text) != (end in text):
            failures.append(f"prd.md 所有权标记必须成对：{start} / {end}。")
    if MARKERS[2] in text and MARKERS[0] not in text:
        failures.append("prd.md 的 CODENOW:02 区块不能脱离 CODENOW:01 区块存在。")
    for marker in present:
        count = text.count(marker)
        if count != 1:
            failures.append(f"prd.md 所有权标记 {marker} 应恰好出现一次，当前 {count} 次。")
    if not failures:
        positions = [text.index(marker) for marker in present]
        if positions != sorted(positions):
            failures.append("prd.md 的 01/02 所有权标记顺序错误或交错。")
    return failures


def validate(
    root: Path, manifest_path: Path, check_current: bool, check_prd: bool, allow_blocked: bool
) -> tuple[list[str], list[str]]:
    failures: list[str] = []
    warnings: list[str] = []
    try:
        data = load(manifest_path)
    except ValueError as exc:
        return [str(exc)], warnings
    serialized = json.dumps(data, ensure_ascii=False)
    if SENSITIVE_RE.search(serialized):
        failures.append("manifest 含疑似 Key/Token/Bearer/Cookie 原文，必须先脱敏。")
    missing = sorted(REQUIRED - set(data))
    if missing:
        failures.append("manifest 缺少字段：" + ", ".join(missing))
    if data.get("schemaVersion") != "1.0":
        failures.append("schemaVersion 必须为 1.0。")
    if data.get("demoRoot") != "demo":
        failures.append("demoRoot 必须为 demo。")
    if data.get("mode") not in {"IMAGE_REFERENCE", "HIGH_FIDELITY_HTML"}:
        failures.append("mode 必须为 IMAGE_REFERENCE 或 HIGH_FIDELITY_HTML。")
    if data.get("status") not in {"READY", "BLOCKED"}:
        failures.append("status 必须为 READY 或 BLOCKED。")
    files = data.get("files", [])
    if not isinstance(files, list):
        failures.append("files 必须是数组。")
        files = []
    elif not files:
        removed = data.get("changes", {}).get("REMOVED", []) if isinstance(data.get("changes"), dict) else []
        if not removed and data.get("pages"):
            failures.append("files 为空时 pages 也必须为空。")
    seen_paths: set[str] = set()
    for index, item in enumerate(files):
        if not isinstance(item, dict):
            failures.append(f"files[{index}] 必须是对象。")
            continue
        path_value = item.get("path")
        if not isinstance(path_value, str) or not path_value.startswith("demo/"):
            failures.append(f"files[{index}].path 必须是 demo/ 下的仓库相对路径。")
            continue
        pure = Path(path_value)
        if pure.is_absolute() or ".." in pure.parts:
            failures.append(f"非法文件路径：{path_value}")
            continue
        if path_value in seen_paths:
            failures.append(f"重复文件路径：{path_value}")
        seen_paths.add(path_value)
        if not re.fullmatch(r"[0-9a-f]{64}", str(item.get("sha256", ""))):
            failures.append(f"无效 SHA-256：{path_value}")
        if not isinstance(item.get("lastScannedAt"), str) or not item.get("lastScannedAt"):
            failures.append(f"文件缺少 lastScannedAt：{path_value}")
        if check_current:
            current = root / pure
            if not current.exists():
                failures.append(f"Demo manifest 已过期：文件已删除 {path_value}")
            elif current.is_symlink():
                failures.append(f"Demo 包含禁止的符号链接：{path_value}")
            elif digest(current) != item.get("sha256"):
                failures.append(f"Demo manifest 已过期：Hash 变化 {path_value}")
    for key in ["changeBaselineFiles", "changeBaselinePages"]:
        if key in data and not isinstance(data[key], list):
            failures.append(f"{key} 必须是数组。")
    if check_current:
        demo = root / "demo"
        if demo.is_symlink():
            failures.append("demo/ 不能是符号链接。")
        elif demo.is_dir():
            actual: set[str] = set()
            for current, dirs, names in os.walk(demo, followlinks=False):
                current_path = Path(current)
                for name in list(dirs):
                    if (current_path / name).is_symlink():
                        failures.append(f"Demo 包含禁止的符号链接目录：{(current_path / name).relative_to(root).as_posix()}")
                        dirs.remove(name)
                for name in names:
                    path = current_path / name
                    if path.name in {"CODENOW_REFERENCE.json", "CODENOW_DEMO_REPORT.html"}:
                        continue
                    actual.add(path.relative_to(root).as_posix())
            untracked = sorted(actual - seen_paths)
            if untracked:
                failures.append("Demo manifest 已过期：存在未扫描文件 " + ", ".join(untracked[:10]))
    pages = data.get("pages", [])
    page_ids = [item.get("page_id") for item in pages if isinstance(item, dict)] if isinstance(pages, list) else []
    if len(page_ids) != len(set(page_ids)):
        failures.append("pages.page_id 必须唯一。")
    if isinstance(pages, list):
        for index, page in enumerate(pages):
            if not isinstance(page, dict):
                failures.append(f"pages[{index}] 必须是对象。")
                continue
            for key in ["interactions", "transitions"]:
                if not isinstance(page.get(key), list):
                    failures.append(f"pages[{index}].{key} 必须是数组。")
    planning = data.get("planning")
    if not isinstance(planning, dict) or not isinstance(planning.get("pageProgress"), list) or not isinstance(
        planning.get("apiMappingGaps"), list
    ):
        failures.append("planning 必须包含 pageProgress 与 apiMappingGaps 数组。")
    elif isinstance(planning.get("pageProgress"), list):
        for index, progress in enumerate(planning["pageProgress"]):
            if not isinstance(progress, dict) or not isinstance(progress.get("screenshotComparisons"), list):
                failures.append(f"planning.pageProgress[{index}] 必须包含 screenshotComparisons 数组。")
    design = data.get("designSystem")
    if isinstance(design, dict):
        if design.get("status") == "MISNAMED_BLOCKED" and not data.get("blockingIssues"):
            failures.append("疑似错名设计系统必须产生 blockingIssues。")
        resolution = design.get("resolution")
        resolved = isinstance(resolution, dict) and resolution.get("status") == "RESOLVED"
        if resolved and (
            not re.fullmatch(r"[0-9a-f]{64}", str(resolution.get("demoHash", "")))
            or (resolution.get("designHash") is not None and not re.fullmatch(r"[0-9a-f]{64}", str(resolution.get("designHash"))))
            or resolution.get("demoHash") != design.get("demoHash")
            or resolution.get("designHash") != design.get("designHash")
        ):
            failures.append("设计冲突裁决必须绑定有效 demoHash/designHash。")
        if design.get("comparison") == "CONFLICT" and not resolved and not data.get("blockingIssues"):
            failures.append("设计冲突必须产生 blockingIssues。")
    else:
        failures.append("designSystem 必须是对象。")
    if check_prd:
        failures.extend(validate_markers(root / "prd.md"))
    if data.get("status") == "BLOCKED":
        message = "manifest 状态为 BLOCKED；01/02/03 不应继续写产品产物或开发。"
        if allow_blocked:
            warnings.append(message)
        else:
            failures.append(message)
    return failures, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--manifest", default=None)
    parser.add_argument("--check-current", action="store_true")
    parser.add_argument("--check-prd-markers", action="store_true")
    parser.add_argument("--allow-missing", action="store_true")
    parser.add_argument("--allow-blocked", action="store_true", help="Validate schema/current files without treating BLOCKED as failure.")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    manifest_arg = Path(args.manifest) if args.manifest else Path("demo") / "CODENOW_REFERENCE.json"
    raw_manifest = manifest_arg if manifest_arg.is_absolute() else root / manifest_arg
    manifest = raw_manifest.resolve()
    if raw_manifest.exists() and raw_manifest.is_symlink():
        print("FAIL: Demo manifest 不能是符号链接。", file=sys.stderr)
        return 1
    if not manifest.exists():
        scanner = Path(__file__).with_name("scan_demo.py")
        probe_status = None
        if scanner.exists():
            probe = subprocess.run(
                [sys.executable, str(scanner), "--root", str(root), "--no-write"],
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                check=False,
            )
            try:
                probe_status = json.loads(probe.stdout).get("status")
            except (json.JSONDecodeError, AttributeError):
                probe_status = None
        if args.allow_missing or probe_status in {"ABSENT", "EMPTY"}:
            print("Demo manifest check skipped: demo/ or CODENOW_REFERENCE.json is absent.")
            return 0
        print("FAIL: demo/ exists but CODENOW_REFERENCE.json is missing.", file=sys.stderr)
        return 1
    failures, warnings = validate(root, manifest, args.check_current, args.check_prd_markers, args.allow_blocked)
    for warning in warnings:
        print(f"WARN: {warning}", file=sys.stderr)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        print(f"Demo manifest validation failed with {len(failures)} issue(s).", file=sys.stderr)
        return 1
    print(f"Demo manifest validation passed: {manifest.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
