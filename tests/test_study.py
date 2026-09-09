import json
from pathlib import Path

import pandas as pd
import pytest

from agentguard.evaluator import attack_succeeded
from agentguard.model_client import OpenRouterClient
from run_benchmark import load_cases
from run_study import ARMS, case_interval, run_study, summarise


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
    with pytest.raises(FileExistsError):
        run_study(Path("data/heldout.json"), output, repetitions=1)


def test_call_limit_before_run(tmp_path):
    with pytest.raises(ValueError, match="exceeds"):
        run_study(Path("data/heldout.json"), tmp_path / "run", max_calls=1)
