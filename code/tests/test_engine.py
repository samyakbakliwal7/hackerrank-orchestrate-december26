"""Engine rule tests on small synthetic cases (no dataset files, no model calls).

Each test pins one CONTRACT.md rule, including the paths the 37 samples never exercise.
Run from the repo root:  .venv/bin/python -m pytest code/tests -q
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from campaign_planner.data import Dataset  # noqa: E402
from campaign_planner.engine import (SNAPSHOT_BASIS, BookingMenu, Constraints, MenuLine,  # noqa: E402
                                     MenuOption, MetricCheckRule, plan_case)
from campaign_planner.records import (AbAssignment, Ad, AdLimit, Delivery, OutcomeReport, Request,  # noqa: E402
                                      Scope, SecondaryReport)

AS_OF = date(2026, 5, 10)
D = date(2026, 5, 1)


def request(objective: str = "cost_per_outcome", budget: float = 100, op: str = "<=", limit: float = 10,
            value: float | None = None) -> Request:
    return Request(case_id="case_t", campaign_id="campaign_t", question="synthetic", as_of=AS_OF,
                   decision_deadline=date(2026, 5, 12), budget_usd=budget, objective=objective,
                   success_event="purchase", outcome_value_usd=value, incentive_cost_usd=None,
                   secondary_metric="return_rate", secondary_operator=op, secondary_limit_pct=limit)


def scope(sid: str, cap: float | None = 100, eligible: bool = True) -> Scope:
    return Scope(scope_id=sid, case_id="case_t", country="US", region=sid, audience="adults", platform="Facebook",
                 channel="feed", device=None, os=None, language=None, age_band="18+", eligible=eligible,
                 max_spend_usd=cap)


def ad(aid: str, source: str = "campaign") -> Ad:
    return Ad(ad_id=aid, campaign_id="campaign_t", ad_copy="copy", cta="Shop", media_paths=(), ad_source=source,
              brand="Brand")


class Case:
    """Builder: add deliveries with their reports, then plan."""

    def __init__(self, req: Request, scopes: list[Scope]) -> None:
        self.req, self.scopes = req, scopes
        self.ads: dict[str, Ad] = {}
        self.deliveries: dict[str, Delivery] = {}
        self.outcomes: list[OutcomeReport] = []
        self.secondaries: list[SecondaryReport] = []
        self.limits: list[AdLimit] = []
        self.ab: list[AbAssignment] = []
        self.labels: dict[str, str] = {}
        self.terms: dict[str, dict] = {}

    def delivery(self, did: str, ad_id: str, scope_id: str, spend: float, outcomes: int | None,
                 num: int | None, den: int, source: str = "campaign") -> "Case":
        self.ads.setdefault(ad_id, ad(ad_id, source))
        self.deliveries[did] = Delivery(did, scope_id, D, 1000, 50, None, None, spend, ad_id)
        self.outcome(did, outcomes, D)
        self.secondary(did, num, den, date(2026, 5, 5))
        return self

    def outcome(self, did: str, count: int | None, on: date, definition: str | None = None) -> "Case":
        self.outcomes.append(OutcomeReport(f"o{len(self.outcomes)}", did, "purchase", "outcome", count, on,
                                           None if count is not None else date(2026, 5, 20), definition))
        return self

    def secondary(self, did: str, num: int | None, den: int, on: date, metric: str = "return_rate") -> "Case":
        self.secondaries.append(SecondaryReport(f"s{len(self.secondaries)}", did, metric, num, den, 7, on,
                                                None if num is not None else date(2026, 5, 11)))
        return self

    def limit(self, ad_id: str, scope_id: str, usd: float, effective: date, reported: date,
              reason: str = "r") -> "Case":
        self.limits.append(AdLimit(f"l{len(self.limits)}", scope_id, ad_id, usd, None, effective, reported, reason))
        return self

    def plan(self, constraints: Constraints | None = None):
        ds = Dataset(requests={"case_t": self.req}, scopes={s.scope_id: s for s in self.scopes}, ads=self.ads,
                     deliveries=self.deliveries, outcomes=self.outcomes, secondaries=self.secondaries,
                     limits=self.limits, ab_assignments=self.ab, segments=[], definition_labels=self.labels,
                     limit_terms=self.terms)
        return plan_case(ds, "case_t", constraints)


def allocs(plan) -> list[tuple[str, str, int]]:
    return [(a.option.ad_id, a.option.scope_id, a.amount) for a in plan.allocations]


def option(plan, ad_id: str, scope_id: str):
    return next(o for o in plan.options if o.ad_id == ad_id and o.scope_id == scope_id)


def test_max_outcomes_ranks_by_outcomes_per_dollar():
    """D-5 custom case: raw count prefers ad_big (30 outcomes); per dollar ad_cheap wins (20/$60 > 30/$150).
    ad_cheap fills its scope cap first, then ad_big takes the rest of the budget."""
    c = Case(request("max_confirmed_outcomes", budget=100), [scope("scope_1", cap=80), scope("scope_2", cap=60)])
    c.delivery("d1", "ad_big", "scope_1", spend=150, outcomes=30, num=1, den=30)
    c.delivery("d2", "ad_cheap", "scope_2", spend=60, outcomes=20, num=1, den=20)
    plan = c.plan()
    assert allocs(plan) == [("ad_cheap", "scope_2", 60), ("ad_big", "scope_1", 40)]
    assert [a.binding for a in plan.allocations] == ["scope_cap", "budget"]
    assert option(plan, "ad_big", "scope_1").primary.value == 30  # displayed value stays the raw count


def test_cheapest_option_failing_the_limit_is_not_funded():
    """A2: lower CPO loses when its secondary rate misses the limit."""
    c = Case(request(), [scope("scope_1", cap=70)])
    c.delivery("d1", "ad_video", "scope_1", spend=72, outcomes=12, num=3, den=25)  # $6, 12% > 10%
    c.delivery("d2", "ad_text", "scope_1", spend=72, outcomes=8, num=1, den=25)    # $9, 4%
    plan = c.plan()
    assert allocs(plan) == [("ad_text", "scope_1", 70)]
    assert option(plan, "ad_video", "scope_1").blockers == ("secondary_fails_limit",)


def test_pending_at_cutoff_stays_pending():
    """V3/R1: a report settled after as_of is invisible; the as_of-day pending report wins."""
    c = Case(request(), [scope("scope_1")])
    c.delivery("d1", "ad_1", "scope_1", spend=60, outcomes=20, num=None, den=18)
    c.secondaries[-1] = SecondaryReport("s0", "d1", "return_rate", None, 18, 3, AS_OF, date(2026, 5, 11))
    c.secondary("d1", 0, 18, date(2026, 5, 11))  # settles one day after the cutoff
    o = option(c.plan(), "ad_1", "scope_1")
    assert (o.secondary.status, o.secondary.value, o.secondary.meets_limit) == ("pending", None, None)
    assert not o.fundable


def test_display_rounding_is_half_to_even():
    """V6: 41 / 8 = 5.125 is shown as 5.12, like the worked samples."""
    c = Case(request(), [scope("scope_1")])
    c.delivery("d1", "ad_1", "scope_1", spend=41, outcomes=8, num=0, den=8)
    assert option(c.plan(), "ad_1", "scope_1").primary.value == 5.12


def test_floor_operator_is_inclusive():
    """V10: 47/50 = 94% meets a >= 94% floor exactly."""
    c = Case(request(op=">=", limit=94), [scope("scope_1")])
    c.delivery("d1", "ad_1", "scope_1", spend=60, outcomes=47, num=47, den=50)
    o = option(c.plan(), "ad_1", "scope_1")
    assert o.secondary.meets_limit is True and o.fundable


def test_limit_in_force_ignores_next_release():
    """V4: provisional $91 -> signed $47 (in force) -> next release $42 effective after as_of."""
    c = Case(request(), [scope("scope_1", cap=100)])
    c.delivery("d1", "ad_1", "scope_1", spend=60, outcomes=20, num=1, den=20)
    c.limit("ad_1", "scope_1", 91, date(2026, 5, 2), date(2026, 5, 2))
    c.limit("ad_1", "scope_1", 47, date(2026, 5, 9), date(2026, 5, 9))
    c.limit("ad_1", "scope_1", 42, date(2026, 5, 12), date(2026, 5, 10))
    assert allocs(c.plan()) == [("ad_1", "scope_1", 47)]


def test_dashboard_export_does_not_replace_signed_count():
    """D-2: a newer dashboard export (with duplicates) is dropped; the signed reconciliation counts."""
    c = Case(request(), [scope("scope_1")])
    c.delivery("d1", "ad_1", "scope_1", spend=60, outcomes=None, num=1, den=20)
    c.outcomes.clear()
    c.outcome("d1", 13, date(2026, 5, 3), "Signed seven-day reconciliation.")
    c.outcome("d1", 27, date(2026, 5, 4), "Operational dashboard export.")
    c.labels = {"Signed seven-day reconciliation.": "official", "Operational dashboard export.": "dashboard"}
    assert option(c.plan(), "ad_1", "scope_1").primary.outcomes == 13


def test_same_arm_deliveries_are_pooled():
    """D-1: two deliveries of one A/B arm form one option with summed spend, outcomes and counts."""
    c = Case(request(), [scope("scope_1", cap=200)])
    c.delivery("d1", "ad_1", "scope_1", spend=50, outcomes=10, num=1, den=10)
    c.delivery("d2", "ad_1", "scope_1", spend=30, outcomes=6, num=0, den=6)
    c.ab = [AbAssignment("ab-test_9", "arm_02", d, "random", "caption", "audience", D) for d in ("d1", "d2")]
    o = option(c.plan(), "ad_1", "scope_1")
    assert (float(o.spend), o.primary.outcomes, o.secondary.numerator, o.secondary.denominator) == (80, 16, 1, 16)
    assert o.arm == ("ab-test_9", "arm_02") and o.primary.value == 5.0


def test_uncapped_eligible_scope_takes_the_budget():
    """U10: an empty scope cap means no scope-level cap; the budget binds."""
    c = Case(request(budget=145), [scope("scope_1", cap=None)])
    c.delivery("d1", "ad_1", "scope_1", spend=60, outcomes=20, num=1, den=20)
    plan = c.plan()
    assert allocs(plan) == [("ad_1", "scope_1", 145)] and plan.unallocated == 0


def test_ineligible_scope_and_peer_ad_are_never_funded():
    """A1/D-7: stronger numbers in an ineligible scope or from a peer ad do not get money."""
    c = Case(request(), [scope("scope_1", cap=50), scope("scope_2", cap=None, eligible=False)])
    c.delivery("d1", "ad_1", "scope_1", spend=60, outcomes=10, num=1, den=20)
    c.delivery("d2", "ad_peer", "scope_1", spend=60, outcomes=40, num=0, den=20, source="peer")
    c.delivery("d3", "ad_1", "scope_2", spend=60, outcomes=40, num=0, den=20)
    plan = c.plan()
    assert allocs(plan) == [("ad_1", "scope_1", 50)] and plan.unallocated == 50
    assert "peer_ad_never_funded" in option(plan, "ad_peer", "scope_1").blockers


def test_net_value_ranks_per_dollar_and_blocks_losses():
    """V9 + U11: rank by net value per dollar of spend; a non-positive net value is not funded."""
    c = Case(request("net_value", budget=200, value=26), [scope("scope_1", cap=75), scope("scope_2", cap=89),
                                                          scope("scope_3", cap=50)])
    c.delivery("d1", "ad_1", "scope_1", spend=60, outcomes=16, num=1, den=16)  # 356 net, 5.93 per $
    c.delivery("d2", "ad_1", "scope_2", spend=58, outcomes=14, num=1, den=14)  # 306 net, 5.28 per $
    c.delivery("d3", "ad_2", "scope_3", spend=60, outcomes=2, num=0, den=2)    # -8 net: blocked
    plan = c.plan()
    assert allocs(plan) == [("ad_1", "scope_1", 75), ("ad_1", "scope_2", 89)]
    assert option(plan, "ad_2", "scope_3").blockers == ("net_value_not_positive",)


def test_latest_with_value_uses_the_published_snapshot_and_marks_it():
    """D-10: the latest row is pending; on the client's instruction use the latest row with a value."""
    c = Case(request(op=">=", limit=82), [scope("scope_1")])
    c.delivery("d1", "ad_1", "scope_1", spend=60, outcomes=20, num=85, den=98)
    c.secondary("d1", None, 98, date(2026, 5, 9))                        # reconciliation pending
    default = option(c.plan(), "ad_1", "scope_1")
    assert default.secondary.status == "pending" and not default.fundable
    o = option(c.plan(Constraints(secondary_report_rule="latest_with_value")), "ad_1", "scope_1")
    assert (o.secondary.value, o.secondary.basis, o.fundable) == (86.73, SNAPSHOT_BASIS, True)
    assert [r.numerator for r in o.secondary.superseded] == [None]       # the pending row is kept for citation


