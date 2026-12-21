from bsbot.agent import QLearningAgent
from bsbot.observation import Action, Observation


def sample():
    return Observation(80, 60, 3, 2, 0, False)


def test_agent_action_is_valid():
    agent = QLearningAgent(seed=1)
    assert agent.act(sample()) in list(Action)


def test_learn_updates_q_value():
    agent = QLearningAgent(seed=1)
    obs = sample()
    agent.learn(obs, Action.ATTACK, 1.0, obs, True)
    assert agent.values(obs)[int(Action.ATTACK)] > 0


def test_save_and_load(tmp_path):
    agent = QLearningAgent(seed=1)
    agent.learn(sample(), Action.ATTACK, 1.0, sample(), True)
    path = tmp_path / "model.json"
    agent.save(path)
    loaded = QLearningAgent.load(path)
    assert loaded.values(sample()) == agent.values(sample())
