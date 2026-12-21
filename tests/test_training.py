from bsbot.agent import QLearningAgent
from bsbot.training import evaluate, train


def test_training_produces_a_loadable_policy(tmp_path):
    agent, stats = train(episodes=40, seed=17)
    assert stats["episodes"] == 40
    assert stats["states_learned"] > 0
    model = tmp_path / "policy.json"
    agent.save(model)
    loaded = QLearningAgent.load(model)
    result = evaluate(loaded, episodes=10, seed=23)
    assert result["episodes"] == 10
    assert 0.0 <= result["win_rate"] <= 1.0
