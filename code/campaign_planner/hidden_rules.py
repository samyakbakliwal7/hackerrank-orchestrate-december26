"""D-3: extract the hidden rules stated in a question into a fixed, validated form. Code applies the form.

Flow per case: build context -> structured Gemini call (cached) -> semantic validation against the dataset
-> up to 2 repair attempts with the validation errors -> on failure an empty form, flagged.
Regex detectors re-read the most common phrasings; they only cross-check the model, they never decide.
"""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from . import models as M
from .data import Dataset
from .engine import BookingMenu, Constraints, MenuLine, MenuOption, MetricCheckRule, _id_num
from .llm import LLM, LLMError
from .paths import PACKAGE_DIR, RESOURCES_DIR

PROMPT_PATH = PACKAGE_DIR / "prompts" / "extract_rules.md"
RULES_PATH = RESOURCES_DIR / "hidden_rules.json"
MAX_REPAIRS = 2

AskFor = Literal["allocation", "ab_review", "test_proposal", "creative_recommendation", "peer_benchmark",
                 "placement_fit", "what_if_calculation"]


class UnitValue(BaseModel):
    ad_id: str
    value_usd: float
    effective_on: str | None = Field(None, description="YYYY-MM-DD, only if the question states it")


class MetricCheck(BaseModel):
    metric: str
    operator: Literal["<=", ">="]
    limit_pct: float


class TestTerms(BaseModel):
    media_per_arm_usd: float | None = None
    arm_count: int | None = None
    one_time_fees_usd: float | None = None
    result_needed_by: str | None = Field(None, description="YYYY-MM-DD, only if the question names a date")
    test_scope_id: str | None = None


class MenuLineIn(BaseModel):
    ad_id: str
    scope_id: str
    spend_usd: float
    projected_outcomes: float
    secondary_numerator: float | None = Field(None, description="projected count behind the secondary metric, "
                                                                "e.g. expected uninstalls")
    secondary_denominator: float | None = Field(None, description="its base, e.g. installs")


class MenuOptionIn(BaseModel):
    name: str
    lines: list[MenuLineIn]


class BookingMenuIn(BaseModel):
    options: list[MenuOptionIn]
    exclusive_groups: list[list[str]] = Field(default_factory=list,
                                              description="option names that cannot be bought together")
    limit_applies_to: Literal["combined", "each_option", "each_line"] = "combined"


class HiddenRules(BaseModel):
    asks_for: list[AskFor] = Field(default_factory=list)
    unit_values: list[UnitValue] = Field(default_factory=list)
    min_confirmed_outcomes: int | None = None
    max_bookings: int | None = None
    whole_blocks_only: bool = False
    projection_rounding: Literal["down", "nearest", "up"] | None = None
    secondary_report_rule: Literal["latest", "latest_with_value"] = "latest"
    extra_metric_checks: list[MetricCheck] = Field(default_factory=list)
    test_terms: TestTerms | None = None
    booking_menu: BookingMenuIn | None = None
    supporting_quotes: list[str] = Field(default_factory=list)

    def has_rules(self) -> bool:
        return bool(self.unit_values or self.min_confirmed_outcomes is not None or self.max_bookings is not None
                    or self.whole_blocks_only or self.projection_rounding or self.extra_metric_checks
                    or self.secondary_report_rule != "latest" or self.test_terms is not None
                    or self.booking_menu is not None)


# ---------------------------------------------------------------- context and validation

def build_context(ds: Dataset, case_id: str) -> dict[str, Any]:
    req = ds.requests[case_id]
    scopes = sorted(ds.scopes_by_case.get(case_id, ()), key=lambda s: _id_num(s.scope_id))
    deliveries = [d for s in scopes for d in ds.deliveries_by_scope.get(s.scope_id, ())]
    pairs = sorted({(d.ad_id, d.scope_id) for d in deliveries}, key=lambda p: (_id_num(p[1]), _id_num(p[0])))
    return {
        "request": {"objective": req.objective, "budget_usd": req.budget_usd, "as_of": req.as_of.isoformat(),
                    "decision_deadline": req.decision_deadline.isoformat(), "success_event": req.success_event,
                    "secondary_metric": req.secondary_metric, "secondary_operator": req.secondary_operator,
                    "secondary_limit_pct": req.secondary_limit_pct},
        "scopes": [{"scope_id": s.scope_id, "region": s.region or s.country, "audience": s.audience,
                    "eligible": s.eligible} for s in scopes],
        "ads": sorted({d.ad_id for d in deliveries}, key=_id_num),
        "delivered_ad_scope_pairs": [{"ad_id": a, "scope_id": sc} for a, sc in pairs],
        "available_secondary_metrics": sorted({r.metric for d in deliveries
                                               for r in ds.secondaries_by_delivery.get(d.delivery_id, ())}),
        "question": req.question,
    }


def _norm(text: str) -> str:
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = text.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", text).strip().lower()


