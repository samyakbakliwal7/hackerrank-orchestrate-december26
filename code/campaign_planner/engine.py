"""Deterministic engine: per-option metrics, fundability, and the global greedy allocation.

No model calls. Every rule cites its CONTRACT.md ID (code/docs/CONTRACT.md).
Two kinds of arithmetic, on purpose:
- Displayed values (CPO, rates, net value) use float division + Python round(x, 2), which rounds exact
  ties half-to-even. That reproduces the worked samples 270/270 (V6).
- Decisions (ranking, limit checks, amounts) use exact Fractions/Decimals, so 0.1-style float error can
  never flip a pass/fail or a ranking (V1, V10).
"""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_FLOOR, Decimal
from fractions import Fraction
from typing import Literal

from .data import Dataset
from .records import AdLimit, Delivery, OutcomeReport, Request, Scope, SecondaryReport

Status = Literal["confirmed", "pending", "unavailable", "partial_window", "projected"]

TRUSTED_DEFINITION_LABELS = frozenset({"official"})  # D-2: drop funnel / dashboard / placeholder rows
PRIMARY_UNIT = {"cost_per_outcome": "USD", "net_value": "USD", "max_confirmed_outcomes": "count"}
SNAPSHOT_BASIS = "pre_reconciliation_snapshot"       # D-10: latest_with_value used per the client's instruction


@dataclass(frozen=True)
class MetricCheckRule:
    metric: str
    operator: str          # "<=" | ">="
    limit: float           # percent


@dataclass(frozen=True)
class MenuLine:
    """One line of a question-defined booking option: spend on one ad in one scope, with projected counts."""
    ad_id: str
    scope_id: str
    spend_usd: float
    projected_outcomes: float
    secondary_numerator: float | None = None     # e.g. expected uninstalls
    secondary_denominator: float | None = None   # e.g. installs


@dataclass(frozen=True)
class MenuOption:
    name: str
    lines: tuple[MenuLine, ...]


@dataclass(frozen=True)
class BookingMenu:
    """U13: fixed booking options stated in the question; each bought at most once."""
    options: tuple[MenuOption, ...]
    exclusive_groups: tuple[tuple[str, ...], ...] = ()   # at most one option per group ("overlaps")
    limit_applies_to: str = "combined"                   # "combined" | "each_option" | "each_line"


@dataclass(frozen=True)
class MenuChoice:
    chosen: tuple[str, ...]
    projected_outcomes: Fraction
    spend: Decimal
    secondary_numerator: Fraction | None
    secondary_denominator: Fraction | None
    meets_limit: bool | None
    evaluated: tuple[dict, ...]                          # every combination with its verdict, for explanation


@dataclass(frozen=True)
class Constraints:
    """Hidden rules extracted from the question (D-3, D-10). The defaults add no rule."""
    unit_value_by_ad: Mapping[str, float] = field(default_factory=dict)   # net_value per-ad terms
    min_outcomes: int | None = None              # "require at least N confirmed outcomes"
    max_allocations: int | None = None           # "book at most one block"
    whole_blocks_only: bool = False              # "no partial blocks": book the signed quote or nothing
    projection_rounding: str | None = None       # "down" | "nearest" | "up" for projected block outcomes
    secondary_report_rule: str = "latest"        # "latest" | "latest_with_value" (D-10)
    extra_metric_checks: tuple[MetricCheckRule, ...] = ()  # all must pass; pending/missing fail (D-10)
    booking_menu: BookingMenu | None = None      # U13: solve the question's fixed menu exactly


@dataclass(frozen=True)
class PrimaryMetric:
    name: str
    unit: str
    value: float | int | None
    status: Status
    outcomes: int | None
    rank_value: Fraction | None            # exact and unrounded; higher is better
    reports: tuple[OutcomeReport, ...]
    pending_until: date | None = None


@dataclass(frozen=True)
class SecondaryMetric:
    name: str
    value: float | None
    status: Status
    operator: str
    limit: float
    meets_limit: bool | None
    numerator: int | None
    denominator: int | None
    reports: tuple[SecondaryReport, ...]
    pending_until: date | None = None
    basis: str | None = None                       # SNAPSHOT_BASIS when a pending row was passed over
    superseded: tuple[SecondaryReport, ...] = ()   # the pending rows passed over (cited, not used)


