"""Extract review frames from a locally available match video.

The script intentionally accepts a local file, not a YouTube URL. Obtain videos
through creator permission or an authorized download/export method, and respect
YouTube's terms and copyright. No DRM or access controls are bypassed.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path, help="Local MP4/MKV file you may use")
    parser.add_argument("--out", type=Path, default=Path("data/review_frames"))
    parser.add_argument("--every-seconds", type=float, default=1.0)
    parser.add_argument("--max-frames", type=int, default=300)
    args = parser.parse_args()
    if args.every_seconds <= 0 or args.max_frames < 1:
        parser.error("--every-seconds must be positive and --max-frames >= 1")
    try:
        import cv2
    except ImportError as exc:
        raise SystemExit("Install optional vision dependencies: pip install -e '.[vision]'") from exc
    if not args.video.is_file():
        raise SystemExit(f"Video not found: {args.video}")

    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened():
        raise SystemExit(f"Could not open video: {args.video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = frame_count / fps if frame_count else 0.0
    step = max(1, round(fps * args.every_seconds))
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = args.out / "manifest.jsonl"
    saved = 0
    frame_index = 0
    with manifest.open("w", encoding="utf-8") as handle:
        while saved < args.max_frames:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_index % step == 0:
                name = f"frame_{saved:06d}_t{frame_index / fps:.2f}.jpg"
                path = args.out / name
                if not cv2.imwrite(str(path), frame):
                    raise SystemExit(f"Could not write frame: {path}")
                handle.write(json.dumps({
                    "frame": name,
                    "source_video": args.video.name,
                    "timestamp_seconds": round(frame_index / fps, 3),
                    "label": None,
                }, ensure_ascii=False) + "\n")
                saved += 1
            frame_index += 1
    cap.release()
    print(json.dumps({
        "frames_saved": saved,
        "fps": fps,
        "duration_seconds": round(duration, 2),
        "manifest": str(manifest),
        "next_step": "Review frames and create annotations.jsonl using the schema in data/README.md",
    }, indent=2))


if __name__ == "__main__":
    main()
