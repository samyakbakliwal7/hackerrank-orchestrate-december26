"""Typed, immutable records for every input table. Dates are parsed; SQL NULL stays None."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Request:
    case_id: str
    campaign_id: str
    question: str
    as_of: date
    decision_deadline: date
    budget_usd: float
    objective: str                  # cost_per_outcome | net_value | max_confirmed_outcomes
    success_event: str
    outcome_value_usd: float | None
    incentive_cost_usd: float | None
    secondary_metric: str
    secondary_operator: str         # "<=" | ">="
    secondary_limit_pct: float


@dataclass(frozen=True)
class Scope:
    scope_id: str
    case_id: str | None             # None = peer scope
    country: str
    region: str | None
    audience: str
    platform: str
    channel: str
    device: str | None
    os: str | None
    language: str | None
    age_band: str | None
    eligible: bool | None           # None for peer scopes
    max_spend_usd: float | None     # None on an eligible scope = no scope-level cap (CONTRACT U10)


@dataclass(frozen=True)
class Ad:
    ad_id: str
    campaign_id: str
    ad_copy: str | None
    cta: str | None
    media_paths: tuple[str, ...]    # carousels hold several paths
    ad_source: str                  # "campaign" | "peer"
    brand: str


@dataclass(frozen=True)
class Delivery:
    delivery_id: str
    scope_id: str
    delivery_date: date
    impressions: int
    clicks: int
    interactions: int | None
    video_starts: int | None
    spend_usd: float
    ad_id: str


@dataclass(frozen=True)
class OutcomeReport:
    report_id: str
    delivery_id: str
    event: str
    stage: str                      # "funnel" | "outcome"
    count: int | None               # None = pending (settles_on set)
    reported_on: date
    settles_on: date | None
    measurement_definition: str | None


@dataclass(frozen=True)
class SecondaryReport:
    report_id: str
    delivery_id: str
    metric: str
    numerator: int | None           # None = pending (settles_on set)
    denominator: int | None
    window_days: int
    reported_on: date
    settles_on: date | None


@dataclass(frozen=True)
class AdLimit:
    limit_id: str
    scope_id: str
    ad_id: str
    max_spend_usd: float | None
    remaining_capacity: int | None
    effective_on: date
    reported_on: date
    reason: str


@dataclass(frozen=True)
class AbAssignment:
    comparison_id: str
    arm_id: str
    delivery_id: str
    assignment_method: str
    changed_element: str
    held_fixed: str
    reported_on: date


@dataclass(frozen=True)
class VideoSegment:
    segment_report_id: str
    delivery_id: str
    segment_start_ms: int
    segment_end_ms: int
    playbacks_at_start: int
    playbacks_at_end: int
    cta_clicks: int | None
    reported_on: date


@dataclass(frozen=True)
class Brief:
    campaign_id: str
    path: str
    text: str
