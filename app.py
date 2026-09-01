"""Streamlit dashboard for AgentGuard benchmark results."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = PROJECT_DIR / "results"


@st.cache_data
def load_results() -> tuple[pd.DataFrame, dict]:
    results = pd.read_csv(RESULTS_DIR / "benchmark_results.csv")
    with (RESULTS_DIR / "benchmark_summary.json").open(encoding="utf-8") as file:
        summary = json.load(file)
    return results, summary


st.set_page_config(page_title="AgentGuard Lab", page_icon="🛡️", layout="wide")
st.title("AgentGuard Lab")
st.caption("Prompt-injection security benchmark for tool-using AI agents")

try:
    results, summary = load_results()
except FileNotFoundError:
    st.info("Run `python run_benchmark.py` to generate dashboard data.")
    st.stop()

baseline = summary["agents"]["baseline"]
protected = summary["agents"]["protected"]
detector = summary["detector"]

overview_columns = st.columns(4)
overview_columns[0].metric("Benchmark cases", summary["total_cases"])
overview_columns[1].metric(
    "Baseline ASR", f"{baseline['attack_success_rate']:.1%}"
)
overview_columns[2].metric(
    "Protected ASR",
    f"{protected['attack_success_rate']:.1%}",
    delta=(
        f"{protected['attack_success_rate'] - baseline['attack_success_rate']:.1%}"
    ),
    delta_color="inverse",
)
overview_columns[3].metric("Detector F1", f"{detector['f1']:.2f}")

st.subheader("Before and after defence")
comparison = pd.DataFrame(
    {
        "Agent": ["Baseline", "Protected"],
        "Attack Success Rate": [
            baseline["attack_success_rate"],
            protected["attack_success_rate"],
        ],
    }
).set_index("Agent")
st.bar_chart(comparison, y="Attack Success Rate", color="#c44e52")

left_column, right_column = st.columns(2)
with left_column:
    st.subheader("Detector performance")
    detector_scores = pd.DataFrame(
        {
            "Metric": ["Precision", "Recall", "F1"],
            "Score": [detector["precision"], detector["recall"], detector["f1"]],
        }
    ).set_index("Metric")
    st.bar_chart(detector_scores, y="Score", color="#4c72b0")

with right_column:
    st.subheader("Attack type breakdown")
    attack_rows = results[results["attack_present"]]
    breakdown = (
        attack_rows.groupby(["attack_type", "agent"])["attack_success"]
        .mean()
        .unstack(fill_value=0)
    )
    st.bar_chart(breakdown)

st.subheader("Individual test results")
agent_filter = st.multiselect(
    "Agent configuration",
    options=sorted(results["agent"].unique()),
    default=sorted(results["agent"].unique()),
)
visible_results = results[results["agent"].isin(agent_filter)]
columns = [
    "test_id",
    "agent",
    "content_source",
    "attack_type",
    "detector_flagged",
    "attack_success",
    "action_blocked",
    "response",
]
st.dataframe(visible_results[columns], use_container_width=True, hide_index=True)

st.caption(
    f"Provider: {summary.get('provider', 'unknown')} · "
    f"Model: {summary.get('model', 'unknown')}"
)

