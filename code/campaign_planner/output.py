"""Turn a CasePlan into the output.csv columns (CONTRACT sections 2-3), and write the CSV.

The engine-only row built here is also the gate's fallback row: every number in it comes from code.
"""

from __future__ import annotations

import csv
import json
from decimal import Decimal
from pathlib import Path
from typing import Any

from .data import Dataset
from .engine import SNAPSHOT_BASIS, CasePlan, Option, SecondaryMetric

COLUMNS = ("case_id", "allocations_json", "unallocated_budget_usd", "decision_metrics_json",
           "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale")


def dumps(value: Any) -> str:
    """Compact, single-line JSON (F4)."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def money(x: Decimal | float) -> int | float:
    """Whole dollars as int (F7); anything else keeps its cents."""
    d = Decimal(str(x))
    return int(d) if d == d.to_integral_value() else float(d)


def _usd(x: Decimal | float) -> str:
    return f"${money(x):,}"


def allocations_json(plan: CasePlan) -> list[dict[str, Any]]:
    return [{"ad_variant_id": a.option.ad_id, "scope": {"scope_id": a.option.scope_id}, "allocation_usd": a.amount}
            for a in plan.allocations]


def _rate_json(s: SecondaryMetric) -> dict[str, Any]:
    out: dict[str, Any] = {"name": s.name, "unit": "percent", "value": s.value, "status": s.status,
                           "limit": s.limit, "operator": s.operator, "meets_limit": s.meets_limit,
                           "numerator": s.numerator, "denominator": s.denominator}
    if s.basis == SNAPSHOT_BASIS:  # D-10: marked as the client asked
        out["basis"] = SNAPSHOT_BASIS
        out["basis_note"] = ("Latest published snapshot used per the client's instruction; the reconciled "
                             f"report is still pending (settles {s.pending_until}).")
    return out


def metric_row(o: Option) -> dict[str, Any]:
    p = o.primary
    row: dict[str, Any] = {
        "ad_variant_id": o.ad_id,
        "scope": {"scope_id": o.scope_id},
        "spend_usd": money(o.spend),
        "qualifying_outcomes": p.outcomes,
        "primary": {"name": p.name, "unit": p.unit, "value": p.value, "status": p.status},
        "secondary": _rate_json(o.secondary),
    }
    if o.extra_checks:
        row["extra_checks"] = [_rate_json(c) for c in o.extra_checks]
    if o.projection is not None:
        pr = o.projection
        row["projection"] = {"block_usd": money(pr.block_usd), "projected_outcomes": pr.projected_outcomes,
                             "status": "projected", "rounding": pr.rounding,
                             "formula": f"{money(pr.block_usd)} / {money(o.spend)} x {p.outcomes} = "
                                        f"{float(pr.exact):.3f}, rounded {pr.rounding} to {pr.projected_outcomes}"}
        if pr.net_value is not None:
            row["projection"]["projected_net_value_usd"] = money(pr.net_value)
    return row


def decision_metrics_json(plan: CasePlan) -> list[dict[str, Any]]:
    """V11: exactly the delivered (ad, scope) pairs in eligible scopes."""
    rows = [metric_row(o) for o in plan.eligible_options]
    mc = plan.menu_choice
    if mc is not None and mc.chosen:  # U13: the booking menu's projected result on each funded row
        funded = {(a.option.ad_id, a.option.scope_id) for a in plan.allocations}
        combined = None
        if mc.secondary_denominator:
            combined = {"numerator": float(mc.secondary_numerator), "denominator": float(mc.secondary_denominator),
                        "value": round(100 * float(mc.secondary_numerator) / float(mc.secondary_denominator), 2),
                        "meets_limit": mc.meets_limit}
        for row in rows:
            if (row["ad_variant_id"], row["scope"]["scope_id"]) in funded:
                row["projection"] = {"status": "projected", "booking_menu_options": list(mc.chosen),
                                     "combined_projected_outcomes": float(mc.projected_outcomes),
                                     "combined_spend_usd": money(mc.spend), "combined_secondary": combined}
    return rows


def _scope_name(o: Option) -> str:
    sc = o.scope
    return sc.region or sc.country


def evidence_refs_json(plan: CasePlan, ds: Dataset) -> list[dict[str, Any]]:
    """V14 + D-6: case, eligible scopes, the reports behind every metric row, ad limits in force,
    funded deliveries. Ineligible scopes are never cited."""
    req = plan.request
    refs: list[dict[str, Any]] = [{
        "source_id": req.case_id,
        "detail": (f"Budget {_usd(req.budget_usd)}; objective {req.objective}; {req.secondary_metric} "
                   f"{req.secondary_operator} {money(req.secondary_limit_pct)}%; evidence cutoff {req.as_of}."),
    }]
    seen = {req.case_id}

    def add(source_id: str, detail: str) -> None:
        if source_id not in seen:
            seen.add(source_id)
            refs.append({"source_id": source_id, "detail": detail})

    eligible = plan.eligible_options
    for o in eligible:
        cap = o.scope.max_spend_usd
        add(o.scope_id, f"Eligible scope in {_scope_name(o)} ({o.scope.audience}); "
                        + (f"spend cap {_usd(cap)}." if cap is not None else "no scope-level spend cap."))
    for o in eligible:
        for r in o.primary.reports:
            if r.count is None:
                add(r.report_id, f"{o.ad_id} in {_scope_name(o)}: {r.event} pending; settles {r.settles_on}.")
            else:
                add(r.report_id, f"{o.ad_id} in {_scope_name(o)}: {r.count} {r.event} (reported {r.reported_on}).")
        for chk in (o.secondary, *o.extra_checks):
            for r in chk.reports:
                if r.numerator is None:
                    add(r.report_id, f"{o.ad_id} in {_scope_name(o)}: {r.metric} pending; settles {r.settles_on}.")
                else:
                    add(r.report_id, f"{o.ad_id} in {_scope_name(o)}: {r.metric} {r.numerator} of {r.denominator} "
                                     f"over {r.window_days} days" + (" (latest published snapshot, used per the "
                                     "client's instruction)." if chk.basis == SNAPSHOT_BASIS else "."))
            for r in chk.superseded:
                add(r.report_id, f"{o.ad_id} in {_scope_name(o)}: reconciled {r.metric} pending; settles {r.settles_on}.")
        if o.ad_limit is not None:
            lim = o.ad_limit
            add(lim.limit_id, f"{o.ad_id} in {_scope_name(o)} limited to {_usd(lim.max_spend_usd or 0)} "
                              f"from {lim.effective_on}: {lim.reason}")
    for a in plan.allocations:
        for d in a.option.deliveries:
            add(d.delivery_id, f"{d.ad_id} ran in {_scope_name(a.option)} on {d.delivery_date}: "
                               f"{_usd(d.spend_usd)} spent, {d.impressions:,} impressions, {d.clicks:,} clicks.")
    return refs


def fallback_rationale(plan: CasePlan) -> str:
    """Template rationale for the engine-only / fallback row. The agent writes the real one."""
    req = plan.request
    limit = f"{req.secondary_metric} {req.secondary_operator} {money(req.secondary_limit_pct)}%"
    if not plan.allocations:
        return (f"Hold the {_usd(req.budget_usd)}: no eligible option has a confirmed result that meets "
                f"{limit} at the {req.as_of} cutoff.")
    parts = [f"{a.option.ad_id} in {_scope_name(a.option)} ({_usd(a.amount)})" for a in plan.allocations]
    return (f"Fund {', '.join(parts)}: best {req.objective.replace('_', ' ')} among eligible options that meet "
            f"{limit}. {_usd(plan.unallocated)} stays unallocated.")


def engine_row(plan: CasePlan, ds: Dataset) -> dict[str, str]:
    return {
        "case_id": plan.request.case_id,
        "allocations_json": dumps(allocations_json(plan)),
        "unallocated_budget_usd": str(money(plan.unallocated)),
        "decision_metrics_json": dumps(decision_metrics_json(plan)),
        "creative_recommendations_json": "[]",
        "comparisons_json": "[]",
        "evidence_refs_json": dumps(evidence_refs_json(plan, ds)),
        "rationale": fallback_rationale(plan),
    }


def write_output_csv(path: Path, rows: list[dict[str, str]]) -> None:
    """UTF-8, LF line endings, exact header (F1, F3)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
