#!/usr/bin/env python3
"""Compare two CodeNow Demo Pack manifests."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"无法读取 manifest {path}: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("files"), list):
        raise ValueError(f"manifest 缺少 files 数组：{path}")
    return data


def compact(item: dict[str, Any]) -> dict[str, Any]:
    return {key: item.get(key) for key in ["path", "kind", "sha256"]}


def compare(old: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    old_files = {item["path"]: item for item in old["files"] if isinstance(item, dict) and "path" in item}
    new_files = {item["path"]: item for item in new["files"] if isinstance(item, dict) and "path" in item}
    modified = []
    for path in sorted(old_files.keys() & new_files.keys()):
        if old_files[path].get("sha256") != new_files[path].get("sha256"):
            modified.append(
                {
                    "path": path,
                    "kind": new_files[path].get("kind"),
                    "beforeSha256": old_files[path].get("sha256"),
                    "afterSha256": new_files[path].get("sha256"),
                }
            )
    removed = {path: old_files[path] for path in old_files.keys() - new_files.keys()}
    added = {path: new_files[path] for path in new_files.keys() - old_files.keys()}
    renamed = []
    for old_path in sorted(list(removed)):
        matches = [
            new_path
            for new_path, item in added.items()
            if item.get("sha256") == removed[old_path].get("sha256") and item.get("kind") == removed[old_path].get("kind")
        ]
        if len(matches) == 1:
            new_path = matches[0]
            renamed.append(
                {
                    "from": old_path,
                    "to": new_path,
                    "kind": added[new_path].get("kind"),
                    "sha256": added[new_path].get("sha256"),
                }
            )
            del removed[old_path]
            del added[new_path]
    return {
        "schemaVersion": "1.0",
        "ADDED": [compact(added[path]) for path in sorted(added)],
        "MODIFIED": modified,
        "REMOVED": [compact(removed[path]) for path in sorted(removed)],
        "RENAMED": renamed,
        "hasChanges": bool(added or modified or removed or renamed),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old")
    parser.add_argument("new")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    try:
        result = compare(load(Path(args.old)), load(Path(args.new)))
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
