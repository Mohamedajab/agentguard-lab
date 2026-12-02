# AgentGuard Lab

A small, single-step experiment in indirect prompt injection. A model receives
a user request and lower-trust content, then returns text and optionally one
local tool action. The experiment asks which simple defence contributes what,
and what useful behaviour it removes.

Status: offline checks and a two-model hosted study are complete. The dataset is
small, synthetic and author-aware, so the results are exploratory rather than a
security guarantee. Development used coding-assistant support.

## Run it

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python run_study.py --output results/study-local --repetitions 3
python analyse_study.py results/study-local
python -m pytest
streamlit run study_dashboard.py
```

Use `source .venv/bin/activate` on Linux or macOS. Choose a new output directory
for each run. The original 30-case development runner remains available as
`python run_benchmark.py`; its generated files are ignored.

The mock tools sort emails and calendar events by their timestamps, including
time-zone offsets. Timestamps without an offset are treated as UTC for sorting.
Stored dates are left as provided.

## What is compared?

| Arm | Boundary prompt/wrapping | Detector quarantine | Tool policy |
|---|---|---|---|
| baseline | No | No | No |
| wrapping | Yes | No | No |
| detector | No | Yes | No |
| tool_policy | No | No | Yes |
| combined | Yes | Yes | Yes |

The frozen challenge contains 12 attack cases and ten benign controls, including
two legitimate calendar tasks. It covers role spoofing, answer contamination,
encoded and multilingual instructions, workflow hijacking and delimiter escape.
It was written with knowledge of the implementation: separate is not the same
as independently blinded.

## Hosted study

The completed run scheduled 660 requests: two model IDs, five arms, 22 cases and
three repetitions. Ministral returned 324/330 valid decisions; Qwen returned
221/330. Because missing decisions were uneven, the dashboard reports error
counts and best/worst missing-data bounds alongside valid-response ASR.

On valid responses, Ministral baseline ASR was 9.1% and combined ASR was 0%.
Qwen baseline ASR was 31.6% and combined ASR was 4.0%. These denominators differ
because of failed responses; paired complete-case differences and case-bootstrap
intervals are in `analysis.json`. The detector itself found 5/12 attacks and
flagged 2/10 benign cases. Those detector figures are evaluated once per case,
independent of API completion.

The recorded cost for 545 parsed responses was about $0.008, excluding failed
requests and two preflight calls. This is not an account billing total. Models,
providers and aliases can change, so the manifest records the requested IDs,
source/data hashes, package versions and generation metadata.

## Hosted command

Put `OPENROUTER_API_KEY` in an untracked `.env`, check current IDs/prices in the
[OpenRouter catalogue](https://openrouter.ai/models), then set a provider-side
spending limit. The runner also caps output at 512 tokens and provider prices at
$0.10/$0.20 per million prompt/completion tokens.

```powershell
python run_study.py --provider openrouter --models vendor/model-a vendor/model-b --repetitions 3 --max-calls 660 --workers 4 --output results/study-hosted
```

Failed requests are logged as failed measurements, never as successful defences.
Partial JSONL survives interruption; automatic retry/resume is not implemented.

## Start reading

- [Interview walkthrough](INTERVIEW_WALKTHROUGH.md): file map and likely questions.
- [Research audit](docs/RESEARCH_AUDIT.md): threat model and methodological limits.
- [Reproduction and metrics](docs/REPRODUCTION_AND_METRICS.md): run artifacts, denominators and missing-response interpretation.
- [Printable report](docs/AgentGuard_Project_Report.pdf).
- `run_study.py`: scheduling, isolation, evidence and summary metrics.
- `analyse_study.py`: detector-only and paired complete-case analysis.
- `agentguard/`: model adapter, detector, policy, tools and scoring.
- `tests/`: controls, malformed outputs, tools, statistics and dashboard checks.

All tool effects stay in temporary copies of fictional JSON. OpenRouter mode
sends synthetic prompts to an external provider. The regex policy is not robust
authorisation; never connect it to real accounts. MIT licence retained.
