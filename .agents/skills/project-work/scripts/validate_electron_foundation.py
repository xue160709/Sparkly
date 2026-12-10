#!/usr/bin/env python3
"""Validate an electron-vite foundation before business implementation."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Iterable


CONFIG_NAMES = (
    "electron.vite.config.ts",
    "electron.vite.config.js",
    "electron.vite.config.mts",
    "electron.vite.config.mjs",
)
MAIN_CANDIDATES = (
    "src/main/index.ts",
    "src/main/main.ts",
    "electron/main/index.ts",
    "electron/main.ts",
)
PRELOAD_CANDIDATES = (
    "src/preload/index.ts",
    "src/preload/preload.ts",
    "electron/preload/index.ts",
    "electron/preload.ts",
)
RENDERER_CANDIDATES = (
    "src/renderer/index.html",
    "src/renderer/src/index.html",
    "src/index.html",
    "index.html",
)
LOCKFILES = {
    "npm": "package-lock.json",
    "pnpm": "pnpm-lock.yaml",
    "yarn": "yarn.lock",
    "bun": "bun.lockb",
}


def first_existing(root: Path, override: str | None, candidates: Iterable[str]) -> Path | None:
    if override:
        path = root / override
        return path if path.is_file() else None
    return next((root / item for item in candidates if (root / item).is_file()), None)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def validate(args: argparse.Namespace) -> list[str]:
    root = Path(args.root).resolve()
    failures: list[str] = []
    package_path = root / "package.json"
    if not package_path.is_file():
        return ["package.json 缺失。"]

    try:
        package = json.loads(read_text(package_path))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"package.json 无法解析：{exc}"]

    dependencies = {
        **package.get("dependencies", {}),
        **package.get("devDependencies", {}),
    }
    for name in ("electron", "electron-vite", "react", "react-dom"):
        if name not in dependencies:
            failures.append(f"package.json 缺少 {name}。")

    scripts = package.get("scripts", {})
    dev_script = scripts.get("dev", "")
    if "electron-vite dev" not in dev_script:
        failures.append("scripts.dev 必须启动 electron-vite dev。")

    config = next((root / name for name in CONFIG_NAMES if (root / name).is_file()), None)
    if config is None:
        failures.append("缺少 electron.vite.config.*。")
        config_text = ""
    else:
        config_text = read_text(config)

    if "--watch" not in dev_script and not re.search(r"\bwatch\s*:", config_text):
        failures.append("main/preload 热重载未启用：dev 缺少 --watch，配置也没有 build.watch。")

    main = first_existing(root, args.main, MAIN_CANDIDATES)
    preload = first_existing(root, args.preload, PRELOAD_CANDIDATES)
    renderer = first_existing(root, args.renderer_html, RENDERER_CANDIDATES)
    if main is None:
        failures.append("找不到 main TypeScript 入口；自定义目录请传 --main。")
    if preload is None:
        failures.append("找不到 preload TypeScript 入口；自定义目录请传 --preload。")
    if renderer is None:
        failures.append("找不到 renderer index.html；自定义目录请传 --renderer-html。")

    if main is not None:
        main_text = read_text(main)
        if "ELECTRON_RENDERER_URL" not in main_text:
            failures.append(f"{main.relative_to(root)} 未使用 ELECTRON_RENDERER_URL 加载开发态 renderer。")
        if not re.search(r"\bcontextIsolation\s*:\s*true\b", main_text):
            failures.append(f"{main.relative_to(root)} 未显式启用 contextIsolation: true。")
        if re.search(r"\bnodeIntegration\s*:\s*true\b", main_text):
            failures.append(f"{main.relative_to(root)} 启用了 nodeIntegration: true。")
        if re.search(r"\bsandbox\s*:\s*false\b", main_text):
            failures.append(f"{main.relative_to(root)} 显式关闭了 renderer sandbox。")

    if preload is not None and "contextBridge" not in read_text(preload):
        failures.append(f"{preload.relative_to(root)} 未通过 contextBridge 暴露最小 bridge。")

    present_lockfiles = [name for name in LOCKFILES.values() if (root / name).is_file()]
    if len(present_lockfiles) > 1:
        failures.append(f"存在多个包管理器锁文件：{', '.join(present_lockfiles)}。")

    package_manager = package.get("packageManager", "")
    if package_manager:
        manager = package_manager.split("@", 1)[0]
        expected = LOCKFILES.get(manager)
        if expected and not (root / expected).is_file():
            failures.append(f"packageManager 指定 {manager}，但缺少 {expected}。")
    elif not present_lockfiles:
        failures.append("未找到锁文件，也未声明 packageManager。")

    return failures


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Electron 项目根目录。")
    parser.add_argument("--main", help="相对项目根目录的自定义 main 入口。")
    parser.add_argument("--preload", help="相对项目根目录的自定义 preload 入口。")
    parser.add_argument("--renderer-html", help="相对项目根目录的自定义 renderer HTML。")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    failures = validate(args)
    if failures:
        print("Electron foundation: FAIL")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("Electron foundation: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
