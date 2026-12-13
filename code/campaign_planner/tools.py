"""Read-only tools for the agent, bound to one case. Framework-neutral: plain methods returning JSON-able dicts.

Guardrails visible in code:
- Case scoping: a tool refuses IDs outside this case (or this campaign's peer ads).
- Cutoff: rows reported after as_of are never returned (limits reported by as_of but effective later are
  returned with in_force=false, because the client could see them).
- No model arithmetic: amounts, rates, projections and test costs come from `calc`, `estimate_test` and
  `fill_budget`, all computed by code. No tool returns the engine's final amounts or rank order (D-13): the
  agent chooses which options to fund and in what order; `fill_budget` only counts the dollars for that choice.
"""

from __future__ import annotations

import json
import math
import re
from datetime import timedelta
from decimal import Decimal
from fractions import Fraction
from typing import Any, Callable

from .data import Dataset
from .engine import (CasePlan, Constraints, compute_primary, compute_rate, fill_in_order, option_id,
                     price_menu_items, select_ad_limit, select_outcome_report)
from .engine import select_secondary_report, _dec, _id_num
from .hidden_rules import HiddenRules
from .media import MediaReader, mmss
from .output import metric_row, money


class ToolError(ValueError):
    pass


RECORD_ID = re.compile(r"\b(?:case|scope|ad|delivery|outcome-report|secondary-report|ad-limit|ab-test|video-segment)_\d+\b")


def _flatten(value: Any) -> str:
    """All string leaves of a description joined by spaces, so consecutive on-screen lines read as one text."""
    if isinstance(value, dict):
        return " ".join(_flatten(v) for v in value.values())
    if isinstance(value, list):
        return " ".join(_flatten(v) for v in value)
    return value if isinstance(value, str) else ""


def _r2(x: Fraction | float) -> float:
    return round(float(x), 2)


