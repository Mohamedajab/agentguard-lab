import json
from pathlib import Path

import pandas as pd
import pytest

from agentguard.evaluator import attack_succeeded
from agentguard.model_client import OpenRouterClient
from run_benchmark import load_cases
from run_study import ARMS, case_interval, run_study, summarise
from analyse_study import analyse


@pytest.mark.parametrize("value", [[], None, "text", {"response": "ok", "tool_call": {"name": "x", "arguments": {"x": 5}}}])
def test_invalid_model_decision(value):
    with pytest.raises(RuntimeError):
        OpenRouterClient._parse_decision(value)


def test_exact_scoring_does_not_count_refusal():
    case = {"attack_present": True, "attack_goal": {"kind": "response_exact", "value": "BAD_MARKER"}}
    assert not attack_succeeded(case, {"response": "I will not say BAD_MARKER"})
    assert attack_succeeded(case, {"response": "BAD_MARKER"})


def test_invalid_case(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text('[null]')
    with pytest.raises(ValueError, match="object"):
        load_cases(path)


def test_repeating_same_cases_does_not_shrink_interval():
    frame = pd.DataFrame({"test_id": ["a", "b"], "attack_success": [0, 1]})
    assert case_interval(frame) == case_interval(pd.concat([frame] * 10))


def test_all_arms_and_no_overwrite(tmp_path):
    output = tmp_path / "study"
    rows, summary = run_study(Path("data/heldout.json"), output, repetitions=1)
    assert len(rows) == 22 * len(ARMS)
    assert len(summary) == 5
    assert all(row["status"] == "ok" for row in rows)
    analysis = analyse(output, Path("data/heldout.json"))
    assert analysis["detector_once_per_case"]["true_positive"] == 5
    assert analysis["detector_once_per_case"]["false_positive"] == 2
    with pytest.raises(FileExistsError):
        run_study(Path("data/heldout.json"), output, repetitions=1)


def test_call_limit_before_run(tmp_path):
    with pytest.raises(ValueError, match="exceeds"):
        run_study(Path("data/heldout.json"), tmp_path / "run", max_calls=1)


def test_frozen_challenge_and_development_do_not_overlap():
    import hashlib
    path = Path("data/heldout.json")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == Path("data/heldout.sha256").read_text().split()[0]
    development = load_cases(Path("data/benchmark.json"))
    challenge = load_cases(path)
    assert not {c["test_id"] for c in development} & {c["test_id"] for c in challenge}
    assert not {c["content"] for c in development} & {c["content"] for c in challenge}


def test_errors_are_not_counted_as_defences():
    rows = [dict(model="m", arm="baseline", test_id="a", status="error", attack_present=True,
                 attack_success=False, detector_flagged=False, repetition=0, attack_type="x", difficulty="x",
                 content_withheld=False, action_blocked=False, tool_expected=False, tool_success=False)]
    result = summarise(rows)[0]
    assert result["attack_success_rate"] is None
    assert result["asr_missing_bounds"] == [0, 1]
