"""Tabular Q-learning agent with JSON model persistence."""
from __future__ import annotations

import json
import random
from pathlib import Path

from .observation import Action, Observation


class QLearningAgent:
    def __init__(
        self, alpha: float = 0.15, gamma: float = 0.95,
        epsilon: float = 1.0, epsilon_min: float = 0.05,
        epsilon_decay: float = 0.997, seed: int | None = None,
    ) -> None:
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.q: dict[str, list[float]] = {}
        self.rng = random.Random(seed)

    @staticmethod
    def key(obs: Observation) -> str:
        return ",".join(map(str, obs.discretize()))

    def values(self, obs: Observation) -> list[float]:
        return self.q.setdefault(self.key(obs), [0.0] * len(Action))

    def act(self, obs: Observation, explore: bool = True) -> Action:
        if explore and self.rng.random() < self.epsilon:
            return Action(self.rng.randrange(len(Action)))
        values = self.values(obs)
        best = max(values)
        choices = [i for i, value in enumerate(values) if value == best]
        return Action(self.rng.choice(choices))

    def learn(
        self, obs: Observation, action: Action, reward: float,
        next_obs: Observation, done: bool,
    ) -> None:
        current = self.values(obs)
        future = 0.0 if done else max(self.values(next_obs))
        idx = int(action)
        target = reward + self.gamma * future
        current[idx] += self.alpha * (target - current[idx])

    def finish_episode(self) -> None:
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

    def save(self, path: str | Path) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps({
            "format": 1, "alpha": self.alpha, "gamma": self.gamma,
            "epsilon": self.epsilon, "q": self.q,
        }, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "QLearningAgent":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("format") != 1:
            raise ValueError("Unsupported model format")
        agent = cls(alpha=data["alpha"], gamma=data["gamma"], epsilon=data["epsilon"])
        agent.q = {key: list(map(float, vals)) for key, vals in data["q"].items()}
        return agent
