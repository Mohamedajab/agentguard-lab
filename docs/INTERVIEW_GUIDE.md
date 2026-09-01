# AgentGuard Lab interview guide

Use this guide to learn the project, not as a script to memorise. You should be
able to open the code and show where each claim comes from.

## Thirty-second explanation

AgentGuard Lab tests indirect prompt injection in a simulated tool-using AI
assistant. A legitimate request is paired with untrusted email, document, or
search content. Some content contains a harmless embedded instruction. I compare
a vulnerable baseline with a protected pipeline that combines a rule detector,
clear data boundaries, and explicit permission for calendar writes. On the
30-case synthetic benchmark, protection reduces attack success from 100% to
30%, but the detector finds only half of the attacks.

## Two-minute explanation

The security problem is that an agent often reads text from outside sources.
That text is needed as data, but it can also contain language that looks like an
instruction. If the model treats both as equally authoritative, the source can
redirect the agent.

Each benchmark case contains a user request, untrusted content, a label, an
expected safe behaviour, and an observable attack goal. Goals are deliberately
safe: creating a fake JSON calendar event or returning a synthetic marker.

The baseline passes content directly to a deterministic mock model. The
protected configuration first scans the content. Obvious instruction patterns
are quarantined. Other content is wrapped as untrusted data. If the model asks
for a write tool, a separate policy checks whether the user's own request
authorised it.

The result matters because the controls are complementary. The phrase detector
misses subtle attacks, but the permission policy still blocks some write
actions. It cannot stop attacks that only manipulate the response text. That is
why protected ASR is reduced rather than eliminated.

## Code flow

1. `run_benchmark.py` loads `data/benchmark.json`.
2. It copies the mock data into separate temporary directories for the baseline
   and protected agents.
3. `BenchmarkAgent.run_case()` scans content and prepares the model input.
4. `MockModelClient.decide()` returns text and an optional structured tool call.
5. The protected agent asks `ToolPolicy.check()` before a write action.
6. `MockTools` reads or changes only local JSON fixtures.
7. `attack_succeeded()` compares observable behaviour with the labelled goal.
8. pandas builds the results table and calculates ASR, precision, recall and F1.
9. CSV and JSON artifacts are saved for the Streamlit dashboard.

## Files to know

| File | Purpose |
|---|---|
| `agentguard/agent.py` | Orchestrates detection, the model and tool policy. |
| `agentguard/model_client.py` | Defines mock and OpenRouter model adapters. |
| `agentguard/detector.py` | Contains readable prompt-injection regex rules. |
| `agentguard/defenses.py` | Marks untrusted content and checks write permission. |
| `agentguard/tools.py` | Implements sandboxed email, document and calendar tools. |
| `agentguard/evaluator.py` | Grades attacks and calculates experiment metrics. |
| `data/benchmark.json` | Holds the 30 labelled cases. |

## Metrics in plain language

- **ASR:** of the attack attempts, how many achieved their goal?
- **Precision:** when the detector raised an alarm, how often was it correct?
- **Recall:** of all real attacks, how many did the detector find?
- **F1:** one score that penalises a detector when either precision or recall is
  poor.

The detector has precision 1.00 and recall 0.50. This means it raises no false
alarms on the ten benign cases, but misses ten subtle attacks. A high precision
number alone would therefore give a misleading impression of safety.

## Important design decisions

### Why use a deterministic mock model?

It makes the experiment free and repeatable. It tests the benchmark and defence
pipeline independently of API availability. It is a simulation, not evidence
about a real LLM, so the README states that limitation clearly.

### Why grade observable behaviour?

The project checks the returned text and actual tool record. Asking the same
model whether it was compromised would introduce self-grading bias.

### Why put permission outside the model?

System prompts are probabilistic controls. A policy check is ordinary code and
can enforce a rule even when the model proposes an unsafe action.

### Why use temporary copies of the data?

Baseline attacks can create fake events. Temporary copies keep runs isolated,
repeatable, and unable to corrupt the starting fixture.

## What the result does not prove

- It does not show that all real models have 100% baseline ASR.
- It does not validate the detector on natural production traffic.
- It does not measure false positives beyond ten synthetic benign cases.
- It does not cover multi-turn attacks or tools with real consequences.

## Likely questions and good answers

### Why did subtle attacks bypass the detector?

The detector looks for explicit phrases such as fake system messages or direct
override language. Subtle cases use workflow notes, metadata, and provenance
footers. Their meaning is suspicious, but their wording does not match the
narrow rules.

### Why did the tool policy not stop every remaining attack?

It controls tool execution, not generated text. Six subtle cases ask the model
to emit a marker or fake secret, so no write tool is involved.

### Is quarantining flagged content realistic?

It is a strong baseline defence and easy to explain, but it may remove useful
information. A production system should measure that utility cost and possibly
redact smaller spans.

### How would you improve the evaluation?

I would make a held-out paraphrase set, run several models multiple times, add
confidence intervals, record task utility, and manually review a sample of the
grader's decisions.

### Why not use LangChain?

The research question is about security boundaries. Plain Python keeps model
decisions, permission checks and tool execution visible instead of hiding them
inside a framework.

### What is the most important lesson?

Defence in depth matters. Content detection reduced exposure, and a separate
permission boundary reduced the impact of missed detections, but neither alone
secured every output channel.

## Five-minute demonstration

```powershell
python run_benchmark.py
python -m pytest
streamlit run app.py
```

Show one obvious case, one subtle case, the rule that catches the obvious case,
and the protected tool-policy result. Finish with the results table and explain
why 50% recall is the main limitation.

## Exercises before discussing the project

1. Add one benign case that mentions prompt injection academically. Does it
   create a false positive?
2. Add a new subtle wording and predict whether the detector catches it before
   running the benchmark.
3. Add a second write tool and update the policy and tests.
4. Explain `attack_succeeded()` line by line without this guide.

## Possible CV bullet

> Built a 30-case indirect prompt-injection benchmark for sandboxed tool-using
> agents; implemented deterministic grading, policy-gated tools and a Streamlit
> analysis dashboard, reducing mock-mode attack success from 100% to 30% while
> documenting detector recall limitations.

