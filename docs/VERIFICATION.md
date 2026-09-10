# Verification record

Local check: 10 September 2026, Python 3.14 on Windows.
Forty-six tests passed, including the five-arm runner, HTTP adapter, analysis and
Streamlit dashboard. Statement coverage was 85% across the `agentguard` package,
`run_study.py` and `analyse_study.py` (641 statements). This is not branch
coverage or evidence that the security claims are valid.

```text
python -m pip install -r requirements-dev.txt
python -m coverage run --source=agentguard,run_study,analyse_study -m pytest
python -m coverage report -m
```

Tracked text was checked for common OpenRouter/GitHub token and private-key
patterns with no match. `.env` is ignored and absent from Git. This remains a
bounded pattern check, not a comprehensive secret audit.