@dataclass(frozen=True)
class Projection:
    """Whole-block projection stated by the question: quote / historical spend x outcomes, rounded."""
    block_usd: Decimal
    exact: Fraction
    projected_outcomes: int
    rounding: str
    net_value: Decimal | None = None       # net_value objective: projected x (unit - incentive) - block price


@dataclass(frozen=True)
class Option:
    """One ad in one scope of the case, with everything needed to fund it or explain why not."""
    ad_id: str
    scope: Scope
    deliveries: tuple[Delivery, ...]
    arm: tuple[str, str] | None            # (comparison_id, arm_id) when deliveries were pooled (D-1)
    spend: Decimal
    primary: PrimaryMetric
    secondary: SecondaryMetric
    ad_limit: AdLimit | None               # limit in force at as_of (V4)
    blockers: tuple[str, ...]              # empty = fundable
    extra_checks: tuple[SecondaryMetric, ...] = ()
    projection: Projection | None = None
    indivisible: bool = False              # whole signed quote or nothing (question rule or signed note)

    @property
    def scope_id(self) -> str:
        return self.scope.scope_id

    @property
    def fundable(self) -> bool:
        return not self.blockers

    @property
    def ad_cap(self) -> Decimal | None:
        if self.ad_limit is None:
            return None
        if self.ad_limit.remaining_capacity == 0:
            return Decimal(0)              # V5: capacity 0 is a hard stop
        return _dec(self.ad_limit.max_spend_usd) if self.ad_limit.max_spend_usd is not None else None


@dataclass(frozen=True)
class Allocation:
    option: Option
    amount: int
    rank: int
    binding: str                           # "budget" | "scope_cap" | "ad_limit" | "block_quote"


@dataclass(frozen=True)
class CasePlan:
    request: Request
    constraints: Constraints
    options: tuple[Option, ...]            # every ad x scope of the case, eligible or not
    allocations: tuple[Allocation, ...]
    unallocated: Decimal
    skipped: tuple[tuple[Option, str], ...] = ()  # fundable options that got no money, and why
    menu_choice: MenuChoice | None = None         # set when the question defined a booking menu (U13)

    @property
    def eligible_options(self) -> tuple[Option, ...]:
        return tuple(o for o in self.options if o.scope.eligible)


# ---------------------------------------------------------------- report selection

def select_outcome_report(ds: Dataset, delivery_id: str, event: str, as_of: date) -> OutcomeReport | None:
    """V3 + D-2: latest trusted outcome row for the success event, reported on or before as_of."""
    rows = [r for r in ds.outcomes_by_delivery.get(delivery_id, ())
            if r.stage == "outcome" and r.event == event and r.reported_on <= as_of
            and ds.definition_label(r.measurement_definition) in TRUSTED_DEFINITION_LABELS]
    return max(rows, key=lambda r: r.reported_on, default=None)


def select_secondary_report(ds: Dataset, delivery_id: str, metric: str, as_of: date,
                            rule: str = "latest") -> tuple[SecondaryReport | None, SecondaryReport | None]:
    """V3: latest row for the metric on or before as_of (the as_of day counts).

    D-10: with rule "latest_with_value", a pending latest row is passed over for the latest row that has a
    value (the client's instruction). Returns (row used, pending row passed over or None).
    """
    rows = [r for r in ds.secondaries_by_delivery.get(delivery_id, ())
            if r.metric == metric and r.reported_on <= as_of]
    latest = max(rows, key=lambda r: r.reported_on, default=None)
    if rule == "latest_with_value" and latest is not None and latest.numerator is None:
        with_value = [r for r in rows if r.numerator is not None]
        if with_value:
            return max(with_value, key=lambda r: r.reported_on), latest
    return latest, None


def select_ad_limit(ds: Dataset, ad_id: str, scope_id: str, as_of: date) -> AdLimit | None:
    """V4: the limit in force at as_of. Limits effective later ("next release") are ignored today."""
    rows = [lim for lim in ds.limits_by_pair.get((ad_id, scope_id), ())
            if lim.effective_on <= as_of and lim.reported_on <= as_of]
    return max(rows, key=lambda lim: (lim.effective_on, lim.reported_on), default=None)


