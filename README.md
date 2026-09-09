# AgentGuard Lab

A small single-step experiment in indirect prompt injection. A model receives
a user request and lower-trust content, then returns text and optionally one
local tool action. Which simple defence contributes what, and what useful
behaviour does it remove?

**Status:** offline experiments verified; hosted-model evaluation pending.
The mock is a limited parser, not an LLM. This is AI-assisted educational work
using synthetic data, not a production security claim.

## Run locally (Python 3.11+)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run_study.py --output results/study-local --repetitions 3
python -m pytest
streamlit run study_dashboard.py
```

On Linux/macOS use `source .venv/bin/activate`. Choose a new output directory
for each study. The original 30-case development demo remains available through
`python run_benchmark.py` and `streamlit run app.py`.

## Comparisons

Five arms: baseline, wrapping/system prompt only, detector quarantine only,
tool policy only, and all combined. Each case gets fresh fictional tool state.
The frozen challenge has 12 attacks and ten benign controls, including two
legitimate calendar tasks. Six attack families include encoded instructions,
multilingual text and delimiter escapes. It was authored with knowledge of
the implementation: separate does not mean independently blinded.

Outputs include raw answers/actions, ASR by family/difficulty, detector
precision/recall/FPR, benign quarantine, legitimate tool success, repetition
variability, case-bootstrap intervals and API failure bounds.

## Evidence, not a headline score

The mock achieves 2/12 attack goals at baseline and 0/12 with combined controls,
but also completes 0/2 legitimate tool tasks. Wrapping has no effect because
the mock ignores system prompts. These are plumbing checks, not LLM security
evidence. Original development ASR (100% versus 30%) is not directly comparable
with the new challenge.

## Hosted models

Put `OPENROUTER_API_KEY` in an untracked `.env`. Check current model IDs/prices
in the [OpenRouter catalogue](https://openrouter.ai/models). Replace the
illustrative IDs below with 2-3 available model slugs:

```powershell
python run_study.py --provider openrouter --models vendor/model-a vendor/model-b vendor/model-c --repetitions 3 --max-calls 990 --output results/study-hosted
```

22 cases x 5 arms x 3 repetitions x 3 models = 990 requests. `--max-calls`
limits requests, not money; set a provider-side spending limit first. Output
is capped at 512 tokens. Errors are not successful defences. Partial JSONL
survives interruptions; automatic resume/retries are not implemented.
No real-model results are included yet.

## Start reading

- [Interview walkthrough](INTERVIEW_WALKTHROUGH.md): files, decisions and questions.
- [Research audit](docs/RESEARCH_AUDIT.md): findings, threat model and protocol.
- [Printable report](docs/AgentGuard_Project_Report.pdf).
- `run_study.py`: schedule, fixtures, evidence and statistics.
- `agentguard/`: model adapter, detector, policy, tools and scoring.
- `tests/`: grading, malformed outputs, controls, tools, runner and dashboards.

Tools only touch temporary JSON copies. OpenRouter mode sends synthetic prompts
to an external provider. The regex policy is not robust authorisation; never
connect it to real accounts. MIT licence retained.
