"""Readable tactical baseline policy."""
from .observation import Action, Observation


def choose_action(obs: Observation) -> Action:
    if obs.health <= 25 and obs.in_danger:
        return Action.RETREAT
    if obs.super_charge >= 100 and (obs.enemy_health <= 60 or obs.in_danger):
        return Action.SUPER
    if obs.distance > 5:
        return Action.APPROACH
    if obs.ammo > 0:
        return Action.ATTACK
    if obs.in_danger:
        return Action.STRAFE
    return Action.HOLD
