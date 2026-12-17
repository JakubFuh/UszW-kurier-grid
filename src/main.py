"""Uruchomienie pojedynczego agenta na wybranej mapie i pokazanie jednego epizodu.

Przykłady:
    python src/main.py --map easy --agent q_learning
    python src/main.py --map hard --agent greedy
    python src/main.py --map medium --agent q_learning --episodes 10000 --slip 0.1
"""

import argparse

from agents import GreedyAgent, QLearningAgent, RandomAgent
from config import EnvironmentConfig, QLearningConfig
from courier_environment import ACTION_NAMES, CourierEnvironment
from maps import MAPS
from training import train_q_learning_agent


def parse_arguments():
    parser = argparse.ArgumentParser(description="Agent-kurier na gridzie")
    parser.add_argument("--map", default="easy", choices=list(MAPS))
    parser.add_argument("--agent", default="q_learning", choices=["random", "greedy", "q_learning"])
    parser.add_argument("--episodes", type=int, default=QLearningConfig.number_of_training_episodes)
    parser.add_argument("--slip", type=float, default=EnvironmentConfig.slip_probability)
    parser.add_argument("--seed", type=int, default=0)
    return parser.parse_args()


def create_agent(agent_name, environment, number_of_episodes, seed):
    if agent_name == "random":
        return RandomAgent(seed=seed)
    if agent_name == "greedy":
        return GreedyAgent(environment, seed=seed)
    agent = QLearningAgent(QLearningConfig(number_of_training_episodes=number_of_episodes), seed=seed)
    print(f"Uczenie Q-learning przez {number_of_episodes} epizodów...")
    train_q_learning_agent(environment, agent, print_progress_every=max(1, number_of_episodes // 10))
    return agent


def show_episode(environment, agent):
    state = environment.reset()
    print(environment.render())
    total_reward = 0.0
    while True:
        action = agent.select_action(state, explore=False)
        state, reward, terminated, truncated, info = environment.step(action)
        total_reward += reward
        print(f"\nakcja={ACTION_NAMES[action]} nagroda={reward:+.0f} zdarzenia={info['events']}")
        print(environment.render())
        if terminated or truncated:
            print(f"\nKoniec epizodu: {info['end_reason']}, zwrot={total_reward:.0f}")
            return


def main():
    arguments = parse_arguments()
    environment = CourierEnvironment(
        EnvironmentConfig(map_name=arguments.map, slip_probability=arguments.slip),
        seed=arguments.seed,
    )
    agent = create_agent(arguments.agent, environment, arguments.episodes, arguments.seed)
    show_episode(environment, agent)


if __name__ == "__main__":
    main()
