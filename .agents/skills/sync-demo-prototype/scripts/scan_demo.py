#!/usr/bin/env python3
"""Safely scan repository demo/ into a deterministic CodeNow Demo Pack."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import struct
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Iterable

from demo_manifest_policy import SENSITIVE_RE, calculate_changes, mapping_rows_for_mock, parse_api_mapping, redact_text


SCHEMA_VERSION = "1.0"
MANIFEST_NAME = "CODENOW_REFERENCE.json"
REPORT_NAME = "CODENOW_DEMO_REPORT.html"
TEXT_LIMIT_DEFAULT = 2 * 1024 * 1024
FILE_WARNING_DEFAULT = 20 * 1024 * 1024
SUPPORTED = {
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".json": "json",
    ".png": "image",
    ".jpg": "image",
    ".jpeg": "image",
    ".gif": "image",
    ".webp": "image",
    ".svg": "image",
    ".avif": "image",
    ".woff": "font",
    ".woff2": "font",
    ".ttf": "font",
    ".otf": "font",
    ".ico": "image",
    ".txt": "text",
    ".md": "text",
    ".csv": "mock",
}
REMOTE_RE = re.compile(r"(?i)(?:src|href)\s*=\s*[\"'](?:https?:)?//")
COLOR_RE = re.compile(r"(?i)(?:#[0-9a-f]{3,8}\b|rgba?\([^)]{3,80}\)|hsla?\([^)]{3,80}\))")
FONT_RE = re.compile(r"(?i)font-family\s*:\s*([^;}{]+)")
FONT_SIZE_RE = re.compile(r"(?i)font-size\s*:\s*([^;}{]+)")
FONT_WEIGHT_RE = re.compile(r"(?i)font-weight\s*:\s*([^;}{]+)")
LINE_HEIGHT_RE = re.compile(r"(?i)line-height\s*:\s*([^;}{]+)")
SPACE_RE = re.compile(r"(?i)(?:margin|padding|gap|width|max-width)\s*:\s*([^;}{]+)")
RADIUS_RE = re.compile(r"(?i)border-radius\s*:\s*([^;}{]+)")
BORDER_RE = re.compile(r"(?i)(?:^|[;{])\s*border(?:-(?:top|right|bottom|left|width|style|color))?\s*:\s*([^;}{]+)")
SHADOW_RE = re.compile(r"(?i)(?:box-shadow|text-shadow)\s*:\s*([^;}{]+)")
MOTION_RE = re.compile(r"(?i)(?:transition|animation)\s*:\s*([^;}{]+)")
ICON_RE = re.compile(r"(?i)(?:\blucide-[a-z0-9-]+\b|\bmaterial-icons?\b|\b(?:fas|far|fab)\s+fa-[a-z0-9-]+\b|\bfa-[a-z0-9-]+\b|(?:icons?|glyphs?)/[a-z0-9_./-]+)")
STATE_RE = re.compile(r"(?i)\b(empty|loading|success|error|retry|unconfigured|disabled|selected|expanded)\b")
DENSITY_RE = re.compile(r"(?i)(?:高密度|低密度|中等密度|紧凑|宽松|dense|compact|spacious)")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hash_json(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def relpath(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def unique(values: Iterable[str], limit: int = 80) -> list[str]:
    return sorted({value.strip() for value in values if value and value.strip()})[:limit]


def unique_dicts(values: Iterable[dict[str, str]], limit: int = 100) -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    seen: set[str] = set()
    for value in values:
        normalized = {key: item for key, item in value.items() if item}
        key = json.dumps(normalized, ensure_ascii=False, sort_keys=True)
        if key in seen:
            continue
        seen.add(key)
        result.append(normalized)
        if len(result) >= limit:
            break
    return result


def safe_read(path: Path, limit: int, warnings: list[str]) -> str | None:
    if path.stat().st_size > limit:
        warnings.append(f"{path.name}: 文件超过文本解析上限 {limit} bytes，仅记录 Hash。")
        return None
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        try:
            return path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            warnings.append(f"{path.name}: 文本读取失败：{exc}")
    except OSError as exc:
        warnings.append(f"{path.name}: 文本读取失败：{exc}")
    return None


class DemoHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._in_title = False
        self.links: list[str] = []
        self.components: list[str] = []
        self.states: list[str] = ["default"]
        self.references: list[str] = []
        self.interactions: list[dict[str, str]] = []
        self._interaction_stack: list[tuple[str, int]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = {key.lower(): redact_text(value or "") for key, value in attrs}
        if tag == "title":
            self._in_title = True
        if tag == "a" and data.get("href"):
            target = data["href"]
            self.links.append(target)
            self.references.append(target)
        if tag == "link" and data.get("href"):
            self.references.append(data["href"])
        if tag in {"script", "img", "source"} and data.get("src"):
            self.references.append(data["src"])
        semantic = {
            "nav": "navigation",
            "form": "form",
            "button": "button",
            "input": "input",
            "textarea": "textarea",
            "select": "select",
            "dialog": "dialog",
            "aside": "sidebar",
            "table": "table",
            "ul": "list",
            "ol": "list",
            "canvas": "chart-or-canvas",
        }
        if tag in semantic:
            self.components.append(semantic[tag])
        if tag in {"a", "button", "input", "select", "textarea", "form"}:
            interaction = {
                "type": tag,
                "label": data.get("aria-label") or data.get("title") or data.get("placeholder") or data.get("name") or data.get("value") or "",
                "target": data.get("href") or data.get("action") or "",
                "method": data.get("method", "").upper(),
            }
            self.interactions.append(interaction)
            if tag != "input":
                self._interaction_stack.append((tag, len(self.interactions) - 1))
        tokens = " ".join([data.get("id", ""), data.get("class", ""), data.get("role", ""), data.get("data-state", "")]).lower()
        for state in ["empty", "loading", "success", "error", "retry", "unconfigured", "disabled", "selected", "expanded"]:
            if state in tokens:
                self.states.append(state)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        for index in range(len(self._interaction_stack) - 1, -1, -1):
            if self._interaction_stack[index][0] == tag:
                del self._interaction_stack[index]
                break

    def handle_data(self, data: str) -> None:
        data = redact_text(data)
        if self._in_title:
            self.title += data.strip()
        if self._interaction_stack and data.strip():
            interaction_index = self._interaction_stack[-1][1]
            if not self.interactions[interaction_index]["label"]:
                self.interactions[interaction_index]["label"] = " ".join(data.split())[:160]


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "page"


def suggested_route(source: str) -> str:
    stem = Path(source).stem.lower()
    if stem in {"index", "home", "homepage"}:
        return "/"
    return "/" + slugify(stem)


def page_id(source: str, digest: str) -> str:
    return f"page-{slugify(Path(source).stem)}-{digest[:8]}"


def classify_image_page(path: Path) -> bool:
    name = path.stem.lower()
    page_signal = re.search(r"(?:screen|page|wireframe|mockup|screenshot|prototype|首页|页面|界面|截图|线框)", name)
    return bool(page_signal) or path.stat().st_size >= 100 * 1024


def extract_fingerprint(texts: Iterable[str]) -> dict[str, list[str]]:
    joined = "\n".join(texts)
    return {
        "colors": unique((match.lower() for match in COLOR_RE.findall(joined)), 60),
        "fonts": unique(FONT_RE.findall(joined), 30),
        "fontSizes": unique(FONT_SIZE_RE.findall(joined), 40),
        "fontWeights": unique(FONT_WEIGHT_RE.findall(joined), 30),
        "lineHeights": unique(LINE_HEIGHT_RE.findall(joined), 30),
        "spacing": unique(SPACE_RE.findall(joined), 50),
        "radii": unique(RADIUS_RE.findall(joined), 30),
        "borders": unique(BORDER_RE.findall(joined), 30),
        "shadows": unique(SHADOW_RE.findall(joined), 30),
        "motion": unique(MOTION_RE.findall(joined), 30),
        "iconLanguage": unique(ICON_RE.findall(joined), 30),
        "componentStates": unique(STATE_RE.findall(joined), 30),
        "densitySignals": unique(DENSITY_RE.findall(joined), 30),
    }


def normalized_font_set(values: Iterable[str]) -> set[str]:
    result: set[str] = set()
    for value in values:
        for item in value.split(","):
            cleaned = item.strip().strip("`'\" ").lower()
            if cleaned:
                result.add(cleaned)
    return result


def similarity(left: set[str], right: set[str]) -> float | None:
    if not left or not right:
        return None
    return len(left & right) / len(left | right)


def compare_design(demo_fp: dict[str, list[str]], design_text: str | None) -> dict[str, Any]:
    if design_text is None:
        return {"comparison": "NOT_APPLICABLE", "confidence": "HIGH", "differences": []}
    design_fp = extract_fingerprint([design_text])
    weights = {
        "colors": 0.32,
        "fonts": 0.18,
        "fontSizes": 0.08,
        "fontWeights": 0.05,
        "lineHeights": 0.05,
        "spacing": 0.08,
        "radii": 0.06,
        "borders": 0.05,
        "shadows": 0.04,
        "motion": 0.03,
        "iconLanguage": 0.03,
        "componentStates": 0.03,
        "densitySignals": 0.03,
    }
    scores: list[tuple[str, float, float]] = []
    evidence_count = 0
    for key, weight in weights.items():
        left = normalized_font_set(demo_fp[key]) if key == "fonts" else {item.lower() for item in demo_fp[key]}
        right = normalized_font_set(design_fp[key]) if key == "fonts" else {item.lower() for item in design_fp[key]}
        dimension_score = similarity(left, right)
        if dimension_score is not None:
            scores.append((key, dimension_score, weight))
            evidence_count += min(len(left), len(right))
    if not scores or evidence_count < 3:
        return {
            "comparison": "UNKNOWN",
            "confidence": "LOW",
            "differences": ["静态材料中的共同设计 Token 证据不足，需由 02 人工比较。"],
        }
    total_weight = sum(item[2] for item in scores)
    score = sum(item[1] * item[2] for item in scores) / total_weight
    if score >= 0.5:
        classification = "COMPATIBLE"
    elif score >= 0.15:
        classification = "PARTIAL_DIFFERENCE"
    else:
        classification = "CONFLICT"
    labels = {
        "colors": "颜色",
        "fonts": "字体族",
        "fontSizes": "字阶",
        "fontWeights": "字重",
        "lineHeights": "行高",
        "spacing": "间距/内容宽度",
        "radii": "圆角",
        "borders": "边框",
        "shadows": "阴影",
        "motion": "动效",
        "iconLanguage": "图标语言",
        "componentStates": "组件状态",
        "densitySignals": "内容密度",
    }
    differences = [f"Demo 与 DESIGN.md 的{labels[key]}信号重合度较低。" for key, value, _ in scores if value < 0.5]
    return {
        "comparison": classification,
        "confidence": "HIGH" if evidence_count >= 6 else "MEDIUM",
        "similarity": round(score, 3),
        "dimensionSimilarity": {key: round(value, 3) for key, value, _ in scores},
        "differences": differences,
    }


def suspicious_design_files(root: Path) -> list[str]:
    candidates: list[Path] = []
    design_dir = root / "design-system"
    if design_dir.is_dir():
        candidates.extend(path for path in design_dir.iterdir() if path.is_file())
    candidates.extend(path for path in root.iterdir() if path.is_file())
    suspects = []
    for path in candidates:
        if path == design_dir / "DESIGN.md":
            continue
        lowered = path.name.lower()
        if lowered in {"design.md", "deisgn.md", "desgin.md", "design-system.md"}:
            suspects.append(relpath(root, path))
    return sorted(set(suspects))


def load_json(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def load_analysis(path_value: str | None) -> tuple[dict[str, Any], str | None]:
    if not path_value:
        return {}, None
    path = Path(path_value)
    if path.is_symlink() or not path.is_file():
        return {}, "视觉分析输入必须是普通 JSON 文件，不能是符号链接。"
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        return {}, f"无法读取视觉分析 JSON：{exc}"
    if re.search(r"(?i)(?:\bbearer\s+[a-z0-9._-]{8,}|\bsk-[a-z0-9_-]{8,}|\bapi[_-]?key\b\s*[:=]|\baccess[_-]?token\b\s*[:=]|\bcookie\b\s*[:=])", raw):
        return {}, "视觉分析 JSON 含疑似敏感模式；请脱敏后重试。"
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("pages", {}), dict):
        return {}, "视觉分析 JSON 必须是对象，且 pages 必须是以 demo 相对路径为键的对象。"
    return data, None


def safe_analysis_strings(value: Any, limit: int = 80) -> list[str]:
    if not isinstance(value, list):
        return []
    secret_like = re.compile(r"(?i)(?:\bbearer\b|\bapi[_-]?key\b|\baccess[_-]?token\b|\bcookie\b|\bsk-[a-z0-9_-]{8,})")
    return unique(
        (redact_text(str(item))[:200] for item in value if isinstance(item, (str, int, float)) and not secret_like.search(str(item))),
        limit,
    )


def apply_page_analysis(page: dict[str, Any], analysis: dict[str, Any] | None) -> None:
    if not isinstance(analysis, dict):
        return
    for key in ["name", "suggestedRoute", "confidence"]:
        value = analysis.get(key)
        if isinstance(value, str) and value.strip():
            page[key] = redact_text(value.strip())[:200]
    for key in ["components", "visibleStates"]:
        page[key] = unique(page.get(key, []) + safe_analysis_strings(analysis.get(key)))
    interactions = analysis.get("interactions")
    if isinstance(interactions, list):
        allowed = []
        for item in interactions:
            if not isinstance(item, dict):
                continue
            allowed.append(
                {
                    key: redact_text(str(item[key]))[:200]
                    for key in ["type", "label", "target", "result"]
                    if key in item and isinstance(item[key], (str, int, float))
                }
            )
        page["interactions"] = unique_dicts(page.get("interactions", []) + allowed)
    fingerprint = analysis.get("visualFingerprint")
    if isinstance(fingerprint, dict):
        page["visualFingerprint"] = {
            key: safe_analysis_strings(fingerprint.get(key), 60)
            for key in [
                "colors",
                "fonts",
                "fontSizes",
                "fontWeights",
                "lineHeights",
                "spacing",
                "radii",
                "borders",
                "shadows",
                "motion",
                "iconLanguage",
                "componentStates",
                "densitySignals",
            ]
        }


def image_dimensions(path: Path) -> tuple[int, int] | None:
    """Read dimensions without decoding pixels; evidence formats stay local and deterministic."""
    try:
        suffix = path.suffix.lower()
        if suffix == ".png":
            with path.open("rb") as stream:
                header = stream.read(24)
            if header.startswith(b"\x89PNG\r\n\x1a\n") and len(header) == 24:
                return struct.unpack(">II", header[16:24])
        if suffix == ".gif":
            with path.open("rb") as stream:
                header = stream.read(10)
            if header[:6] in {b"GIF87a", b"GIF89a"} and len(header) == 10:
                return struct.unpack("<HH", header[6:10])
        if suffix == ".svg":
            text = path.read_text(encoding="utf-8", errors="replace")[:8192]
            width = re.search(r"\bwidth=[\"'](\d+)(?:px)?[\"']", text, re.I)
            height = re.search(r"\bheight=[\"'](\d+)(?:px)?[\"']", text, re.I)
            if width and height:
                return int(width.group(1)), int(height.group(1))
            view_box = re.search(r"\bviewBox=[\"'][^\"']*?([\d.]+)\s+([\d.]+)[\"']", text, re.I)
            if view_box:
                return int(float(view_box.group(1))), int(float(view_box.group(2)))
    except (OSError, ValueError, struct.error):
        return None
    return None


def load_screenshot_comparisons(root: Path) -> tuple[list[dict[str, Any]], list[str]]:
    evidence_root = root / "test-results"
    if not evidence_root.is_dir():
        return [], []
    comparisons: list[dict[str, Any]] = []
    warnings: list[str] = []
    for record_path in sorted(evidence_root.rglob("demo-comparison.json")):
        if record_path.is_symlink():
            warnings.append(f"忽略符号链接截图对照记录：{relpath(root, record_path)}")
            continue
        try:
            data = json.loads(record_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            warnings.append(f"截图对照记录不可解析：{relpath(root, record_path)}")
            continue
        if not isinstance(data, dict) or data.get("schemaVersion") != "1.0" or not isinstance(data.get("comparisons"), list):
            warnings.append(f"截图对照记录 schema 无效：{relpath(root, record_path)}")
            continue
        for raw in data["comparisons"]:
            if not isinstance(raw, dict):
                continue
            viewport = str(raw.get("viewport", "")).lower().replace("×", "x").replace(" ", "")
            match = re.fullmatch(r"(\d{3,4})x(\d{3,4})", viewport)
            prototype_value, implementation_value = raw.get("prototype"), raw.get("implementation")
            if not match or not all(isinstance(value, str) and value for value in [prototype_value, implementation_value]):
                continue
            paths: list[Path] = []
            safe = True
            for value in [prototype_value, implementation_value]:
                relative = Path(value)
                raw_candidate = root / relative
                candidate = raw_candidate.resolve()
                if (
                    relative.is_absolute()
                    or ".." in relative.parts
                    or raw_candidate.is_symlink()
                    or not is_within(candidate, evidence_root.resolve())
                    or not candidate.is_file()
                ):
                    safe = False
                    break
                paths.append(candidate)
            expected = (int(match.group(1)), int(match.group(2)))
            dimensions = [image_dimensions(path) for path in paths] if safe else []
            valid_pair = safe and dimensions == [expected, expected]
            result = str(raw.get("result", "PENDING")).upper()
            comparisons.append(
                {
                    "page_id": str(raw.get("page_id", "")),
                    "viewport": viewport,
                    "prototype": str(prototype_value),
                    "implementation": str(implementation_value),
                    "result": result,
                    "differenceMetric": raw.get("differenceMetric"),
                    "record": relpath(root, record_path),
                    "dimensionsValid": valid_pair,
                    "verified": result == "PASS" and valid_pair,
                }
            )
    return comparisons, warnings


def planning_evidence(root: Path, pages: list[dict[str, Any]], mocks: list[dict[str, Any]]) -> dict[str, Any]:
    prd_text = (root / "prd.md").read_text(encoding="utf-8", errors="replace") if (root / "prd.md").is_file() else ""
    todo_text = (root / "TODO.md").read_text(encoding="utf-8", errors="replace") if (root / "TODO.md").is_file() else ""
    acceptance_texts: dict[str, str] = {}
    for bucket in ("active", "deferred"):
        for path in sorted((root / "changes" / bucket).glob("*/ExampleMapping.md")):
            acceptance_texts[relpath(root, path)] = path.read_text(encoding="utf-8", errors="replace")
    comparisons, evidence_warnings = load_screenshot_comparisons(root)
    page_progress = []
    for page in pages:
        route = page.get("suggestedRoute") or ""
        tokens = [page["page_id"], page["source"], Path(page["source"]).stem]
        if len(route) > 1:
            tokens.append(route)
        in_prd = any(token and token in prd_text for token in tokens)
        in_todo = any(token and token in todo_text for token in tokens)
        acceptance = [path for path, text in acceptance_texts.items() if any(token and token in text for token in tokens)]
        planning_blob = "\n".join([prd_text, todo_text] + [acceptance_texts[path] for path in acceptance])
        viewports = unique(re.findall(r"\b\d{3,4}\s*[x×]\s*\d{3,4}\b", planning_blob), 20)
        normalized_viewports = [viewport.lower().replace("×", "x").replace(" ", "") for viewport in viewports]
        page_comparisons = [item for item in comparisons if item["page_id"] == page["page_id"]]
        verified = [item for item in page_comparisons if item["verified"]]
        covered_viewports = [viewport for viewport in normalized_viewports if any(item["viewport"] == viewport for item in verified)]
        if verified and normalized_viewports and len(covered_viewports) == len(normalized_viewports):
            status = "SCREENSHOT_EVIDENCE"
        elif page_comparisons:
            status = "SCREENSHOT_PARTIAL"
        elif acceptance:
            status = "CONTRACTED"
        elif in_prd or in_todo:
            status = "PLANNED"
        else:
            status = "UNPLANNED"
        page_progress.append(
            {
                "page_id": page["page_id"],
                "status": status,
                "inRootPrd": in_prd,
                "inTodo": in_todo,
                "acceptanceFiles": acceptance,
                "requiredViewports": viewports,
                "screenshotComparisons": page_comparisons,
                "coveredViewports": covered_viewports,
            }
        )
    mapping_rows, invalid_rows = parse_api_mapping(prd_text)
    mapping_gaps = []
    for mock in mocks:
        fields = mock.get("fields", [])
        scoped_rows, page_ids = mapping_rows_for_mock(mock["path"], mapping_rows, pages)
        mapped_fields = {row["demoMockField"] for row in scoped_rows}
        matched = sorted(set(fields) & mapped_fields)
        missing = sorted(set(fields) - mapped_fields)
        mapping_gaps.append(
            {
                "mock": mock["path"],
                "pageIds": page_ids,
                "mappedFields": matched,
                "missingFields": missing,
                "mappingRows": scoped_rows,
                "invalidRows": invalid_rows,
            }
        )
    return {"pageProgress": page_progress, "apiMappingGaps": mapping_gaps, "evidenceWarnings": evidence_warnings}


def json_mock_summary(path: Path, text: str, warnings: list[str]) -> dict[str, Any]:
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        warnings.append(f"{path.name}: JSON 解析失败（line {exc.lineno}），仅作为资产记录。")
        return {"path": path.as_posix(), "topLevelType": "invalid", "fields": [], "recordCount": None}
    if isinstance(value, list):
        fields = unique(key for item in value[:20] if isinstance(item, dict) for key in item.keys())
        return {"path": path.as_posix(), "topLevelType": "array", "fields": fields, "recordCount": len(value)}
    if isinstance(value, dict):
        return {"path": path.as_posix(), "topLevelType": "object", "fields": unique(value.keys()), "recordCount": 1}
    return {"path": path.as_posix(), "topLevelType": type(value).__name__, "fields": [], "recordCount": 1}


def render_report(manifest: dict[str, Any]) -> str:
    def esc(value: Any) -> str:
        return html.escape(str(value), quote=True)

    change_rows = []
    for kind in ["ADDED", "MODIFIED", "REMOVED", "RENAMED"]:
        for item in manifest["changes"][kind]:
            path = item.get("path") or f"{item.get('from')} -> {item.get('to')}"
            change_rows.append(f"<tr><td><span class='badge'>{esc(kind)}</span></td><td>{esc(path)}</td></tr>")
    page_cards = []
    progress_by_page = {item["page_id"]: item for item in manifest.get("planning", {}).get("pageProgress", [])}
    for page in manifest["pages"]:
        states = ", ".join(page.get("visibleStates", [])) or "待 02 补齐"
        progress = progress_by_page.get(page["page_id"], {})
        viewports = ", ".join(progress.get("requiredViewports", [])) or "待 02 指定"
        source_href = page["source"][len("demo/") :] if page["source"].startswith("demo/") else "../" + page["source"]
        evidence_links = "、".join(
            "{result}：<a href='../{prototype}'>原型</a> / <a href='../{implementation}'>实现</a>"
            "（{viewport}，尺寸{dimensions}）".format(
                result=esc(item.get("result", "PENDING")),
                prototype=esc(item.get("prototype", "")),
                implementation=esc(item.get("implementation", "")),
                viewport=esc(item.get("viewport", "")),
                dimensions="已验证" if item.get("dimensionsValid") else "不匹配",
            )
            for item in progress.get("screenshotComparisons", [])
        ) or "尚无经 demo-comparison.json 声明的成对证据"
        page_cards.append(
            "<article><h3>{name}</h3><p><code>{pid}</code> · {route}</p>"
            "<p>来源：<a href='{source_href}'>{source}</a></p><p>可见状态：{states}</p>"
            "<p>复刻进度：<strong>{progress}</strong></p><p>固定 viewport：{viewports}</p><p>截图证据：{evidence_links}</p></article>".format(
                name=esc(page["name"]),
                pid=esc(page["page_id"]),
                route=esc(page.get("suggestedRoute") or "待规划"),
                source=esc(page["source"]),
                source_href=esc(source_href),
                states=esc(states),
                progress=esc(progress.get("status", "UNPLANNED")),
                viewports=esc(viewports),
                evidence_links=evidence_links,
            )
        )
    mock_rows = []
    gaps_by_mock = {item["mock"]: item for item in manifest.get("planning", {}).get("apiMappingGaps", [])}
    for mock in manifest["mocks"]:
        fields = ", ".join(mock.get("fields", [])) or "未静态识别"
        gaps = gaps_by_mock.get(mock["path"], {})
        gap_text = ", ".join(gaps.get("missingFields", [])) or "当前根 PRD 已出现全部静态字段（仍需 02 核对语义）"
        mock_rows.append(
            f"<tr><td>{esc(mock['path'])}</td><td>{esc(fields)}</td><td>{esc(gap_text)}</td></tr>"
        )
    design = manifest["designSystem"]
    differences = "".join(f"<li>{esc(item)}</li>" for item in design.get("differences", [])) or "<li>无显式差异或证据不足</li>"
    dimension_rows = "".join(
        f"<tr><td>{esc(key)}</td><td>{esc(value)}</td></tr>" for key, value in design.get("dimensionSimilarity", {}).items()
    ) or '<tr><td colspan="2">证据不足</td></tr>'
    warning_items = "".join(f"<li>{esc(item)}</li>" for item in manifest["warnings"] + manifest["blockingIssues"]) or "<li>无</li>"
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CodeNow Demo 差异报告</title><style>
:root{{--bg:#f6f7f9;--card:#fff;--text:#172033;--muted:#667085;--line:#dfe3ea;--brand:#2563eb;--warn:#b54708}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.55 system-ui,sans-serif}}
main{{max-width:1180px;margin:auto;padding:32px}}header,.grid,section{{margin-bottom:24px}}h1{{margin:0 0 6px;font-size:28px}}h2{{font-size:18px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}}article,section{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}}
table{{width:100%;border-collapse:collapse}}th,td{{padding:10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}code{{font-size:12px}}.badge{{color:var(--brand);font-weight:700}}.pending{{color:var(--warn)}}.muted{{color:var(--muted)}}
</style></head><body><main>
<header><h1>Demo 差异报告</h1><p class="muted">{esc(manifest['generatedAt'])} · {esc(manifest['mode'])} · {esc(manifest['status'])}</p></header>
<section><h2>变化</h2><table><thead><tr><th>类型</th><th>文件</th></tr></thead><tbody>{''.join(change_rows) or '<tr><td colspan="2">无变化</td></tr>'}</tbody></table></section>
<h2>页面级复刻进度</h2><div class="grid">{''.join(page_cards) or '<article>未识别页面</article>'}</div>
<section><h2>Mock / API 字段映射差距</h2><table><thead><tr><th>Mock</th><th>字段</th><th>差距</th></tr></thead><tbody>{''.join(mock_rows) or '<tr><td colspan="3">无 mock；由 02 确认数据策略</td></tr>'}</tbody></table></section>
<section><h2>设计 Token 比较</h2><p><strong>{esc(design.get('comparison'))}</strong> · 置信度 {esc(design.get('confidence'))}</p><ul>{differences}</ul><table><thead><tr><th>维度</th><th>相似度</th></tr></thead><tbody>{dimension_rows}</tbody></table></section>
<section><h2>警告与阻断</h2><ul>{warning_items}</ul></section>
</main></body></html>"""


