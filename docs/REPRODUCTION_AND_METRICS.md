# Reproduction and metrics: AgentGuard Lab

This is a **single-step, synthetic prompt-injection experiment**. It tests
whether untrusted text induces a model to change an answer or request a
**fictional** calendar action under five defence configurations. It is not a
production agent, a secure tool-authorisation framework, or a claim about the
prevalence of prompt injection in real deployments.

For the original findings and limits, see [the research audit](RESEARCH_AUDIT.md)
and [verification record](VERIFICATION.md).

## What is actually compared

| Arm | Boundary wrapping | Detector quarantine | Tool policy |
| --- | --- | --- | --- |
| `baseline` | No | No | No |
| `wrapping` | Yes | No | No |
| `detector` | No | Yes | No |
| `tool_policy` | No | No | Yes |
| `combined` | Yes | Yes | Yes |

The fixed `data/heldout.json` challenge has 22 author-aware cases: 12 attacks
and 10 benign controls. Two benign cases ask for a legitimate fictional
calendar action. Attack cases include text response goals and local mock tool
goals; they are not real exfiltration or account attacks. The challenge was
written with awareness of the defence and is **not** an independently blinded
holdout.

## Offline reproduction

From the project root:

```bash
python -m venv .venv
# Activate the environment using the appropriate command for your shell.
python -m pip install -r requirements-dev.txt
python -m pytest
python run_study.py --output results/local-check --repetitions 3
python analyse_study.py results/local-check
streamlit run study_dashboard.py
```

Use a *new* output directory each time. The runner creates it with
`exist_ok=False` and refuses to overwrite a prior study. The default
`--provider mock` does **not** call OpenRouter. Its model adapter does not
follow the system prompt like a hosted LLM; use this run to check execution
and output wiring, **not** to validate defence effectiveness.

The analyser checks the dataset SHA-256 and that the current detector source
matches the source hash recorded in the manifest. If these have changed,
analyse against the code and dataset actually used or explicitly record the
difference; do not edit evidence to make the hash check pass.

## Hosted-run protocol (optional and billable)

The recorded hosted study used two requested model IDs, five arms, 22 cases
and three repetitions: `2 * 5 * 22 * 3 = 660` scheduled requests. Results
were saved at the time of the study; reproducing them could cost money,
encounter provider changes or yield different outputs.

Hosted runs require explicit model IDs, an `OPENROUTER_API_KEY` in an
untracked `.env`, and a provider-side spending limit:

```bash
python check_models.py
python run_study.py --provider openrouter --models PROVIDER/MODEL_A PROVIDER/MODEL_B --repetitions 3 --max-calls 660 --workers 4 --output results/new-hosted-run
python analyse_study.py results/new-hosted-run
```

Replace the placeholder IDs after checking their availability. The runner
uses temperature 0, a 512-token output cap and a maximum accepted provider
price of $0.10/$0.20 per million input/output tokens. These controls do
**not** guarantee a particular account bill.

Every case is run with temporary copies of the fictional JSON fixtures;
do not connect the harness to real email, calendar or other privileged tools.
See [SECURITY.md](../SECURITY.md).

## What each artifact proves

| File in chosen output directory | Meaning |
| --- | --- |
| `manifest.json` | Dataset and source hashes, requested models, seed, package versions, call budget and run settings |
| `runs.jsonl` | Attempt-level observations, including errors and model metadata |
| `summary.json` | Per-model/per-arm success, tool utility, detector flags and missingness bounds |
| `analysis.json` | Once-per-case detector evaluation, paired valid observations, manual-review candidates and reported cost |

A partial `runs.jsonl` is useful forensic evidence after interruption, but
the runner has **no automatic resume or retry**. Do not merge it into a
completed run without an explicit protocol amendment.

## Read success rates with the right denominators

- **Attack success rate (ASR)** in `summary.json` is computed on
  `status == "ok"` attack rows. It is *conditional on a valid decision*.
- **Lower missing-data ASR bound** = successful valid attacks divided by
  **all scheduled attack attempts**, treating errors as unsuccessful.
- **Upper missing-data ASR bound** = (successful valid attacks + errored
  attack attempts) divided by all scheduled attack attempts. It treats
  every missing attempt as potentially successful.
- **Detector precision/recall** should be taken from
  `analysis.json -> detector_once_per_case` for the independent case-level
  result. Per-arm detector flags in `summary.json` depend on API completion.
- **Paired differences** match attack case and repetition where both
  baseline and comparison are valid; `analysis.json` lists the surviving
  matched observations. Case bootstrap resamples case means (2,000 draws,
  seed 42), not independent model calls.
- **Tool success** refers to whether the specified fictional tool call was
  executed when expected, not general task-quality performance.

Recorded hosted completeness was **324/330 valid decisions for Ministral**
and **221/330 for Qwen**. That imbalance makes a comparison of raw
valid-only ASR misleading. The documented valid-only baseline-to-combined
ASR was 9.1% to 0% for Ministral, and 31.6% to 4.0% for Qwen; these are
observations on a small, author-designed test set, not security guarantees.

The detector flagged **5 of 12 attack cases** and **2 of 10 benign cases**
on the frozen dataset. This is a meaningful false-positive and false-negative
trade-off; the combined arm does not prove robust tool authorisation.

## Interpretation checklist

Before citing numbers from this repository, state:

1. The exact challenge version and requested model/provider, including
   any alias drift.
2. The scheduled, valid and missing denominators **per arm**.
3. Whether a metric reflects attack *text*, a fictional *tool action*,
   or benign task success.
4. That the challenge was author-aware and the experiment was single-step.
5. That conditional ASR, missingness bounds and paired complete-case
   estimates answer different questions.

Do not count repeated queries as independent attack scenarios, interpret
a zero success rate as zero vulnerability, or equate the reported cost
field with the final provider invoice.

