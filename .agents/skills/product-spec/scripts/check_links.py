#!/usr/bin/env python3
"""Check repository-local links and explicit paths in text configuration files."""

from __future__ import annotations

import argparse
import html
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote


SCANNED_SUFFIXES = {".md", ".toml", ".yaml"}
SKIPPED_DIRECTORIES = {".git", "node_modules", "__pycache__", ".venv", "venv"}
SKIPPED_ROOTS = {"output"}
MIGRATION_ROOT_FILES = {"TODO.md", "V3.md"}
MIGRATION_DIRECTORIES = {"旧版方案", "迁移档案"}
OPTIONAL_ARTIFACT_ROOTS = {"design-system", "demo", "prd", "test-results", "node_modules"}
FIXTURE_SUBPATH = ("skills", "product-spec", "tests", "fixtures")

MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]\n]*\]\((?P<target>[^)\n]+)\)")
AUTOLINK_RE = re.compile(r"<(?:(?:https?|mailto):)[^>]+>", re.IGNORECASE)
FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"(?P<ticks>`+)(?P<body>.*?)(?P=ticks)")
COMMAND_RE = re.compile(
    r"^\s*(?:\$\s*)?(?:python\d*|pytest|bash|sh|zsh|node|npm|npx|pnpm|yarn|"
    r"git|rg|grep|find|sed|awk|curl|make|just|cargo|go)\b"
)
BARE_PATH_RE = re.compile(
    r"(?<![\w:/])(?P<path>"
    r"(?:\.agents/[A-Za-z0-9_./\[\]{}<>*?\-]+|"
    r"(?:\.{1,2}/)?[A-Za-z0-9_.\[\]{}<>*?\-]+(?:/[A-Za-z0-9_.\[\]{}<>*?\-]+)+"
    r"\.(?:md|toml|yaml|yml|json|py|sh|ps1))"
    r")"
)
ATX_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(?P<text>.*?)(?:\s+#+\s*)?$")
SETEXT_RE = re.compile(r"^\s{0,3}(?:=+|-+)\s*$")
HTML_ANCHOR_RE = re.compile(
    r"<(?:a|[A-Za-z][\w:-]*)\b[^>]*\b(?:id|name)=[\"'](?P<id>[^\"']+)[\"']",
    re.IGNORECASE,
)
LINE_SUFFIX_RE = re.compile(r"^(?P<path>.+?):(?P<line>\d+)(?:-(?P<end>\d+))?$")
CONFIG_VALUE_RE = re.compile(
    r"^\s*(?:-\s+|[A-Za-z0-9_.-]+\s*[:=]\s*)[\"']?(?P<value>[^\"'#\s]+)[\"']?\s*$"
)


@dataclass(frozen=True)
class Reference:
    source: Path
    line: int
    raw_target: str
    markdown: bool


@dataclass(frozen=True)
class Defect:
    source: Path
    line: int
    target: str
    reason: str


def iter_source_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in SCANNED_SUFFIXES:
            continue
        relative_parts = path.relative_to(root).parts
        if any(part in SKIPPED_DIRECTORIES for part in relative_parts):
            continue
        if relative_parts and relative_parts[0] in SKIPPED_ROOTS:
            continue
        if relative_parts[:2] == ("changes", "archive"):
            continue
        if len(relative_parts) == 1 and relative_parts[0] in MIGRATION_ROOT_FILES:
            continue
        if len(relative_parts) >= 5 and relative_parts[1:5] == FIXTURE_SUBPATH:
            continue
        if any(part in MIGRATION_DIRECTORIES for part in relative_parts):
            continue
        yield path


def _mask_span(text: str, start: int, end: int) -> str:
    return text[:start] + (" " * (end - start)) + text[end:]


def _mask_non_path_content(line: str) -> str:
    masked = AUTOLINK_RE.sub(lambda match: " " * len(match.group(0)), line)
    offset = 0
    for match in list(INLINE_CODE_RE.finditer(masked)):
        body = match.group("body")
        if COMMAND_RE.match(body) or body.lstrip().startswith("-"):
            start, end = match.span()
            masked = _mask_span(masked, start + offset, end + offset)
    return masked


def _looks_like_placeholder_or_glob(target: str) -> bool:
    if any(character in target for character in ("<", ">", "{", "}", "[", "]", "*", "?")):
        return True
    if "..." in target or "…" in target or "${" in target:
        return True
    components = [part.lower() for part in target.replace("\\", "/").split("/")]
    if any(part in {"path", "to", "file", "example", "your-project", "repo"} for part in components):
        return True
    return any(re.search(r"(?:^|[-_.])(?:nnn|xxx)(?:$|[-_.])", part) for part in components)


def _is_external_or_ignored(target: str) -> bool:
    lowered = target.lower()
    if lowered.startswith(("http://", "https://", "mailto:", "data:", "javascript:")):
        return True
    if target.startswith(("#", "/")):
        return target.startswith("/")
    return _looks_like_placeholder_or_glob(target)


def extract_references(source: Path, root: Path) -> list[Reference]:
    references: list[Reference] = []
    in_fence = False
    text = source.read_text(encoding="utf-8")
    for line_number, original_line in enumerate(text.splitlines(), 1):
        if FENCE_RE.match(original_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        line = _mask_non_path_content(original_line)
        markdown_spans: list[tuple[int, int]] = []
        for match in MARKDOWN_LINK_RE.finditer(line):
            markdown_spans.append(match.span())
            target = match.group("target").strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            # Markdown permits an optional quoted title after the destination.
            target = re.split(r"\s+[\"']", target, maxsplit=1)[0]
            if not _is_external_or_ignored(target):
                references.append(Reference(source, line_number, target, True))

        bare_line = line
        for start, end in reversed(markdown_spans):
            bare_line = _mask_span(bare_line, start, end)

        # A .agents/ prefix is unambiguously repository-local even in ordinary
        # prose. Other bare paths are only explicit enough inside inline code;
        # this avoids treating slash-separated state names as directories.
        prose_line = bare_line
        for match in reversed(list(INLINE_CODE_RE.finditer(prose_line))):
            prose_line = _mask_span(prose_line, *match.span())
        candidate_segments = [
            (match.group(0), False)
            for match in re.finditer(r"\.agents/[A-Za-z0-9_./{}<>*?\-]+", prose_line)
        ]
        candidate_segments.extend(
            (match.group("body"), True) for match in INLINE_CODE_RE.finditer(bare_line)
        )
        if source.suffix.lower() in {".toml", ".yaml"}:
            config_match = CONFIG_VALUE_RE.match(bare_line)
            if config_match:
                candidate_segments.append((config_match.group("value"), False))
        for segment, is_code in candidate_segments:
            if is_code and (COMMAND_RE.match(segment) or segment.lstrip().startswith("-")):
                continue
            for match in BARE_PATH_RE.finditer(segment):
                target = match.group("path").rstrip(".,;:!，。；：！）]")
                if not _is_external_or_ignored(target):
                    references.append(Reference(source, line_number, target, False))
    return references


def github_slug(heading: str) -> str:
    heading = html.unescape(heading)
    heading = re.sub(r"<[^>]+>", "", heading)
    heading = re.sub(r"!?(?:\[([^]]*)\])\([^)]*\)", r"\1", heading)
    heading = heading.replace("`", "").strip().lower()
    chars: list[str] = []
    for character in heading:
        category = unicodedata.category(character)
        if character.isspace():
            chars.append("-")
        elif category[0] in {"L", "N", "M"} or character in {"-", "_"}:
            chars.append(character)
    return "".join(chars)


def markdown_anchors(path: Path) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    previous_line = ""
    in_fence = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            previous_line = ""
            continue
        if in_fence:
            continue
        for match in HTML_ANCHOR_RE.finditer(line):
            anchors.add(unquote(match.group("id")))
        match = ATX_HEADING_RE.match(line)
        heading = match.group("text") if match else None
        if heading is None and previous_line.strip() and SETEXT_RE.match(line):
            heading = previous_line.strip()
        if heading is not None:
            base = github_slug(heading)
            duplicate = counts.get(base, 0)
            anchors.add(base if duplicate == 0 else f"{base}-{duplicate}")
            counts[base] = duplicate + 1
        previous_line = line
    return anchors


def _split_target(raw_target: str) -> tuple[str, str]:
    path, separator, fragment = raw_target.partition("#")
    return unquote(path), unquote(fragment if separator else "")


def _strip_line_suffix(path_text: str) -> str:
    match = LINE_SUFFIX_RE.match(path_text)
    return match.group("path") if match else path_text


def _is_optional_artifact_target(path_text: str) -> bool:
    parts = path_text.replace("\\", "/").split("/")
    while parts and parts[0] in {"", ".", ".."}:
        parts.pop(0)
    return bool(parts and parts[0] in OPTIONAL_ARTIFACT_ROOTS)


def resolve_reference(reference: Reference, root: Path) -> Defect | None:
    path_text, anchor = _split_target(reference.raw_target)
    path_text = _strip_line_suffix(path_text)
    if not path_text and anchor:
        target = reference.source
    elif reference.markdown:
        target = reference.source.parent / path_text
    else:
        repository_target = root / path_text.removeprefix("./")
        source_relative_target = reference.source.parent / path_text
        target = repository_target if repository_target.exists() else source_relative_target
    target = target.resolve(strict=False)

    try:
        target.relative_to(root)
    except ValueError:
        return Defect(reference.source, reference.line, reference.raw_target, "target escapes repository")

    if not target.exists() and _is_optional_artifact_target(path_text):
        return None
    if not target.exists():
        return Defect(reference.source, reference.line, reference.raw_target, "target does not exist")
    if anchor:
        if not target.is_file() or target.suffix.lower() != ".md":
            return Defect(reference.source, reference.line, reference.raw_target, "anchor target is not Markdown")
        anchors = markdown_anchors(target)
        if anchor not in anchors:
            return Defect(reference.source, reference.line, reference.raw_target, f"Markdown anchor #{anchor} does not exist")
    return None


def check_repository(root: Path) -> list[Defect]:
    root = root.resolve()
    defects: list[Defect] = []
    for source in iter_source_files(root):
        for reference in extract_references(source, root):
            defect = resolve_reference(reference, root)
            if defect is not None:
                defects.append(defect)
    return defects


def default_repository_root() -> Path:
    return Path(__file__).resolve().parents[4]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=default_repository_root())
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f"repository root is not a directory: {root}")

    defects = check_repository(root)
    for defect in defects:
        source = defect.source.relative_to(root)
        print(f"{source}:{defect.line}: {defect.reason}: {defect.target}")
    if defects:
        print(f"broken repository references: {len(defects)}", file=sys.stderr)
        return 1
    print(f"repository references OK: {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
