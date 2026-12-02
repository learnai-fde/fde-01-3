# fde-01-3: Early Golden-Set Evals & Cost/Latency Budgets

Companion repository for LearnAI.dev: FDE Roadmap, Module 01.3.

## What This Project Demonstrates

- Golden-set evaluation: Scores candidate outputs against expected categories and escalation flags across deterministic test cases.
- Cost and P95 latency tracking: Computes per-call and batch token costs plus nearest-rank P95 latency.
- Budget compliance checks: Evaluates cost and P95 latency utilization against explicit thresholds.

## Project Structure

```text
fde-01-3/
├── .github/
│   └── workflows/
│       └── pytest.yml
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
├── src/
│   └── fde_01_3/
│       ├── __init__.py
│       ├── budgets.py
│       ├── evaluator.py
│       └── schemas.py
└── tests/
    ├── test_budgets.py
    └── test_evaluator.py
