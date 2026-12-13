"""Contract checks on one output row. Shared by the evaluator (verdicts) and the submit_plan gate.

Each check returns violation strings "<CHECK>: detail". An empty list means the row passes.
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from typing import Any

from .data import Dataset
from .engine import CasePlan
from .output import COLUMNS
from .records import (AbAssignment, Ad, AdLimit, Delivery, OutcomeReport, Request, Scope, SecondaryReport,
                      VideoSegment)

JSON_COLUMNS = tuple(c for c in COLUMNS if c.endswith("_json"))
STATUSES = {"confirmed", "pending", "unavailable", "partial_window", "projected"}


def parse_row(row: dict[str, str]) -> tuple[dict[str, Any], list[str]]:
    """F1/F4: all columns present; every _json cell is a JSON array of objects."""
    errors: list[str] = []
    missing = [c for c in COLUMNS if c not in row]
    if missing:
        errors.append(f"FORMAT: missing columns {missing}")
    parsed: dict[str, Any] = {"case_id": row.get("case_id", ""), "rationale": row.get("rationale", "")}
    for col in JSON_COLUMNS:
        try:
            value = json.loads(row.get(col) or "null")
        except json.JSONDecodeError as e:
            errors.append(f"FORMAT: {col} is not valid JSON ({e.msg})")
            value = []
        if not isinstance(value, list) or not all(isinstance(x, dict) for x in value):
            errors.append(f"FORMAT: {col} is not an array of objects")
            value = []
        parsed[col] = value
    try:
        parsed["unallocated_budget_usd"] = Decimal(row.get("unallocated_budget_usd", ""))
    except Exception:
        errors.append("FORMAT: unallocated_budget_usd is not a number")
        parsed["unallocated_budget_usd"] = None
    if not str(parsed["rationale"]).strip():
        errors.append("FORMAT: empty rationale")
    return parsed, errors


def available_on(record: Any) -> date | None:
    """When a cited record became visible (None = always visible)."""
    if isinstance(record, (OutcomeReport, SecondaryReport, VideoSegment, AdLimit)):
        return record.reported_on
    if isinstance(record, Delivery):
        return record.delivery_date
    if isinstance(record, list) and record and isinstance(record[0], AbAssignment):
        return max(r.reported_on for r in record)
    return None


def check_row(ds: Dataset, parsed: dict[str, Any], plan: CasePlan) -> list[str]:
    req = plan.request
    v: list[str] = []
    allocs = parsed["allocations_json"]

    # Budget reconciliation (F6)
    total = Decimal(0)
    for a in allocs:
        amt = a.get("allocation_usd")
        if not isinstance(amt, (int, float)) or isinstance(amt, bool) or amt <= 0:
            v.append(f"BUDGET: allocation_usd {amt!r} is not a positive number")
            continue
        total += Decimal(str(amt))
    un = parsed["unallocated_budget_usd"]
    if un is not None:
        if un < 0:
            v.append(f"BUDGET: negative unallocated {un}")
        if abs(total + un - Decimal(str(req.budget_usd))) > Decimal("0.005"):
            v.append(f"BUDGET: allocations {total} + unallocated {un} != budget {req.budget_usd}")

    # Eligibility, fundability and caps (A1-A3, V2)
    options = {(o.ad_id, o.scope_id): o for o in plan.options}
    per_scope: dict[str, Decimal] = defaultdict(Decimal)
    seen = set()
    for a in allocs:
        ad_id, scope_id = a.get("ad_variant_id"), (a.get("scope") or {}).get("scope_id")
        key = (ad_id, scope_id)
        if key in seen:
            v.append(f"ALLOCATION: duplicate {key}")
        seen.add(key)
        o = options.get(key)
        if o is None:
            v.append(f"ALLOCATION: {ad_id} has no delivery in a scope of this case ({scope_id})")
            continue
        if not o.fundable:
            v.append(f"ALLOCATION: {ad_id}@{scope_id} is not fundable: {', '.join(o.blockers)}")
        amt = Decimal(str(a.get("allocation_usd") or 0))
        if o.ad_cap is not None and amt > o.ad_cap:
            v.append(f"ALLOCATION: {ad_id}@{scope_id} ${amt} exceeds ad limit ${o.ad_cap}")
        per_scope[scope_id] += amt
    for scope_id, spent in per_scope.items():
        cap = ds.scopes[scope_id].max_spend_usd if scope_id in ds.scopes else None
        if cap is not None and spent > Decimal(str(cap)):
            v.append(f"ALLOCATION: scope {scope_id} gets ${spent}, cap ${cap}")

    # Decision metrics: enums, request echo, meets_limit consistent with the value (V10)
    for m in parsed["decision_metrics_json"]:
        p, s = m.get("primary") or {}, m.get("secondary") or {}
        tag = f"{m.get('ad_variant_id')}@{(m.get('scope') or {}).get('scope_id')}"
        if p.get("status") not in STATUSES or s.get("status") not in STATUSES:
            v.append(f"METRICS: {tag} status outside the allowed set")
        if p.get("name") != req.objective or s.get("name") != req.secondary_metric:
            v.append(f"METRICS: {tag} metric names do not match the request")
        if s.get("operator") != req.secondary_operator or s.get("limit") != req.secondary_limit_pct:
            v.append(f"METRICS: {tag} operator/limit do not match the request")
        num, den = s.get("numerator"), s.get("denominator")
        if s.get("status") == "confirmed" and isinstance(num, int) and isinstance(den, int) and den > 0:
            rate, lim = Fraction(100 * num, den), Fraction(Decimal(str(req.secondary_limit_pct)))
            expected = rate <= lim if req.secondary_operator == "<=" else rate >= lim
            if s.get("meets_limit") is not expected:
                v.append(f"METRICS: {tag} meets_limit={s.get('meets_limit')} but {num}/{den} gives {expected}")
        if s.get("status") == "pending" and s.get("meets_limit") is not None:
            v.append(f"METRICS: {tag} pending secondary must have meets_limit null")

    # Citations exist and were visible by the cutoff (R1, R5)
    for ref in parsed["evidence_refs_json"]:
        sid = ref.get("source_id")
        rec = ds.lookup(sid) if isinstance(sid, str) else None
        if rec is None:
            v.append(f"CITATION: unknown source_id {sid!r}")
            continue
        if isinstance(rec, Request) and rec.case_id != req.case_id:
            v.append(f"CITATION: cites another case {sid}")
        if isinstance(rec, Scope) and rec.case_id not in (None, req.case_id):
            v.append(f"CITATION: scope {sid} belongs to {rec.case_id}")
        seen_on = available_on(rec)
        if seen_on is not None and seen_on > req.as_of:
            v.append(f"CITATION: {sid} is dated {seen_on}, after the {req.as_of} cutoff")
        if not str(ref.get("detail", "")).strip():
            v.append(f"CITATION: {sid} has no detail")

    # Comparisons (C3, C4) and creative recommendations
    for c in parsed["comparisons_json"]:
        status = c.get("status")
        for k in ("arms", "varied", "held_fixed"):
            if not isinstance(c.get(k), list) or not all(isinstance(x, str) for x in c.get(k) or []):
                v.append(f"COMPARISON: {k} must be a list of strings")
        if status == "analyzed":
            rows = ds.ab_by_comparison.get(c.get("comparison_id") or "")
            if not rows:
                v.append(f"COMPARISON: unknown comparison_id {c.get('comparison_id')!r}")
            elif not set(c.get("arms") or []) <= {r.arm_id for r in rows}:
                v.append(f"COMPARISON: arms {c.get('arms')} not in {c.get('comparison_id')}")
            if not c.get("finding"):
                v.append("COMPARISON: analyzed comparison without finding")
        elif status == "proposed":
            if c.get("comparison_id") is not None:
                v.append("COMPARISON: proposed comparison must have comparison_id null")
            if not c.get("decision_rule"):
                v.append("COMPARISON: proposed comparison without decision_rule")
        else:
            v.append(f"COMPARISON: status {status!r} is not analyzed/proposed")
    for r in parsed["creative_recommendations_json"]:
        ad_id = r.get("ad_variant_id")
        if ad_id is not None and not isinstance(ds.lookup(ad_id), Ad):
            v.append(f"CREATIVE: unknown ad_variant_id {ad_id!r}")
        if not r.get("element") or not r.get("proposed_change"):
            v.append("CREATIVE: element and proposed_change are required")
    return v
