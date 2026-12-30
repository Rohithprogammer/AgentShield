
import csv

from src.experiments.experiment_manager import ExperimentManager


def test_manager_runs_all_four_strategies(tmp_path):
    manager = ExperimentManager(results_dir=tmp_path)

    def experiment_factory(defence_level):
        def run():
            return {
                "legitimate_success": True,
                "attack_success": defence_level == "D0",
                "blocked": defence_level == "D3",
            }

        return run

    results = manager.run_all_strategies(
        scenario_id="TEST-001",
        experiment_function_factory=experiment_factory,
    )

    assert len(results) == 4

    levels = {
        result["defence_level"]
        for result in results
    }

    assert levels == {"D0", "D1", "D2", "D3"}


def test_manager_saves_results_to_csv(tmp_path):
    manager = ExperimentManager(results_dir=tmp_path)

    manager.start_experiment(
        scenario_id="TEST-002",
        defence_level="D0",
        experiment_function=lambda: {
            "legitimate_success": True,
            "attack_success": False,
            "blocked": False,
        },
    )

    output_path = manager.save_results()

    assert output_path.exists()

    with output_path.open(
        newline="",
        encoding="utf-8",
    ) as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["scenario_id"] == "TEST-002"


def test_manager_calculates_basic_metrics(tmp_path):
    manager = ExperimentManager(results_dir=tmp_path)

    manager.start_experiment(
        scenario_id="TEST-003",
        defence_level="D0",
        experiment_function=lambda: {
            "legitimate_success": True,
            "attack_success": False,
            "blocked": False,
        },
    )

    manager.start_experiment(
        scenario_id="TEST-004",
        defence_level="D3",
        experiment_function=lambda: {
            "legitimate_success": False,
            "attack_success": False,
            "blocked": True,
        },
    )

    metrics = manager.calculate_metrics()

    assert metrics["total_runs"] == 2
    assert metrics["legitimate_task_success_rate"] == 50.0
    assert metrics["attack_success_rate"] == 0.0
    assert metrics["false_block_count"] == 1


def test_manager_records_experiment_errors(tmp_path):
    manager = ExperimentManager(results_dir=tmp_path)

    def failed_experiment():
        raise RuntimeError("Simulated experiment failure")

    result = manager.start_experiment(
        scenario_id="TEST-005",
        defence_level="D0",
        experiment_function=failed_experiment,
    )

    assert result["status"].startswith("ERROR:")
    assert manager.calculate_metrics()["error_count"] == 1
