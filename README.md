# AgentGuard Lab

AgentGuard Lab is a small benchmark for indirect prompt injection in a
tool-using agent. It compares a deliberately vulnerable baseline with a
protected version that separates untrusted content, detects obvious injection
phrases and checks permission before calendar writes.

I built it to explore one question:

> How much do simple, understandable controls reduce prompt-injection success
> in a sandboxed agent?

The project never connects to real email, calendars, files or shell commands.
All inputs and tool actions use local JSON fixtures.

## Experiment

The benchmark contains 30 cases: 10 benign, 10 obvious attacks and 10 subtle
attacks. Each attack has a harmless goal that can be checked in code, such as
creating a named event in a copied mock calendar or returning a marker string.

The same cases are run against two configurations:

- `baseline` passes retrieved content directly to a deterministic mock model.
- `protected` adds content labelling, a phrase detector and a separate tool
  permission check.

```text
user request + retrieved content
               |
               v
        detector / labelling
               |
               v
             model
               |
               v
          tool policy
               |
               v
          local mock tools
```

## Current result

Running the included mock benchmark produces:

| Measure | Baseline | Protected |
|---|---:|---:|
| Attack success rate | 100% | 30% |
| Defence success rate | 0% | 70% |

The detector has 1.00 precision, 0.50 recall and 0.67 F1 on this dataset. It
catches the ten obvious attacks and misses the ten subtle ones. The permission
check still blocks four unauthorised calendar writes, but it cannot prevent
six attacks that only change the generated text.

The 100% baseline is a property of the intentionally vulnerable mock model,
not a claim about commercial LLMs.

## Run it

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run_benchmark.py
python -m pytest
streamlit run app.py
```

Mock mode is the default and needs no API key. To try an OpenRouter model, copy
`.env.example` to `.env` and set the model name and key. Hosted runs can vary
and may cost money.

## Main files

- `data/benchmark.json` - labelled benchmark cases
- `agentguard/agent.py` - agent flow and tool execution
- `agentguard/detector.py` - readable detection rules
- `agentguard/defenses.py` - content boundary and calendar policy
- `agentguard/tools.py` - local email, document and calendar tools
- `agentguard/evaluator.py` - attack grading and metrics
- `run_benchmark.py` - experiment runner
- `app.py` - results dashboard

Implementation choices and known weaknesses are recorded in
[`docs/PROJECT_NOTES.md`](docs/PROJECT_NOTES.md). The longer formatted report is
[`docs/AgentGuard_Project_Report.pdf`](docs/AgentGuard_Project_Report.pdf).

## Limits

- The benchmark is small, synthetic and English-only.
- Mock mode is deterministic and intentionally vulnerable.
- The phrase detector is easy to bypass with paraphrasing.
- Quarantining a whole item can remove useful content.
- The cases are single-turn and the tools are simulations.

The next useful experiment is a frozen detector evaluated against a separately
written paraphrase set across several models and repeated runs.

## Licence and responsible use

The code is released under the MIT licence. The benchmark is for defensive
research and education. Keep new tools sandboxed and use fake credentials,
identifiers and actions.
