# Brawl Stars competitive match corpus

## First milestone: 100 completed match series

- `match_catalog_100.json` contains 100 distinct completed competitive series from the 2026 results listing.
- `official_vods_2026.json` contains 18 public broadcast references (official Brawl Stars Esports and event-linked VODs).
- `scripts/validate_match_catalog.py` checks IDs, row count and duplicate matchups.
- `scripts/batch_sample_vods.py` samples locally available authorized broadcast files in one batch.

Validate the results catalog:

```bash
python scripts/validate_match_catalog.py
```

**Important:** match results and video URLs are catalog metadata, not visual training data. A series only becomes a training example after its footage has been reviewed, sampled, assigned a stable `match_id`, and labeled. VOD links may point to a full tournament broadcast containing several series; the match boundaries must be verified manually. The results site says 117 results were listed in the previous six months, with 22 linked to VODs. This project’s 100 rows are a selected results subset, not 100 processed videos.

## Batch video preparation

Place authorized local copies in `data/raw_vods/` with the source IDs from `official_vods_2026.json` as filenames, for example `wf26-d1.mp4` or `lcq26-d2.mkv`. Then run:

```bash
pip install -e ".[vision,dev]"
python scripts/batch_sample_vods.py --every-seconds 2 --max-frames-per-video 600
```

This saves frames and enriched manifests under `data/video_frames/<source-id>/`. The manifest deliberately leaves `match_id` empty until a human verifies which series a frame belongs to.

For an individual authorized match clip:

```bash
python scripts/sample_video_frames.py path/to/authorized_match.mp4 --every-seconds 1 --max-frames 500
```

## Annotation and training

Review frames and create `data/annotations.jsonl`, one object per labeled moment. Each row needs a stable `match_id` (use IDs from the 100-match catalog), timestamp/frame, and these fields: `health`, `enemy_health`, `distance`, `ammo`, `super_charge`, `in_danger`, `obstacle_near`, `action`.

```bash
python scripts/audit_annotations.py --data data/annotations.jsonl --strict
python scripts/train_from_annotations.py --data data/annotations.jsonl
```

Video does not reveal exact controller inputs or all hidden game state, so labels are human-reviewed estimates rather than ground-truth button telemetry. Split validation by entire match, not neighboring frames.

## Provenance and reuse

The result listing attributes its match data to Liquipedia and says that the data is licensed CC BY-SA 3.0. Preserve attribution and share-alike terms for those result fields. Video rights are separate: only process broadcasts you own, have permission to use, or are otherwise authorized to process. No DRM or access controls should be bypassed.

The catalog was assembled from public match results and broadcast references. It does not claim that any video has already been downloaded, viewed frame-by-frame, or used to train the policy.
