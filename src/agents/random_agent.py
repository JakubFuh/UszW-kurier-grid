import random

from courier_environment import NUMBER_OF_ACTIONS


class RandomAgent:
    """Baseline: w każdym kroku wybiera losową akcję."""

    name = "random"

    def __init__(self, seed=None):
        self.random_generator = random.Random(seed)

    def select_action(self, state, explore=False):
        return self.random_generator.randrange(NUMBER_OF_ACTIONS)
