"""Audit a Brawl Stars match annotation dataset before training.

Expected JSONL fields are documented in data/README.md. This tool never
pretends catalog entries or unreviewed video frames are training examples.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

ACTIONS = {"HOLD", "APPROACH", "RETREAT", "STRAFE", "ATTACK", "SUPER"}
REQUIRED = {
    "health", "enemy_health", "distance", "ammo", "super_charge",
    "in_danger", "obstacle_near", "action",
}


def audit(path: Path, target_min: int = 3000, target_max: int = 6000) -> dict:
    if target_min < 1 or target_max < target_min:
        raise ValueError("invalid target range")
    actions: Counter[str] = Counter()
    matches: set[str] = set()
    seen: set[tuple[str, str]] = set()
    errors: list[str] = []
    warnings: list[str] = []
    rows = 0
    with path.open(encoding="utf-8") as handle:
        for line_no, raw in enumerate(handle, 1):
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            try:
                item = json.loads(raw)
                if not isinstance(item, dict):
                    raise ValueError("row must be a JSON object")
                missing = REQUIRED - item.keys()
                if missing:
                    raise ValueError(f"missing fields: {', '.join(sorted(missing))}")
                action = str(item["action"]).upper()
                if action not in ACTIONS:
                    raise ValueError(f"unknown action {action!r}")
                for key in ("health", "enemy_health", "super_charge"):
                    value = int(item[key])
                    if not 0 <= value <= 100:
                        raise ValueError(f"{key} must be 0..100")
                if not 0 <= int(item["ammo"]) <= 3:
                    raise ValueError("ammo must be 0..3")
                if int(item["distance"]) < 0:
                    raise ValueError("distance must be >= 0")
                if not isinstance(item["in_danger"], bool) or not isinstance(item["obstacle_near"], bool):
                    raise ValueError("in_danger and obstacle_near must be booleans")
                match_id = str(item.get("match_id", "")).strip()
                stamp = str(item.get("timestamp_seconds", item.get("frame", ""))).strip()
                if not match_id:
                    warnings.append(f"line {line_no}: missing match_id; cannot prevent match leakage")
                else:
                    matches.add(match_id)
                    if stamp:
                        identity = (match_id, stamp)
                        if identity in seen:
                            raise ValueError(f"duplicate match_id/timestamp-or-frame: {identity}")
                        seen.add(identity)
                actions[action] += 1
                rows += 1
            except (ValueError, TypeError, json.JSONDecodeError) as exc:
                errors.append(f"line {line_no}: {exc}")

    coverage = len(matches)
    return {
        "annotation_rows": rows,
        "unique_matches": coverage,
        "target_matches": {"minimum": target_min, "stretch": target_max},
        "remaining_to_minimum": max(0, target_min - coverage),
        "remaining_to_stretch": max(0, target_max - coverage),
        "action_counts": dict(sorted(actions.items())),
        "actions_missing": sorted(ACTIONS - actions.keys()),
        "errors": errors,
        "warnings": warnings,
        "ready_for_training": rows > 0 and not errors and coverage > 0,
        "note": "Unique match count uses labeled rows only; catalog entries and raw frames are not counted.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/annotations.jsonl"))
    parser.add_argument("--target-min", type=int, default=3000)
    parser.add_argument("--target-max", type=int, default=6000)
    parser.add_argument("--strict", action="store_true", help="fail if any row lacks match_id")
    args = parser.parse_args()
    if not args.data.is_file():
        raise SystemExit(f"Annotation file not found: {args.data}")
    report = audit(args.data, args.target_min, args.target_max)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["errors"] or not report["ready_for_training"] or (args.strict and report["warnings"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
