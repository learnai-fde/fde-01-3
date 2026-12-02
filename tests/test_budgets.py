"""Tests for budget compliance evaluation."""

import pytest

from fde_01_3.budgets import evaluate_budget_compliance
from fde_01_3.schemas import EvalReport


def _sample_report(cost: float, p95: float) -> EvalReport:
    return EvalReport(
        total_cases=10,
        passed_cases=9,
        pass_rate=0.9,
        total_input_tokens=1000,
        total_output_tokens=500,
        total_cost_usd=cost,
        avg_latency_ms=p95 * 0.7,
        p95_latency_ms=p95,
        results=[],
    )


def test_budget_compliance_pass_boundary_and_breaches() -> None:
    ok_res = evaluate_budget_compliance(_sample_report(0.05, 500.0), 0.05, 500.0)
    assert ok_res["within_cost_budget"] is True
    assert ok_res["within_latency_budget"] is True
    assert ok_res["cost_utilization"] == pytest.approx(1.0)
    assert ok_res["latency_utilization"] == pytest.approx(1.0)
    assert ok_res["passed"] is True

    cost_breach = evaluate_budget_compliance(_sample_report(0.08, 250.0), 0.05, 500.0)
    assert cost_breach["within_cost_budget"] is False
    assert cost_breach["within_latency_budget"] is True
    assert cost_breach["cost_utilization"] == pytest.approx(1.6)
    assert cost_breach["latency_utilization"] == pytest.approx(0.5)
    assert cost_breach["passed"] is False


def test_budget_compliance_rejects_non_positive_thresholds() -> None:
    rep = _sample_report(0.01, 100.0)
    with pytest.raises(ValueError):
        evaluate_budget_compliance(rep, 0.0, 500.0)
    with pytest.raises(ValueError):
        evaluate_budget_compliance(rep, 0.05, -10.0)
