"""Testy przypadków brzegowych środowiska.

Uruchomienie (z katalogu głównego repozytorium):
    python -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from config import EnvironmentConfig
from courier_environment import (
    ACTION_DOWN,
    ACTION_LEFT,
    ACTION_RIGHT,
    ACTION_UP,
    END_REASON_ENERGY_DEPLETED,
    END_REASON_STEP_LIMIT,
    END_REASON_SUCCESS,
    END_REASON_TRAP,
    CourierEnvironment,
    CourierState,
)
from shortest_solution import find_shortest_solution


def create_environment(map_name, **config_changes):
    return CourierEnvironment(EnvironmentConfig(map_name=map_name, **config_changes), seed=0)


class CourierEnvironmentTests(unittest.TestCase):
    def test_reset_puts_agent_on_base_with_full_energy(self):
        environment = create_environment("easy")
        state = environment.reset()
        self.assertEqual((state.row, state.column), environment.base_position)
        self.assertEqual(state.energy, environment.maximum_energy)
        self.assertEqual(state.collected_packages_mask, 0)

    def test_bumping_into_wall_keeps_position_and_costs_energy(self):
        environment = create_environment("easy")
        state = environment.reset()
        next_state, reward, terminated, truncated, info = environment.step(ACTION_UP)
        self.assertEqual((next_state.row, next_state.column), (state.row, state.column))
        self.assertEqual(next_state.energy, state.energy - 1)
        self.assertIn("bumped_into_wall", info["events"])
        self.assertEqual(reward, environment.config.reward_step)

    def test_invalid_action_raises_error(self):
        environment = create_environment("easy")
        environment.reset()
        with self.assertRaises(ValueError):
            environment.step(7)

    def test_step_after_episode_end_raises_error(self):
        environment = create_environment("easy", maximum_steps_per_episode=1)
        environment.reset()
        environment.step(ACTION_UP)
        with self.assertRaises(RuntimeError):
            environment.step(ACTION_UP)

    def test_step_limit_truncates_episode(self):
        environment = create_environment("easy", maximum_steps_per_episode=3)
        environment.reset()
        for _ in range(3):
            _, _, terminated, truncated, info = environment.step(ACTION_UP)
        self.assertFalse(terminated)
        self.assertTrue(truncated)
        self.assertEqual(info["end_reason"], END_REASON_STEP_LIMIT)

    def test_energy_depletion_ends_episode(self):
        environment = create_environment("easy")
        environment.reset()
        for _ in range(environment.maximum_energy):
            _, reward, terminated, _, info = environment.step(ACTION_UP)
        self.assertTrue(terminated)
        self.assertEqual(info["end_reason"], END_REASON_ENERGY_DEPLETED)
        expected_reward = environment.config.reward_step + environment.config.reward_energy_depleted
        self.assertEqual(reward, expected_reward)

    def test_entering_trap_ends_episode(self):
        environment = create_environment("hard")
        environment.reset()
        environment.state = CourierState(3, 8, 10, 0)
        _, _, terminated, _, info = environment.step(ACTION_RIGHT)
        self.assertTrue(terminated)
        self.assertEqual(info["end_reason"], END_REASON_TRAP)

    def test_package_is_rewarded_only_once(self):
        environment = create_environment("hard")
        environment.reset()
        environment.step(ACTION_DOWN)
        _, collecting_reward, _, _, collecting_info = environment.step(ACTION_DOWN)
        environment.step(ACTION_UP)
        _, repeated_reward, _, _, _ = environment.step(ACTION_DOWN)
        self.assertIn("package_collected", collecting_info["events"])
        self.assertEqual(
            collecting_reward, environment.config.reward_step + environment.config.reward_package_collected
        )
        self.assertEqual(repeated_reward, environment.config.reward_step)

    def test_doors_close_after_required_number_of_packages(self):
        environment = create_environment("hard")
        environment.reset()
        door_row, door_column = 3, 5
        self.assertTrue(environment.is_passable(door_row, door_column, 0b000))
        self.assertTrue(environment.is_passable(door_row, door_column, 0b001))
        self.assertFalse(environment.is_passable(door_row, door_column, 0b011))

    def test_charging_station_restores_full_energy(self):
        environment = create_environment("hard")
        environment.reset()
        environment.state = CourierState(3, 3, 5, 0)
        next_state, _, _, _, info = environment.step(ACTION_RIGHT)
        self.assertEqual(next_state.energy, environment.maximum_energy)
        self.assertIn("charged", info["events"])

    def test_every_map_is_solvable_and_shortest_solution_succeeds(self):
        for map_name in ("easy", "medium", "hard"):
            environment = create_environment(map_name)
            solution = find_shortest_solution(environment)
            self.assertIsNotNone(solution, map_name)
            environment.reset()
            for action in solution:
                _, _, terminated, truncated, info = environment.step(action)
            self.assertEqual(info["end_reason"], END_REASON_SUCCESS, map_name)

    def test_slip_changes_executed_action(self):
        environment = create_environment("easy", slip_probability=1.0)
        environment.reset()
        _, _, _, _, info = environment.step(ACTION_LEFT)
        self.assertIn("slipped", info["events"])


if __name__ == "__main__":
    unittest.main()
