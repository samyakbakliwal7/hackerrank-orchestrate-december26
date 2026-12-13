"""submit_plan gate: the agent proposes, code accepts.

The agent submits allocations plus the narrative fields. The gate:
1. validates the payload against a closed schema;
2. requires the allocations to equal the engine's plan exactly (the model never decides money);
3. checks citations, comparisons, creative recommendations and completeness against what the question asks;
4. assembles the row (engine decision metrics + engine baseline evidence + the agent's narrative, with test
   cost fields filled by code) and runs the full contract check on it.
On rejection it returns the problems (never the correct numbers). After MAX_REJECTIONS rejections it falls back
to the engine-only row and flags the case.
"""

from __future__ import annotations

import re
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, BeforeValidator, Field, ValidationError
from typing_extensions import Annotated

from .data import Dataset
from .engine import CasePlan, Option, _rank_key, fill_in_order
from .hidden_rules import HiddenRules
from .output import decision_metrics_json, dumps, engine_row, evidence_refs_json, money
from .records import Ad, Delivery, OutcomeReport, Scope, SecondaryReport
from .tools import CaseTools
from .validation import check_row, parse_row

MAX_REJECTIONS = 2          # initial submission + 2 corrected resubmissions
MAX_RATIONALE_CHARS = 600  # same limit as the agent prompt
# D-12: wording that states a test price, cost or budget fit (a "cost per outcome" is not a price claim).
PRICE_CLAIM = re.compile(
    r"estimated cost|test cost|total cost|fits?[ _-]?(?:the )?budget|within (?:the )?(?:test |remaining )?budget|"
    r"budget (?:fit|left|remaining)|per arm|setup fee|one-time fee|readout setup|media floor|"
    r"available for (?:the )?test|\$\s?\d[\d,.]*\s*(?:per arm|setup|fee|total|of media)", re.I)
DOLLAR = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)")
# D-12 quote check: quoted text in a creative reference (an apostrophe inside a word does not end a quote).
QUOTED = re.compile(r"(?:^|(?<=[\s:(\[/—–-]))[\"'“‘](.+?)[\"'”’](?=$|[\s,.;:!?)\]/…—–-])")
TIMESTAMP = re.compile(r"\d{1,2}:\d{2}(?:\.\d+)?\s*(?:[–-]|to)\s*\d{1,2}:\d{2}(?:\.\d+)?|\d{1,2}:\d{2}(?:\.\d+)?")
AD_ID = re.compile(r"\bad_\d+\b")


def norm_text(text: str) -> str:
    """Tolerant comparison: lowercase, straight quotes, collapsed whitespace."""
    text = text.replace("\\n", " ").replace("\\'", "'").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", text).strip().lower()


def allowed_creative_targets(funded: set[str], proposed_arms: list[str], eligible_ads: set[str]) -> set[str]:
    """D-12: a creative recommendation targets a funded ad or the ad in the proposed test; when the plan funds
    nothing, any ad delivered in an eligible scope (the ad under review). Holds for all 7 gold recommendations."""
    allowed = set(funded) | {a for arm in proposed_arms for a in AD_ID.findall(arm)}
    return allowed if funded else allowed | set(eligible_ads)


def quote_alternatives(reference: str) -> list[list[str]]:
    """Ways to read a reference as quoted text. Each alternative is a list of pieces (split on "/" or "…");
    the reference passes if every piece of one alternative appears in the quote corpus."""
    ref = reference.replace("\\'", "'")
    quotes = QUOTED.findall(ref)
    if quotes:
        candidates = [" / ".join(quotes)]
    else:
        body = TIMESTAMP.sub(" ", ref).strip(" :;,-–—")
        candidates = [body] + ([body.rsplit(":", 1)[1]] if ":" in body else [])
    out = []
    for cand in candidates:
        pieces = [norm_text(p).strip(" .,;:!?\"'") for p in re.split(r"/|…|\.\.\.", cand)]
        pieces = [p for p in pieces if len(p) >= 3]
        if pieces:
            out.append(pieces)
    return out


class AllocationIn(BaseModel):
    ad_variant_id: str
    scope_id: str
    allocation_usd: float


