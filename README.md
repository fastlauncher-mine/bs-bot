# Brawl AI — bs-bot

Research prototype for a Brawl Stars tactical AI. It currently has a synthetic Q-learning environment and a video-review pipeline for human-labeled match examples.

## First milestone: 100 competitive series\n\nCheck the researched results catalog with `python scripts/validate_match_catalog.py`. The catalog includes public result metadata and some linked VODs; it is **not** 100 trained matches. See `data/README.md` for provenance and the video-review workflow.\n\n## Learn from match videos
Use only videos you own, have permission to use, or are otherwise authorized to process. Respect platform terms and copyright; no automated scraping or DRM bypass is included.

1. Install: `pip install -e ".[vision,dev]"`
2. Sample a locally available authorized match: `python scripts/sample_video_frames.py path/to/match.mp4 --every-seconds 1`
3. Review frames and create `data/annotations.jsonl` using the schema in `data/README.md`.
4. Train: `python scripts/train_from_annotations.py --data data/annotations.jsonl`
5. The imitation model is saved as `models/youtube_imitation_qtable.json`.

A match video does not expose exact controller inputs or all hidden game state. Labels are human-reviewed estimates; this is behavior cloning from state/action labels, not raw-pixel end-to-end training. Split validation by whole match/video, not neighboring frames.

## Synthetic simulator
`python scripts/train_and_evaluate.py --episodes 30000 --eval-episodes 500`

Metrics from the synthetic simulator do not predict real Brawl Stars win rate.

## Structure
- `src/bsbot/`: Q-learning, observation, tactical policy and simulator.
- `scripts/sample_video_frames.py`: sample frames from an authorized local video.
- `scripts/train_from_annotations.py`: behavior-cloning trainer.
- `scripts/audit_annotations.py`: validates reviewed labels; first milestone is 100 labeled matches, later target 3k–6k.
- `scripts/validate_match_catalog.py`: checks the 100-result catalog.
- `data/match_catalog_100.json`: 100 competitive series results (metadata only).
- `data/official_vods_2026.json`: 18 public broadcast references (not downloaded or processed).
- `data/DATASET_SCALE.md`: collection targets and data-quality rules.
- `data/README.md`: annotation schema and responsible dataset workflow.
- `android/`: early Android starter; not a complete autonomous player.

## Android
Android 10+ is the declared minimum target. Actual support on Android 10–17 requires device testing. Do not use automation in public matches where it violates game rules or risks account penalties.
