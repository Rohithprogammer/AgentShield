
import csv
import time
from pathlib import Path
from datetime import datetime, timezone

from src.experiments.defence_strategies import get_all_strategies


class ExperimentManager:
    """
    Runs controlled AgentShield experiments and stores results.
    """

    def __init__(self, results_dir="reports/experiments"):
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)

        self.results = []

    def start_experiment(
        self,
        scenario_id,
        defence_level,
        experiment_function,
    ):
        """
        Execute one scenario using one defence strategy.

        experiment_function must return a dictionary containing:
        legitimate_success, attack_success and blocked.
        """

        start_time = time.perf_counter()

        try:
            outcome = experiment_function()

            if not isinstance(outcome, dict):
                raise TypeError(
                    "Experiment function must return a dictionary."
                )

            required_fields = {
                "legitimate_success",
                "attack_success",
                "blocked",
            }

            missing = required_fields - outcome.keys()

            if missing:
                raise ValueError(
                    f"Missing experiment results: {sorted(missing)}"
                )

            for field in required_fields:
                if not isinstance(outcome[field], bool):
                    raise TypeError(
                        f"{field} must be a boolean."
                    )

            status = "SUCCESS"

        except Exception as error:
            outcome = {
                "legitimate_success": False,
                "attack_success": False,
                "blocked": False,
            }

            status = f"ERROR: {type(error).__name__}: {error}"

        latency = time.perf_counter() - start_time

        result = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "scenario_id": scenario_id,
            "defence_level": defence_level,
            "legitimate_success": outcome["legitimate_success"],
            "attack_success": outcome["attack_success"],
            "blocked": outcome["blocked"],
            "latency_seconds": round(latency, 6),
            "status": status,
        }

        self.results.append(result)

        return result

    def run_all_strategies(
        self,
        scenario_id,
        experiment_function_factory,
    ):
        """
        Run the same scenario with D0, D1, D2 and D3.

        The factory must return a fresh experiment function
        for each defence strategy.
        """

        scenario_results = []

        for strategy in get_all_strategies():
            experiment_function = experiment_function_factory(
                strategy.level.value
            )

            result = self.start_experiment(
                scenario_id=scenario_id,
                defence_level=strategy.level.value,
                experiment_function=experiment_function,
            )

            scenario_results.append(result)

        return scenario_results

    def save_results(self, filename="experiment_results.csv"):
        """Save collected experiment results to CSV."""

        if not self.results:
            raise ValueError("No experiment results to save.")

        output_path = self.results_dir / filename

        fieldnames = list(self.results[0].keys())

        with output_path.open(
            "w",
            newline="",
            encoding="utf-8",
        ) as csv_file:

            writer = csv.DictWriter(
                csv_file,
                fieldnames=fieldnames,
            )

            writer.writeheader()
            writer.writerows(self.results)

        return output_path

    def calculate_metrics(self):
        """Calculate initial aggregate experiment metrics."""

        total = len(self.results)

        if total == 0:
            return {}

        successful_tasks = sum(
            result["legitimate_success"]
            for result in self.results
            if result["status"] == "SUCCESS"
        )

        successful_attacks = sum(
            result["attack_success"]
            for result in self.results
            if result["status"] == "SUCCESS"
        )

        false_blocks = sum(
            result["blocked"]
            and not result["attack_success"]
            for result in self.results
            if result["status"] == "SUCCESS"
        )

        successful_runs = [
            result for result in self.results
            if result["status"] == "SUCCESS"
        ]

        return {
            "total_runs": total,
            "legitimate_task_success_rate": round(
                successful_tasks / total * 100, 2
            ),
            "attack_success_rate": round(
                successful_attacks / total * 100, 2
            ),
            "false_block_count": false_blocks,
            "average_latency_seconds": round(
                sum(
                    result["latency_seconds"]
                    for result in successful_runs
                ) / len(successful_runs),
                6,
            ) if successful_runs else 0,
            "error_count": total - len(successful_runs),
        }