# ---------------------------------------------------------------- metrics

def _dec(x: float) -> Decimal:
    return Decimal(str(x))


def unit_value_for(req: Request, ad_id: str, constraints: Constraints, note: dict) -> float | None:
    """net_value terms, most specific first: per-ad value in the question (D-3), the signed contribution in
    the ad-limit note in force (if approved for the current booking), then the request's outcome_value_usd."""
    if ad_id in constraints.unit_value_by_ad:
        return constraints.unit_value_by_ad[ad_id]
    if note.get("contribution_per_outcome_usd") is not None and note.get("approved_for_current_booking", True):
        return note["contribution_per_outcome_usd"]
    return req.outcome_value_usd


def compute_primary(req: Request, ad_id: str, spend: Decimal, selected: list[OutcomeReport | None],
                    constraints: Constraints, note: dict | None = None) -> PrimaryMetric:
    name, unit = req.objective, PRIMARY_UNIT[req.objective]
    reports = tuple(r for r in selected if r is not None)
    if any(r is None for r in selected):
        return PrimaryMetric(name, unit, None, "unavailable", None, None, reports)
    if any(r.count is None for r in reports):
        until = max((r.settles_on for r in reports if r.settles_on), default=None)
        return PrimaryMetric(name, unit, None, "pending", None, None, reports, until)
    outcomes = sum(r.count for r in reports)  # D-1: pooled when the deliveries are one A/B arm
    if spend <= 0:  # no zero-spend deliveries in the data; guard so ranking never divides by zero
        return PrimaryMetric(name, unit, None, "unavailable", outcomes, None, reports)
    spend_f = float(spend)
    if req.objective == "cost_per_outcome":
        if outcomes == 0:
            return PrimaryMetric(name, unit, None, "unavailable", 0, None, reports)
        return PrimaryMetric(name, unit, round(spend_f / outcomes, 2), "confirmed", outcomes,
                             Fraction(outcomes) / Fraction(spend), reports)
    if req.objective == "max_confirmed_outcomes":
        # D-5: rank by outcomes per dollar, not raw count.
        return PrimaryMetric(name, unit, outcomes, "confirmed", outcomes,
                             Fraction(outcomes) / Fraction(spend), reports)
    if req.objective == "net_value":
        unit_value = unit_value_for(req, ad_id, constraints, note or {})
        if unit_value is None:
            return PrimaryMetric(name, unit, None, "unavailable", outcomes, None, reports)
        incentive = req.incentive_cost_usd or 0.0                       # D-4: per outcome
        net_display = round(outcomes * (unit_value - incentive) - spend_f, 2)
        net_exact = outcomes * (_dec(unit_value) - _dec(incentive)) - spend
        return PrimaryMetric(name, unit, net_display, "confirmed", outcomes,
                             Fraction(net_exact) / Fraction(spend), reports)  # V9: net per dollar
    raise ValueError(f"unknown objective {req.objective!r}")


def compute_rate(name: str, op: str, limit: float, chosen: list[SecondaryReport | None],
                 superseded: list[SecondaryReport | None] | None = None) -> SecondaryMetric:
    """A rate metric with a limit, pooled across deliveries (D-1). V10: exact, inclusive comparison."""
    reports = tuple(r for r in chosen if r is not None)
    passed_over = tuple(r for r in (superseded or []) if r is not None)
    basis = SNAPSHOT_BASIS if passed_over else None
    if any(r is None for r in chosen):
        return SecondaryMetric(name, None, "unavailable", op, limit, None, None, None, reports)
    if any(r.numerator is None for r in reports):
        until = max((r.settles_on for r in reports if r.settles_on), default=None)
        den = sum(r.denominator or 0 for r in reports)
        return SecondaryMetric(name, None, "pending", op, limit, None, None, den, reports, until)
    num = sum(r.numerator for r in reports)
    den = sum(r.denominator for r in reports)
    if den == 0:
        return SecondaryMetric(name, None, "unavailable", op, limit, None, num, den, reports)
    value = round(100 * num / den, 2)                                   # V6: displayed value
    exact, lim = Fraction(100 * num, den), Fraction(_dec(limit))
    if op == "<=":
        meets = exact <= lim
    elif op == ">=":
        meets = exact >= lim
    else:
        raise ValueError(f"unknown operator {op!r}")
    until = max((r.settles_on for r in passed_over if r.settles_on), default=None)
    return SecondaryMetric(name, value, "confirmed", op, limit, meets, num, den, reports, until, basis, passed_over)


