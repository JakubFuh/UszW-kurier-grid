"""Wszystkie parametry projektu w jednym miejscu.

Aby zmienić zachowanie środowiska lub uczenia, wystarczy zmienić wartości domyślne
poniżej albo utworzyć obiekt konfiguracji z innymi wartościami w skrypcie eksperymentu.
"""

from dataclasses import dataclass


@dataclass
class EnvironmentConfig:
    map_name: str = "easy"
    maximum_steps_per_episode: int = 200
    energy_cost_per_step: int = 1
    slip_probability: float = 0.0

    reward_step: float = -1.0
    reward_package_collected: float = 10.0
    reward_all_packages_delivered: float = 50.0
    reward_trap: float = -20.0
    reward_energy_depleted: float = -20.0


@dataclass
class QLearningConfig:
    number_of_training_episodes: int = 20000
    learning_rate: float = 0.5
    discount_factor: float = 0.99
    epsilon_start: float = 1.0
    epsilon_end: float = 0.05
    epsilon_decay_fraction: float = 0.8


@dataclass
class ExperimentConfig:
    map_names: tuple = ("easy", "medium", "hard")
    training_seeds: tuple = (0, 1, 2)
    number_of_evaluation_episodes: int = 100
    moving_average_window: int = 500
    results_directory: str = "results"
