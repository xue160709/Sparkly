"""Security, change-baseline and scoped-mapping policy for Demo manifests."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any


SENSITIVE_RE = re.compile(
    r"(?i)(?:\bbearer\s+[a-z0-9._~+/=-]{8,}|\bsk-[a-z0-9_-]{8,}|"
    r"(?:api[_-]?key|access[_-]?token|refresh[_-]?token|authorization|cookie|client[_-]?secret)"
    r"\s*(?::|=|\s)\s*[\"']?[a-z0-9._~+/=-]{8,})"
)


def redact_text(value: str) -> str:
    return SENSITIVE_RE.sub("[REDACTED]", value)


def parse_api_mapping(prd_text: str) -> tuple[list[dict[str, str]], list[str]]:
    """Parse page/mock-scoped mappings from the CODENOW:02 API mapping table."""
    block = re.search(r"<!--\s*CODENOW:02:START\s*-->(.*?)<!--\s*CODENOW:02:END\s*-->", prd_text, re.S)
    if not block:
        return [], ["缺少 CODENOW:02 所有权区块"]
    section = re.search(r"【API 字段映射】(.*?)(?=\n【|\Z|<!--)", block.group(1), re.S)
    if not section:
        return [], ["CODENOW:02 缺少【API 字段映射】表"]
    rows: list[dict[str, str]] = []
    invalid: list[str] = []
    for line_number, line in enumerate(section.group(1).splitlines(), 1):
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        is_header = bool(cells and cells[0] in {"页面 / Mock", "页面/Mock"})
        is_separator = bool(cells and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells))
        if is_header or is_separator:
            continue
        if len(cells) != 6:
            invalid.append(f"API 映射表第 {line_number} 行必须恰好有六列，并以页面 / Mock 为首列")
            continue
        if any(not cell for cell in cells):
            invalid.append(f"API 映射表第 {line_number} 行存在空单元格")
            continue
        rows.append(dict(zip(["scope", "uiField", "demoMockField", "apiField", "transform", "missingBehavior"], cells)))
    return rows, invalid


def mapping_rows_for_mock(
    mock_path: str, rows: list[dict[str, str]], pages: list[dict[str, Any]]
) -> tuple[list[dict[str, str]], list[str]]:
    related_pages = [page for page in pages if mock_path in page.get("mockSources", [])]
    scopes = {mock_path, Path(mock_path).name, Path(mock_path).stem}
    for page in related_pages:
        scopes.update(
            value
            for value in [page.get("page_id"), page.get("source"), page.get("suggestedRoute")]
            if isinstance(value, str) and value
        )
    matched_rows = []
    for row in rows:
        row_scopes = {item.strip() for item in re.split(r"[,，]", row["scope"]) if item.strip()}
        if row_scopes & scopes:
            matched_rows.append(row)
    return matched_rows, sorted(page["page_id"] for page in related_pages)


def change_record(file: dict[str, Any]) -> dict[str, Any]:
    return {key: file[key] for key in ["path", "kind", "sha256"]}


def calculate_changes(
    previous: dict[str, Any] | None, current_files: list[dict[str, Any]]
) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {"ADDED": [], "MODIFIED": [], "REMOVED": [], "RENAMED": []}
    if not previous:
        result["ADDED"] = [change_record(item) for item in current_files]
        return result
    old_files = {item["path"]: item for item in previous.get("files", []) if isinstance(item, dict) and "path" in item}
    new_files = {item["path"]: item for item in current_files}
    for path in sorted(old_files.keys() & new_files.keys()):
        old, new = old_files[path], new_files[path]
        if old.get("sha256") != new.get("sha256"):
            result["MODIFIED"].append(
                {"path": path, "kind": new["kind"], "beforeSha256": old.get("sha256"), "afterSha256": new["sha256"]}
            )
    removed = {path: old_files[path] for path in old_files.keys() - new_files.keys()}
    added = {path: new_files[path] for path in new_files.keys() - old_files.keys()}
    for old_path in sorted(list(removed)):
        old = removed[old_path]
        matches = [
            new_path
            for new_path, new in added.items()
            if new.get("sha256") == old.get("sha256") and new.get("kind") == old.get("kind")
        ]
        if len(matches) == 1:
            new_path = matches[0]
            result["RENAMED"].append(
                {"from": old_path, "to": new_path, "kind": old.get("kind"), "sha256": old.get("sha256")}
            )
            del removed[old_path]
            del added[new_path]
    result["ADDED"] = [change_record(added[path]) for path in sorted(added)]
    result["REMOVED"] = [change_record(removed[path]) for path in sorted(removed)]
    return result