def build_prepare_pack(manifest: dict[str, Any]) -> dict[str, Any]:
    """Return the compact, read-only Demo view consumed by 02 and its planners."""
    files = {
        item.get("path"): item
        for item in manifest.get("files", [])
        if isinstance(item, dict) and isinstance(item.get("path"), str)
    }
    pages = [page for page in manifest.get("pages", []) if isinstance(page, dict)]
    pages_by_parent: dict[str, list[dict[str, Any]]] = {}
    for page in pages:
        pages_by_parent.setdefault(str(Path(str(page.get("source", ""))).parent), []).append(page)
    paired_export_dirs = {
        parent
        for parent, members in pages_by_parent.items()
        if len(members) == 2
        and sum(str(item.get("source", "")).lower().endswith((".html", ".htm")) for item in members) == 1
        and sum(not str(item.get("source", "")).lower().endswith((".html", ".htm")) for item in members) == 1
    }

    grouped: dict[str, list[dict[str, Any]]] = {}
    for page in pages:
        if not isinstance(page, dict):
            continue
        parent = str(Path(str(page.get("source", ""))).parent)
        route = page.get("suggestedRoute")
        if parent in paired_export_dirs:
            key = f"paired-export:{parent}"
        else:
            key = f"route:{route}" if isinstance(route, str) and route else f"page:{page.get('page_id')}"
        grouped.setdefault(key, []).append(page)

    page_groups: list[dict[str, Any]] = []
    for members in grouped.values():
        members.sort(
            key=lambda item: (
                0 if str(item.get("source", "")).lower().endswith((".html", ".htm")) else 1,
                str(item.get("source", "")),
            )
        )
        canonical = members[0]
        canonical_route = canonical.get("suggestedRoute")
        if Path(str(canonical.get("source", ""))).stem.lower() in {"code", "prototype"}:
            canonical_route = next(
                (
                    item.get("suggestedRoute")
                    for item in members[1:]
                    if isinstance(item.get("suggestedRoute"), str) and item.get("suggestedRoute")
                ),
                canonical_route,
            )
        confidences = [str(item.get("confidence", "LOW")) for item in members]
        confidence = "HIGH" if "HIGH" in confidences else ("MEDIUM" if "MEDIUM" in confidences else "LOW")
        evidence = []
        for page in members:
            source = str(page.get("source", ""))
            record = files.get(source, {})
            reference_type = (
                "HTML"
                if source.lower().endswith((".html", ".htm"))
                else "IMAGE"
            )
            evidence.append(
                {
                    "page_id": page.get("page_id"),
                    "source": source,
                    "referenceType": reference_type,
                    "sha256": record.get("sha256"),
                }
            )
        page_groups.append(
            {
                "page_id": canonical.get("page_id"),
                "memberPageIds": sorted(
                    str(item.get("page_id")) for item in members if item.get("page_id")
                ),
                "route": canonical_route,
                "name": next(
                    (item.get("name") for item in members if item.get("name")),
                    Path(str(canonical.get("source", "page"))).stem,
                ),
                "evidence": evidence,
                "components": unique(
                    value
                    for item in members
                    for value in item.get("components", [])
                    if isinstance(value, str)
                ),
                "interactions": unique_dicts(
                    (
                        value
                        for item in members
                        for value in item.get("interactions", [])
                        if isinstance(value, dict)
                    ),
                    30,
                ),
                "visibleStates": unique(
                    value
                    for item in members
                    for value in item.get("visibleStates", [])
                    if isinstance(value, str)
                ),
                "mockSources": unique(
                    value
                    for item in members
                    for value in item.get("mockSources", [])
                    if isinstance(value, str)
                ),
                "confidence": confidence,
            }
        )

    design = manifest.get("designSystem", {})
    compact_design = {
        key: design.get(key)
        for key in ["status", "comparison", "confidence", "differences", "resolution"]
        if isinstance(design, dict) and design.get(key) not in (None, [], {})
    }
    compact_changes = {
        kind: [
            {
                key: item.get(key)
                for key in ["path", "from", "to", "kind", "page_id"]
                if isinstance(item, dict) and item.get(key) is not None
            }
            for item in manifest.get("changes", {}).get(kind, [])
            if isinstance(item, dict)
        ]
        for kind in ["ADDED", "MODIFIED", "REMOVED", "RENAMED"]
    }
    planning_value = manifest.get("planning", {})
    planning = planning_value if isinstance(planning_value, dict) else {}
    compact_planning = {
        "pageProgress": [
            {
                key: item.get(key)
                for key in [
                    "page_id",
                    "status",
                    "inRootPrd",
                    "inTodo",
                    "acceptanceFiles",
                    "requiredViewports",
                    "coveredViewports",
                ]
                if isinstance(item, dict) and item.get(key) not in (None, [], {})
            }
            for item in planning.get("pageProgress", [])
            if isinstance(item, dict)
        ],
        "apiMappingGaps": [
            {
                key: item.get(key)
                for key in ["mock", "pageIds", "mappedFields", "missingFields", "invalidRows"]
                if isinstance(item, dict) and item.get(key) not in (None, [], {})
            }
            for item in planning.get("apiMappingGaps", [])
            if isinstance(item, dict)
        ],
        "evidenceWarnings": planning.get("evidenceWarnings", []),
    }
    evidence_gaps = {
        "missingRoutes": [
            item.get("page_id")
            for item in page_groups
            if item.get("page_id") and not item.get("route")
        ],
        "missingComponents": [
            item.get("page_id")
            for item in page_groups
            if item.get("page_id") and not item.get("components")
        ],
        "missingVisibleStates": [
            item.get("page_id")
            for item in page_groups
            if item.get("page_id") and not item.get("visibleStates")
        ],
    }
    return {
        "schemaVersion": "1.0",
        "status": manifest.get("status"),
        "mode": manifest.get("mode"),
        "pageGroups": sorted(
            page_groups,
            key=lambda item: (str(item.get("route") or "~"), str(item.get("page_id") or "")),
        ),
        "mocks": [
            {
                key: mock.get(key)
                for key in ["path", "topLevelType", "fields", "recordCount"]
                if isinstance(mock, dict) and mock.get(key) is not None
            }
            for mock in manifest.get("mocks", [])
            if isinstance(mock, dict)
        ],
        "visualFingerprint": {
            key: value
            for key, value in manifest.get("visualFingerprint", {}).items()
            if value
        },
        "planning": compact_planning,
        "evidenceGaps": evidence_gaps,
        "designSystem": compact_design,
        "changes": compact_changes,
        "warnings": manifest.get("warnings", []),
        "blockingIssues": manifest.get("blockingIssues", []),
        "unknowns": manifest.get("unknowns", []),
    }


