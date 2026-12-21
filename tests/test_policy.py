from bsbot.observation import Action, Observation
from bsbot.policy import choose_action


def test_retreat_when_critical():
    obs = Observation(10, 80, 1, 1, 0, True)
    assert choose_action(obs) == Action.RETREAT


def test_use_super_when_ready():
    obs = Observation(80, 30, 3, 2, 100, False)
    assert choose_action(obs) == Action.SUPER
