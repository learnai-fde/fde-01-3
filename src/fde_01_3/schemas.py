"""Pydantic schemas for golden-set evaluation cases, pricing, and reports."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

CategoryLiteral = Literal["billing", "auth", "infra", "general"]


class GoldenCase(BaseModel):
    """Single golden evaluation example with expected outputs."""

    model_config = ConfigDict(extra="forbid", strict=True)

    case_id: str = Field(min_length=1)
    prompt: str = Field(min_length=1)
    expected_category: CategoryLiteral
    expected_escalation: bool


class CaseEvaluation(BaseModel):
    """Evaluation outcome, token usage, latency, and cost for one case."""

    model_config = ConfigDict(extra="forbid", strict=True)

    case_id: str = Field(min_length=1)
    passed: bool
    actual_category: CategoryLiteral
    actual_escalation: bool
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    latency_ms: float = Field(ge=0.0)
    cost_usd: float = Field(ge=0.0)


class PricingConfig(BaseModel):
    """Token pricing rates in USD per one million tokens."""

    model_config = ConfigDict(extra="forbid", strict=True)

    input_cost_per_million_usd: float = Field(ge=0.0)
    output_cost_per_million_usd: float = Field(ge=0.0)


class EvalReport(BaseModel):
    """Aggregated golden-set evaluation metrics and per-case results."""

    model_config = ConfigDict(extra="forbid", strict=True)

    total_cases: int = Field(ge=0)
    passed_cases: int = Field(ge=0)
    pass_rate: float = Field(ge=0.0, le=1.0)
    total_input_tokens: int = Field(ge=0)
    total_output_tokens: int = Field(ge=0)
    total_cost_usd: float = Field(ge=0.0)
    avg_latency_ms: float = Field(ge=0.0)
    p95_latency_ms: float = Field(ge=0.0)
    results: list[CaseEvaluation]
