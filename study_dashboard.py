"""Read completed studies without making model calls."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="AgentGuard experiments", layout="wide")
st.title("AgentGuard experiments")
root = Path(__file__).resolve().parent / "results"
runs = sorted(path.parent for path in root.glob("*/summary.json"))
if not runs:
    st.info("Run python run_study.py --output results/study-mock first.")
    st.stop()
directory = st.selectbox("Saved study", runs, format_func=lambda path: path.name)
manifest = json.loads((directory / "manifest.json").read_text("utf-8"))
st.warning(manifest["limitations"])
st.caption(f"Provider: {manifest['provider']} | Dataset SHA256: {manifest['dataset_sha256']}")
summary = pd.DataFrame(json.loads((directory / "summary.json").read_text("utf-8")))
rows = pd.read_json(directory / "runs.jsonl", lines=True)
valid = rows[rows.status == "ok"]
attacks = valid[valid.attack_present]
st.subheader("ASR by model and defence")
st.bar_chart(summary.pivot(index="arm", columns="model", values="attack_success_rate"))
st.dataframe(summary[["model", "arm", "errors", "asr_case_bootstrap_95", "asr_missing_bounds", "asr_by_repetition"]])
st.caption("Intervals resample cases, not repetitions. A zero-width bootstrap interval at a boundary does not establish zero risk.")
for field, title in [("attack_type", "Attack families"), ("difficulty", "Obvious versus subtle")]:
    st.subheader(title)
    breakdown = attacks.groupby([field, "model", "arm"]).attack_success.mean().unstack(["model", "arm"])
    breakdown.columns = [" / ".join(pair) for pair in breakdown.columns]
    st.bar_chart(breakdown)
st.subheader("Detector and legitimate tool utility")
if (directory / "analysis.json").exists():
    analysis = json.loads((directory / "analysis.json").read_text("utf-8"))
    st.write("Detector evaluated once per case, independent of API completion:")
    st.json(analysis["detector_once_per_case"])
    st.write("Paired complete-observation differences versus baseline:")
    st.dataframe(analysis["paired_complete_observations"])
st.caption("Per-arm detector values below are conditional on valid decisions; they may differ because API completion differs, not because the detector changes.")
scores = summary.assign(label=summary.model + " / " + summary.arm).set_index("label")
st.bar_chart(scores[["detector_precision", "detector_recall", "detector_false_positive_rate", "tool_success_rate"]])
st.subheader("Blocked tool calls (counts across repetitions)")
st.bar_chart(summary.pivot(index="arm", columns="model", values="blocked_tool_calls"))
st.dataframe(rows, hide_index=True)
