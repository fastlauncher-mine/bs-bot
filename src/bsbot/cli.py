"""Command-line interface."""
import argparse
import json

from .agent import QLearningAgent
from .observation import Action
from .simulator import DuelEnv
from .training import evaluate, train


def main() -> None:
    parser = argparse.ArgumentParser(prog="bsbot", description="Brawl AI research sandbox")
    sub = parser.add_subparsers(dest="command", required=True)

    p_train = sub.add_parser("train", help="Train Q-learning agent in local simulator")
    p_train.add_argument("--episodes", type=int, default=3000)
    p_train.add_argument("--output", default="models/brawl_qtable.json")
    p_train.add_argument("--seed", type=int, default=7)

    p_eval = sub.add_parser("evaluate", help="Evaluate a saved model")
    p_eval.add_argument("--episodes", type=int, default=200)
    p_eval.add_argument("--model", default="models/brawl_qtable.json")

    p_demo = sub.add_parser("demo", help="Run one demonstration episode")
    p_demo.add_argument("--model", default="models/brawl_qtable.json")

    args = parser.parse_args()
    if args.command == "train":
        agent, stats = train(max(1, args.episodes), args.seed)
        agent.save(args.output)
        print(json.dumps(stats, indent=2))
        print(f"Model saved to {args.output}")
    elif args.command == "evaluate":
        agent = QLearningAgent.load(args.model)
        print(json.dumps(evaluate(agent, max(1, args.episodes)), indent=2))
    elif args.command == "demo":
        agent = QLearningAgent.load(args.model)
        env = DuelEnv(seed=123)
        obs = env.reset()
        done = False
        while not done:
            action = agent.act(obs, explore=False)
            obs, reward, done, info = env.step(action)
            print(f"turn={info['turn']:02d} action={Action(action).name:<8} "
                  f"hp={env.health:3d} enemy={env.enemy_health:3d} "
                  f"dist={env.distance} reward={reward:+.2f}")
        print("WIN" if env.enemy_health <= 0 and env.health > 0 else "EPISODE END")


if __name__ == "__main__":
    main()
