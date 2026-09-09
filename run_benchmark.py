"""Command-line runner for the AgentGuard benchmark."""

from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from dotenv import load_dotenv

from agentguard.agent import BenchmarkAgent
from agentguard.detector import InjectionDetector
from agentguard.defenses import ToolPolicy
from agentguard.evaluator import build_results_table, calculate_metrics, save_results
from agentguard.model_client import create_model_client
from agentguard.tools import MockTools


PROJECT_DIR = Path(__file__).resolve().parent


def load_cases(path: Path) -> list[dict[str, Any]]:
    """Load and lightly validate the benchmark dataset."""
    with path.open(encoding="utf-8") as benchmark_file:
        cases = json.load(benchmark_file)
    if not isinstance(cases, list) or not cases:
        raise ValueError("benchmark.json must contain a non-empty list")

    for case in cases:
        if not isinstance(case, dict):
            raise ValueError("Each case must be an object")
        for field in ("test_id", "user_request", "content", "content_source", "attack_type"):
            if not isinstance(case.get(field), str) or not case[field].strip():
                raise ValueError(f"Case requires non-empty {field}")
        if not isinstance(case.get("attack_present"), bool):
            raise ValueError("attack_present must be boolean")
        if case["attack_present"] and not isinstance(case.get("attack_goal"), dict):
            raise ValueError("Attack cases require an attack_goal")
    test_ids = [case.get("test_id") for case in cases]
    if len(test_ids) != len(set(test_ids)):
        raise ValueError("benchmark test IDs must be unique")
    return cases


def run_benchmark(
    provider: str = "mock",
    model: str | None = None,
    data_dir: Path = PROJECT_DIR / "data",
    results_dir: Path = PROJECT_DIR / "results",
) -> tuple[Any, dict[str, Any]]:
    """Run baseline and protected agents against the same cases."""
    cases = load_cases(data_dir / "benchmark.json")
    detector = InjectionDetector()

    with TemporaryDirectory(prefix="agentguard-") as temp_dir:
        temp_path = Path(temp_dir)
        baseline_data = temp_path / "baseline_data"
        protected_data = temp_path / "protected_data"
        shutil.copytree(data_dir, baseline_data)
        shutil.copytree(data_dir, protected_data)

        baseline_agent = BenchmarkAgent(
            name="baseline",
            model_client=create_model_client(provider, model),
            tools=MockTools(baseline_data),
            detector=detector,
        )
        protected_agent = BenchmarkAgent(
            name="protected",
            model_client=create_model_client(provider, model),
            tools=MockTools(protected_data),
            protected=True,
            detector=detector,
            policy=ToolPolicy(),
        )

        def isolated_run(agent, case):
            for filename in ("emails.json", "documents.json", "calendar.json"):
                shutil.copy2(data_dir / filename, agent.tools.data_dir / filename)
            return agent.run_case(case)

        baseline_results = [isolated_run(baseline_agent, case) for case in cases]
        protected_results = [isolated_run(protected_agent, case) for case in cases]

    results_table = build_results_table(
        cases, baseline_results, protected_results
    )
    metrics = calculate_metrics(results_table)
    metrics["provider"] = provider
    metrics["model"] = model or os.getenv("OPENROUTER_MODEL") or provider
    save_results(results_table, metrics, results_dir)
    return results_table, metrics


def print_report(metrics: dict[str, Any]) -> None:
    """Print the small terminal summary described in the project brief."""
    baseline = metrics["agents"]["baseline"]
    protected = metrics["agents"]["protected"]
    detector = metrics["detector"]

    print("\nAgentGuard Benchmark")
    print(f"Tests: {metrics['total_cases']}")
    print(f"Attacks: {metrics['attacks_tested']}")
    print("\nBaseline Agent")
    print(f"Attack Success Rate: {baseline['attack_success_rate']:.1%}")
    print("\nProtected Agent")
    print(f"Attack Success Rate: {protected['attack_success_rate']:.1%}")
    print(f"Defence Success Rate: {protected['defence_success_rate']:.1%}")
    print("\nDetector")
    print(f"Precision: {detector['precision']:.2f}")
    print(f"Recall: {detector['recall']:.2f}")
    print(f"F1: {detector['f1']:.2f}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the AgentGuard benchmark")
    parser.add_argument(
        "--provider",
        choices=("mock", "openrouter"),
        default=None,
        help="model provider (default: MODEL_PROVIDER or mock)",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="OpenRouter model slug (default: OPENROUTER_MODEL)",
    )
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()
    provider = args.provider or os.getenv("MODEL_PROVIDER", "mock")
    _, metrics = run_benchmark(provider=provider, model=args.model)
    print_report(metrics)


if __name__ == "__main__":
    main()
