# Large-scale dataset operations

Target: 3,000 verified matches for the first large training corpus, with 6,000 as the stretch target. These are goals, not current dataset counts.

## Audit labeled data

Each annotation should include a stable `match_id` and preferably `timestamp_seconds` or `frame`, in addition to the observation/action fields. This enables duplicate detection and split-by-match validation.

```bash
python scripts/audit_annotations.py --data data/annotations.jsonl
python scripts/audit_annotations.py --data data/annotations.jsonl --strict
```

The report counts only unique match IDs that actually appear in labeled examples. It does not count YouTube links, catalog records, or unreviewed frames as matches. The strict mode rejects rows without match IDs.

## Scaling rules

- Keep one immutable ID per match, even if several matches are cut from one tournament VOD.
- Keep source URL, event, teams, mode, map, brawler, segment timestamps, and rights/permission notes in a separate catalog.
- Never split adjacent frames from one match across train and validation sets.
- Balance modes, maps, brawlers, sides, and tactical actions; do not let one long broadcast dominate.
- Exclude overlays, replays, draft screens, pauses, and frames where the controlled player/state cannot be identified.
- Keep raw source media outside Git; commit only metadata and small reviewed samples where permitted.
- A 3k-match target is not 3k labeled frames. Each match should contribute many timestamped, reviewed situations.

## Current status

The small `match_catalog.json` is a list of broadcast chapter references only. It is not a 3,000-match dataset and does not prove that the linked video has been downloaded or reviewed.