class EvidenceIn(BaseModel):
    source_id: str = Field(min_length=3, description="exactly one record ID you retrieved with a tool in this case, "
                                                     "e.g. outcome-report_92; never an option_id such as "
                                                     "ad_73@scope_114 (those are only for fill_budget)")
    detail: str = Field(min_length=3, description="the claim this one record supports")


def _as_list(value: Any) -> Any:
    """A single string where a list of strings is expected becomes a one-item list (lenient, still a list)."""
    return [value] if isinstance(value, str) else value


StrList = Annotated[list[str], BeforeValidator(_as_list)]


class CreativeIn(BaseModel):
    ad_variant_id: str | None = None
    element: str = Field(min_length=2)
    proposed_change: str = Field(min_length=5)
    reference: str = Field(min_length=3, description="exact on-screen text, image detail or copy line from "
                                                     "inspect_creative, with the video window if any")
    reason: str | None = None
    source_id: str | None = None


class ComparisonIn(BaseModel):
    status: Literal["analyzed", "proposed"]
    comparison_id: str | None = None          # omitted = null (a proposed test has none)
    arms: StrList = Field(min_length=2)
    varied: StrList = Field(min_length=1)
    held_fixed: StrList = Field(min_length=1)
    finding: str | None = None
    decision_rule: str | None = None


class PeerCheckIn(BaseModel):
    peer_ad_id: str
    same_goal: bool
    same_audience: bool
    same_measurement_window: bool
    reason: str


class PlanSubmission(BaseModel):
    allocations: list[AllocationIn]
    creative_recommendations: list[CreativeIn] = Field(default_factory=list)
    comparisons: list[ComparisonIn] = Field(default_factory=list)
    evidence_refs: list[EvidenceIn] = Field(default_factory=list)
    rationale: str = Field(min_length=20)
    peer_comparability: list[PeerCheckIn] = Field(default_factory=list)


def _metric_key(o: Option) -> tuple:
    """The objective's ranking key without the ID tie-breaks (lower = better)."""
    return _rank_key(o)[:3]


def _metric_text(worse: Option, better: Option) -> str:
    """Name the metric that orders two options, with both values from get_option_metrics."""
    if worse.projection is not None and worse.primary.name == "max_confirmed_outcomes":
        return f"projected outcomes for its block ({worse.projection.projected_outcomes} vs " \
               f"{better.projection.projected_outcomes if better.projection else 'n/a'})"
    if worse.projection is not None and worse.projection.net_value is not None:
        return f"projected net value ({money(worse.projection.net_value)} vs " \
               f"{money(better.projection.net_value) if better.projection and better.projection.net_value is not None else 'n/a'})"
    if worse.primary.name == "cost_per_outcome":
        if worse.primary.rank_value == better.primary.rank_value:
            return f"tie-break (equal cost per outcome {worse.primary.value}; more confirmed outcomes go first)"
        return f"cost per outcome ({worse.primary.value} vs {better.primary.value})"
    if worse.primary.name == "net_value":
        return f"net value per dollar of spend ({float(worse.primary.rank_value):.3f} vs {float(better.primary.rank_value):.3f})"
    return f"outcomes per dollar of spend ({float(worse.primary.rank_value):.4f} vs {float(better.primary.rank_value):.4f})"


