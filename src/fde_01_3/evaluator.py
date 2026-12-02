"""Golden-set evaluation runner and estimated token cost / P95 latency helpers."""

from __future__ import annotations

import math
from typing import Callable

from fde_01_3.schemas import (
    CaseEvaluation,
    CategoryLiteral,
    EvalReport,
    GoldenCase,
    PricingConfig,
)

CandidateOutput = tuple[CategoryLiteral, bool, int, int, float]
CandidateRunner = Callable[[GoldenCase], CandidateOutput]


def compute_call_cost_usd(
    input_tokens: int,
    output_tokens: int,
    pricing: PricingConfig,
) -> float:
    """Compute estimated request cost in USD from configured per-million rates.

    This is an estimate based on configured rates rather than a final provider
    invoice; actual billing can vary with model pricing, cached tokens, and
    provider-specific factors.
    """
    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("Token counts must be non-negative")
    input_cost = (input_tokens / 1_000_000.0) * pricing.input_cost_per_million_usd
    output_cost = (output_tokens / 1_000_000.0) * pricing.output_cost_per_million_usd
    return input_cost + output_cost


def nearest_rank_p95(latencies_ms: list[float]) -> float:
    """Compute nearest-rank P95 latency using 1-based rank ceil(0.95 * n)."""
    if not latencies_ms:
        return 0.0
    ordered = sorted(latencies_ms)
    idx = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return float(ordered[idx])


def run_golden_eval(
    cases: list[GoldenCase],
    runner: CandidateRunner,
    pricing: PricingConfig,
) -> EvalReport:
    """Evaluate a list of golden cases and return quality, cost, and latency metrics."""
    if not cases:
        return EvalReport(
            total_cases=0,
            passed_cases=0,
            pass_rate=0.0,
            total_input_tokens=0,
            total_output_tokens=0,
            total_cost_usd=0.0,
            avg_latency_ms=0.0,
            p95_latency_ms=0.0,
            results=[],
        )

    evaluations: list[CaseEvaluation] = []
    for case in cases:
        actual_cat, actual_esc, in_tok, out_tok, lat_ms = runner(case)
        if (
            in_tok < 0
            or out_tok < 0
            or not math.isfinite(lat_ms)
            or lat_ms < 0.0
        ):
            raise ValueError("Runner returned invalid token count or latency")
        cost = compute_call_cost_usd(in_tok, out_tok, pricing)
        passed = (
            actual_cat == case.expected_category
            and actual_esc == case.expected_escalation
        )
        evaluations.append(
            CaseEvaluation(
                case_id=case.case_id,
                passed=passed,
                actual_category=actual_cat,
                actual_escalation=actual_esc,
                input_tokens=in_tok,
                output_tokens=out_tok,
                latency_ms=lat_ms,
                cost_usd=cost,
            )
        )

    total_cases = len(evaluations)
    passed_cases = sum(1 for item in evaluations if item.passed)
    pass_rate = passed_cases / total_cases
    total_in = sum(item.input_tokens for item in evaluations)
    total_out = sum(item.output_tokens for item in evaluations)
    total_cost = sum(item.cost_usd for item in evaluations)
    latencies = [item.latency_ms for item in evaluations]
    avg_lat = sum(latencies) / total_cases
    p95_lat = nearest_rank_p95(latencies)

    return EvalReport(
        total_cases=total_cases,
        passed_cases=passed_cases,
        pass_rate=pass_rate,
        total_input_tokens=total_in,
        total_output_tokens=total_out,
        total_cost_usd=total_cost,
        avg_latency_ms=avg_lat,
        p95_latency_ms=p95_lat,
        results=evaluations,
    )