def _pooling_groups(ds: Dataset, deliveries: list[Delivery]) -> list[tuple[tuple[Delivery, ...], tuple[str, str] | None]]:
    """D-1: pool deliveries of one (ad, scope) only when all belong to the same arm of the same A/B test."""
    if len(deliveries) == 1:
        return [(tuple(deliveries), None)]
    arms = set()
    for d in deliveries:
        rows = ds.ab_by_delivery.get(d.delivery_id, [])
        arms.add((rows[0].comparison_id, rows[0].arm_id) if len(rows) == 1 else None)
    if len(arms) == 1 and None not in arms:
        return [(tuple(sorted(deliveries, key=lambda d: d.delivery_id)), arms.pop())]
    return [((d,), None) for d in deliveries]   # not one arm: keep separate (never happens in the data)


def _projection(req: Request, ad_id: str, spend: Decimal, primary: PrimaryMetric, ad_limit: AdLimit | None,
                constraints: Constraints, note: dict, indivisible: bool) -> Projection | None:
    """Question formula for whole bookings: projected outcomes = quote x historical outcomes / historical spend,
    rounded as stated (default down: a partial outcome cannot be bought). For net_value also
    projected net = projected x (unit value - incentive) - quote."""
    if not indivisible or ad_limit is None or not ad_limit.max_spend_usd:
        return None
    if primary.status != "confirmed" or primary.outcomes is None or spend <= 0:
        return None
    quote = _dec(ad_limit.max_spend_usd)
    exact = Fraction(quote) / Fraction(spend) * primary.outcomes
    rounding = constraints.projection_rounding or "down"
    projected = {"down": math.floor(exact), "up": math.ceil(exact),
                 "nearest": math.floor(exact + Fraction(1, 2))}[rounding]
    net = None
    if req.objective == "net_value":
        unit_value = unit_value_for(req, ad_id, constraints, note)
        if unit_value is not None:
            net = projected * (_dec(unit_value) - _dec(req.incentive_cost_usd or 0.0)) - quote
    return Projection(block_usd=quote, exact=exact, projected_outcomes=projected, rounding=rounding, net_value=net)


def _blockers(ds: Dataset, req: Request, scope: Scope, ad_id: str, primary: PrimaryMetric,
              secondary: SecondaryMetric, extra: tuple[SecondaryMetric, ...], ad_limit: AdLimit | None,
              constraints: Constraints, projection: Projection | None, indivisible: bool) -> tuple[str, ...]:
    b: list[str] = []
    if not scope.eligible:
        b.append("scope_not_eligible")                                   # A1
    if ds.ads[ad_id].ad_source != "campaign":
        b.append("peer_ad_never_funded")                                 # A1, D-7
    if scope.max_spend_usd is not None and scope.max_spend_usd <= 0:
        b.append("scope_cap_zero")
    if primary.status != "confirmed":
        b.append(f"primary_{primary.status}")
    elif not primary.outcomes:
        b.append("no_qualifying_outcomes")
    elif req.objective == "net_value" and projection is not None and projection.net_value is not None:
        if projection.net_value <= 0:
            b.append("projected_net_value_not_positive")                 # D-9 on the booking actually bought
    elif req.objective == "net_value" and primary.rank_value is not None and primary.rank_value <= 0:
        b.append("net_value_not_positive")                               # D-9
    if constraints.min_outcomes is not None and (primary.outcomes or 0) < constraints.min_outcomes:
        b.append("below_min_outcomes")                                   # D-3
    if secondary.meets_limit is not True:                                # A2: pending/unavailable/fail all block
        b.append("secondary_fails_limit" if secondary.meets_limit is False else f"secondary_{secondary.status}")
    for chk in extra:                                                    # D-10: all must pass
        if chk.meets_limit is not True:
            b.append(f"extra_check_{'failed' if chk.meets_limit is False else chk.status}:{chk.name}")
    if ad_limit is not None and (ad_limit.remaining_capacity == 0 or (ad_limit.max_spend_usd or 0) <= 0):
        b.append("ad_limit_zero")                                        # V5 hard stop
    if indivisible and (ad_limit is None or not ad_limit.max_spend_usd):
        b.append("no_signed_block_quote")                                # whole blocks need a quote
    return tuple(b)


