"""Training and evaluation loops."""
from .agent import QLearningAgent
from .simulator import DuelEnv


def train(episodes: int, seed: int = 7) -> tuple[QLearningAgent, dict]:
    env = DuelEnv(seed=seed)
    agent = QLearningAgent(seed=seed)
    rewards: list[float] = []
    wins = 0
    for _ in range(episodes):
        obs = env.reset()
        total = 0.0
        done = False
        while not done:
            action = agent.act(obs)
            next_obs, reward, done, _ = env.step(action)
            agent.learn(obs, action, reward, next_obs, done)
            obs = next_obs
            total += reward
        wins += int(env.enemy_health <= 0 and env.health > 0)
        rewards.append(total)
        agent.finish_episode()
    stats = {
        "episodes": episodes,
        "wins": wins,
        "win_rate": wins / max(1, episodes),
        "mean_reward": sum(rewards) / max(1, len(rewards)),
        "states_learned": len(agent.q),
        "final_epsilon": agent.epsilon,
    }
    return agent, stats


def evaluate(agent: QLearningAgent, episodes: int = 100, seed: int = 101) -> dict:
    env = DuelEnv(seed=seed)
    wins = 0
    rewards = []
    for _ in range(episodes):
        obs = env.reset()
        total = 0.0
        done = False
        while not done:
            action = agent.act(obs, explore=False)
            obs, reward, done, _ = env.step(action)
            total += reward
        wins += int(env.enemy_health <= 0 and env.health > 0)
        rewards.append(total)
    return {
        "episodes": episodes,
        "wins": wins,
        "win_rate": wins / max(1, episodes),
        "mean_reward": sum(rewards) / max(1, len(rewards)),
    }
