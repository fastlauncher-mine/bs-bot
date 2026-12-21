# Match-video dataset workflow

Use only videos you own, have permission to use, or are otherwise authorized to process. Respect YouTube's terms, copyright, creator rights, and privacy. Do not bypass DRM, login walls, or access controls. The repository does not scrape YouTube automatically.

## Curated source

`match_catalog.json` contains 10 match chapter markers from the official [Brawl Stars Championship 2026 World Finals Day 1 broadcast](https://www.youtube.com/watch?v=XRAXvl3SH8I). The timestamps are broadcast markers and must be checked before labeling. The official broadcast is a source reference, not a downloaded dataset.

If you have an authorized local copy of that broadcast, prepare all listed match segments:

```bash
pip install -e ".[vision]"
python scripts/prepare_catalog_matches.py path/to/authorized_world_finals_day1.mp4
```

This creates a separate folder per match under `data/matches/`, sampling at two-second intervals by default. Change the interval and per-match frame cap with `--every-seconds` and `--max-frames-per-match`.

For one local video or a custom segment:

```bash
python scripts/sample_video_frames.py path/to/authorized_match.mp4 --start-seconds 1881 --end-seconds 4643 --every-seconds 1.0
```

## 1. Prepare video

The sampler saves review frames and a timestamp manifest. It accepts a local file, not a YouTube URL.

## 2. Human-review annotations

Create `data/annotations.jsonl`, one JSON object per labeled moment. Labels estimate the visible player's tactical action; video alone does not reveal exact touch input. Suggested actions: HOLD, APPROACH, RETREAT, STRAFE, ATTACK, SUPER.

Example:

```json
{"health":75,"enemy_health":50,"distance":3,"ammo":2,"super_charge":80,"in_danger":false,"obstacle_near":true,"action":"ATTACK"}
{"health":25,"enemy_health":80,"distance":2,"ammo":1,"super_charge":100,"in_danger":true,"obstacle_near":false,"action":"RETREAT"}
```

Values use the same compact scale expected by `Observation`: health/enemy_health 0-100, distance in coarse game units, ammo 0-3, super_charge 0-100, booleans for danger/near obstacle. Use only frames where the player and relevant state are reasonably visible. Keep match/video IDs and timestamps in a separate audit sheet if needed; do not commit personal data.

## 3. Audit, train and evaluate

```bash
python scripts/audit_annotations.py --data data/annotations.jsonl
```

The audit counts only unique match IDs represented in reviewed labels, checks duplicates and invalid values, and reports progress toward 3,000 (minimum) / 6,000 (stretch) matches. See `data/DATASET_SCALE.md` for scaling rules.

## 4. Train and evaluate

```bash
python scripts/train_from_annotations.py --data data/annotations.jsonl
```

The output is `models/youtube_imitation_qtable.json`. Split by entire match/video (not adjacent frames) into training and held-out validation sets to avoid leakage. Compare accuracy and per-action F1 against a simple baseline before claiming quality.

## Limits

- This is behavior cloning from manually reviewed state/action labels, not raw-pixel end-to-end learning.
- A video frame cannot reliably reveal hidden ammo, cooldowns, exact joystick position, or intent. Mark uncertain values carefully and omit ambiguous frames.
- The model is a research policy and is not connected to live public matches.
