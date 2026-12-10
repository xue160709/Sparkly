#!/usr/bin/env python3
"""Validate the frozen structure of a DESIGN_DIALOGUE Exploration Brief."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

STOP_REASONS = {
    "DOMINANT_SOLUTION",
    "DECISION_READY",
    "SATURATED",
    "BUDGET_EXHAUSTED",
    "BLOCKED_BY_EVIDENCE",
    "NO_VIABLE_OPTION",
}
REQUIRED = {
    "kind", "change_id", "change_revision", "candidate_id", "goal", "sources",
    "hard_boundaries", "orthogonal_constraint", "evidence_rules", "peers",
    "eval", "escalation_stop", "completion_stop", "report",
}
EVAL_REQUIRED = {
    "deliverable_contract", "fork_point_format", "evidence_rules",
    "completion_conditions",
}


class BriefError(RuntimeError):
    pass


def load_brief(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        value = json.loads(text)
    else:
        try:
            import yaml  # type: ignore
        except ImportError as exc:
            raise BriefError("YAML validation needs PyYAML; use JSON or install PyYAML") from exc
        value = yaml.safe_load(text)
    if not isinstance(value, dict):
        raise BriefError("brief root must be an object")
    return value


def strings(value: Any, label: str, *, nonempty: bool = True) -> list[str]:
    if not isinstance(value, list) or (nonempty and not value):
        raise BriefError(f"{label} must be {'a non-empty ' if nonempty else 'an '}array")
    if any(not isinstance(item, str) or not item.strip() for item in value):
        raise BriefError(f"{label} must contain non-empty strings")
    return value


def validate(data: dict[str, Any]) -> None:
    missing = sorted(REQUIRED - data.keys())
    if missing:
        raise BriefError("missing fields: " + ", ".join(missing))
    if data["kind"] != "exploration":
        raise BriefError("kind must be exploration")
    for key in ("change_id", "candidate_id", "goal", "orthogonal_constraint", "evidence_rules"):
        if not isinstance(data[key], str) or not data[key].strip():
            raise BriefError(f"{key} must be a non-empty string")
    if not isinstance(data["change_revision"], int) or data["change_revision"] < 1:
        raise BriefError("change_revision must be a positive integer")
    for key in ("sources", "hard_boundaries", "escalation_stop", "completion_stop", "report"):
        strings(data[key], key)
    peers = data["peers"]
    if not isinstance(peers, list):
        raise BriefError("peers must be an array")
    seen: set[str] = set()
    for index, peer in enumerate(peers):
        if not isinstance(peer, dict) or set(peer) != {"candidate_id", "exchange"}:
            raise BriefError(f"peers[{index}] must contain candidate_id and exchange")
        peer_id = peer["candidate_id"]
        if not isinstance(peer_id, str) or not peer_id.strip() or peer_id in seen:
            raise BriefError(f"peers[{index}].candidate_id must be unique and non-empty")
        seen.add(peer_id)
        strings(peer["exchange"], f"peers[{index}].exchange")
    evaluation = data["eval"]
    if not isinstance(evaluation, dict) or set(evaluation) != EVAL_REQUIRED:
        raise BriefError("eval must contain exactly: " + ", ".join(sorted(EVAL_REQUIRED)))
    for key in ("deliverable_contract", "evidence_rules", "completion_conditions"):
        strings(evaluation[key], f"eval.{key}")
    if not isinstance(evaluation["fork_point_format"], str) or not evaluation["fork_point_format"].strip():
        raise BriefError("eval.fork_point_format must be a non-empty string")
    if not re.search(r"stop_reason", " ".join(data["report"]), re.I):
        raise BriefError("report must include stop_reason")


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("validate-brief")
    check.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        data = load_brief(args.path)
        validate(data)
    except (OSError, json.JSONDecodeError, BriefError) as exc:
        print(json.dumps({"structure_ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps({"structure_ok": True, "allowed_stop_reasons": sorted(STOP_REASONS)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
