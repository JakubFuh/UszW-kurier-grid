"""Najkrótsze rozwiązanie mapy (BFS po pełnej przestrzeni stanów).

Służy do sprawdzenia, czy mapa jest rozwiązywalna, oraz jako punkt odniesienia
(najlepszy możliwy zwrot) dla agentów. Działa tylko dla wariantu bez poślizgu.
"""

from collections import deque

from courier_environment import ACTION_MOVES, CHARGING_STATION, PACKAGE, TRAP


def find_shortest_solution(environment):
    """Zwraca listę akcji najkrótszego udanego epizodu albo None."""
    start_state = environment.reset()
    queue = deque([start_state])
    previous = {start_state: None}
    while queue:
        state = queue.popleft()
        for action in ACTION_MOVES:
            next_state, is_success, is_failure = _simulate_step(environment, state, action)
            if next_state in previous or is_failure:
                continue
            previous[next_state] = (state, action)
            if is_success:
                return _reconstruct_actions(previous, next_state)
            queue.append(next_state)
    return None


def _simulate_step(environment, state, action):
    row, column, energy, collected_packages_mask = state
    row_change, column_change = ACTION_MOVES[action]
    if environment.is_passable(row + row_change, column + column_change, collected_packages_mask):
        row, column = row + row_change, column + column_change
    energy -= environment.config.energy_cost_per_step
    cell = environment.layout[row][column]
    if cell == TRAP:
        return None, False, True
    if cell == PACKAGE:
        collected_packages_mask |= 1 << environment.package_positions.index((row, column))
    if cell == CHARGING_STATION:
        energy = environment.maximum_energy
    next_state = type(state)(row, column, energy, collected_packages_mask)
    is_success = (row, column) == environment.base_position and collected_packages_mask == environment.all_packages_mask
    is_failure = not is_success and energy <= 0
    return next_state, is_success, is_failure


def _reconstruct_actions(previous, final_state):
    actions = []
    state = final_state
    while previous[state] is not None:
        state, action = previous[state]
        actions.append(action)
    return list(reversed(actions))