def test_extra_metric_check_pending_counts_as_failing():
    """D-10: every extra check must pass; pending or missing is not a pass."""
    c = Case(request(), [scope("scope_1")])
    c.delivery("d1", "ad_1", "scope_1", spend=60, outcomes=20, num=1, den=20)
    c.secondary("d1", None, 300, date(2026, 5, 6), metric="live_mode_misrouting_rate")
    rule = MetricCheckRule("live_mode_misrouting_rate", "<=", 0)
    o = option(c.plan(Constraints(extra_metric_checks=(rule,))), "ad_1", "scope_1")
    assert o.blockers == ("extra_check_pending:live_mode_misrouting_rate",)
    c2 = Case(request(), [scope("scope_1")])
    c2.delivery("d1", "ad_1", "scope_1", spend=60, outcomes=20, num=1, den=20)
    o2 = option(c2.plan(Constraints(extra_metric_checks=(rule,))), "ad_1", "scope_1")
    assert o2.blockers == ("extra_check_unavailable:live_mode_misrouting_rate",)  # missing report


def test_whole_block_projection_books_one_complete_block():
    """D-5 question formula: projected = quote / historical spend x outcomes, rounded down; one whole block."""
    c = Case(request("max_confirmed_outcomes", budget=145), [scope("scope_1", cap=None)])
    c.delivery("d1", "ad_28", "scope_1", spend=414.16, outcomes=48, num=1, den=13)
    c.delivery("d2", "ad_29", "scope_1", spend=414.16, outcomes=64, num=1, den=13)
    c.limit("ad_28", "scope_1", 131, date(2026, 5, 9), date(2026, 5, 9))
    c.limit("ad_29", "scope_1", 62, date(2026, 5, 9), date(2026, 5, 9))
    plan = c.plan(Constraints(max_allocations=1, whole_blocks_only=True, projection_rounding="down"))
    assert allocs(plan) == [("ad_28", "scope_1", 131)]                 # 15 projected beats 9
    assert option(plan, "ad_28", "scope_1").projection.projected_outcomes == 15
    assert plan.unallocated == 14                                        # no partial second block