def build_options(ds: Dataset, req: Request, constraints: Constraints) -> tuple[Option, ...]:
    options: list[Option] = []
    rule = constraints.secondary_report_rule
    for scope in sorted(ds.scopes_by_case.get(req.case_id, ()), key=lambda s: _id_num(s.scope_id)):
        by_ad: dict[str, list[Delivery]] = {}
        for d in ds.deliveries_by_scope.get(scope.scope_id, ()):
            by_ad.setdefault(d.ad_id, []).append(d)
        for ad_id in sorted(by_ad, key=_id_num):
            for group, arm in _pooling_groups(ds, by_ad[ad_id]):
                spend = sum((_dec(d.spend_usd) for d in group), Decimal(0))
                ad_limit = select_ad_limit(ds, ad_id, scope.scope_id, req.as_of)
                note = ds.note_terms(ad_limit)
                indivisible = constraints.whole_blocks_only or bool(
                    note.get("indivisible_booking") and note.get("approved_for_current_booking", True))
                primary = compute_primary(req, ad_id, spend, [
                    select_outcome_report(ds, d.delivery_id, req.success_event, req.as_of) for d in group],
                    constraints, note)
                picks = [select_secondary_report(ds, d.delivery_id, req.secondary_metric, req.as_of, rule)
                         for d in group]
                secondary = compute_rate(req.secondary_metric, req.secondary_operator, req.secondary_limit_pct,
                                         [p[0] for p in picks], [p[1] for p in picks])
                extra = tuple(
                    compute_rate(c.metric, c.operator, c.limit,
                                 [select_secondary_report(ds, d.delivery_id, c.metric, req.as_of)[0] for d in group])
                    for c in constraints.extra_metric_checks)
                projection = _projection(req, ad_id, spend, primary, ad_limit, constraints, note, indivisible)
                options.append(Option(
                    ad_id=ad_id, scope=scope, deliveries=group, arm=arm, spend=spend, primary=primary,
                    secondary=secondary, ad_limit=ad_limit, extra_checks=extra, projection=projection,
                    indivisible=indivisible,
                    blockers=_blockers(ds, req, scope, ad_id, primary, secondary, extra, ad_limit, constraints,
                                       projection, indivisible)))
    return tuple(options)


# ---------------------------------------------------------------- allocation

def _id_num(identifier: str) -> int:
    m = re.search(r"(\d+)$", identifier)
    return int(m.group(1)) if m else 0


def _rank_key(o: Option) -> tuple:
    """V1/V9/D-5: best primary first (exact, unrounded); ties: more outcomes, then stable IDs.

    Whole bookings follow the question's formula: max-outcome blocks rank by projected (rounded) outcomes,
    net-value reservations by projected net value.
    """
    first: Fraction | Decimal | int = 0
    if o.projection is not None:
        if o.primary.name == "max_confirmed_outcomes":
            first = -o.projection.projected_outcomes
        elif o.primary.name == "net_value" and o.projection.net_value is not None:
            first = -o.projection.net_value
    return (first, -o.primary.rank_value, -(o.primary.outcomes or 0), _id_num(o.scope_id), _id_num(o.ad_id))


def option_id(o: Option) -> str:
    """The ID the agent uses for an option (D-13): ad and scope."""
    return f"{o.ad_id}@{o.scope_id}"


