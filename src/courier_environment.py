"""Środowisko gridowe: kurier zbierający paczki z ograniczoną energią."""

import random
from typing import NamedTuple

from config import EnvironmentConfig
from maps import get_map

WALL = "#"
EMPTY = "."
BASE = "S"
PACKAGE = "P"
TRAP = "T"
DOOR = "D"
CHARGING_STATION = "C"

ACTION_UP = 0
ACTION_DOWN = 1
ACTION_LEFT = 2
ACTION_RIGHT = 3
ACTION_NAMES = ["UP", "DOWN", "LEFT", "RIGHT"]
ACTION_MOVES = {
    ACTION_UP: (-1, 0),
    ACTION_DOWN: (1, 0),
    ACTION_LEFT: (0, -1),
    ACTION_RIGHT: (0, 1),
}
NUMBER_OF_ACTIONS = len(ACTION_NAMES)

END_REASON_SUCCESS = "success"
END_REASON_TRAP = "trap"
END_REASON_ENERGY_DEPLETED = "energy_depleted"
END_REASON_STEP_LIMIT = "step_limit"


class CourierState(NamedTuple):
    row: int
    column: int
    energy: int
    collected_packages_mask: int


class CourierEnvironment:
    def __init__(self, config=None, seed=None):
        self.config = config if config is not None else EnvironmentConfig()
        self.map_definition = get_map(self.config.map_name)
        self.layout = [list(row) for row in self.map_definition.layout]
        self.number_of_rows = len(self.layout)
        self.number_of_columns = len(self.layout[0])
        self.maximum_energy = self.map_definition.maximum_energy
        self.doors_close_after_packages = self.map_definition.doors_close_after_packages

        self.base_position = self._find_cells(BASE)[0]
        self.package_positions = self._find_cells(PACKAGE)
        self.number_of_packages = len(self.package_positions)
        self.all_packages_mask = (1 << self.number_of_packages) - 1

        self.random_generator = random.Random(seed)
        self.state = None
        self.step_count = 0
        self.is_episode_finished = True

    def _find_cells(self, symbol):
        return [
            (row, column)
            for row in range(self.number_of_rows)
            for column in range(self.number_of_columns)
            if self.layout[row][column] == symbol
        ]

    def reset(self, seed=None):
        if seed is not None:
            self.random_generator.seed(seed)
        base_row, base_column = self.base_position
        self.state = CourierState(base_row, base_column, self.maximum_energy, 0)
        self.step_count = 0
        self.is_episode_finished = False
        return self.state

    def count_collected_packages(self, collected_packages_mask):
        return bin(collected_packages_mask).count("1")

    def are_doors_closed(self, collected_packages_mask):
        if self.doors_close_after_packages is None:
            return False
        collected = self.count_collected_packages(collected_packages_mask)
        return collected >= self.doors_close_after_packages

    def is_passable(self, row, column, collected_packages_mask):
        if not (0 <= row < self.number_of_rows and 0 <= column < self.number_of_columns):
            return False
        cell = self.layout[row][column]
        if cell == WALL:
            return False
        if cell == DOOR and self.are_doors_closed(collected_packages_mask):
            return False
        return True

    def step(self, action):
        if self.is_episode_finished:
            raise RuntimeError("Epizod się zakończył - wywołaj reset().")
        if action not in ACTION_MOVES:
            raise ValueError(f"Niedozwolona akcja: {action}")

        self.step_count += 1
        row, column, energy, collected_packages_mask = self.state
        reward = self.config.reward_step
        events = []

        executed_action = action
        if self.random_generator.random() < self.config.slip_probability:
            other_actions = [other for other in ACTION_MOVES if other != action]
            executed_action = self.random_generator.choice(other_actions)
            events.append("slipped")

        row_change, column_change = ACTION_MOVES[executed_action]
        target_row, target_column = row + row_change, column + column_change
        if self.is_passable(target_row, target_column, collected_packages_mask):
            row, column = target_row, target_column
        else:
            events.append("bumped_into_wall")

        energy -= self.config.energy_cost_per_step
        cell = self.layout[row][column]
        terminated = False
        end_reason = None

        if cell == TRAP:
            reward += self.config.reward_trap
            terminated = True
            end_reason = END_REASON_TRAP
        else:
            if cell == PACKAGE:
                package_index = self.package_positions.index((row, column))
                package_bit = 1 << package_index
                if not collected_packages_mask & package_bit:
                    collected_packages_mask |= package_bit
                    reward += self.config.reward_package_collected
                    events.append("package_collected")

            if cell == CHARGING_STATION:
                energy = self.maximum_energy
                events.append("charged")

            all_collected = collected_packages_mask == self.all_packages_mask
            if (row, column) == self.base_position and all_collected:
                reward += self.config.reward_all_packages_delivered
                terminated = True
                end_reason = END_REASON_SUCCESS
            elif energy <= 0:
                reward += self.config.reward_energy_depleted
                terminated = True
                end_reason = END_REASON_ENERGY_DEPLETED

        truncated = not terminated and self.step_count >= self.config.maximum_steps_per_episode
        if truncated:
            end_reason = END_REASON_STEP_LIMIT

        self.state = CourierState(row, column, energy, collected_packages_mask)
        self.is_episode_finished = terminated or truncated
        info = {
            "events": events,
            "end_reason": end_reason,
            "collected_packages": self.count_collected_packages(collected_packages_mask),
            "doors_closed": self.are_doors_closed(collected_packages_mask),
        }
        return self.state, reward, terminated, truncated, info

    def render(self):
        row, column, energy, collected_packages_mask = self.state
        doors_closed = self.are_doors_closed(collected_packages_mask)
        lines = []
        for row_index, map_row in enumerate(self.layout):
            characters = []
            for column_index, cell in enumerate(map_row):
                if (row_index, column_index) == (row, column):
                    characters.append("A")
                elif cell == PACKAGE:
                    package_index = self.package_positions.index((row_index, column_index))
                    characters.append(EMPTY if collected_packages_mask & (1 << package_index) else PACKAGE)
                elif cell == DOOR and doors_closed:
                    characters.append("X")
                else:
                    characters.append(cell)
            lines.append("".join(characters))
        collected = self.count_collected_packages(collected_packages_mask)
        lines.append(
            f"krok={self.step_count} energia={energy}/{self.maximum_energy} "
            f"paczki={collected}/{self.number_of_packages}"
        )
        return "\n".join(lines)