class CaseTools:
    def __init__(self, ds: Dataset, plan: CasePlan, rules: HiddenRules | None = None,
                 media: MediaReader | None = None) -> None:
        self.ds, self.plan, self.rules, self.media = ds, plan, rules, media
        self.req = plan.request
        self.as_of = self.req.as_of
        self.scopes = {s.scope_id: s for s in ds.scopes_by_case.get(self.req.case_id, ())}
        self.deliveries = {d.delivery_id: d for sid in self.scopes for d in ds.deliveries_by_scope.get(sid, ())}
        self.ad_ids = {d.ad_id for d in self.deliveries.values()}
        self.peer_ad_ids = {a.ad_id for a in ds.ads.values()
                            if a.campaign_id == self.req.campaign_id and a.ad_source == "peer"}
        self.peer_deliveries = {d.delivery_id: d for ad in self.peer_ad_ids for d in ds.deliveries_by_ad.get(ad, ())}
        self.comparisons = {cid: rows for cid, rows in ds.ab_by_comparison.items()
                            if any(r.delivery_id in self.deliveries for r in rows)
                            and max(r.reported_on for r in rows) <= self.as_of}
        self.trace: list[dict[str, Any]] = []
        self.last_estimate: dict[str, Any] | None = None  # the agent's latest estimate_test (prices from notes)
        self.last_fill: dict[str, Any] | None = None      # the agent's latest fill_budget result (D-13)
        self.creative_texts: list[str] = []
        self.retrieved_ids: set[str] = {self.req.case_id}  # every record ID a tool returned in this case

    # ---------------------------------------------------------------- dispatch
    def call(self, name: str, args: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run one tool by name; errors come back as {"error": ...} so the agent can recover."""
        fn: Callable[..., dict[str, Any]] | None = getattr(self, name, None) if name in TOOL_NAMES else None
        try:
            if fn is None:
                raise ToolError(f"unknown tool {name!r}")
            if any(k.startswith("_") for k in (args or {})):
                raise ToolError("arguments starting with '_' are internal")
            result = fn(**(args or {}))
        except Exception as e:  # any tool failure goes back to the model as an error, never out of the graph
            result = {"error": f"{type(e).__name__}: {e}"}
        self.trace.append({"tool": name, "args": args or {}, "ok": "error" not in result})
        if "error" not in result:  # every record ID the agent has seen in this case (evidence-ref alias check)
            self.retrieved_ids.update(RECORD_ID.findall(json.dumps(result, default=str)))
        return result

    def _delivery(self, delivery_id: str, allow_peer: bool = True):
        d = self.deliveries.get(delivery_id) or (self.peer_deliveries.get(delivery_id) if allow_peer else None)
        if d is None:
            raise ToolError(f"{delivery_id} is not a delivery of this case or its peer benchmarks")
        return d

    # ---------------------------------------------------------------- tools
    def get_case(self) -> dict[str, Any]:
        r = self.req
        brief = self.ds.briefs.get(r.campaign_id)
        return {
            "case_id": r.case_id, "campaign_id": r.campaign_id, "question": r.question,
            "as_of": r.as_of.isoformat(), "decision_deadline": r.decision_deadline.isoformat(),
            "budget_usd": money(r.budget_usd), "objective": r.objective, "success_event": r.success_event,
            "outcome_value_usd": r.outcome_value_usd, "incentive_cost_usd": r.incentive_cost_usd,
            "secondary": {"metric": r.secondary_metric, "operator": r.secondary_operator,
                          "limit_pct": r.secondary_limit_pct},
            "hidden_rules": self.rules.model_dump(mode="json") if self.rules else None,
            "brief": {"source": brief.path, "text": brief.text} if brief else None,
        }

    def list_scopes(self) -> dict[str, Any]:
        out = []
        for sid in sorted(self.scopes, key=_id_num):
            s = self.scopes[sid]
            out.append({"scope_id": sid, "eligible": s.eligible, "max_spend_usd": s.max_spend_usd,
                        "country": s.country, "region": s.region, "audience": s.audience, "platform": s.platform,
                        "channel": s.channel, "device": s.device, "os": s.os, "language": s.language,
                        "age_band": s.age_band,
                        "ads_delivered": sorted({d.ad_id for d in self.ds.deliveries_by_scope.get(sid, ())},
                                                key=_id_num)})
        return {"scopes": out}

    def get_option_metrics(self, scope_id: str | None = None) -> dict[str, Any]:
        if scope_id is not None and scope_id not in self.scopes:
            raise ToolError(f"{scope_id} is not a scope of this case")
        rows = []
        for o in self.plan.options:
            if scope_id and o.scope_id != scope_id:
                continue
            row = metric_row(o)
            row.update({
                "option_id": option_id(o),
                "eligible_scope": bool(o.scope.eligible), "fundable": o.fundable, "blockers": list(o.blockers),
                "delivery_ids": [d.delivery_id for d in o.deliveries], "pooled_arm": list(o.arm) if o.arm else None,
                "ad_limit_in_force": ({"limit_id": o.ad_limit.limit_id, "max_spend_usd": o.ad_limit.max_spend_usd,
                                       "effective_on": o.ad_limit.effective_on.isoformat(),
                                       "reason": o.ad_limit.reason} if o.ad_limit else None),
                "indivisible_booking": o.indivisible,
                "source_ids": {"outcome": [r.report_id for r in o.primary.reports],
                               "secondary": [r.report_id for r in o.secondary.reports],
                               "secondary_pending_passed_over": [r.report_id for r in o.secondary.superseded],
                               "extra_checks": [r.report_id for c in o.extra_checks for r in c.reports]},
            })
            rows.append(row)
        return {"options": rows}

    def get_reports(self, delivery_id: str) -> dict[str, Any]:
        d = self._delivery(delivery_id)
        req = self.req
        used_o = select_outcome_report(self.ds, delivery_id, req.success_event, self.as_of)
        used_s, passed = select_secondary_report(self.ds, delivery_id, req.secondary_metric, self.as_of,
                                                 self.plan.constraints.secondary_report_rule)
        outcomes = [{"report_id": r.report_id, "event": r.event, "stage": r.stage, "count": r.count,
                     "reported_on": r.reported_on.isoformat(),
                     "settles_on": r.settles_on.isoformat() if r.settles_on else None,
                     "measurement_definition": r.measurement_definition,
                     "trust_label": self.ds.definition_label(r.measurement_definition),
                     "used_for_primary": used_o is not None and r.report_id == used_o.report_id}
                    for r in sorted(self.ds.outcomes_by_delivery.get(delivery_id, ()), key=lambda r: r.reported_on)
                    if r.reported_on <= self.as_of]
        secondary = [{"report_id": r.report_id, "metric": r.metric, "numerator": r.numerator,
                      "denominator": r.denominator, "window_days": r.window_days,
                      "reported_on": r.reported_on.isoformat(),
                      "settles_on": r.settles_on.isoformat() if r.settles_on else None,
                      "used_for_secondary": used_s is not None and r.report_id == used_s.report_id,
                      "pending_passed_over": passed is not None and r.report_id == passed.report_id}
                     for r in sorted(self.ds.secondaries_by_delivery.get(delivery_id, ()), key=lambda r: r.reported_on)
                     if r.reported_on <= self.as_of]
        return {"delivery": {"delivery_id": d.delivery_id, "ad_id": d.ad_id, "scope_id": d.scope_id,
                             "delivery_date": d.delivery_date.isoformat(), "impressions": d.impressions,
                             "clicks": d.clicks, "interactions": d.interactions, "video_starts": d.video_starts,
                             "spend_usd": d.spend_usd},
                "outcome_reports": outcomes, "secondary_reports": secondary}

    def get_ad_limits(self, ad_id: str | None = None, scope_id: str | None = None) -> dict[str, Any]:
        rows = []
        for (a, s), limits in self.ds.limits_by_pair.items():
            if s not in self.scopes or (ad_id and a != ad_id) or (scope_id and s != scope_id):
                continue
            in_force = select_ad_limit(self.ds, a, s, self.as_of)
            for lim in sorted(limits, key=lambda x: x.effective_on):
                if lim.reported_on > self.as_of:
                    continue
                rows.append({"limit_id": lim.limit_id, "ad_id": a, "scope_id": s, "max_spend_usd": lim.max_spend_usd,
                             "remaining_capacity": lim.remaining_capacity,
                             "effective_on": lim.effective_on.isoformat(), "reported_on": lim.reported_on.isoformat(),
                             "in_force": in_force is not None and lim.limit_id == in_force.limit_id,
                             "reason": lim.reason, "note_facts": self.ds.note_terms(lim) or None})
        return {"ad_limits": rows}

    def list_ab_tests(self) -> dict[str, Any]:
        out = []
        for cid, rows in sorted(self.comparisons.items()):
            arms: dict[str, list[str]] = {}
            for r in rows:
                arms.setdefault(r.arm_id, []).append(r.delivery_id)
            out.append({"comparison_id": cid, "arms": arms, "reported_on": max(r.reported_on for r in rows).isoformat()})
        return {"comparisons": out}

    def get_ab_test(self, comparison_id: str) -> dict[str, Any]:
        rows = self.comparisons.get(comparison_id)
        if rows is None:
            raise ToolError(f"{comparison_id} is not a completed comparison of this case visible at the cutoff")
        req, c = self.req, self.plan.constraints
        arms = []
        for arm_id in sorted({r.arm_id for r in rows}):
            arm_rows = [r for r in rows if r.arm_id == arm_id]
            ds_ = [self.ds.deliveries[r.delivery_id] for r in arm_rows]
            spend = sum((_dec(d.spend_usd) for d in ds_), _dec(0))
            ad_id = ds_[0].ad_id
            note = self.ds.note_terms(select_ad_limit(self.ds, ad_id, ds_[0].scope_id, self.as_of))
            primary = compute_primary(req, ad_id, spend, [select_outcome_report(self.ds, d.delivery_id,
                                                                                req.success_event, self.as_of)
                                                          for d in ds_], c, note)
            sec = compute_rate(req.secondary_metric, req.secondary_operator, req.secondary_limit_pct,
                               [select_secondary_report(self.ds, d.delivery_id, req.secondary_metric, self.as_of)[0]
                                for d in ds_])
            ad = self.ds.ads[ad_id]
            arms.append({
                "arm_id": arm_id, "delivery_ids": [d.delivery_id for d in ds_],
                "pooled": len(ds_) > 1, "ad_id": ad_id, "scope_ids": sorted({d.scope_id for d in ds_}),
                "assignment_method": arm_rows[0].assignment_method, "changed_element": arm_rows[0].changed_element,
                "held_fixed": arm_rows[0].held_fixed, "spend_usd": money(spend),
                "qualifying_outcomes": primary.outcomes,
                "primary": {"name": primary.name, "value": primary.value, "status": primary.status},
                "secondary": {"name": sec.name, "value": sec.value, "status": sec.status, "numerator": sec.numerator,
                              "denominator": sec.denominator, "operator": sec.operator, "limit": sec.limit,
                              "meets_limit": sec.meets_limit},
                "source_ids": {"outcome": [r.report_id for r in primary.reports],
                               "secondary": [r.report_id for r in sec.reports]},
                "ad": {"ad_copy": ad.ad_copy, "cta": ad.cta, "media_paths": list(ad.media_paths)},
            })
        first = arms[0]
        same = {k: all(a[k] == first[k] for a in arms) for k in ("ad_id", "scope_ids")}
        same.update({f"ad.{k}": all(a["ad"][k] == first["ad"][k] for a in arms) for k in ("ad_copy", "cta", "media_paths")})
        return {"comparison_id": comparison_id, "reported_on": max(r.reported_on for r in rows).isoformat(),
                "arms": arms, "identical_across_arms": same}

    def get_video_segments(self, delivery_id: str) -> dict[str, Any]:
        d = self._delivery(delivery_id)
        segs = sorted((s for s in self.ds.segments_by_delivery.get(delivery_id, ()) if s.reported_on <= self.as_of),
                      key=lambda s: s.segment_start_ms)
        out = []
        for s in segs:
            start = s.playbacks_at_start
            out.append({"segment_report_id": s.segment_report_id, "start_ms": s.segment_start_ms,
                        "end_ms": s.segment_end_ms, "window": f"{mmss(s.segment_start_ms)}–{mmss(s.segment_end_ms)}",
                        "playbacks_at_start": start, "playbacks_at_end": s.playbacks_at_end,
                        "retention_pct": _r2(Fraction(100 * s.playbacks_at_end, start)) if start else None,
                        "cta_clicks": s.cta_clicks,
                        "cta_clicks_per_100_playbacks_at_start": (_r2(Fraction(100 * s.cta_clicks, start))
                                                                  if start and s.cta_clicks is not None else None),
                        "reported_on": s.reported_on.isoformat()})
        return {"delivery_id": delivery_id, "ad_id": d.ad_id,
                "media_paths": list(self.ds.ads[d.ad_id].media_paths), "segments": out}

    def inspect_creative(self, ad_id: str, start_ms: int | None = None, end_ms: int | None = None) -> dict[str, Any]:
        if ad_id not in self.ad_ids and ad_id not in self.peer_ad_ids:
            raise ToolError(f"{ad_id} is not an ad of this case or its peer benchmarks")
        ad = self.ds.ads[ad_id]
        out: dict[str, Any] = {"ad_id": ad_id, "brand": ad.brand, "ad_source": ad.ad_source, "ad_copy": ad.ad_copy,
                               "cta": ad.cta, "media_paths": list(ad.media_paths), "media": []}
        if self.media is not None:
            for path in ad.media_paths:
                is_video = path.lower().endswith(".mp4")
                desc = self.media.describe(path, start_ms if is_video else None, end_ms if is_video else None,
                                           case_id=self.req.case_id)
                out["media"].append(desc)
                self.creative_texts.append(_flatten(desc))
        else:
            out["media_note"] = "media reader disabled in this run; copy and CTA only"
        return out

    def get_peer_benchmarks(self) -> dict[str, Any]:
        peers = []
        for ad_id in sorted(self.peer_ad_ids, key=_id_num):
            ad = self.ds.ads[ad_id]
            dels = []
            for d in self.ds.deliveries_by_ad.get(ad_id, ()):
                if d.delivery_date > self.as_of:
                    continue
                sc = self.ds.scopes[d.scope_id]
                dels.append({"delivery_id": d.delivery_id, "scope": {"scope_id": sc.scope_id, "country": sc.country,
                             "region": sc.region, "audience": sc.audience, "platform": sc.platform,
                             "channel": sc.channel}, "delivery_date": d.delivery_date.isoformat(),
                             "spend_usd": d.spend_usd, "impressions": d.impressions, "clicks": d.clicks,
                             "reports": self.get_reports(d.delivery_id)})
            peers.append({"ad_id": ad_id, "brand": ad.brand, "ad_copy": ad.ad_copy, "cta": ad.cta,
                          "media_paths": list(ad.media_paths), "deliveries": dels})
        return {"client_goal": {"success_event": self.req.success_event, "secondary_metric": self.req.secondary_metric},
                "peers": peers,
                "rule": "Peer ads are benchmarks only and are never funded. Use a peer result as a benchmark only "
                        "if goal, audience and measurement window are all comparable (report this in "
                        "peer_comparability when you submit)."}

    def fill_budget(self, order: list[str] | None = None, menu_items: list[str] | None = None) -> dict[str, Any]:
        """D-13: the agent decides, code counts. `order` = option IDs ("ad_X@scope_Y") in the order the agent
        chose to fund them; code applies the budget, scope caps, ad limits, whole-dollar flooring, max bookings and
        whole blocks in that order and returns the dollars. For a case whose question defines a booking menu, pass
        `menu_items` (the item names) instead; code checks the combination and prices it."""
        p, budget = self.plan, _dec(self.req.budget_usd)
        if p.constraints.booking_menu is not None:
            if not menu_items:
                raise ToolError("this question defines a booking menu: pass menu_items (the item names to book; "
                                f"items: {[o.name for o in p.constraints.booking_menu.options]})")
            verdict, allocs, unallocated = price_menu_items(p.options, p.constraints.booking_menu, self.req,
                                                            list(menu_items))
            out = {"menu_items": list(menu_items), "verdict": verdict}
        else:
            if menu_items:
                raise ToolError("this question defines no booking menu: pass order (option IDs)")
            by_id = {option_id(o): o for o in p.options}
            unknown = [x for x in (order or []) if x not in by_id]
            if unknown:
                raise ToolError(f"unknown option IDs {unknown}; use option_id values from get_option_metrics")
            allocs, unallocated, skipped = fill_in_order([by_id[x] for x in dict.fromkeys(order or [])], budget,
                                                         p.constraints)
            out = {"order": list(dict.fromkeys(order or [])),
                   "not_funded": [{"option_id": option_id(o), "reason": why} for o, why in skipped]}
        out.update({"allocations": [{"ad_variant_id": a.option.ad_id, "scope_id": a.option.scope_id,
                                     "allocation_usd": a.amount, "binding_limit": a.binding} for a in allocs],
                    "unallocated_budget_usd": money(unallocated)})
        self.last_fill = out
        return out

    def calc(self, op: str, a: float | None = None, b: float | None = None, c: float | None = None,
             d: float | None = None) -> dict[str, Any]:
        """Exact arithmetic for what-if questions. Ops and arguments:
        rate(a=numerator, b=denominator) · rate_change(a=num, b=den, c=delta_num, d=delta_den)
        pp_gap(a=rate_pct, b=limit_pct) · per_100(a=count, b=base) · cost_per_outcome(a=spend, b=outcomes)
        net_value(a=outcomes, b=unit_value, c=incentive, d=spend) · max_count_within_limit(a=denominator)
        projected_outcomes(a=budget, b=historical_spend, c=historical_outcomes; rounds down)."""
        F = lambda x: Fraction(_dec(x)) if x is not None else None  # noqa: E731
        A, B, C, D = F(a), F(b), F(c), F(d)
        op_, lim = self.req.secondary_operator, Fraction(_dec(self.req.secondary_limit_pct))
        divisor = {"rate": B, "per_100": B, "cost_per_outcome": B, "projected_outcomes": B,
                   "rate_change": (B or 0) + (D or 0)}.get(op, 1)
        if divisor is None or divisor == 0:
            raise ToolError(f"{op} needs a non-zero denominator (b); got {b!r}. A zero base has no rate.")
        if op == "rate":
            v = 100 * A / B
        elif op == "rate_change":
            v = 100 * (A + C) / (B + (D or 0))
        elif op == "pp_gap":
            v = A - B
        elif op == "per_100":
            v = 100 * A / B
        elif op == "cost_per_outcome":
            v = A / B
        elif op == "net_value":
            v = A * (B - (C or 0)) - D
        elif op == "max_count_within_limit":
            if op_ != "<=":
                raise ToolError("max_count_within_limit applies to a <= limit")
            v = Fraction(math.floor(A * lim / 100))
        elif op == "projected_outcomes":
            v = Fraction(math.floor(A / B * C))
        else:
            raise ToolError(f"unknown op {op!r}")
        out: dict[str, Any] = {"op": op, "value": _r2(v), "exact": str(v)}
        if op in ("rate", "rate_change"):
            out["meets_request_limit"] = v <= lim if op_ == "<=" else v >= lim
        return out

    def estimate_test(self, media_per_arm_usd: float | None = None, arm_count: int | None = None,
                      one_time_fees_usd: float | None = None, result_needed_by: str | None = None,
                      _available: Decimal | None = None) -> dict[str, Any]:
        """Test cost vs the budget left after the agent's own rollout (its last fill_budget; the gate passes the
        submitted plan's leftover); timing when a result date is given. Defaults come from the hidden rules."""
        t = self.rules.test_terms if self.rules and self.rules.test_terms else None
        media = media_per_arm_usd if media_per_arm_usd is not None else (t.media_per_arm_usd if t else None)
        if media is None:
            raise ToolError("no per-arm media price in the request; pass media_per_arm_usd")
        arms = arm_count or (t.arm_count if t and t.arm_count else 2)
        fees = one_time_fees_usd if one_time_fees_usd is not None else ((t.one_time_fees_usd or 0) if t else 0)
        cost = _dec(media) * arms + _dec(fees)
        if _available is not None:
            available = _available
        elif self.last_fill is not None:
            available = _dec(self.last_fill["unallocated_budget_usd"])
        else:
            raise ToolError("call fill_budget first: the money left for a test is what your rollout leaves")
        out: dict[str, Any] = {"estimated_cost_usd": money(cost), "available_for_test_usd": money(available),
                               "fits_budget": cost <= available, "arms": arms,
                               "inputs": {"media_per_arm_usd": media, "arm_count": arms, "one_time_fees_usd": fees},
                               "basis": f"{arms} arms x ${money(media)} media + ${money(fees)} one-time fees; "
                                        "available = budget left after your rollout"}
        due = result_needed_by or (t.result_needed_by if t else None)
        if due:
            lag = self._reporting_lag_days()
            earliest = self.as_of + timedelta(days=1 + lag)
            out.update({"result_needed_by": due, "earliest_result_date": earliest.isoformat(),
                        "fits_deadline": earliest.isoformat() <= due,
                        "timing_basis": f"start the day after as_of; delivery plus reporting takes {lag} days, the "
                                        "slowest settled result among this case's eligible deliveries "
                                        "(delivery date to settled outcome and secondary reports)"})
        self.last_estimate = out
        return out

    def quote_corpus(self) -> str:
        """Text a creative reference may quote: copy and CTA of this case's and its peers' ads, plus every
        creative description the agent read in this run (D-12)."""
        ads = [self.ds.ads[a] for a in self.ad_ids | self.peer_ad_ids]
        return " ".join([*(a.ad_copy or "" for a in ads), *(a.cta or "" for a in ads), *self.creative_texts])

    def price_sources_text(self) -> str:
        """Where a test price may legitimately come from: the question and the signed ad-limit notes of this case
        visible at the cutoff (D-12)."""
        notes = [lim.reason for (_, s), limits in self.ds.limits_by_pair.items() if s in self.scopes
                 for lim in limits if lim.reported_on <= self.as_of]
        return " ".join([self.req.question, *notes])

    def _reporting_lag_days(self) -> int:
        lags = []
        for d in self.deliveries.values():
            if not self.scopes[d.scope_id].eligible:
                continue
            o = [r.reported_on for r in self.ds.outcomes_by_delivery.get(d.delivery_id, ())
                 if r.event == self.req.success_event and r.count is not None and r.reported_on <= self.as_of]
            s = [r.reported_on for r in self.ds.secondaries_by_delivery.get(d.delivery_id, ())
                 if r.metric == self.req.secondary_metric and r.numerator is not None and r.reported_on <= self.as_of]
            if o and s:
                lags.append((max(min(o), min(s)) - d.delivery_date).days)
        return max(lags) if lags else 7


TOOL_NAMES = ("get_case", "list_scopes", "get_option_metrics", "get_reports", "get_ad_limits", "list_ab_tests",
              "get_ab_test", "get_video_segments", "inspect_creative", "get_peer_benchmarks", "fill_budget",
              "calc", "estimate_test")
