import random
from collections import deque

from courier_environment import ACTION_MOVES, NUMBER_OF_ACTIONS, TRAP


class GreedyAgent:
    """Baseline heurystyczny ze znajomością mapy.

    Idzie najkrótszą ścieżką (BFS) do najbliższej niezebranej paczki, a po zebraniu
    wszystkich paczek wraca do bazy. Omija pułapki, ale nie bierze pod uwagę energii,
    stacji ładowania ani tego, że przejścia mogą się zamknąć.
    Jeżeli żaden cel nie jest osiągalny, wykonuje losowy ruch.
    """

    name = "greedy"

    def __init__(self, environment, seed=None):
        self.environment = environment
        self.random_generator = random.Random(seed)

    def select_action(self, state, explore=False):
        target_positions = self._get_target_positions(state)
        first_action = self._find_first_action_to_nearest_target(state, target_positions)
        if first_action is None:
            return self.random_generator.randrange(NUMBER_OF_ACTIONS)
        return first_action

    def _get_target_positions(self, state):
        uncollected_packages = [
            position
            for package_index, position in enumerate(self.environment.package_positions)
            if not state.collected_packages_mask & (1 << package_index)
        ]
        if uncollected_packages:
            return set(uncollected_packages)
        return {self.environment.base_position}

    def _find_first_action_to_nearest_target(self, state, target_positions):
        start_position = (state.row, state.column)
        visited = {start_position}
        queue = deque()
        for action, (row_change, column_change) in ACTION_MOVES.items():
            next_position = (state.row + row_change, state.column + column_change)
            if self._can_enter(next_position, state) and next_position not in visited:
                visited.add(next_position)
                queue.append((next_position, action))

        while queue:
            position, first_action = queue.popleft()
            if position in target_positions:
                return first_action
            for row_change, column_change in ACTION_MOVES.values():
                next_position = (position[0] + row_change, position[1] + column_change)
                if self._can_enter(next_position, state) and next_position not in visited:
                    visited.add(next_position)
                    queue.append((next_position, first_action))
        return None

    def _can_enter(self, position, state):
        row, column = position
        if not self.environment.is_passable(row, column, state.collected_packages_mask):
            return False
        return self.environment.layout[row][column] != TRAP