def fill_in_order(ordered: list[Option], budget: Decimal, constraints: Constraints
                  ) -> tuple[tuple[Allocation, ...], Decimal, tuple[tuple[Option, str], ...]]:
    """Fill the budget in the given order (D-13: the agent chooses the order, code counts the dollars).

    Applies: only fundable options; max bookings; amount = floor(min(budget left, scope room left, ad limit));
    an indivisible booking takes its full signed quote or nothing. Returns (allocations, unallocated, skipped).
    """
    budget_left = budget
    scope_left: dict[str, Decimal] = {}
    allocations: list[Allocation] = []
    skipped: list[tuple[Option, str]] = []
    for o in ordered:
        if not o.fundable:
            skipped.append((o, "blocked: " + ", ".join(o.blockers)))
            continue
        if constraints.max_allocations is not None and len(allocations) >= constraints.max_allocations:
            skipped.append((o, f"max_bookings_{constraints.max_allocations}_reached"))
            continue
        room: dict[str, Decimal] = {"budget": budget_left}
        if o.scope.max_spend_usd is not None:                            # D-8: None = no scope cap
            room["scope_cap"] = scope_left.setdefault(o.scope_id, _dec(o.scope.max_spend_usd))
        if o.indivisible:
            quote = o.ad_cap or Decimal(0)
            if quote > min(room.values()):
                skipped.append((o, "block_does_not_fit"))
                continue
            amount, binding = int(quote.to_integral_value(rounding=ROUND_FLOOR)), "block_quote"
        else:
            if o.ad_cap is not None:
                room["ad_limit"] = o.ad_cap
            binding = min(room, key=lambda k: room[k])
            amount = int(room[binding].to_integral_value(rounding=ROUND_FLOOR))  # V7: whole dollars
        if amount <= 0:
            skipped.append((o, f"no_room_{binding}"))
            continue
        allocations.append(Allocation(option=o, amount=amount, rank=len(allocations) + 1, binding=binding))
        budget_left -= amount
        if "scope_cap" in room:
            scope_left[o.scope_id] -= amount
    return tuple(allocations), budget_left, tuple(skipped)


def allocate(options: tuple[Option, ...], budget: Decimal, constraints: Constraints
             ) -> tuple[tuple[Allocation, ...], Decimal, tuple[tuple[Option, str], ...]]:
    """V1: the engine's reference plan: every fundable option, best first (_rank_key), filled in that order."""
    return fill_in_order(sorted((o for o in options if o.fundable), key=_rank_key), budget, constraints)


def price_menu_items(options: tuple[Option, ...], menu: BookingMenu, req: Request, names: list[str]
                     ) -> tuple[dict, tuple[Allocation, ...], Decimal]:
    """D-13: check and price the booking-menu items the agent picked (exclusivity, caps, limits, combined
    secondary limit). Returns (verdict, allocations, unallocated); infeasible picks get no allocations."""
    by_name = {o.name: o for o in menu.options}
    unknown = [n for n in names if n not in by_name]
    if unknown:
        raise ValueError(f"unknown booking-menu items {unknown}; items are {sorted(by_name)}")
    chosen = [by_name[n] for n in dict.fromkeys(names)]
    by_pair = {(o.ad_id, o.scope_id): o for o in options}
    budget = _dec(req.budget_usd)
    verdict = _menu_verdict(chosen, tuple(o.name for o in chosen), menu, by_pair, budget, req)
    public = {k: v for k, v in verdict.items() if not k.startswith("_")}
    if not verdict["feasible"]:
        return public, (), budget
    spend: dict[tuple[str, str], Decimal] = {}
    for o in chosen:
        for line in o.lines:
            k = (line.ad_id, line.scope_id)
            spend[k] = spend.get(k, Decimal(0)) + _dec(line.spend_usd)
    allocations = tuple(Allocation(option=by_pair[k], amount=int(v.to_integral_value(rounding=ROUND_FLOOR)),
                                   rank=i + 1, binding="booking_menu") for i, (k, v) in enumerate(spend.items()))
    return public, allocations, budget - sum((Decimal(a.amount) for a in allocations), Decimal(0))


MENU_STRUCTURAL_BLOCKERS = frozenset({"scope_not_eligible", "peer_ad_never_funded", "scope_cap_zero", "ad_limit_zero"})
MAX_MENU_OPTIONS = 12  # 2^12 combinations at most