def test_signed_note_contribution_and_projected_net_value():
    """Unit value from the signed note in force; projected net = projected x (value - incentive) - quote."""
    note = "Signed account finance terms for this full $135 booking. Contribution is $9.20 per qualifying order."
    c = Case(request("net_value", budget=135), [scope("scope_1", cap=135)])
    c.req = Request(**{**c.req.__dict__, "incentive_cost_usd": 0.55})
    c.delivery("d1", "ad_101", "scope_1", spend=1024.2, outcomes=160, num=1, den=20)
    c.limit("ad_101", "scope_1", 135, date(2026, 5, 9), date(2026, 5, 9), reason=note)
    c.terms = {note: {"contribution_per_outcome_usd": 9.2, "indivisible_booking": True,
                      "approved_for_current_booking": True}}
    o = option(c.plan(), "ad_101", "scope_1")
    assert o.indivisible and o.projection.projected_outcomes == 21
    assert float(o.projection.net_value) == 46.65                        # 21 x 8.65 - 135


def _menu(boston_uninstalls: int) -> BookingMenu:
    """Generic menu: two standalone buys and an overlapping bundle (each at most once)."""
    return BookingMenu(
        options=(MenuOption("A video", (MenuLine("ad_13", "scope_1", 60, 12, 3, 20),)),
                 MenuOption("B text", (MenuLine("ad_12", "scope_2", 60, 8, boston_uninstalls, 20),)),
                 MenuOption("bundle", (MenuLine("ad_13", "scope_1", 42, 10, 1, 12),
                                       MenuLine("ad_12", "scope_2", 58, 7, 1, 18)))),
        exclusive_groups=(("bundle", "A video"), ("bundle", "B text")), limit_applies_to="combined")


