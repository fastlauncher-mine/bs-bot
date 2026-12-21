"""Small deterministic-enough 1v1 training environment; not the actual game."""
import random
from dataclasses import dataclass

from .observation import Action, Observation


@dataclass
class DuelEnv:
    seed: int | None = None

    def __post_init__(self) -> None:
        self.rng = random.Random(self.seed)
        self.reset()

    def reset(self) -> Observation:
        self.health = 100
        self.enemy_health = 100
        self.distance = self.rng.randint(2, 8)
        self.ammo = 3
        self.super_charge = 0
        self.turn = 0
        return self.observe()

    def observe(self) -> Observation:
        return Observation(
            health=self.health,
            enemy_health=self.enemy_health,
            distance=self.distance,
            ammo=self.ammo,
            super_charge=self.super_charge,
            in_danger=self.distance <= 2 and self.enemy_health > 0,
            obstacle_near=self.distance in (1, 8),
        )

    def step(self, action: Action) -> tuple[Observation, float, bool, dict]:
        self.turn += 1
        reward = -0.02
        if action == Action.APPROACH:
            self.distance = max(1, self.distance - 1)
        elif action == Action.RETREAT:
            self.distance = min(8, self.distance + 1)
        elif action == Action.STRAFE:
            self.distance = min(8, max(1, self.distance + self.rng.choice((-1, 1))))
            reward += 0.03
        elif action == Action.ATTACK:
            if self.ammo > 0 and self.distance <= 5:
                damage = self.rng.randint(12, 24)
                self.enemy_health = max(0, self.enemy_health - damage)
                self.super_charge = min(100, self.super_charge + damage // 2)
                self.ammo -= 1
                reward += damage / 100
            else:
                reward -= 0.08
        elif action == Action.SUPER:
            if self.super_charge >= 100 and self.distance <= 5:
                self.enemy_health = max(0, self.enemy_health - self.rng.randint(30, 45))
                self.super_charge = 0
                reward += 0.65
            else:
                reward -= 0.1
        elif action == Action.HOLD:
            reward -= 0.01

        # Opponent behavior: pressures at close range and reloads over time.
        if self.enemy_health > 0:
            if self.distance <= 3:
                damage = self.rng.randint(5, 13)
                if action in (Action.RETREAT, Action.STRAFE):
                    damage = max(1, damage - 5)
                self.health = max(0, self.health - damage)
                reward -= damage / 120
            elif self.distance > 5:
                self.distance = max(1, self.distance - 1)
        self.ammo = min(3, self.ammo + (1 if self.turn % 2 == 0 else 0))

        done = self.health <= 0 or self.enemy_health <= 0 or self.turn >= 80
        if self.enemy_health <= 0:
            reward += 1.0
        elif self.health <= 0:
            reward -= 1.0
        elif done:
            reward += (self.health - self.enemy_health) / 200
        return self.observe(), reward, done, {"turn": self.turn}
