"""Batch-sample locally available, authorized tournament VOD files.

Expected filenames are <source-id>.mp4/.mkv/.mov/.webm. This script does
not download from YouTube. Source VODs may contain multiple matches; sampled
frames are not assigned a match_id until a human verifies the segment.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


EXTENSIONS = (".mp4", ".mkv", ".mov", ".webm")


def find_video(video_dir: Path, source_id: str) -> Path | None:
    for extension in EXTENSIONS:
        candidate = video_dir / f"{source_id}{extension}"
        if candidate.is_file():
            return candidate
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-dir", type=Path, default=Path("data/raw_vods"))
    parser.add_argument("--catalog", type=Path, default=Path("data/official_vods_2026.json"))
    parser.add_argument("--out", type=Path, default=Path("data/video_frames"))
    parser.add_argument("--every-seconds", type=float, default=2.0)
    parser.add_argument("--max-frames-per-video", type=int, default=600)
    parser.add_argument("--strict", action="store_true", help="fail if any VOD file is missing")
    args = parser.parse_args()
    if args.every_seconds <= 0 or args.max_frames_per_video < 1:
        parser.error("sampling interval and max frames must be positive")
    if not args.catalog.is_file():
        raise SystemExit(f"VOD catalog not found: {args.catalog}")
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    sampler = Path("scripts/sample_video_frames.py")
    if not sampler.is_file():
        raise SystemExit(f"Frame sampler not found: {sampler}")

    processed: list[dict] = []
    missing: list[str] = []
    for source in catalog.get("sources", []):
        source_id = source["id"]
        video = find_video(args.video_dir, source_id)
        if video is None:
            missing.append(source_id)
            continue
        output_dir = args.out / source_id
        command = [
            sys.executable, str(sampler), str(video),
            "--out", str(output_dir),
            "--every-seconds", str(args.every_seconds),
            "--max-frames", str(args.max_frames_per_video),
        ]
        subprocess.run(command, check=True)
        manifest_path = output_dir / "manifest.jsonl"
        enriched_path = output_dir / "source_manifest.jsonl"
        with manifest_path.open(encoding="utf-8") as source_handle, enriched_path.open(
            "w", encoding="utf-8"
        ) as enriched_handle:
            for line in source_handle:
                if not line.strip():
                    continue
                frame = json.loads(line)
                frame.update({
                    "source_id": source_id,
                    "source_event": source.get("event"),
                    "source_url": source.get("url"),
                    "match_id": None,
                    "match_assignment_status": "needs_human_segment_review",
                })
                enriched_handle.write(json.dumps(frame, ensure_ascii=False) + "\\n")
        processed.append({
            "source_id": source_id,
            "video_file": video.name,
            "manifest": str(enriched_path),
        })

    report = {
        "video_sources_in_catalog": len(catalog.get("sources", [])),
        "processed_videos": len(processed),
        "missing_local_videos": len(missing),
        "processed": processed,
        "missing_source_ids": missing,
        "warning": "Frames from tournament broadcasts are not match-labeled or training examples until reviewed.",
    }
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "batch_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.strict and missing:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
