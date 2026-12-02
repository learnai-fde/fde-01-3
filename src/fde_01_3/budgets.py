"""Cost and latency budget compliance helpers."""

from __future__ import annotations

from fde_01_3.schemas import EvalReport


def evaluate_budget_compliance(
    report: EvalReport,
    max_cost_usd: float,
    max_p95_latency_ms: float,
) -> dict[str, object]:
    """Check whether an evaluation report meets cost and P95 latency budgets."""
    if max_cost_usd <= 0.0:
        raise ValueError("max_cost_usd must be positive")
    if max_p95_latency_ms <= 0.0:
        raise ValueError("max_p95_latency_ms must be positive")

    within_cost = report.total_cost_usd <= max_cost_usd
    within_latency = report.p95_latency_ms <= max_p95_latency_ms
    cost_utilization = report.total_cost_usd / max_cost_usd
    latency_utilization = report.p95_latency_ms / max_p95_latency_ms

    return {
        "within_cost_budget": within_cost,
        "within_latency_budget": within_latency,
        "cost_utilization": cost_utilization,
        "latency_utilization": latency_utilization,
        "passed": within_cost and within_latency,
    }
