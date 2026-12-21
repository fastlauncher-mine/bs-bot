"""Create per-match frame folders from a local copy of the curated broadcast.

This does not download videos. The user must already have a local copy they are
authorized to process. Broadcast chapter markers are approximate; review output.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def seconds(value: str) -> int:
    parts = [int(part) for part in value.split(":")]
    if len(parts) != 3:
        raise ValueError(f"Expected HH:MM:SS timestamp, got {value!r}")
    hours, minutes, secs = parts
    return hours * 3600 + minutes * 60 + secs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path, help="Local authorized broadcast video")
    parser.add_argument("--catalog", type=Path, default=Path("data/match_catalog.json"))
    parser.add_argument("--every-seconds", type=float, default=2.0)
    parser.add_argument("--max-frames-per-match", type=int, default=120)
    parser.add_argument("--out", type=Path, default=Path("data/matches"))
    args = parser.parse_args()
    if not args.video.is_file():
        raise SystemExit(f"Video not found: {args.video}")
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    matches = sorted(catalog["matches"], key=lambda item: seconds(item["broadcast_start"]))
    sampler = Path("scripts/sample_video_frames.py")
    if not sampler.is_file():
        raise SystemExit(f"Sampler not found: {sampler}")

    for index, match in enumerate(matches):
        start = seconds(match["broadcast_start"])
        end = seconds(matches[index + 1]["broadcast_start"]) if index + 1 < len(matches) else None
        command = [
            sys.executable, str(sampler), str(args.video),
            "--out", str(args.out / match["id"]),
            "--start-seconds", str(start),
            "--every-seconds", str(args.every_seconds),
            "--max-frames", str(args.max_frames_per_match),
        ]
        if end is not None:
            command.extend(["--end-seconds", str(end)])
        print(f"\n[{match['id']}] {match['teams'][0]} vs {match['teams'][1]}")
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
