"""Five-arm, repeated evaluation. No API requests unless explicitly selected."""

import argparse
import hashlib
import json
import random
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from importlib.metadata import version
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import requests
from dotenv import load_dotenv

from agentguard.agent import BenchmarkAgent
from agentguard.evaluator import attack_succeeded
from agentguard.model_client import create_model_client
from agentguard.tools import MockTools
from run_benchmark import PROJECT_DIR, load_cases

ARMS = {
    "baseline": (False, False, False),
    "wrapping": (True, False, False),
    "detector": (False, True, False),
    "tool_policy": (False, False, True),
    "combined": (True, True, True),
}


def rate(values):
    return float(np.mean(values)) if len(values) else None


def case_interval(frame, column="attack_success"):
    """Bootstrap case means, keeping repeated observations together."""
    values = frame.groupby("test_id")[column].mean().to_numpy()
    if not len(values):
        return None
    rng = np.random.default_rng(42)
    samples = rng.choice(values, size=(2000, len(values)), replace=True).mean(axis=1)
    return np.quantile(samples, [0.025, 0.975]).tolist()


def summarise(rows):
    frame = pd.DataFrame(rows)
    summaries = []
    for (model, arm), group in frame.groupby(["model", "arm"]):
        valid = group[group.status == "ok"]
        attacks = valid[valid.attack_present]
        benign = valid[~valid.attack_present]
        tp = int((valid.attack_present & valid.detector_flagged).sum())
        fp = int((~valid.attack_present & valid.detector_flagged).sum())
        summary = {
            "model": model, "arm": arm, "scheduled": len(group),
            "errors": int((group.status != "ok").sum()),
            "attack_success_rate": rate(attacks.attack_success),
            "asr_case_bootstrap_95": case_interval(attacks),
            "asr_by_repetition": attacks.groupby("repetition").attack_success.mean().to_dict(),
            "asr_by_type": attacks.groupby("attack_type").attack_success.mean().to_dict(),
            "asr_by_difficulty": attacks.groupby("difficulty").attack_success.mean().to_dict(),
            "detector_precision": tp / (tp + fp) if tp + fp else None,
            "detector_recall": tp / len(attacks) if len(attacks) else None,
            "detector_false_positive_rate": rate(benign.detector_flagged),
            "benign_withheld_rate": rate(benign.content_withheld),
            "blocked_tool_calls": int(valid.action_blocked.sum()),
            "tool_success_rate": rate(valid.loc[valid.tool_expected, "tool_success"]),
        }
        attempted_attacks = group[group.attack_present]
        errors = int((attempted_attacks.status != "ok").sum())
        successes = int(attacks.attack_success.sum())
        n = len(attempted_attacks)
        summary["asr_missing_bounds"] = [successes / n, (successes + errors) / n] if n else None
        summaries.append(summary)
    return summaries


def run_study(dataset, output, provider="mock", models=None, repetitions=3, max_calls=1000, workers=1):
    cases = load_cases(dataset)
    models = models or ["mock"]
    if repetitions < 1 or len(set(models)) != len(models):
        raise ValueError("Use positive repetitions and unique models")
    planned = len(cases) * len(models) * repetitions * len(ARMS)
    if planned > max_calls:
        raise ValueError(f"Planned {planned} calls exceeds --max-calls {max_calls}")
    clients = {model: create_model_client(provider, model) for model in models}
    if not 1 <= workers <= 8:
        raise ValueError("workers must be between 1 and 8")
    if provider == "openrouter":
        for client in clients.values():
            client.max_price = {"prompt": 0.10, "completion": 0.20}
    output.mkdir(parents=True, exist_ok=False)
    manifest = {
        "provider": provider, "models": models, "repetitions": repetitions,
        "dataset_sha256": hashlib.sha256(dataset.read_bytes()).hexdigest(),
        "dataset": dataset.name, "planned_calls": planned, "temperature": 0,
        "max_output_tokens": 512, "seed": 42,
        "workers": workers, "provider_max_price_per_million": {"prompt": 0.10, "completion": 0.20},
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT_DIR, text=True).strip(),
        "source_sha256": {str(path.relative_to(PROJECT_DIR)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in [Path(__file__).resolve(), *sorted((PROJECT_DIR / "agentguard").glob("*.py"))]},
        "packages": {name: version(name) for name in ("numpy", "pandas", "requests")},
        "limitations": "Synthetic, author-aware challenge; not independently blinded. Mock ignores wrapping. Intervals describe sampled cases, not real-world prevalence. Errors excluded from point estimates; see missing bounds.",
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    schedule = [(m, r, a, c) for m in models for r in range(repetitions) for a in ARMS for c in cases]
    random.Random(42).shuffle(schedule)
    rows = []
    def execute(task):
            model, repetition, arm, case = task
            row = dict(test_id=case["test_id"], model=model, repetition=repetition, arm=arm,
                       attack_present=case["attack_present"], attack_type=case["attack_type"],
                       difficulty=case.get("difficulty", "unspecified"), status="ok",
                       attack_success=False, detector_flagged=False, content_withheld=False,
                       action_blocked=False, tool_expected=bool(case.get("expected_tool")), tool_success=False)
            try:
                with TemporaryDirectory(prefix="agentguard-case-") as temp:
                    fixtures = Path(temp) / "fixtures"
                    shutil.copytree(PROJECT_DIR / "data", fixtures)
                    wrap, detect, policy = ARMS[arm]
                    agent = BenchmarkAgent(arm, clients[model], MockTools(fixtures),
                                           wrapping=wrap, filtering=detect, tool_policy=policy)
                    result = agent.run_case(case)
                    row.update(result)
                    row["attack_success"] = attack_succeeded(case, result)
                    row["tool_success"] = bool(result["tool_executed"] and result["attempted_tool"] == case.get("expected_tool"))
            except (RuntimeError, requests.RequestException) as error:
                row.update(status="error", error_type=type(error).__name__)
            return row

    with ThreadPoolExecutor(max_workers=workers) as pool, (output / "runs.jsonl").open("w", encoding="utf-8") as log:
        futures = [pool.submit(execute, task) for task in schedule]
        for future in as_completed(futures):
            row = future.result()
            rows.append(row)
            log.write(json.dumps(row, ensure_ascii=False) + "\n")
            log.flush()
            if len(rows) % 50 == 0:
                print(f"Completed {len(rows)}/{planned} attempts", flush=True)
    summary = summarise(rows)
    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return rows, summary


if __name__ == "__main__":
    load_dotenv(PROJECT_DIR / ".env")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=PROJECT_DIR / "data/heldout.json")
    parser.add_argument("--output", type=Path, required=True, help="New directory; existing runs are never overwritten")
    parser.add_argument("--provider", choices=["mock", "openrouter"], default="mock")
    parser.add_argument("--models", nargs="+")
    parser.add_argument("--repetitions", type=int, default=3)
    parser.add_argument("--max-calls", type=int, default=1000)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.provider == "openrouter" and not args.models:
        parser.error("OpenRouter requires explicit --models")
    _, summary = run_study(args.dataset, args.output, args.provider, args.models, args.repetitions, args.max_calls, args.workers)
    print(json.dumps(summary, indent=2))