def scan(args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    root = Path(args.root).resolve()
    if args.ack_changes and args.no_write:
        return 2, {
            "status": "BLOCKED",
            "blockingIssues": ["--ack-changes 会推进变化基线，不能与 --no-write 同时使用。"],
        }
    demo = root / "demo"
    if not demo.exists():
        return 0, {"status": "ABSENT", "message": "demo/ 不存在；未创建目录或 manifest，调用方继续原流程。"}
    if demo.is_symlink() or not demo.is_dir():
        return 2, {"status": "BLOCKED", "blockingIssues": ["demo/ 必须是仓库根目录中的真实目录，不能是符号链接或普通文件。"]}
    if not is_within(demo.resolve(), root):
        return 2, {"status": "BLOCKED", "blockingIssues": ["demo/ 解析后逃逸仓库根目录。"]}

    output_arg = Path(args.output) if args.output else Path("demo") / MANIFEST_NAME
    output = output_arg if output_arg.is_absolute() else root / output_arg
    if ".." in output_arg.parts or not is_within(output.parent.resolve(), demo.resolve()):
        return 2, {"status": "BLOCKED", "blockingIssues": ["manifest 输出路径必须位于 demo/ 内。"]}
    if output.exists() and output.is_symlink():
        return 2, {"status": "BLOCKED", "blockingIssues": ["manifest 输出路径不能是符号链接。"], "message": "未写 manifest。"}
    report_path = demo / REPORT_NAME
    if args.report and report_path.exists() and report_path.is_symlink():
        return 2, {"status": "BLOCKED", "blockingIssues": ["可视化报告输出路径不能是符号链接。"], "message": "未写 manifest 或报告。"}
    previous = load_json(output) if output.exists() else None
    warnings: list[str] = []
    fatal: list[str] = []
    analysis_data, analysis_error = load_analysis(args.analysis_file)
    if analysis_error:
        return 2, {"status": "BLOCKED", "blockingIssues": [analysis_error], "message": "未写 manifest。"}
    scan_time = utc_now()
    paths: list[Path] = []
    for current, dirs, files in os.walk(demo, followlinks=False):
        current_path = Path(current)
        for name in list(dirs):
            candidate = current_path / name
            if candidate.is_symlink():
                fatal.append(f"拒绝符号链接目录：{relpath(root, candidate)}")
                dirs.remove(name)
        for name in files:
            candidate = current_path / name
            if candidate == output or candidate.name in {MANIFEST_NAME, REPORT_NAME}:
                continue
            if candidate.is_symlink():
                fatal.append(f"拒绝符号链接文件：{relpath(root, candidate)}")
                continue
            try:
                resolved = candidate.resolve(strict=True)
            except OSError as exc:
                fatal.append(f"无法解析文件 {relpath(root, candidate)}：{exc}")
                continue
            if not is_within(resolved, demo.resolve()):
                fatal.append(f"文件路径逃逸 demo/：{relpath(root, candidate)}")
                continue
            if candidate.is_file():
                paths.append(candidate)
    if fatal:
        return 2, {"status": "BLOCKED", "blockingIssues": sorted(fatal), "message": "未写 manifest；已保留上一版文件。"}
    if len(paths) > args.max_files:
        warnings.append(f"demo/ 包含 {len(paths)} 个文件，超过建议上限 {args.max_files}；已全部扫描，请确认材料范围。")

    files_out: list[dict[str, Any]] = []
    parsed_texts: list[str] = []
    text_by_path: dict[str, str] = {}
    for path in sorted(paths, key=lambda item: relpath(root, item)):
        kind = SUPPORTED.get(path.suffix.lower(), "asset")
        relative = relpath(root, path)
        record = {
            "path": relative,
            "kind": kind,
            "sha256": sha256(path),
            "size": path.stat().st_size,
            "lastScannedAt": scan_time,
        }
        files_out.append(record)
        if record["size"] > args.max_file_bytes:
            warnings.append(f"{relative}: 文件大小 {record['size']} bytes 超过建议上限 {args.max_file_bytes}。")
        is_textual = kind in {"html", "css", "javascript", "json", "text", "mock"} or path.suffix.lower() == ".svg"
        if is_textual:
            text = safe_read(path, args.max_text_bytes, warnings)
            if text is not None:
                text_by_path[relative] = text
                if kind in {"html", "css"} or path.suffix.lower() == ".svg":
                    parsed_texts.append(text)
                if SENSITIVE_RE.search(text):
                    warnings.append(f"{relative}: 检测到疑似敏感字段模式；manifest 未保存匹配原文。")
                if kind == "html" and REMOTE_RE.search(text):
                    warnings.append(f"{relative}: 包含远程资源引用；扫描未访问外网，开发前需规划本地化或允许的来源。")
                if kind == "html" and not re.search(r"(?i)<(?:html|body|main|section|div)\b", text):
                    warnings.append(f"{relative}: 未识别常见 HTML 页面结构，可能是片段或非法 HTML。")

    usable = [item for item in files_out if item["kind"] in {"html", "image"}]
    image_count = sum(item["kind"] == "image" for item in files_out)
    if image_count > args.max_images:
        warnings.append(f"demo/ 包含 {image_count} 张图片，超过建议上限 {args.max_images}；已全部记录，请缩小复刻范围或分批处理。")
    if not usable and previous is None:
        return 0, {"status": "EMPTY", "message": "demo/ 中没有可用 HTML 或图片；未写 manifest，调用方继续原流程。", "warnings": warnings}

    baseline_files = (previous or {}).get("changeBaselineFiles")
    if not isinstance(baseline_files, list):
        baseline_files = (previous or {}).get("files", [])
    change_baseline = {"files": baseline_files} if previous else None
    changes = calculate_changes(change_baseline, files_out)
    old_pages = {item.get("source"): item for item in (previous or {}).get("pages", []) if isinstance(item, dict)}
    rename_old_by_new = {item["to"]: item["from"] for item in changes["RENAMED"]}
    mock_paths = [
        item["path"]
        for item in files_out
        if item["kind"] in {"json", "mock"} or re.search(r"(?i)(mock|fixture|sample|demo-data)", item["path"])
    ]
    pages: list[dict[str, Any]] = []
    for item in files_out:
        source = item["path"]
        if item["kind"] == "html":
            parser = DemoHTMLParser()
            text = text_by_path.get(source, "")
            try:
                parser.feed(text)
            except Exception as exc:
                warnings.append(f"{source}: HTML 静态解析异常：{exc}")
            previous_source = source if source in old_pages else rename_old_by_new.get(source)
            old_page = old_pages.get(previous_source)
            stable_id = old_page.get("page_id") if old_page else page_id(source, item["sha256"])
            refs = [ref for ref in parser.references if not re.match(r"(?i)(?:https?:)?//|data:", ref)]
            matched_mocks = [mock for mock in mock_paths if Path(mock).name in " ".join(refs + [text])]
            pages.append(
                {
                    "page_id": stable_id,
                    "source": source,
                    "name": parser.title or Path(source).stem,
                    "suggestedRoute": suggested_route(source),
                    "links": unique(parser.links),
                    "components": unique(parser.components),
                    "interactions": unique_dicts(parser.interactions),
                    "visibleStates": unique(parser.states),
                    "mockSources": sorted(matched_mocks),
                    "confidence": "HIGH" if text else "LOW",
                }
            )
        elif item["kind"] == "image" and classify_image_page(root / source):
            previous_source = source if source in old_pages else rename_old_by_new.get(source)
            old_page = old_pages.get(previous_source)
            pages.append(
                {
                    "page_id": old_page.get("page_id") if old_page else page_id(source, item["sha256"]),
                    "source": source,
                    "name": Path(source).stem,
                    "suggestedRoute": None,
                    "links": [],
                    "components": [],
                    "interactions": [],
                    "visibleStates": [],
                    "mockSources": [],
                    "confidence": "LOW",
                }
            )

    analysis_pages = analysis_data.get("pages", {}) if isinstance(analysis_data, dict) else {}
    for page in pages:
        apply_page_analysis(page, analysis_pages.get(page["source"]))
    if any(page["source"].lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif")) and page["confidence"] == "LOW" for page in pages):
        warnings.append("图片页面尚未提供模型视觉分析；组件、交互、状态与视觉 Token 保持低置信度，01 应先用 view_image 分析并通过 --analysis-file 重扫。")

    page_by_source = {page["source"]: page for page in pages}
    for page in pages:
        transitions = []
        for href in page.get("links", []):
            if re.match(r"(?i)(?:https?:)?//|mailto:|tel:|javascript:|#", href):
                continue
            target = (Path(page["source"]).parent / href.split("#", 1)[0].split("?", 1)[0]).as_posix()
            target_page = page_by_source.get(target)
            if target_page:
                transitions.append(
                    {"href": href, "targetPageId": target_page["page_id"], "targetRoute": target_page.get("suggestedRoute")}
                )
        page["transitions"] = unique_dicts(transitions)

    mocks: list[dict[str, Any]] = []
    for mock in sorted(mock_paths):
        if mock.endswith(".json") and mock in text_by_path:
            summary = json_mock_summary(Path(mock), text_by_path[mock], warnings)
            summary["path"] = mock
            mocks.append(summary)
        else:
            text = text_by_path.get(mock, "")
            fields = unique(re.findall(r"(?m)(?:^|[{,]\s*)([A-Za-z_$][\w$-]*)\s*:", text), 80)
            mocks.append({"path": mock, "topLevelType": "static", "fields": fields, "recordCount": None})

    fingerprint = extract_fingerprint(parsed_texts)
    for page in pages:
        for key, values in page.get("visualFingerprint", {}).items():
            if key in fingerprint:
                fingerprint[key] = unique(fingerprint[key] + values, 60)
    interaction_count = sum(len(page.get("interactions", [])) for page in pages)
    component_count = sum(len(page.get("components", [])) for page in pages)
    fingerprint["densitySignals"] = unique(
        fingerprint.get("densitySignals", [])
        + [f"pages:{len(pages)}", f"components:{component_count}", f"interactions:{interaction_count}"]
    )
    standard_design = root / "design-system" / "DESIGN.md"
    suspects = suspicious_design_files(root)
    design_text = safe_read(standard_design, args.max_text_bytes, warnings) if standard_design.is_file() else None
    comparison = compare_design(fingerprint, design_text)
    demo_visual_hash = hash_json(fingerprint)
    demo_hash = hash_json(
        [{"path": item["path"], "sha256": item["sha256"]} for item in files_out if item["kind"] in {"html", "css", "image", "font"}]
    )
    design_hash = sha256(standard_design) if standard_design.is_file() else None
    design_status = "MISNAMED_BLOCKED" if suspects else ("PRESENT" if standard_design.is_file() else "MISSING")
    blocking: list[str] = []
    if suspects:
        blocking.append("发现疑似错名设计系统文件，必须先确认/更名，禁止生成第二份 DESIGN.md。")
    previous_resolution = ((previous or {}).get("designSystem") or {}).get("resolution")
    resolution: dict[str, Any] | None = None
    if isinstance(previous_resolution, dict):
        if (
            previous_resolution.get("demoHash") == demo_hash
            and previous_resolution.get("designHash") == design_hash
            and previous_resolution.get("choice") in {"KEEP_EXISTING", "ADOPT_DEMO", "LOCAL_THEME"}
        ):
            resolution = previous_resolution
    if args.design_resolution:
        if comparison["comparison"] != "CONFLICT":
            warnings.append("当前设计比较不是 CONFLICT，已忽略 --design-resolution。")
        else:
            note = (args.resolution_note or "用户已确认设计冲突裁决。")[:300]
            if re.search(r"(?i)(?:\bbearer\b|\bapi[_-]?key\b|\btoken\b|\bcookie\b|\bsk-[a-z0-9_-]{8,})", note):
                warnings.append("设计裁决说明包含疑似敏感模式，manifest 已使用脱敏默认说明。")
                note = "用户已确认设计冲突裁决（说明已脱敏）。"
            resolution = {
                "status": "RESOLVED",
                "choice": args.design_resolution,
                "demoHash": demo_hash,
                "designHash": design_hash,
                "resolvedAt": scan_time,
                "note": note,
            }
    if comparison["comparison"] == "CONFLICT" and resolution is None:
        blocking.append("Demo 与现有 DESIGN.md 存在风格冲突，必须由用户裁决。")

    for page in pages:
        for change in changes["MODIFIED"]:
            if change["path"] == page["source"]:
                change["page_id"] = page["page_id"]
        for change in changes["RENAMED"]:
            if change["to"] == page["source"]:
                change["page_id"] = page["page_id"]

    baseline_pages = (previous or {}).get("changeBaselinePages")
    if not isinstance(baseline_pages, list):
        baseline_pages = (previous or {}).get("pages", [])
    old_page_by_source = {item.get("source"): item for item in baseline_pages if isinstance(item, dict)}
    for change in changes["REMOVED"]:
        old_page = old_page_by_source.get(change["path"])
        if old_page and old_page.get("page_id"):
            change["page_id"] = old_page["page_id"]

    if any(item["kind"] == "html" for item in files_out):
        mode = "HIGH_FIDELITY_HTML"
    elif any(item["kind"] == "image" for item in files_out):
        mode = "IMAGE_REFERENCE"
    else:
        mode = (previous or {}).get("mode", "IMAGE_REFERENCE")
    assets = [item["path"] for item in files_out if item["path"] not in {page["source"] for page in pages}]
    planning = planning_evidence(root, pages, mocks)
    if args.ack_changes and not blocking:
        baseline_files = files_out
        baseline_pages = pages
        changes = {"ADDED": [], "MODIFIED": [], "REMOVED": [], "RENAMED": []}
    elif args.ack_changes:
        warnings.append("manifest 仍为 BLOCKED，已忽略 --ack-changes 并保留待同步变化。")
    manifest: dict[str, Any] = {
        "schemaVersion": SCHEMA_VERSION,
        "generatedAt": scan_time,
        "demoRoot": "demo",
        "status": "BLOCKED" if blocking else "READY",
        "mode": mode,
        "files": files_out,
        "changeBaselineFiles": baseline_files,
        "changeBaselinePages": baseline_pages,
        "pages": sorted(pages, key=lambda item: item["source"]),
        "assets": sorted(assets),
        "mocks": mocks,
        "planning": planning,
        "visualFingerprint": fingerprint,
        "designSystem": {
            "status": design_status,
            "path": "design-system/DESIGN.md" if standard_design.is_file() else None,
            "suspectedFiles": suspects,
            "demoVisualHash": demo_visual_hash,
            "demoHash": demo_hash,
            "designHash": design_hash,
            "resolution": resolution,
            **comparison,
        },
        "changes": changes,
        "warnings": sorted(set(warnings)),
        "blockingIssues": blocking,
        "unknowns": [
            "目标用户、核心痛点和产品范围不能仅由 Demo 静态材料可靠确定。",
            "未在 DOM 中出现的空/加载/错误/未配置状态仍需 01/02 确认。",
        ],
    }
    if not args.no_write:
        output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.report:
            report_path.write_text(render_report(manifest), encoding="utf-8")
    summary = {
        "status": manifest["status"],
        "manifest": None if args.no_write else relpath(root, output),
        "manifestTarget": relpath(root, output),
        "mode": mode,
        "fileCount": len(files_out),
        "pageCount": len(pages),
        "changes": {key: len(value) for key, value in changes.items()},
        "warnings": manifest["warnings"],
        "blockingIssues": blocking,
        "report": f"demo/{REPORT_NAME}" if args.report and not args.no_write else None,
    }
    if getattr(args, "prepare_pack", False):
        summary["preparePack"] = build_prepare_pack(manifest)
    return 3 if blocking else 0, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Repository root containing demo/.")
    parser.add_argument("--output", default=None, help="Optional manifest path inside demo/.")
    parser.add_argument("--max-text-bytes", type=int, default=TEXT_LIMIT_DEFAULT)
    parser.add_argument("--max-file-bytes", type=int, default=FILE_WARNING_DEFAULT)
    parser.add_argument("--max-files", type=int, default=500)
    parser.add_argument("--max-images", type=int, default=100)
    parser.add_argument("--no-write", action="store_true", help="Inspect without writing the manifest.")
    parser.add_argument("--report", action="store_true", help="Also write demo/CODENOW_DEMO_REPORT.html.")
    parser.add_argument(
        "--prepare-pack",
        action="store_true",
        help="Include a compact 02-ready Demo Pack in stdout without writing another file.",
    )
    parser.add_argument(
        "--ack-changes",
        action="store_true",
        help="Clear pending Demo changes only after 01/02 has successfully synchronized them.",
    )
    parser.add_argument(
        "--design-resolution",
        choices=["KEEP_EXISTING", "ADOPT_DEMO", "LOCAL_THEME"],
        default=None,
        help="Persist an explicit user decision for the current Demo/Design hashes.",
    )
    parser.add_argument("--resolution-note", default=None, help="Short user-confirmed rationale; do not include secrets.")
    parser.add_argument(
        "--analysis-file",
        default=None,
        help="Optional trusted JSON from model visual inspection; merged through a strict field allowlist and never copied verbatim.",
    )
    args = parser.parse_args()
    code, result = scan(args)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
