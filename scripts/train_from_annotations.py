"""Train an interpretable behavior-cloning policy from reviewed match annotations.

Labels are human-reviewed action estimates, not ground-truth button telemetry.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from bsbot.agent import QLearningAgent
from bsbot.observation import Action, Observation


REQUIRED = {
    "health", "enemy_health", "distance", "ammo", "super_charge",
    "in_danger", "obstacle_near", "action",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data/annotations.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("models/youtube_imitation_qtable.json"))
    args = parser.parse_args()
    if not args.data.is_file():
        raise SystemExit(f"Annotation file not found: {args.data}")
    counts: dict[str, list[int]] = defaultdict(lambda: [0] * len(Action))
    rows = 0
    with args.data.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            try:
                item = json.loads(line)
                missing = REQUIRED - item.keys()
                if missing:
                    raise ValueError(f"missing fields: {sorted(missing)}")
                action = Action[str(item["action"]).upper()]
                obs = Observation(
                    health=int(item["health"]),
                    enemy_health=int(item["enemy_health"]),
                    distance=int(item["distance"]),
                    ammo=int(item["ammo"]),
                    super_charge=int(item["super_charge"]),
                    in_danger=bool(item["in_danger"]),
                    obstacle_near=bool(item["obstacle_near"]),
                )
            except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
                raise SystemExit(f"{args.data}:{line_no}: {exc}") from exc
            counts[QLearningAgent.key(obs)][int(action)] += 1
            rows += 1
    if rows == 0:
        raise SystemExit("No labeled examples found.")
    # Store normalized action frequencies as Q values: inference uses argmax.
    agent = QLearningAgent(epsilon=0.0)
    agent.q = {
        state: [n / sum(action_counts) for n in action_counts]
        for state, action_counts in counts.items()
    }
    agent.save(args.output)
    print(json.dumps({
        "labeled_examples": rows,
        "states": len(agent.q),
        "model": str(args.output),
        "method": "tabular behavior cloning from human-reviewed labels",
        "warning": "Not trained end-to-end from raw pixels; unseen states need more labels.",
    }, indent=2))


if __name__ == "__main__":
    main()
