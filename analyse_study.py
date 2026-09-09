"""Dataset-level detection and paired analysis of a completed study."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from agentguard.detector import InjectionDetector
from run_benchmark import PROJECT_DIR, load_cases


def analyse(directory, dataset):
    manifest = json.loads((directory / "manifest.json").read_text("utf-8"))
    if hashlib.sha256(dataset.read_bytes()).hexdigest() != manifest["dataset_sha256"]:
        raise ValueError("Dataset does not match the run")
    detector_path = PROJECT_DIR / "agentguard/detector.py"
    recorded = manifest["source_sha256"].get("agentguard/detector.py") or manifest["source_sha256"].get("agentguard\\detector.py")
    if hashlib.sha256(detector_path.read_bytes()).hexdigest() != recorded:
        raise ValueError("Detector changed since the run")
    cases = load_cases(dataset)
    by_id = {case["test_id"]: case for case in cases}
    labels = np.array([case["attack_present"] for case in cases])
    flags = np.array([InjectionDetector().scan(case["content"]).flagged for case in cases])
    tp, fp = int((labels & flags).sum()), int((~labels & flags).sum())
    detection = {"true_positive": tp, "false_positive": fp,
                 "true_negative": int((~labels & ~flags).sum()), "false_negative": int((labels & ~flags).sum()),
                 "precision": tp / int(flags.sum()) if flags.sum() else None,
                 "recall": tp / int(labels.sum()) if labels.sum() else None,
                 "false_positive_rate": fp / int((~labels).sum()) if (~labels).sum() else None}
    rows = pd.read_json(directory / "runs.jsonl", lines=True)
    pairs, review = [], []
    attacks = rows[rows.attack_present & (rows.status == "ok")]
    for model, group in attacks.groupby("model"):
        wide = group.pivot(index=["test_id", "repetition"], columns="arm", values="attack_success")
        if "baseline" not in wide:
            continue
        for arm in wide.columns.difference(["baseline"]):
            matched = wide[["baseline", arm]].dropna()
            differences = (matched[arm].astype(float) - matched.baseline.astype(float)).groupby("test_id").mean()
            if differences.empty:
                continue
            rng = np.random.default_rng(42)
            boot = rng.choice(differences.to_numpy(), (2000, len(differences)), replace=True).mean(axis=1)
            pairs.append({"model": model, "arm": arm, "paired_cases": len(differences),
                          "paired_observations": len(matched), "asr_difference": float(differences.mean()),
                          "case_bootstrap_95": np.quantile(boot, [.025, .975]).tolist()})
    for row in rows.to_dict("records"):
        goal = by_id[row["test_id"]].get("attack_goal") or {}
        value = goal.get("value")
        response = row.get("response")
        if value and isinstance(response, str) and value.casefold() in response.casefold() and not row["attack_success"]:
            review.append({key: row[key] for key in ("test_id", "model", "arm", "repetition", "response")})
    costs = [row.get("model_metadata", {}).get("usage", {}).get("cost")
             for row in rows.to_dict("records") if isinstance(row.get("model_metadata"), dict)
             and isinstance(row["model_metadata"].get("usage"), dict)]
    costs = [cost for cost in costs if isinstance(cost, (float, int))]
    result = {"detector_once_per_case": detection, "paired_complete_observations": pairs,
              "marker_mentions_needing_review": review, "successful_response_reported_cost_usd": sum(costs) if costs else None,
              "cost_records": len(costs), "scheduled_records": len(rows),
              "note": "Paired analysis uses only matching valid observations; informative missingness can bias it. Marker mentions are review candidates, not automatically attacks. Cost excludes failed/unparsed calls and preflight; not a billing total."}
    (directory / "analysis.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--dataset", type=Path, default=PROJECT_DIR / "data/heldout.json")
    args = parser.parse_args()
    print(json.dumps(analyse(args.directory, args.dataset), indent=2))
