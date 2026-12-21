"""Validate the curated 100-match results catalog; this does not validate footage."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def validate(path: Path, expected: int = 100) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    matches = data.get("matches")
    errors: list[str] = []
    ids: set[str] = set()
    keys: set[tuple[str, str, str, str]] = set()
    if not isinstance(matches, list):
        return {"valid": False, "errors": ["matches must be a list"], "count": 0}
    for index, item in enumerate(matches, 1):
        for field in (
            "id", "match_id", "date", "event", "team_a", "team_b", "score", "result_source"
        ):
            if not item.get(field):
                errors.append(f"match {index}: missing {field}")
        match_id = item.get("match_id")
        if match_id in ids:
            errors.append(f"match {index}: duplicate match_id {match_id}")
        ids.add(match_id)
        key = (
            item.get("date", ""),
            item.get("event", ""),
            item.get("team_a", ""),
            item.get("team_b", ""),
        )
        if key in keys:
            errors.append(f"match {index}: duplicate matchup {key}")
        keys.add(key)
        if item.get("team_a") == item.get("team_b"):
            errors.append(f"match {index}: team_a equals team_b")
        if item.get("video_status") == "vod_linked_full_broadcast_or_match" and not item.get("vod_url"):
            errors.append(f"match {index}: VOD status set but URL missing")
    return {
        "valid": not errors and len(matches) == expected,
        "catalog_matches": len(matches),
        "expected_matches": expected,
        "matches_with_direct_vod_links": sum(bool(item.get("vod_url")) for item in matches),
        "matches_without_direct_vod_links": sum(not bool(item.get("vod_url")) for item in matches),
        "unique_events": len({item.get("event") for item in matches}),
        "errors": errors,
        "warning": "A valid results catalog is not a processed video dataset or trained policy.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path("data/match_catalog_100.json"))
    parser.add_argument("--expected", type=int, default=100)
    args = parser.parse_args()
    report = validate(args.catalog, args.expected)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["valid"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