def _valid_date(value: str | None) -> bool:
    if value is None:
        return True
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def validate(form: HiddenRules, ctx: dict[str, Any]) -> list[str]:
    """Semantic checks against the case data. Every message is phrased so the model can fix it."""
    errs: list[str] = []
    ads, scopes = set(ctx["ads"]), {s["scope_id"] for s in ctx["scopes"]}
    metrics, req = set(ctx["available_secondary_metrics"]), ctx["request"]
    if not form.asks_for:
        errs.append("asks_for is empty; choose at least one item")
    seen = set()
    for uv in form.unit_values:
        if uv.ad_id not in ads:
            errs.append(f"unit_values: {uv.ad_id!r} is not one of this case's ads {sorted(ads)}")
        if uv.value_usd <= 0:
            errs.append(f"unit_values: value for {uv.ad_id} must be positive")
        if not _valid_date(uv.effective_on):
            errs.append(f"unit_values: effective_on {uv.effective_on!r} is not YYYY-MM-DD")
        if uv.ad_id in seen:
            errs.append(f"unit_values: {uv.ad_id} appears twice")
        seen.add(uv.ad_id)
    if form.min_confirmed_outcomes is not None and form.min_confirmed_outcomes < 1:
        errs.append("min_confirmed_outcomes must be at least 1 or null")
    if form.max_bookings is not None and form.max_bookings < 1:
        errs.append("max_bookings must be at least 1 or null")
    for chk in form.extra_metric_checks:
        if chk.metric == req["secondary_metric"]:
            errs.append(f"extra_metric_checks repeats the request's own metric {chk.metric}; remove it")
        elif chk.metric not in metrics:
            errs.append(f"extra_metric_checks: {chk.metric!r} is not in available_secondary_metrics {sorted(metrics)}")
        if not 0 <= chk.limit_pct <= 100:
            errs.append(f"extra_metric_checks: limit_pct {chk.limit_pct} must be a percentage 0-100")
    t = form.test_terms
    if t is not None:
        for name in ("media_per_arm_usd", "one_time_fees_usd"):
            value = getattr(t, name)
            if value is not None and value < 0:
                errs.append(f"test_terms.{name} must not be negative")
        if t.arm_count is not None and not 2 <= t.arm_count <= 6:
            errs.append("test_terms.arm_count must be between 2 and 6")
        if not _valid_date(t.result_needed_by):
            errs.append(f"test_terms.result_needed_by {t.result_needed_by!r} is not YYYY-MM-DD")
        if t.test_scope_id is not None and t.test_scope_id not in scopes:
            errs.append(f"test_terms.test_scope_id {t.test_scope_id!r} is not one of this case's scopes")
    m = form.booking_menu
    if m is not None:
        pairs = {(p["ad_id"], p["scope_id"]) for p in ctx["delivered_ad_scope_pairs"]}
        names = [o.name for o in m.options]
        if len(m.options) < 2:
            errs.append("booking_menu needs at least two options; otherwise leave it null")
        if len(set(names)) != len(names):
            errs.append("booking_menu option names must be unique")
        for o in m.options:
            if not o.lines:
                errs.append(f"booking_menu option {o.name!r} has no lines")
            for ln in o.lines:
                if (ln.ad_id, ln.scope_id) not in pairs:
                    errs.append(f"booking_menu line {ln.ad_id}@{ln.scope_id} is not a delivered ad/scope pair "
                                "of this case (see delivered_ad_scope_pairs and the scopes' regions)")
                if ln.spend_usd <= 0 or ln.projected_outcomes < 0:
                    errs.append(f"booking_menu line {ln.ad_id}@{ln.scope_id}: spend must be > 0, outcomes >= 0")
                if (ln.secondary_numerator is None) != (ln.secondary_denominator is None):
                    errs.append(f"booking_menu line {ln.ad_id}@{ln.scope_id}: give both secondary counts or neither")
                elif ln.secondary_numerator is not None and not 0 <= ln.secondary_numerator <= ln.secondary_denominator:
                    errs.append(f"booking_menu line {ln.ad_id}@{ln.scope_id}: secondary numerator must be "
                                "between 0 and the denominator")
        for g in m.exclusive_groups:
            if not set(g) <= set(names):
                errs.append(f"booking_menu exclusive group {g} names unknown options {sorted(set(g) - set(names))}")
    question = _norm(ctx["question"])
    for quote in form.supporting_quotes:
        if _norm(quote) not in question:
            errs.append(f"supporting quote is not verbatim in the question: {quote[:80]!r}")
    if form.has_rules() and not form.supporting_quotes:
        errs.append("rules were extracted but supporting_quotes is empty; quote the exact words")
    return errs


# ---------------------------------------------------------------- extraction

