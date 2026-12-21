"""Reproducible training run that saves a Q-table and an evaluation report.

This trains only in the project's synthetic DuelEnv. It does not learn from live
Brawl Stars matches or interact with the game client.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from bsbot.agent import QLearningAgent
from bsbot.training import evaluate, train


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and evaluate Brawl AI in the local simulator")
    parser.add_argument("--episodes", type=int, default=30_000)
    parser.add_argument("--eval-episodes", type=int, default=500)
    parser.add_argument("--seed", type=int, default=20_261_221)
    parser.add_argument("--model", type=Path, default=Path("models/brawl_qtable.json"))
    parser.add_argument("--report", type=Path, default=Path("reports/training_run.json"))
    args = parser.parse_args()

    agent, training_stats = train(max(1, args.episodes), seed=args.seed)
    agent.save(args.model)
    evaluation_stats = evaluate(agent, episodes=max(1, args.eval_episodes), seed=9001)

    report = {
        "experiment": "tabular-q-learning-duel-simulator",
        "seed": args.seed,
        "training": training_stats,
        "evaluation": evaluation_stats,
        "environment": "synthetic 1v1 DuelEnv; not the Brawl Stars game",
        "limitations": [
            "Metrics measure performance only in the simplified simulator.",
            "No real match footage or player data was used.",
            "Results do not predict win rate in Brawl Stars.",
        ],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Model saved: {args.model}")


if __name__ == "__main__":
    main()