class Gate:
    def __init__(self, ds: Dataset, plan: CasePlan, tools: CaseTools, rules: HiddenRules | None = None) -> None:
        self.ds, self.plan, self.tools, self.rules = ds, plan, tools, rules
        self.req = plan.request
        self.rejections = 0
        self.accepted_row: dict[str, str] | None = None
        self.history: list[dict[str, Any]] = []

    # ---------------------------------------------------------------- public
    def submit(self, payload: dict[str, Any]) -> dict[str, Any]:
        if self.accepted_row is not None:
            return {"accepted": True, "problems": [], "note": "already accepted"}
        if self.rejections > MAX_REJECTIONS:
            return {"accepted": False, "problems": ["no attempts left; the engine plan will be used"],
                    "attempts_left": 0}
        payload = self._map_evidence_aliases(payload)
        try:
            sub = PlanSubmission.model_validate(payload)
            self._available = Decimal(str(self.req.budget_usd)) - sum(
                (Decimal(str(a.allocation_usd)) for a in sub.allocations), Decimal(0))
            problems = self._check(sub)
            row = self._assemble(sub) if not problems else None
            if row is not None:
                parsed, fmt = parse_row(row)
                problems += [f"contract: {v}" for v in fmt + check_row(self.ds, parsed, self.plan)]
        except ValidationError as e:
            problems = [f"schema: {err['loc']}: {err['msg']}" for err in e.errors()][:10]
            row = None
        self.history.append({"accepted": not problems, "problems": problems})
        if problems:
            self.rejections += 1
            return {"accepted": False, "problems": problems,
                    "attempts_left": max(0, MAX_REJECTIONS + 1 - self.rejections)}
        self.accepted_row = row
        return {"accepted": True, "problems": []}

    def final_row(self) -> tuple[dict[str, str], str]:
        """(row, outcome): outcome is 'accepted' or 'fallback' (engine-only row)."""
        if self.accepted_row is not None:
            return self.accepted_row, "accepted"
        return engine_row(self.plan, self.ds), "fallback"

    # ---------------------------------------------------------------- checks
    def _check(self, sub: PlanSubmission) -> list[str]:
        p: list[str] = []
        p += self._check_allocations(sub)

        for e in sub.evidence_refs:
            p += self._check_citation(e.source_id)
        cited = {e.source_id for e in sub.evidence_refs}

        for c in sub.comparisons:
            if c.status == "analyzed":
                rows = self.tools.comparisons.get(c.comparison_id or "")
                if rows is None:
                    p.append(f"analyzed comparison {c.comparison_id!r} is not a completed test of this case "
                             "(call list_ab_tests)")
                elif not set(c.arms) <= {r.arm_id for r in rows}:
                    p.append(f"arms {c.arms} are not arm IDs of {c.comparison_id}")
                if not c.finding:
                    p.append("an analyzed comparison needs a finding with both arms' primary and secondary results")
            else:
                if c.comparison_id is not None:
                    p.append("a proposed comparison must have comparison_id null")
                if not c.decision_rule:
                    p.append("a proposed comparison needs a decision_rule naming the primary and secondary result "
                             "that would make you switch")

        p += self._check_test_prices(sub)
        p += self._check_reference_quotes(sub)
        p += self._check_one_ad_tests(sub)
        p += self._check_creative_targets(sub)

        for r in sub.creative_recommendations:
            if not r.reference.strip():
                p.append(f"creative recommendation for {r.ad_variant_id} needs a reference: quote the on-screen "
                         "text, image detail or copy line from inspect_creative (with the video window)")
            if r.ad_variant_id is not None and r.ad_variant_id not in self.tools.ad_ids | self.tools.peer_ad_ids:
                p.append(f"creative recommendation names {r.ad_variant_id}, which is not an ad of this case")
            if r.reference and self._creative_source(r) is None \
                    and not any(self._is_creative_source(s) for s in cited):
                p.append("a creative recommendation with a reference needs its source: set source_id to the video "
                         "segment or ad you quoted, or cite it in evidence_refs")

        if len(sub.rationale) > MAX_RATIONALE_CHARS:
            p.append(f"rationale is {len(sub.rationale)} characters; keep it under {MAX_RATIONALE_CHARS}")

        asks = set(self.rules.asks_for) if self.rules else set()
        if "test_proposal" in asks and not any(c.status == "proposed" for c in sub.comparisons):
            p.append("the question asks for a test: add a proposed comparison")
        if "ab_review" in asks and self.tools.comparisons and not any(c.status == "analyzed" for c in sub.comparisons):
            p.append("the question asks about a completed comparison: add an analyzed comparison (list_ab_tests)")
        # V12 (37/37 samples): a proposed test always comes with the creative recommendation it tests.
        if ({"creative_recommendation", "test_proposal"} & asks) and not sub.creative_recommendations:
            p.append("the question asks for a creative change or a test: add the creative recommendation "
                     "(element, proposed change, reference) behind it")
        if "peer_benchmark" in asks and self.tools.peer_ad_ids and not sub.peer_comparability:
            p.append("the question uses a peer: fill peer_comparability for the peer ad you relied on")
        for pc in sub.peer_comparability:
            if pc.peer_ad_id not in self.tools.peer_ad_ids:
                p.append(f"peer_comparability names {pc.peer_ad_id}, which is not a peer ad of this campaign")
        return p

    def test_pricing(self) -> tuple[dict[str, Any] | None, str]:
        """D-12: (estimate, source). Test-cost fields only ever come from estimate_test, and only when the price
        is given by the question or written in a signed note of this case; otherwise (None, "none").
        The money available is what the submitted plan leaves (D-13), never the engine's figure."""
        terms = self.rules.test_terms if self.rules else None
        if terms is not None and terms.media_per_arm_usd is not None:
            return self.tools.estimate_test(_available=self._available), "question"
        est = self.tools.last_estimate
        if est is not None and self._price_backed(est["inputs"]):
            return self.tools.estimate_test(**est["inputs"], result_needed_by=est.get("result_needed_by"),
                                            _available=self._available), "signed note"
        return None, "none"

    def _map_evidence_aliases(self, payload: dict[str, Any]) -> dict[str, Any]:
        """An evidence ref whose ID arrives under another key name (e.g. "record_id") is mapped to source_id, but
        only when exactly one such value is an ID the agent retrieved with a tool in this case. Invented or
        unseen IDs are left alone, so the schema and citation checks still reject them."""
        refs = payload.get("evidence_refs")
        if not isinstance(refs, list):
            return payload
        fixed = []
        for ref in refs:
            if isinstance(ref, dict) and "source_id" not in ref:
                keys = [k for k, v in ref.items() if k != "detail" and isinstance(v, str)
                        and v in self.tools.retrieved_ids]
                if len(keys) == 1:
                    ref = {**{k: v for k, v in ref.items() if k != keys[0]}, "source_id": ref[keys[0]]}
            fixed.append(ref)
        return {**payload, "evidence_refs": fixed}

    # ---------------------------------------------------------------- D-13 allocation check
    def _check_allocations(self, sub: PlanSubmission) -> list[str]:
        """The submitted allocation must equal the engine's plan. On a mismatch, say why (blocked option, wrong
        order by the objective's metric, a better option left out, amounts not from fill_budget), never the
        correct order or amounts."""
        p: list[str] = []
        engine = {(a.option.ad_id, a.option.scope_id): a.amount for a in self.plan.allocations}
        submitted: dict[tuple[str, str], float] = {}
        for a in sub.allocations:
            key = (a.ad_variant_id, a.scope_id)
            if key in submitted:
                p.append(f"{key[0]}@{key[1]} appears twice in your allocation")
            submitted[key] = a.allocation_usd
        if submitted == {k: float(v) for k, v in engine.items()}:
            return p
        options = {(o.ad_id, o.scope_id): o for o in self.plan.options}
        if self.plan.menu_choice is not None:
            return p + ["the booking-menu items you funded are not the best feasible combination for the objective: "
                        "price each combination with fill_budget(menu_items=...) and compare projected outcomes "
                        "under the combined secondary limit, the budget and the caps"]
        for key in submitted:
            o = options.get(key)
            if o is None:
                p.append(f"{key[0]}@{key[1]} is not an option of this case (no delivery of that ad in that scope)")
            elif not o.fundable:
                p.append(f"option {key[0]}@{key[1]} is blocked: {', '.join(o.blockers)}")
        funded = [options[k] for k in submitted if k in options and options[k].fundable]
        for i, a in enumerate(funded):
            for b in funded[i + 1:]:
                if _metric_key(a) > _metric_key(b):
                    p.append(f"{a.ad_id}@{a.scope_id} is ranked above {b.ad_id}@{b.scope_id} but has a worse "
                             f"{_metric_text(a, b)}")
        worst = max(funded, key=_metric_key, default=None)
        for o in self.plan.options:
            k = (o.ad_id, o.scope_id)
            if o.fundable and k not in submitted and worst is not None and _metric_key(o) < _metric_key(worst):
                p.append(f"{worst.ad_id}@{worst.scope_id} is funded but {o.ad_id}@{o.scope_id}, which is fundable, "
                         f"has a better {_metric_text(worst, o)}")
            elif o.fundable and k not in submitted and not funded and k in engine:
                p.append(f"{o.ad_id}@{o.scope_id} is fundable but your plan funds nothing")
        if not p:
            order = [options[k] for k in submitted if k in options]
            allocs, _, _ = fill_in_order(order, Decimal(str(self.req.budget_usd)), self.plan.constraints)
            if {(a.option.ad_id, a.option.scope_id): float(a.amount) for a in allocs} != submitted:
                p.append("the amounts are not what fill_budget computes for your order: submit fill_budget's amounts")
            else:
                p.append("your allocation differs from the plan the evidence supports for this objective: re-check "
                         "which fundable options to include, ties (more confirmed outcomes first, then lower scope "
                         "and ad numbers) and the hidden rules (max bookings, whole blocks)")
        return list(dict.fromkeys(p))

    def _price_backed(self, inputs: dict[str, Any]) -> bool:
        text = self.tools.price_sources_text()

        def found(x: float | None) -> bool:
            return not x or any(f"${v}" in text for v in {f"{x:g}", f"{x:.2f}", f"{x:,.0f}"})
        return found(inputs.get("media_per_arm_usd")) and found(inputs.get("one_time_fees_usd"))

    def _check_test_prices(self, sub: PlanSubmission) -> list[str]:
        est, source = self.test_pricing()
        allowed: set[float] = set()
        if est is not None:
            i = est["inputs"]
            allowed = {float(est["estimated_cost_usd"]), float(est["available_for_test_usd"]),
                       float(i["media_per_arm_usd"] or 0), float(i["one_time_fees_usd"] or 0),
                       float(i["media_per_arm_usd"] or 0) * i["arm_count"]}
        problems = []
        for c in sub.comparisons:
            if c.status != "proposed":
                continue
            text = " ".join([*c.arms, *c.varied, *c.held_fixed, c.decision_rule or "", c.finding or ""])
            for m in PRICE_CLAIM.finditer(text):
                if est is None:
                    problems.append("the request and the case's signed notes give no test price: remove the price, "
                                    f"cost or budget claim from the proposed test ({m.group(0)!r})")
                    break
                window = text[max(0, m.start() - 40):m.end() + 40]
                for amount in DOLLAR.findall(window):
                    if float(amount.replace(",", "")) not in allowed:
                        problems.append(f"test cost figure ${amount} does not come from estimate_test "
                                        f"({source} price); use estimate_test's numbers or none")
        return list(dict.fromkeys(problems))

    def _check_reference_quotes(self, sub: PlanSubmission) -> list[str]:
        """D-12: a creative reference must quote text that exists: every piece of the quote (split on "/" or "…")
        must appear in the ad copy/CTA or in a creative description the agent read with inspect_creative."""
        corpus = norm_text(self.tools.quote_corpus())
        problems = []
        for r in sub.creative_recommendations:
            alternatives = quote_alternatives(r.reference)
            if not alternatives:
                problems.append(f"creative reference for {r.ad_variant_id} quotes no text: quote the exact on-screen "
                                "text, image detail or copy line (plus the video window)")
                continue
            if not any(all(piece in corpus for piece in alt) for alt in alternatives):
                missing = next(p for p in alternatives[0] if p not in corpus)
                problems.append(f"creative reference text {missing!r} is not in the ad copy or in the creative "
                                "descriptions you read: quote it exactly (call inspect_creative first)")
        return problems

    def _check_creative_targets(self, sub: PlanSubmission) -> list[str]:
        allowed = allowed_creative_targets(
            {a.option.ad_id for a in self.plan.allocations},
            [arm for c in sub.comparisons if c.status == "proposed" for arm in c.arms],
            {o.ad_id for o in self.plan.eligible_options})
        return [f"the creative recommendation must target a funded ad or the ad in your proposed test "
                f"({', '.join(sorted(allowed))}); you targeted {r.ad_variant_id}"
                for r in sub.creative_recommendations if r.ad_variant_id is not None and r.ad_variant_id not in allowed]

    def _check_one_ad_tests(self, sub: PlanSubmission) -> list[str]:
        """D-12: a proposed test changes one element of one ad (as in every gold sample), so its arms never name
        two different existing ads."""
        problems = []
        for c in sub.comparisons:
            if c.status != "proposed":
                continue
            ads = sorted({a for arm in c.arms for a in AD_ID.findall(arm)})
            if len(ads) > 1:
                problems.append(f"the proposed test compares different ads ({', '.join(ads)}): test one change to one "
                                "ad (its current version against the changed version), holding everything else fixed")
        return problems

    def _creative_source(self, r: CreativeIn) -> str | None:
        """The record a creative reference quotes: its source_id if valid, else the recommended ad itself."""
        for candidate in (r.source_id, r.ad_variant_id):
            if candidate and self._is_creative_source(candidate) and not self._check_citation(candidate):
                return candidate
        return None

    def _is_creative_source(self, source_id: str) -> bool:
        return source_id.startswith("video-segment_") or isinstance(self.ds.lookup(source_id), Ad)

    def _check_citation(self, source_id: str) -> list[str]:
        if "@" in source_id:
            return [f"citation '{source_id}' is an option_id, which is only for fill_budget and must never be cited: "
                    "cite the real record IDs you retrieved behind it (delivery, outcome or secondary report, scope "
                    "or ad IDs)"]
        rec = self.ds.lookup(source_id)
        if rec is None:
            return [f"citation {source_id!r} does not exist"]
        t = self.tools
        if isinstance(rec, Scope) and source_id not in t.scopes:
            return [f"citation {source_id} is a scope of another case"]
        if isinstance(rec, Delivery) and source_id not in t.deliveries and source_id not in t.peer_deliveries:
            return [f"citation {source_id} is a delivery of another case"]
        if isinstance(rec, (OutcomeReport, SecondaryReport)) and rec.delivery_id not in t.deliveries \
                and rec.delivery_id not in t.peer_deliveries:
            return [f"citation {source_id} belongs to another case"]
        if isinstance(rec, Ad) and source_id not in t.ad_ids | t.peer_ad_ids:
            return [f"citation {source_id} is an ad of another case"]
        if source_id.startswith("case_") and source_id != self.req.case_id:
            return [f"citation {source_id} is another case"]
        if isinstance(rec, list) and source_id not in t.comparisons:
            return [f"citation {source_id} is not a completed comparison of this case"]
        if source_id not in self.tools.retrieved_ids:
            return [f"citation {source_id!r} is a real record but no tool returned it in this case: cite only records "
                    "you retrieved (call the tool that shows it, e.g. get_reports, get_ad_limits, get_ab_test)"]
        return []

    # ---------------------------------------------------------------- assembly
    def _assemble(self, sub: PlanSubmission) -> dict[str, str]:
        plan = self.plan
        comparisons = []
        est, _ = self.test_pricing()                      # D-12: only a sourced price, only via estimate_test
        for c in sub.comparisons:
            item = {k: v for k, v in c.model_dump().items() if v is not None or k == "comparison_id"}
            if c.status == "proposed" and est is not None:
                item.update({k: est[k] for k in ("estimated_cost_usd", "available_for_test_usd", "fits_budget")})
                if "fits_deadline" in est:
                    item["fits_deadline"] = est["fits_deadline"]
            comparisons.append(item)
        evidence = evidence_refs_json(plan, self.ds)
        have = {e["source_id"] for e in evidence}
        evidence += [e.model_dump() for e in sub.evidence_refs if e.source_id not in have]
        have = {e["source_id"] for e in evidence}
        for r in sub.creative_recommendations:       # the quoted source is always cited
            src = self._creative_source(r)
            if src and src not in have:
                evidence.append({"source_id": src, "detail": f"Creative reference: {r.reference[:200]}"})
                have.add(src)
        creative = [{k: v for k, v in r.model_dump().items() if v is not None or k == "ad_variant_id"}
                    for r in sub.creative_recommendations]
        return {
            "case_id": self.req.case_id,
            # D-13: the agent's own allocation, already verified equal to the engine's plan by the gate
            "allocations_json": dumps([{"ad_variant_id": a.ad_variant_id, "scope": {"scope_id": a.scope_id},
                                        "allocation_usd": money(a.allocation_usd)} for a in sub.allocations]),
            "unallocated_budget_usd": str(money(self._available)),
            "decision_metrics_json": dumps(decision_metrics_json(plan)),
            "creative_recommendations_json": dumps(creative),
            "comparisons_json": dumps(comparisons),
            "evidence_refs_json": dumps(evidence),
            "rationale": sub.rationale.strip(),
        }