def system_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def extract_case(llm: LLM, ds: Dataset, case_id: str, model: str = M.DEFAULT_MODEL,
                 effort: str = M.EFFORT["extract"]) -> dict[str, Any]:
    ctx = build_context(ds, case_id)
    base = json.dumps(ctx, ensure_ascii=False, indent=1)
    history: list[list[str]] = []
    for attempt in range(1 + MAX_REPAIRS):
        prompt = base if not history else (
            base + "\n\nYour previous form had these problems. Return a corrected form:\n- "
            + "\n- ".join(history[-1]))
        try:
            form, _ = llm.structured(model=model, effort=effort, system=system_prompt(), prompt=prompt,
                                     schema=HiddenRules, purpose="extract_rules", case_id=case_id)
        except LLMError as e:
            history.append([str(e)])
            continue
        errs = validate(form, ctx)
        if not errs:
            return {"status": "ok" if attempt == 0 else "repaired", "attempts": attempt + 1,
                    "errors": [e for h in history for e in h], "form": form.model_dump(mode="json")}
        history.append(errs)
    return {"status": "failed", "attempts": 1 + MAX_REPAIRS, "errors": [e for h in history for e in h],
            "form": HiddenRules().model_dump(mode="json")}


# ---------------------------------------------------------------- use by the engine

def load_rules(path: Path = RULES_PATH) -> dict[str, HiddenRules]:
    if not path.exists():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {cid: HiddenRules.model_validate(entry["form"]) for cid, entry in payload["cases"].items()}


def to_constraints(form: HiddenRules | None, as_of: date) -> Constraints:
    """Map the form to engine constraints. Unit-value terms not yet effective at as_of are ignored."""
    if form is None:
        return Constraints()
    unit_values = {uv.ad_id: uv.value_usd for uv in form.unit_values
                   if uv.effective_on is None or date.fromisoformat(uv.effective_on) <= as_of}
    menu = None
    if form.booking_menu is not None:
        bm = form.booking_menu
        menu = BookingMenu(
            options=tuple(MenuOption(o.name, tuple(MenuLine(ln.ad_id, ln.scope_id, ln.spend_usd, ln.projected_outcomes,
                                                          ln.secondary_numerator, ln.secondary_denominator)
                                                 for ln in o.lines)) for o in bm.options),
            exclusive_groups=tuple(tuple(g) for g in bm.exclusive_groups), limit_applies_to=bm.limit_applies_to)
    return Constraints(
        booking_menu=menu,
        unit_value_by_ad=unit_values,
        min_outcomes=form.min_confirmed_outcomes,
        max_allocations=form.max_bookings,
        whole_blocks_only=form.whole_blocks_only,
        projection_rounding=form.projection_rounding,
        secondary_report_rule=form.secondary_report_rule,
        extra_metric_checks=tuple(MetricCheckRule(c.metric, c.operator, c.limit_pct)
                                  for c in form.extra_metric_checks),
    )


# ---------------------------------------------------------------- cross-check detectors (evaluation only)

_DETECTORS: dict[str, tuple[str, Any]] = {
    "min_confirmed_outcomes": (r"at least (\d+) confirmed outcomes", lambda m: int(m.group(1))),
    "whole_blocks_only": (r"no partial blocks|complete block at its signed amount", lambda m: True),
    "max_bookings": (r"book at most one complete block|book just one", lambda m: 1),
    "projection_rounding": (r"round the projected count down", lambda m: "down"),
    "secondary_report_rule": (r"latest published snapshot even if reconciliation is pending",
                              lambda m: "latest_with_value"),
    "test_terms.media_per_arm_usd": (r"\$(\d+(?:\.\d+)?) of media (?:per|for each) arm", lambda m: float(m.group(1))),
    "test_terms.one_time_fees_usd": (r"one-time \$(\d+(?:\.\d+)?) setup fee", lambda m: float(m.group(1))),
    "unit_values": (r"\$(\d+(?:\.\d+)?) per qualifying unit for (ad_\d+) and \$(\d+(?:\.\d+)?) for (ad_\d+)",
                    lambda m: {m.group(2): float(m.group(1)), m.group(4): float(m.group(3))}),
    "extra_metric_checks": (r"both safety checks|clean live-mode audit", lambda m: True),
    "booking_menu": (r"fixed booking options", lambda m: True),
}


def detected_value(form: HiddenRules, field: str) -> Any:
    if field == "unit_values":
        return {uv.ad_id: uv.value_usd for uv in form.unit_values}
    if field == "extra_metric_checks":
        return bool(form.extra_metric_checks)
    if field == "booking_menu":
        return form.booking_menu is not None
    if field.startswith("test_terms."):
        return getattr(form.test_terms, field.split(".", 1)[1]) if form.test_terms else None
    return getattr(form, field)


def cross_check(question: str, form: HiddenRules) -> list[tuple[str, Any, Any]]:
    """[(field, expected_by_regex, extracted)] for every detector that fires on the question."""
    out = []
    for field, (pattern, value_of) in _DETECTORS.items():
        m = re.search(pattern, question, re.I)
        if m:
            out.append((field, value_of(m), detected_value(form, field)))
    return out
