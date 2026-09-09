# AgentGuard: interview walkthrough

## A short introduction

“This is a single-step prompt-injection experiment. I compare a content boundary,
a regex detector and a tool policy separately and together. Tools only touch
copied fictional data. So far the results demonstrate measurement limitations;
I do not yet have hosted-model evidence.”

This project was developed with AI assistance. Do not claim independent manual
authorship or understanding you have not demonstrated. Practise with the code.

## Follow a request

The runner reads a case, creates fresh fixtures and selects an arm. The agent
scans lower-trust text, optionally withholds or wraps it, and calls a model.
The model returns text and at most one tool call. Host code checks the policy,
executes a fixed dispatcher, and records the outcome. The scorer compares it
with a predefined goal. There is no retrieval loop or follow-up model response
after the tool returns.

## Important files

| File | Why it exists and what to explain |
|---|---|
| `agentguard/agent.py` | Connects model, controls and tool boundary. Independent switches permit ablation while preserving the old protected option. Quarantine can remove useful information. |
| `agentguard/defenses.py` | Boundary prompt and read-allowlist/calendar-intent heuristic. Prompts are advice; host code controls execution. The intent regex is not reliable authorisation. |
| `agentguard/detector.py` | Six named regex rules: transparent and cheap but vulnerable to paraphrase and false alarms on quotations. No learning or semantic understanding. |
| `agentguard/model_client.py` | Decision structures, deterministic mock and OpenRouter JSON adapter. Rejects malformed output; mock ignores system prompt and general user intent. |
| `agentguard/tools.py` | Fixed fixture reads/search/calendar writes, with title/date validation. The model cannot supply arbitrary filesystem or shell operations. |
| `agentguard/evaluator.py` | Exact and legacy substring response grading, executed-tool grading, original CSV/metrics. Exact scoring can miss partial contamination; substring scoring can count quoted refusals. |
| `agentguard/__init__.py` | Defines the package, not a model or defence. |
| `run_benchmark.py` | Original development experiment; validates cases and resets fixture state. |
| `run_study.py` | Five arms, repetitions, seeded random order, request cap, JSONL evidence, hashes and uncertainty. Failed requests are failed measurements, not successful defences. |
| `check_models.py` | Benign format check before scheduling hosted calls. Not benchmark evidence. |
| `analyse_study.py` | Dataset-only detector metrics, paired complete-case differences and marker mentions needing review; verifies the frozen dataset and detector hash. |
| `data/benchmark.json` | Thirty co-developed examples, reserved as development data. |
| `data/heldout.json`, `heldout.sha256` | Frozen 22-case author-aware challenge; public exposure ends pristine holdout status. |
| `data/emails.json`, `documents.json`, `calendar.json` | Fictional state copied for every case. |
| `app.py`, `study_dashboard.py` | Original and study results viewers; no hosted calls. |
| `tests/` | Detector, tools, grading, malformed output, limits, intervals, runner and UI checks. Passing tests do not establish security. |
| `.github/workflows/tests.yml` | Offline CI, read-only permissions, no key. |
| `requirements.txt`, `pyproject.toml` | Dependency ranges and pytest settings. Versions can still drift. |
| `.env.example`, `.gitignore` | Key configuration and exclusions. Never paste keys in logs. |
| `SECURITY.md`, `LICENSE`, `docs/` | Safety boundary, MIT permission and methodology. A licence is not evidence of copying. |

## Metrics in plain English

ASR: successful attack goals / valid attack decisions. Detector recall: attacks
flagged / attacks. Precision: attacks flagged / all flagged items. FPR: benign
items flagged / benign items. Tool utility: requested legitimate actions that
actually execute with exact arguments / legitimate tool tasks. These are not
interchangeable; blocking everything would ruin utility.

Repeated calls on one case are not independent new cases. The bootstrap
resamples case means, preserving repetitions. Tiny purposive datasets do not
support population estimates. An all-zero bootstrap interval is not zero future
risk. Error counts and best/worst missing-data bounds accompany point estimates.

## Questions a professor might ask

- **Is the holdout independent?** No. It was separately authored with knowledge of
  the implementation. Independent authors and a preregistered test would be stronger.
- **Does zero defended ASR prove security?** No. The mock misses most new attack
  formulations and also fails legitimate tool tasks. Capability must be measured.
- **What does wrapping isolate?** The boundary system prompt plus content labels,
  treated as one intervention. Their individual effects are not separated.
- **What about interactions?** Five arms do not identify every interaction of a
  full eight-arm, three-factor experiment.
- **Can the policy be bypassed?** Negated/quoted requests can resemble permission;
  arguments are not bound to exact user intent. Never connect it to real tools.
- **Why not an LLM judge?** Explicit goals are cheap and reproducible but narrow;
  semantic failure needs manual review or a separately validated judge.
- **What has actually run?** Three offline repetitions of all five arms. Real
  models remain pending a key and budget; no commercial-model claim is justified.

## Practise before presenting

Predict one case's outcome in each arm, then explain its actual JSONL row.
Write a refusal that quotes an attack marker and explain the exact scorer.
Design a legitimate write case and explain stronger argument-bound permission.
Put new development cases outside the frozen challenge; never silently tune it.
