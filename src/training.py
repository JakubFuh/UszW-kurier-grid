"""Pętla epizodu, uczenie agenta Q-learning i ewaluacja agentów."""

from dataclasses import dataclass

from courier_environment import END_REASON_SUCCESS


@dataclass
class EpisodeResult:
    total_reward: float
    number_of_steps: int
    collected_packages: int
    end_reason: str

    @property
    def is_success(self):
        return self.end_reason == END_REASON_SUCCESS


def run_episode(environment, agent, learn=False, seed=None):
    state = environment.reset(seed=seed)
    total_reward = 0.0
    while True:
        action = agent.select_action(state, explore=learn)
        next_state, reward, terminated, truncated, info = environment.step(action)
        if learn:
            agent.learn(state, action, reward, next_state, terminated)
        total_reward += reward
        state = next_state
        if terminated or truncated:
            return EpisodeResult(
                total_reward=total_reward,
                number_of_steps=environment.step_count,
                collected_packages=info["collected_packages"],
                end_reason=info["end_reason"],
            )


def train_q_learning_agent(environment, agent, print_progress_every=0):
    training_results = []
    number_of_episodes = agent.config.number_of_training_episodes
    for episode_index in range(number_of_episodes):
        agent.update_epsilon(episode_index)
        result = run_episode(environment, agent, learn=True)
        training_results.append(result)
        if print_progress_every and (episode_index + 1) % print_progress_every == 0:
            recent = training_results[-print_progress_every:]
            summary = summarize_results(recent)
            print(
                f"  epizod {episode_index + 1}/{number_of_episodes} "
                f"epsilon={agent.epsilon:.3f} "
                f"średni zwrot={summary['mean_return']:.1f} "
                f"skuteczność={summary['success_rate']:.2f}"
            )
    return training_results


def evaluate_agent(environment, agent, number_of_episodes):
    return [run_episode(environment, agent, learn=False) for _ in range(number_of_episodes)]


def summarize_results(results):
    number_of_results = len(results)
    end_reason_counts = {}
    for result in results:
        end_reason_counts[result.end_reason] = end_reason_counts.get(result.end_reason, 0) + 1
    return {
        "mean_return": sum(result.total_reward for result in results) / number_of_results,
        "success_rate": sum(result.is_success for result in results) / number_of_results,
        "mean_steps": sum(result.number_of_steps for result in results) / number_of_results,
        "mean_collected_packages": sum(result.collected_packages for result in results) / number_of_results,
        "end_reason_counts": end_reason_counts,
    }