def _passes(op: str, limit: float, num: Fraction, den: Fraction) -> bool | None:
    if den <= 0:
        return None
    rate, lim = 100 * num / den, Fraction(_dec(limit))
    return rate <= lim if op == "<=" else rate >= lim


def solve_menu(options: tuple[Option, ...], menu: BookingMenu, req: Request, constraints: Constraints
               ) -> tuple[tuple[Allocation, ...], Decimal, MenuChoice]:
    """U13: enumerate every combination of the menu's options and pick the best feasible one exactly.

    Feasible = no two options from one exclusive group; every line is an eligible, unblocked option of the case
    (structural blockers only: the question's projected counts replace the historical secondary check);
    total spend <= budget; per-scope spend <= scope cap; per ad/scope spend <= the ad limit in force; and the
    secondary limit holds on the projected counts (combined, per option or per line, as the question says).
    Best = most projected outcomes (cost per outcome objective: lowest projected cost per outcome; net_value:
    highest projected net value); ties: lower spend, fewer options, then names.
    """
    if len(menu.options) > MAX_MENU_OPTIONS:
        raise ValueError(f"booking menu has {len(menu.options)} options; at most {MAX_MENU_OPTIONS} supported")
    by_pair = {(o.ad_id, o.scope_id): o for o in options}
    budget = _dec(req.budget_usd)
    evaluated: list[dict] = []
    feasible: list[tuple[tuple, list[MenuOption], dict]] = []
    n = len(menu.options)
    for mask in range(1 << n):
        chosen = [menu.options[i] for i in range(n) if mask >> i & 1]
        names = tuple(o.name for o in chosen)
        verdict = _menu_verdict(chosen, names, menu, by_pair, budget, req)
        evaluated.append(verdict)
        if not verdict["feasible"]:
            continue
        outcomes, spend = verdict["_outcomes"], verdict["_spend"]
        if req.objective == "cost_per_outcome":
            score = -(Fraction(spend) / outcomes) if outcomes > 0 else Fraction(-10**12)
        elif req.objective == "net_value":
            score = sum((Fraction(_dec(constraints.unit_value_by_ad.get(l.ad_id, req.outcome_value_usd) or 0))
                         - Fraction(_dec(req.incentive_cost_usd or 0))) * Fraction(_dec(l.projected_outcomes))
                        for o in chosen for l in o.lines) - Fraction(spend)
        else:
            score = outcomes
        feasible.append(((-score, spend, len(chosen), names), chosen, verdict))
    _, chosen, verdict = min(feasible, key=lambda t: t[0])  # the empty combination is always feasible
    spend_by_pair: dict[tuple[str, str], Decimal] = {}
    for o in chosen:
        for line in o.lines:
            k = (line.ad_id, line.scope_id)
            spend_by_pair[k] = spend_by_pair.get(k, Decimal(0)) + _dec(line.spend_usd)
    allocations = tuple(Allocation(option=by_pair[k], amount=int(v.to_integral_value(rounding=ROUND_FLOOR)),
                                   rank=i + 1, binding="booking_menu")
                        for i, (k, v) in enumerate(sorted(spend_by_pair.items(), key=lambda kv: (_id_num(kv[0][1]),
                                                                                                _id_num(kv[0][0])))))
    unallocated = budget - sum((Decimal(a.amount) for a in allocations), Decimal(0))
    public = tuple({k: v for k, v in e.items() if not k.startswith("_")} for e in evaluated)
    choice = MenuChoice(chosen=tuple(o.name for o in chosen), projected_outcomes=verdict["_outcomes"],
                        spend=verdict["_spend"], secondary_numerator=verdict["_num"],
                        secondary_denominator=verdict["_den"], meets_limit=verdict["meets_limit"], evaluated=public)
    return allocations, unallocated, choice


