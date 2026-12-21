# Match-video dataset workflow

Use only videos you own, have permission to use, or are otherwise authorized to process. Respect YouTube's terms, copyright, creator rights, and privacy. Do not bypass DRM, login walls, or access controls. The repository does not scrape YouTube automatically.

## 1. Prepare video
Obtain an authorized local video file, then install optional dependencies:

```bash
pip install -e ".[vision]"
python scripts/sample_video_frames.py path/to/authorized_match.mp4 --every-seconds 1.0
```

This saves review frames and a timestamp manifest under `data/review_frames/`.

## 2. Human-review annotations
Create `data/annotations.jsonl`, one JSON object per labeled moment. Labels estimate the visible player's tactical action; video alone does not reveal exact touch input. Suggested actions: HOLD, APPROACH, RETREAT, STRAFE, ATTACK, SUPER.

Example:
```json
{"health":75,"enemy_health":50,"distance":3,"ammo":2,"super_charge":80,"in_danger":false,"obstacle_near":true,"action":"ATTACK"}
{"health":25,"enemy_health":80,"distance":2,"ammo":1,"super_charge":100,"in_danger":true,"obstacle_near":false,"action":"RETREAT"}
```

Values use the same compact scale expected by `Observation`: health/enemy_health 0-100, distance in coarse game units, ammo 0-3, super_charge 0-100, booleans for danger/near obstacle. Use only frames where the player and relevant state are reasonably visible. Keep match/video IDs and timestamps in a separate private audit sheet if needed; do not commit personal data.

## 3. Train and evaluate
```bash
python scripts/train_from_annotations.py --data data/annotations.jsonl
```

The output is `models/youtube_imitation_qtable.json`. Split by entire match/video (not adjacent frames) into training and held-out validation sets to avoid leakage. Compare accuracy and per-action F1 against a simple baseline before claiming quality.

## Limits
- This is behavior cloning from manually reviewed state/action labels, not raw-pixel end-to-end learning.
- A video frame cannot reliably reveal hidden ammo, cooldowns, exact joystick position, or intent. Mark uncertain values carefully and omit ambiguous frames.
- The model is a research policy and is not connected to live public matches.
