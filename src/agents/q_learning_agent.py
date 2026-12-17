import random

from config import QLearningConfig
from courier_environment import NUMBER_OF_ACTIONS


class QLearningAgent:
    """Tablicowy Q-learning z polityką epsilon-zachłanną.

    Tablica Q to słownik: stan (CourierState) -> lista wartości Q dla każdej akcji.
    Stany, których agent jeszcze nie odwiedził, mają wartości Q równe 0.
    """

    name = "q_learning"

    def __init__(self, config=None, seed=None):
        self.config = config if config is not None else QLearningConfig()
        self.random_generator = random.Random(seed)
        self.q_table = {}
        self.epsilon = self.config.epsilon_start

    def get_q_values(self, state):
        if state not in self.q_table:
            self.q_table[state] = [0.0] * NUMBER_OF_ACTIONS
        return self.q_table[state]

    def select_action(self, state, explore=False):
        if explore and self.random_generator.random() < self.epsilon:
            return self.random_generator.randrange(NUMBER_OF_ACTIONS)
        return self.select_best_action(state)

    def select_best_action(self, state):
        q_values = self.get_q_values(state)
        best_value = max(q_values)
        best_actions = [action for action, value in enumerate(q_values) if value == best_value]
        return self.random_generator.choice(best_actions)

    def learn(self, state, action, reward, next_state, terminated):
        q_values = self.get_q_values(state)
        if terminated:
            target = reward
        else:
            target = reward + self.config.discount_factor * max(self.get_q_values(next_state))
        q_values[action] += self.config.learning_rate * (target - q_values[action])

    def update_epsilon(self, episode_index):
        decay_episodes = max(1, int(self.config.number_of_training_episodes * self.config.epsilon_decay_fraction))
        progress = min(1.0, episode_index / decay_episodes)
        self.epsilon = self.config.epsilon_start + progress * (self.config.epsilon_end - self.config.epsilon_start)