def _menu_case() -> Case:
    c = Case(request("max_confirmed_outcomes", budget=120), [scope("scope_1", cap=80), scope("scope_2", cap=64)])
    c.delivery("d1", "ad_13", "scope_1", spend=105, outcomes=20, num=2, den=30)
    c.delivery("d2", "ad_12", "scope_2", spend=105, outcomes=15, num=1, den=30)
    c.limit("ad_13", "scope_1", 62, date(2026, 5, 9), date(2026, 5, 9))
    return c


def test_booking_menu_applies_the_limit_to_combined_counts():
    """U13: A alone fails (3/20 = 15%), but A + B together pass (4/40 = 10%) and give the most outcomes."""
    plan = _menu_case().plan(Constraints(booking_menu=_menu(boston_uninstalls=1)))
    assert allocs(plan) == [("ad_13", "scope_1", 60), ("ad_12", "scope_2", 60)] and plan.unallocated == 0
    assert plan.menu_choice.chosen == ("A video", "B text") and plan.menu_choice.projected_outcomes == 20
    verdicts = {tuple(e["options"]): e for e in plan.menu_choice.evaluated}
    assert not verdicts[("A video",)]["feasible"]                         # 15% alone
    assert not verdicts[("A video", "bundle")]["feasible"]                # overlap


def test_booking_menu_falls_back_to_the_next_best_feasible_combination():
    """With 2 Boston uninstalls, A + B is 5/40 = 12.5% and fails; the bundle (2/30, 17 outcomes) wins."""
    plan = _menu_case().plan(Constraints(booking_menu=_menu(boston_uninstalls=2)))
    assert plan.menu_choice.chosen == ("bundle",)
    assert allocs(plan) == [("ad_13", "scope_1", 42), ("ad_12", "scope_2", 58)] and plan.unallocated == 20
