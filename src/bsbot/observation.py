"""Typed game-state representation used by policies and future vision adapters."""
from dataclasses import dataclass
from enum import IntEnum


class Action(IntEnum):
    HOLD = 0
    APPROACH = 1
    RETREAT = 2
    STRAFE = 3
    ATTACK = 4
    SUPER = 5


@dataclass(frozen=True)
class Observation:
    health: int
    enemy_health: int
    distance: int
    ammo: int
    super_charge: int
    in_danger: bool
    obstacle_near: bool = False

    def discretize(self) -> tuple[int, ...]:
        """Convert continuous-ish values to a compact state for tabular learning."""
        return (
            min(4, max(0, self.health // 25)),
            min(4, max(0, self.enemy_health // 25)),
            min(4, max(0, self.distance // 2)),
            min(3, max(0, self.ammo)),
            min(3, max(0, self.super_charge // 25)),
            int(self.in_danger),
            int(self.obstacle_near),
        )
