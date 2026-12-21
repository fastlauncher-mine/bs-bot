# Brawl Stars competitive video dataset

## First milestone: 100 completed match series

- `match_catalog_100.json` contains 100 distinct completed competitive series from the 2026 results listing.
- `official_vods_2026.json` contains 18 public broadcast references (official Brawl Stars Esports and match VODs).
- `validate_match_catalog.py` checks the results catalog's IDs, row count and duplicate matchups.

Validate it:

```bash
python scripts/validate_match_catalog.py
```

**Important:** match results and video URLs are catalog metadata, not visual training data. A series only becomes a training example after its footage has been reviewed, sampled, assigned a stable `match_id`, and labeled. The listed VODs may be long tournament broadcasts containing several matches; their match boundaries need verification. Some catalog rows have no direct VOD URL yet.

## Video preparation

For each source video that you are authorized to process, use a local media file:

```bash
pip install -e ".[vision,dev]"
python scripts/sample_video_frames.py path/to/authorized_broadcast.mp4 --every-seconds 1 --max-frames 500
```

The script saves JPEG frames and a JSONL manifest. Then manually review frames and create `data/annotations.jsonl`. A YouTube match video does not expose exact controller inputs or all hidden game state, so labels are human-reviewed estimates rather than ground-truth button telemetry.

## Provenance and reuse

The result listing says its match data is sourced from Liquipedia and licensed CC BY-SA 3.0. Preserve attribution and share-alike terms for those result fields. Video rights are separate: only process broadcasts you own, have permission to use, or are otherwise authorized to process. No DRM or access controls should be bypassed.

The catalog was assembled from public match results and official/linked video references. It does not claim that any video has already been downloaded, watched frame-by-frame, or used to train the policy.