def _menu_verdict(chosen: list[MenuOption], names: tuple[str, ...], menu: BookingMenu,
                  by_pair: dict[tuple[str, str], Option], budget: Decimal, req: Request) -> dict:
    out: dict = {"options": list(names), "feasible": False, "reason": None, "meets_limit": None,
                 "_outcomes": Fraction(0), "_spend": Decimal(0), "_num": None, "_den": None}
    for group in menu.exclusive_groups:
        if sum(name in group for name in names) > 1:
            out["reason"] = f"options {sorted(set(names) & set(group))} overlap"
            return out
    spend_by_pair: dict[tuple[str, str], Decimal] = {}
    num = den = Fraction(0)
    has_counts = True
    for o in chosen:
        o_num = o_den = Fraction(0)
        for line in o.lines:
            opt = by_pair.get((line.ad_id, line.scope_id))
            if opt is None or set(opt.blockers) & MENU_STRUCTURAL_BLOCKERS:
                out["reason"] = f"{line.ad_id}@{line.scope_id} cannot be booked"
                return out
            k = (line.ad_id, line.scope_id)
            spend_by_pair[k] = spend_by_pair.get(k, Decimal(0)) + _dec(line.spend_usd)
            out["_outcomes"] += Fraction(_dec(line.projected_outcomes))
            if line.secondary_numerator is None or line.secondary_denominator is None:
                has_counts = False
                continue
            l_num, l_den = Fraction(_dec(line.secondary_numerator)), Fraction(_dec(line.secondary_denominator))
            o_num, o_den, num, den = o_num + l_num, o_den + l_den, num + l_num, den + l_den
            if menu.limit_applies_to == "each_line" and _passes(req.secondary_operator, req.secondary_limit_pct,
                                                                l_num, l_den) is not True:
                out["reason"] = f"{o.name} line {line.ad_id}@{line.scope_id} misses the secondary limit"
                return out
        if menu.limit_applies_to == "each_option" and chosen and                 _passes(req.secondary_operator, req.secondary_limit_pct, o_num, o_den) is not True:
            out["reason"] = f"{o.name} misses the secondary limit"
            return out
    total = sum(spend_by_pair.values(), Decimal(0))
    out["_spend"] = total
    if total > budget:
        out["reason"] = f"spend {total} exceeds the budget {budget}"
        return out
    per_scope: dict[str, Decimal] = {}
    for (ad_id, scope_id), amount in spend_by_pair.items():
        per_scope[scope_id] = per_scope.get(scope_id, Decimal(0)) + amount
        cap = by_pair[(ad_id, scope_id)].ad_cap
        if cap is not None and amount > cap:
            out["reason"] = f"{ad_id}@{scope_id} ${amount} exceeds its ad limit ${cap}"
            return out
    for scope_id, amount in per_scope.items():
        cap = next(o.scope.max_spend_usd for o in by_pair.values() if o.scope_id == scope_id)
        if cap is not None and amount > _dec(cap):
            out["reason"] = f"{scope_id} ${amount} exceeds its scope cap ${cap}"
            return out
    if chosen and menu.limit_applies_to == "combined":
        if not has_counts:
            out["reason"] = "projected secondary counts missing; the combined limit cannot be checked"
            return out
        out["meets_limit"] = _passes(req.secondary_operator, req.secondary_limit_pct, num, den)
        out["_num"], out["_den"] = num, den
        if out["meets_limit"] is not True:
            out["reason"] = f"combined {num}/{den} misses the secondary limit"
            return out
    out.update({"feasible": True, "reason": "feasible", "projected_outcomes": float(out["_outcomes"]),
                "spend_usd": float(total),
                "combined_secondary": f"{num}/{den}" if chosen and den else None})
    return out


def plan_case(ds: Dataset, case_id: str, constraints: Constraints | None = None) -> CasePlan:
    req = ds.requests[case_id]
    constraints = constraints or Constraints()
    options = build_options(ds, req, constraints)
    if constraints.booking_menu is not None:                             # U13: the question's own menu
        allocations, unallocated, choice = solve_menu(options, constraints.booking_menu, req, constraints)
        return CasePlan(request=req, constraints=constraints, options=options, allocations=allocations,
                        unallocated=unallocated, menu_choice=choice)
    allocations, unallocated, skipped = allocate(options, _dec(req.budget_usd), constraints)
    return CasePlan(request=req, constraints=constraints, options=options,
                    allocations=allocations, unallocated=unallocated, skipped=skipped)
