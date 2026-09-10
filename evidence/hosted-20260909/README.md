# Hosted study evidence

Completed 9 September 2026 using the frozen 22-case synthetic challenge.

- `manifest.json`: protocol, model IDs, hashes and local package versions.
- `runs.jsonl`: one record for each of 660 scheduled attempts.
- `summary.json`: per-model/per-arm metrics and missing-data bounds.
- `analysis.json`: detector-only results, paired complete cases and cost caveat.

The source hash points to commit `45d789f`, which was created before the study.
Later commits document and display the unchanged results. The evidence contains
no API key; model prompts and responses are fictional benchmark content.

Qwen returned many invalid/error decisions. Do not calculate a single aggregate
ASR without showing completion rates and the supplied missing-data bounds.
