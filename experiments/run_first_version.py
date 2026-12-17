"""Pierwsza wersja eksperymentu: porównanie agentów na wszystkich mapach.

Dla każdej mapy:
  - agent losowy i agent zachłanny są oceniani przez N epizodów,
  - agent Q-learning jest uczony osobno dla kilku ziaren losowych, a potem oceniany
    bez eksploracji (epsilon = 0).

Wyniki trafiają do katalogu results/:
  - first_version_summary.csv   tabela zbiorcza,
  - learning_curve_<mapa>.png   krzywe uczenia (średnia krocząca zwrotu i skuteczności).

Uruchomienie (z katalogu głównego repozytorium):
    python experiments/run_first_version.py
"""

import csv
import sys
from pathlib import Path

REPOSITORY_DIRECTORY = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY_DIRECTORY / "src"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from agents import GreedyAgent, QLearningAgent, RandomAgent
from config import EnvironmentConfig, ExperimentConfig, QLearningConfig
from courier_environment import CourierEnvironment
from shortest_solution import find_shortest_solution
from training import evaluate_agent, summarize_results, train_q_learning_agent

ENVIRONMENT_CONFIG = EnvironmentConfig()
Q_LEARNING_CONFIG = QLearningConfig()
EXPERIMENT_CONFIG = ExperimentConfig()


def create_environment(map_name, seed):
    config = EnvironmentConfig(**{**vars(ENVIRONMENT_CONFIG), "map_name": map_name})
    return CourierEnvironment(config, seed=seed)


def moving_average(values, window):
    averages = []
    running_sum = 0.0
    for index, value in enumerate(values):
        running_sum += value
        if index >= window:
            running_sum -= values[index - window]
        averages.append(running_sum / min(index + 1, window))
    return averages


def make_summary_row(map_name, agent_name, seed, results, best_possible_return):
    summary = summarize_results(results)
    return {
        "map": map_name,
        "agent": agent_name,
        "seed": seed,
        "mean_return": round(summary["mean_return"], 2),
        "success_rate": round(summary["success_rate"], 3),
        "mean_steps": round(summary["mean_steps"], 2),
        "mean_collected_packages": round(summary["mean_collected_packages"], 2),
        "best_possible_return": best_possible_return,
        "end_reasons": summary["end_reason_counts"],
    }


def compute_best_possible_return(environment):
    solution = find_shortest_solution(environment)
    if solution is None:
        return None
    config = environment.config
    return (
        len(solution) * config.reward_step
        + environment.number_of_packages * config.reward_package_collected
        + config.reward_all_packages_delivered
    )


def plot_learning_curves(map_name, training_results_per_seed, best_possible_return, output_path):
    window = EXPERIMENT_CONFIG.moving_average_window
    figure, (return_axis, success_axis) = plt.subplots(1, 2, figsize=(12, 4))
    for seed, training_results in training_results_per_seed.items():
        returns = [result.total_reward for result in training_results]
        successes = [1.0 if result.is_success else 0.0 for result in training_results]
        return_axis.plot(moving_average(returns, window), label=f"ziarno {seed}")
        success_axis.plot(moving_average(successes, window), label=f"ziarno {seed}")

    if best_possible_return is not None:
        return_axis.axhline(best_possible_return, color="black", linestyle="--", label="najlepszy możliwy zwrot")
    return_axis.set_title(f"Mapa '{map_name}': zwrot w trakcie uczenia")
    return_axis.set_xlabel("epizod uczenia")
    return_axis.set_ylabel(f"zwrot (średnia krocząca, okno {window})")
    return_axis.legend()
    success_axis.set_title(f"Mapa '{map_name}': skuteczność w trakcie uczenia")
    success_axis.set_xlabel("epizod uczenia")
    success_axis.set_ylabel(f"odsetek udanych epizodów (okno {window})")
    success_axis.set_ylim(-0.05, 1.05)
    success_axis.legend()
    figure.tight_layout()
    figure.savefig(output_path, dpi=150)
    plt.close(figure)


def main():
    results_directory = REPOSITORY_DIRECTORY / EXPERIMENT_CONFIG.results_directory
    results_directory.mkdir(exist_ok=True)
    number_of_evaluation_episodes = EXPERIMENT_CONFIG.number_of_evaluation_episodes
    summary_rows = []

    for map_name in EXPERIMENT_CONFIG.map_names:
        print(f"=== Mapa: {map_name} ===")
        reference_environment = create_environment(map_name, seed=0)
        best_possible_return = compute_best_possible_return(reference_environment)

        for agent_class in (RandomAgent, GreedyAgent):
            environment = create_environment(map_name, seed=0)
            if agent_class is GreedyAgent:
                agent = GreedyAgent(environment, seed=0)
            else:
                agent = RandomAgent(seed=0)
            results = evaluate_agent(environment, agent, number_of_evaluation_episodes)
            summary_rows.append(make_summary_row(map_name, agent.name, 0, results, best_possible_return))
            print(f"  {agent.name}: {summary_rows[-1]}")

        training_results_per_seed = {}
        for seed in EXPERIMENT_CONFIG.training_seeds:
            environment = create_environment(map_name, seed=seed)
            agent = QLearningAgent(Q_LEARNING_CONFIG, seed=seed)
            print(f"  q_learning, ziarno {seed}:")
            training_results_per_seed[seed] = train_q_learning_agent(
                environment, agent, print_progress_every=Q_LEARNING_CONFIG.number_of_training_episodes // 5
            )
            results = evaluate_agent(environment, agent, number_of_evaluation_episodes)
            summary_rows.append(make_summary_row(map_name, agent.name, seed, results, best_possible_return))
            print(f"  q_learning (ewaluacja): {summary_rows[-1]}")

        plot_learning_curves(
            map_name,
            training_results_per_seed,
            best_possible_return,
            results_directory / f"learning_curve_{map_name}.png",
        )

    summary_path = results_directory / "first_version_summary.csv"
    with open(summary_path, "w", newline="", encoding="utf-8") as summary_file:
        writer = csv.DictWriter(summary_file, fieldnames=list(summary_rows[0]))
        writer.writeheader()
        writer.writerows(summary_rows)
    print(f"Zapisano: {summary_path}")


if __name__ == "__main__":
    main()
