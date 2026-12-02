"""Tests for golden-set evaluation, estimated cost calculation, and P95 latency."""

import math
import pytest

from fde_01_3.evaluator import compute_call_cost_usd, nearest_rank_p95, run_golden_eval
from fde_01_3.schemas import GoldenCase, PricingConfig


def test_run_golden_eval_empty_cases() -> None:
    pricing = PricingConfig(input_cost_per_million_usd=2.0, output_cost_per_million_usd=6.0)
    report = run_golden_eval([], lambda _c: ("general", False, 0, 0, 0.0), pricing)

    assert report.total_cases == 0
    assert report.passed_cases == 0
    assert report.pass_rate == 0.0
    assert report.total_cost_usd == 0.0
    assert report.avg_latency_ms == 0.0
    assert report.p95_latency_ms == 0.0
    assert report.results == []


def test_golden_case_example_and_eval_scoring() -> None:
    sample_case = GoldenCase(
        case_id="CASE-001",
        prompt="I cannot access my account after resetting my password.",
        expected_category="auth",
        expected_escalation=False,
    )
    pricing = PricingConfig(
        input_cost_per_million_usd=1_000_000.0,
        output_cost_per_million_usd=2_000_000.0,
    )

    report = run_golden_eval(
        [sample_case],
        lambda _case: ("auth", False, 1, 2, 120.0),
        pricing,
    )
    assert report.total_cases == 1
    assert report.passed_cases == 1
    assert report.pass_rate == pytest.approx(1.0)
    assert report.results[0].case_id == "CASE-001"
    assert report.results[0].passed is True


def test_run_golden_eval_scores_cases_tokens_cost_and_p95() -> None:
    cases = [
        GoldenCase(
            case_id=f"c-{i:02d}",
            prompt=f"Ticket prompt {i}",
            expected_category="billing" if i % 2 == 0 else "auth",
            expected_escalation=(i % 5 == 0),
        )
        for i in range(20)
    ]
    pricing = PricingConfig(
        input_cost_per_million_usd=1_000_000.0,
        output_cost_per_million_usd=2_000_000.0,
    )

    def runner(case: GoldenCase):
        idx = int(case.case_id.split("-")[1])
        actual_cat = case.expected_category
        actual_esc = case.expected_escalation if idx != 19 else (not case.expected_escalation)
        latency = float((idx + 1) * 10)
        return (actual_cat, actual_esc, 1, 2, latency)

    report = run_golden_eval(cases, runner, pricing)
    assert report.total_cases == 20
    assert report.passed_cases == 19
    assert report.pass_rate == pytest.approx(0.95)
    assert report.total_input_tokens == 20
    assert report.total_output_tokens == 40
    assert report.total_cost_usd == pytest.approx(20 * 1.0 + 40 * 2.0)
    assert report.avg_latency_ms == pytest.approx(105.0)
    assert report.p95_latency_ms == pytest.approx(190.0)


def test_compute_call_cost_and_p95_edge_cases() -> None:
    pricing = PricingConfig(input_cost_per_million_usd=3.0, output_cost_per_million_usd=15.0)
    assert compute_call_cost_usd(500_000, 100_000, pricing) == pytest.approx(1.5 + 1.5)
    assert nearest_rank_p95([]) == 0.0
    assert nearest_rank_p95([42.0]) == 42.0

    with pytest.raises(ValueError):
        compute_call_cost_usd(-1, 10, pricing)


def test_run_golden_eval_rejects_non_finite_latency() -> None:
    case = GoldenCase(
        case_id="CASE-NAN",
        prompt="Test non-finite latency",
        expected_category="general",
        expected_escalation=False,
    )
    pricing = PricingConfig(input_cost_per_million_usd=1.0, output_cost_per_million_usd=2.0)

    for bad_latency in (math.nan, math.inf, -math.inf):
        with pytest.raises(ValueError):
            run_golden_eval(
                [case],
                lambda _c, lat=bad_latency: ("general", False, 10, 5, lat),
                pricing,
            )
