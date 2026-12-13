"""Agent tools and the submit_plan gate on real sample cases (needs dataset/; no model calls)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from campaign_planner.data import Dataset  # noqa: E402
from campaign_planner.engine import option_id, plan_case  # noqa: E402
from campaign_planner.gate import MAX_REJECTIONS, Gate  # noqa: E402
from campaign_planner.hidden_rules import load_rules, to_constraints  # noqa: E402
from campaign_planner.output import engine_row  # noqa: E402
from campaign_planner.paths import DEFAULT_DATA_DIR  # noqa: E402
from campaign_planner.tools import CaseTools  # noqa: E402

pytestmark = pytest.mark.skipif(not DEFAULT_DATA_DIR.exists(), reason="needs the kickoff dataset")


@pytest.fixture(scope="module")
def ds() -> Dataset:
    return Dataset.load()


def engine_fill(tools: CaseTools) -> dict:
    """What a correct agent gets from fill_budget when it orders the options the way the evidence supports."""
    return tools.fill_budget(order=[option_id(a.option) for a in tools.plan.allocations])


def setup(ds: Dataset, case_id: str):
    rules = load_rules().get(case_id)
    plan = plan_case(ds, case_id, to_constraints(rules, ds.requests[case_id].as_of))
    tools = CaseTools(ds, plan, rules)
    return plan, tools, Gate(ds, plan, tools, rules)


def good_case_01(tools: CaseTools) -> dict:
    tools.call("get_option_metrics")
    tools.call("get_ab_test", {"comparison_id": "ab-test_01"})                       # retrieve what the plan cites
    tools.call("get_video_segments", {"delivery_id": "delivery_03"})
    tools.creative_texts.append("STARBUCKS REWARDS Order ahead in the app")  # as read by inspect_creative
    alloc = engine_fill(tools)["allocations"]
    return {
        "allocations": [{k: a[k] for k in ("ad_variant_id", "scope_id", "allocation_usd")} for a in alloc],
        "comparisons": [
            {"status": "analyzed", "comparison_id": "ab-test_01", "arms": ["arm_01", "arm_02"],
             "varied": ["video attached versus text only"], "held_fixed": ["copy", "CTA", "audience"],
             "finding": "Video cost $6 per order but 12% uninstalls missed the 10% limit; text passed at 4%."},
            {"status": "proposed", "comparison_id": None, "arms": ["current opening", "order ahead first"],
             "varied": ["opening scene"], "held_fixed": ["Seattle audience", "copy", "CTA"],
             "decision_rule": "Switch if cost per order falls and uninstalls stay at or below 10%."}],
        "creative_recommendations": [{"ad_variant_id": "ad_13", "element": "video opening",
                                      "proposed_change": "Open with the order-ahead phone shot.",
                                      "reference": "00:03–00:04: 'Order ahead in the app'",
                                      "source_id": "video-segment_02"}],
        "evidence_refs": [{"source_id": "ab-test_01", "detail": "Boston video versus text comparison"},
                          {"source_id": "video-segment_02", "detail": "Phone shot at 00:03–00:04"}],
        "rationale": "Use Boston text: the video is cheaper but misses the uninstall limit. Keep the Seattle video.",
    }


def test_gate_accepts_a_correct_plan_and_keeps_engine_numbers(ds):
    plan, tools, gate = setup(ds, "case_01")
    assert gate.submit(good_case_01(tools))["accepted"]
    row, outcome = gate.final_row()
    assert outcome == "accepted"
    assert row["decision_metrics_json"] == engine_row(plan, ds)["decision_metrics_json"]
    assert json.loads(row["allocations_json"]) == json.loads(engine_row(plan, ds)["allocations_json"])
    cited = {e["source_id"] for e in json.loads(row["evidence_refs_json"])}
    assert {"case_01", "ab-test_01", "video-segment_02"} <= cited


def test_gate_rejects_wrong_amount_without_revealing_it(ds):
    _, tools, gate = setup(ds, "case_01")
    bad = good_case_01(tools)
    bad["allocations"][0]["allocation_usd"] += 5
    res = gate.submit(bad)
    assert not res["accepted"] and res["attempts_left"] == MAX_REJECTIONS
    assert not any("55" in p or "110" in p for p in res["problems"])  # the correct amounts are not leaked
    assert any("not what fill_budget computes" in p for p in res["problems"])


def test_gate_rejects_post_cutoff_citation_and_bad_comparisons(ds):
    _, tools, gate = setup(ds, "case_01")
    bad = good_case_01(tools)
    bad["evidence_refs"].append({"source_id": "secondary-report_05", "detail": "Seattle text 0 of 28"})
    bad["comparisons"][0]["comparison_id"] = "ab-test_99"
    bad["comparisons"][1]["decision_rule"] = None
    problems = " | ".join(gate.submit(bad)["problems"])
    assert "after the 2026-06-05 cutoff" in problems or "ab-test_99" in problems
    assert "ab-test_99" in problems and "decision_rule" in problems


def test_gate_falls_back_to_engine_row_after_repeated_rejections(ds):
    plan, tools, gate = setup(ds, "case_01")
    bad = good_case_01(tools)
    bad["allocations"] = []
    for _ in range(MAX_REJECTIONS + 1):
        assert not gate.submit(bad)["accepted"]
    row, outcome = gate.final_row()
    assert outcome == "fallback" and row == engine_row(plan, ds)


def test_gate_requires_what_the_question_asks_for(ds):
    _, tools, gate = setup(ds, "case_01")
    bad = good_case_01(tools)
    bad["creative_recommendations"] = []
    bad["comparisons"] = [c for c in bad["comparisons"] if c["status"] == "analyzed"]
    problems = " | ".join(gate.submit(bad)["problems"])
    assert "add a proposed comparison" in problems and "creative recommendation" in problems


def test_tools_hide_reports_after_the_cutoff(ds):
    _, tools, _ = setup(ds, "case_01")
    ids = {r["report_id"] for r in tools.get_reports("delivery_04")["secondary_reports"]}
    assert "secondary-report_04" in ids and "secondary-report_05" not in ids  # 05 is dated 2026-06-08


def test_tools_refuse_other_cases(ds):
    _, tools, _ = setup(ds, "case_01")
    assert "error" in tools.call("get_reports", {"delivery_id": "delivery_271"})  # an Amul delivery
    assert "error" in tools.call("get_option_metrics", {"scope_id": "scope_114"})


def test_video_segments_use_data_bounds(ds):
    _, tools, _ = setup(ds, "case_01")
    seg = {s["segment_report_id"]: s for s in tools.call("get_video_segments", {"delivery_id": "delivery_03"})["segments"]}
    assert seg["video-segment_02"]["window"] == "00:03–00:04"
    assert seg["video-segment_02"]["cta_clicks_per_100_playbacks_at_start"] == round(100 * 36 / 690, 2)


@pytest.mark.parametrize("case_id,available,fits", [("case_636", 60, True), ("case_637", 30, False)])
def test_estimate_test_matches_the_worked_samples(ds, case_id, available, fits):
    _, tools, _ = setup(ds, case_id)
    engine_fill(tools)                                   # the money left is what the agent's rollout leaves
    est = tools.estimate_test()
    assert (est["estimated_cost_usd"], est["available_for_test_usd"], est["fits_budget"]) == (50, available, fits)


def test_calc_is_exact(ds):
    _, tools, _ = setup(ds, "case_03")
    assert tools.calc("max_count_within_limit", a=24)["value"] == 1     # 6% of 24 reviewed orders
    assert tools.calc("rate_change", a=1, b=24, c=1)["value"] == round(200 / 24, 2)


def test_gate_attaches_cost_fields_from_the_agents_estimate(ds):
    """case_50: the test price is in a signed note, not the question; the agent's estimate_test result is used."""
    plan, tools, gate = setup(ds, "case_50")
    engine_fill(tools)
    tools.call("get_ad_limits")
    tools.call("get_option_metrics")
    est = tools.estimate_test(media_per_arm_usd=22, arm_count=2, one_time_fees_usd=6, result_needed_by="2026-01-31")
    alloc = engine_fill(tools)["allocations"]
    sub = {"allocations": [{k: a[k] for k in ("ad_variant_id", "scope_id", "allocation_usd")} for a in alloc],
           "comparisons": [{"status": "proposed", "comparison_id": None, "arms": ["control", "model check"],
                            "varied": ["copy"], "held_fixed": ["image", "CTA", "audience"],
                            "decision_rule": "Switch if cost per outcome falls and rejections stay within limit."}],
           "creative_recommendations": [{"ad_variant_id": "ad_05", "element": "copy",
                                         "proposed_change": "Ask viewers to check their dresser model first.",
                                         "reference": "Anchoring furniture keeps homes safer"}],
           "evidence_refs": [{"source_id": "ad-limit_10", "detail": "$22 media per arm, $6 setup, slot Jan 28"},
                             {"source_id": "ad_05", "detail": "Current copy: 'Anchoring furniture keeps homes safer'"}],
           "rationale": "Fund the two eligible placements; test the model-check copy with the remaining budget."}
    res = gate.submit(sub)
    assert res["accepted"], res["problems"]
    cmp = json.loads(gate.final_row()[0]["comparisons_json"])[0]
    assert {k: cmp[k] for k in ("estimated_cost_usd", "available_for_test_usd", "fits_budget", "fits_deadline")} == \
        {k: est[k] for k in ("estimated_cost_usd", "available_for_test_usd", "fits_budget", "fits_deadline")}


def _case_68_submission(tools: CaseTools, decision_rule: str) -> dict:
    tools.call("get_peer_benchmarks")
    tools.call("get_option_metrics")
    tools.creative_texts.append("Up to 40% off select styles")  # as read from ad_95 by inspect_creative
    alloc = engine_fill(tools)["allocations"]
    return {"allocations": [{k: a[k] for k in ("ad_variant_id", "scope_id", "allocation_usd")} for a in alloc],
            "comparisons": [{"status": "proposed", "comparison_id": None, "arms": ["control", "overlay"],
                             "varied": ["on-image text"], "held_fixed": ["audience", "CTA"],
                             "decision_rule": decision_rule}],
            "creative_recommendations": [{"ad_variant_id": "ad_92", "element": "image text",
                                          "proposed_change": "Add a short availability line on the image.",
                                          "reference": "peer ad_95 image text: 'Up to 40% off'"}],
            "peer_comparability": [{"peer_ad_id": "ad_95", "same_goal": False, "same_audience": True,
                                    "same_measurement_window": False, "reason": "different goal and window"}],
            "evidence_refs": [{"source_id": "ad_95", "detail": "Peer creative with an on-image offer line"}],
            "rationale": "Fund ad_92, the cheapest option within the return limit; test an on-image text line."}


def test_gate_rejects_unsourced_test_price(ds):
    """D-12: case_68 gives no test price; a made-up estimate is never attached and a price claim is rejected."""
    _, tools, gate = setup(ds, "case_68")
    engine_fill(tools)
    tools.estimate_test(media_per_arm_usd=50)          # invented price, not in the question or any signed note
    res = gate.submit(_case_68_submission(tools, "Switch if CPO improves; the test costs $100 per arm and fits "
                                                 "the budget."))
    assert not res["accepted"] and any("no test price" in p for p in res["problems"])
    assert gate.submit(_case_68_submission(tools, "Switch if cost per outcome improves and returns stay within "
                                                  "10%."))["accepted"]
    cmp = json.loads(gate.final_row()[0]["comparisons_json"])[0]
    assert "estimated_cost_usd" not in cmp and "fits_budget" not in cmp


def test_gate_requires_a_creative_reference(ds):
    _, tools, gate = setup(ds, "case_01")
    bad = good_case_01(tools)
    bad["creative_recommendations"][0]["reference"] = ""
    res = gate.submit(bad)
    assert not res["accepted"] and any("reference" in p for p in res["problems"])


def test_reference_quotes_must_exist_tolerantly(ds):
    """D-12: pieces split on "/" or "…" must each appear (case and spacing ignored) in copy or read descriptions."""
    _, tools, gate = setup(ds, "case_01")
    sub = good_case_01(tools)
    ok_refs = ["00:03–00:04: 'ORDER   ahead in the app'",                       # case and spacing ignored
               "Copy: 'On a tight break?' / video: 'Order ahead in the app'",    # two quoted pieces
               "'Order ahead … in the app'"]                                       # split on the ellipsis
    for ref in ok_refs:
        sub["creative_recommendations"][0]["reference"] = ref
        assert gate._check_reference_quotes(type("S", (), {"creative_recommendations": [
            type("R", (), {"reference": ref, "ad_variant_id": "ad_13"})()]})()) == [], ref
    sub["creative_recommendations"][0]["reference"] = "00:03–00:04: 'Grab your drink before the train'"
    res = gate.submit(sub)
    assert not res["accepted"] and any("not in the ad copy" in p for p in res["problems"])
    sub["creative_recommendations"][0]["reference"] = "00:00–00:03 vs 00:03–00:04"   # timestamps, no quote
    assert any("quotes no text" in p for p in gate.submit(sub)["problems"])


def test_proposed_test_must_change_one_ad(ds):
    """D-12: no gold sample's proposed test compares two existing ads; arms naming two ads are rejected."""
    _, tools, gate = setup(ds, "case_68")
    sub = _case_68_submission(tools, "Switch if cost per outcome improves and returns stay within 10%.")
    sub["comparisons"][0]["arms"] = ["ad_92", "ad_93"]
    res = gate.submit(sub)
    assert not res["accepted"] and any("compares different ads (ad_92, ad_93)" in p for p in res["problems"])
    sub["comparisons"][0]["arms"] = ["Current ad_92 image", "ad_92 with an availability line"]  # gold pattern
    assert gate.submit(sub)["accepted"]


def test_gate_is_lenient_on_form_but_not_on_content(ds):
    """Omitted nulls, a string for a list, a quote across two consecutive on-screen lines of one description and
    an uncited quoted ad are accepted (the citation is added by code); a quote stitched across two different
    windows is rejected unless its pieces are separated by "/"."""
    from campaign_planner.tools import _flatten
    _, tools, gate = setup(ds, "case_01")
    sub = good_case_01(tools)
    tools.creative_texts.append(_flatten({"on_screen_text": ["Coffee break?", "We've got you."]}))  # 00:00–00:03
    sub["comparisons"][1].pop("comparison_id")                       # omitted instead of null
    sub["comparisons"][1]["held_fixed"] = "copy, CTA and audience"   # a string, not a list
    rec = sub["creative_recommendations"][0]
    rec.pop("source_id")
    sub["evidence_refs"] = [e for e in sub["evidence_refs"] if e["source_id"] != "video-segment_02"]
    rec["reference"] = "00:00–00:03: 'Coffee break? We've got you. Order ahead in the app'"  # stitched: rejected
    assert any("not in the ad copy" in p for p in gate.submit(sub)["problems"])
    rec["reference"] = "00:00–00:03: 'Coffee break? We\\'ve got you.' / 00:03–00:04: 'Order ahead in the app'"
    assert gate.submit(sub)["accepted"]
    row = gate.final_row()[0]
    assert "ad_13" in {e["source_id"] for e in json.loads(row["evidence_refs_json"])}   # citation added by code
    assert json.loads(row["comparisons_json"])[1]["held_fixed"] == ["copy, CTA and audience"]


def test_creative_target_rule_holds_for_every_gold_recommendation(ds):
    """Calibration: the rule is checked against all 7 gold creative recommendations before it is enforced."""
    import csv
    from campaign_planner.gate import allowed_creative_targets
    with (DEFAULT_DATA_DIR / "sample_output.csv").open(newline="", encoding="utf-8") as f:
        gold = list(csv.DictReader(f))
    checked = 0
    for row in gold:
        recs = json.loads(row["creative_recommendations_json"])
        if not recs:
            continue
        plan = plan_case(ds, row["case_id"])
        allowed = allowed_creative_targets(
            {a["ad_variant_id"] for a in json.loads(row["allocations_json"])},
            [arm for c in json.loads(row["comparisons_json"]) if c["status"] == "proposed" for arm in c["arms"]],
            {o.ad_id for o in plan.eligible_options})
        assert all(r["ad_variant_id"] is None or r["ad_variant_id"] in allowed for r in recs), row["case_id"]
        checked += 1
    assert checked == 7


def test_gate_rejects_creative_on_an_unfunded_ad(ds):
    """case_01 funds ad_12 (Boston) and ad_13 (Seattle); a creative on another ad is rejected with the options."""
    _, tools, gate = setup(ds, "case_01")
    sub = good_case_01(tools)
    sub["creative_recommendations"][0]["ad_variant_id"] = "ad_14"
    res = gate.submit(sub)
    assert not res["accepted"]
    assert any("must target a funded ad or the ad in your proposed test (ad_12, ad_13); you targeted ad_14" in p
               for p in res["problems"])
    sub["creative_recommendations"][0]["ad_variant_id"] = None          # a brand-new creative stays allowed
    assert gate.submit(sub)["accepted"]


def test_no_tool_returns_the_engines_final_plan(ds):
    """D-13: propose_allocation is gone; option metrics carry no amounts or rank; a test estimate needs the
    agent's own fill first."""
    from campaign_planner.tools import TOOL_NAMES
    _, tools, _ = setup(ds, "case_17")
    assert "propose_allocation" not in TOOL_NAMES and not hasattr(tools, "propose_allocation")
    rows = tools.get_option_metrics()["options"]
    assert all(not {"allocation_usd", "rank", "amount", "binding_limit"} & set(r) for r in rows)
    assert "error" in tools.call("estimate_test", {"media_per_arm_usd": 25})
    assert "error" in tools.call("fill_budget", {"order": [], "_available": 1})   # internal args refused


def test_fill_budget_counts_dollars_for_the_agents_order(ds):
    """case_17: Parbhani ad_73 ($3.11) then Nashik ad_71 ($3.40) gives $69 + $59; the reverse order gives
    Nashik its full $71 cap and leaves Parbhani $57: same rules, different order, different dollars."""
    _, tools, _ = setup(ds, "case_17")
    good = tools.fill_budget(order=["ad_73@scope_114", "ad_71@scope_63"])
    assert [(a["ad_variant_id"], a["allocation_usd"]) for a in good["allocations"]] == [("ad_73", 69), ("ad_71", 59)]
    rev = tools.fill_budget(order=["ad_71@scope_63", "ad_73@scope_114"])
    assert [(a["ad_variant_id"], a["allocation_usd"]) for a in rev["allocations"]] == [("ad_71", 71), ("ad_73", 57)]
    blocked = tools.fill_budget(order=["ad_72@scope_114", "ad_73@scope_114"])
    assert blocked["not_funded"][0]["reason"].startswith("blocked: secondary_fails_limit")


def _submission(tools: CaseTools, allocations: list[dict]) -> dict:
    return {"allocations": [{k: a[k] for k in ("ad_variant_id", "scope_id", "allocation_usd")} for a in allocations],
            "evidence_refs": [{"source_id": tools.req.case_id, "detail": "Budget and limit of the request."}],
            "rationale": "Fund the cheapest options per verified purchase that meet the code-rejection limit."}


def test_gate_explains_a_wrong_order_without_the_answer(ds):
    _, tools, gate = setup(ds, "case_17")
    rev = tools.fill_budget(order=["ad_71@scope_63", "ad_73@scope_114"])["allocations"]
    res = gate.submit(_submission(tools, rev))
    assert not res["accepted"]
    assert any("ad_71@scope_63 is ranked above ad_73@scope_114 but has a worse cost per outcome (3.4 vs 3.11)" in p
               for p in res["problems"])
    assert not any("69" in p or "59" in p for p in res["problems"])        # never the correct amounts


def test_gate_names_a_blocked_option(ds):
    _, tools, gate = setup(ds, "case_17")
    res = gate.submit(_submission(tools, [{"ad_variant_id": "ad_72", "scope_id": "scope_114", "allocation_usd": 69}]))
    assert any("option ad_72@scope_114 is blocked: secondary_fails_limit" in p for p in res["problems"])


def test_accepted_row_writes_the_agents_allocation(ds):
    plan, tools, gate = setup(ds, "case_17")
    fill = tools.fill_budget(order=["ad_73@scope_114", "ad_71@scope_63"])
    assert gate.submit(_submission(tools, fill["allocations"]))["accepted"]
    row = gate.final_row()[0]
    assert json.loads(row["allocations_json"]) == [{"ad_variant_id": a["ad_variant_id"], "scope": {"scope_id": a["scope_id"]},
                                                    "allocation_usd": a["allocation_usd"]} for a in fill["allocations"]]
    assert row["unallocated_budget_usd"] == "0"


def test_booking_menu_items_are_checked_and_priced(ds):
    """case_293: the agent picks menu items; code checks the combined limit and prices them."""
    _, tools, gate = setup(ds, "case_293")
    both = tools.fill_budget(menu_items=["Seattle video", "Boston text"])
    assert both["verdict"]["feasible"] and [a["allocation_usd"] for a in both["allocations"]] == [60, 60]
    alone = tools.fill_budget(menu_items=["Seattle video"])
    assert not alone["verdict"]["feasible"] and alone["allocations"] == []      # 3/20 = 15% misses the limit
    bundle = tools.fill_budget(menu_items=["Two-market bundle"])["allocations"]
    res = gate.submit(_submission(tools, bundle))
    assert not res["accepted"] and any("not the best feasible combination" in p for p in res["problems"])


def test_evidence_id_under_another_key_is_mapped_only_if_retrieved(ds):
    """A renamed key holding an ID the agent retrieved is accepted; an invented ID is still rejected."""
    _, tools, gate = setup(ds, "case_17")
    tools.call("get_reports", {"delivery_id": "delivery_270"})            # retrieves outcome-report_540
    fill = tools.fill_budget(order=["ad_73@scope_114", "ad_71@scope_63"])
    sub = _submission(tools, fill["allocations"])
    sub["evidence_refs"] = [{"record_id": "outcome-report_540", "detail": "18 verified purchases for ad_73"}]
    assert gate.submit(sub)["accepted"]
    cited = {e["source_id"] for e in json.loads(gate.final_row()[0]["evidence_refs_json"])}
    assert "outcome-report_540" in cited
    _, tools, gate = setup(ds, "case_17")
    fill = tools.fill_budget(order=["ad_73@scope_114", "ad_71@scope_63"])
    sub = _submission(tools, fill["allocations"])
    sub["evidence_refs"] = [{"record_id": "outcome-report_9999", "detail": "invented"}]
    res = gate.submit(sub)
    assert not res["accepted"] and any("source_id" in p for p in res["problems"])


def test_evidence_refs_require_one_source_id(ds):
    """The submit_plan schema requires source_id and says one retrieved ID per ref; a ref without an ID is rejected."""
    from campaign_planner.agent import TOOLS
    decl = next(d for d in TOOLS[0].function_declarations if d.name == "submit_plan")
    item = decl.parameters_json_schema["properties"]["evidence_refs"]["items"]
    assert "source_id" in item["required"] and "exactly one record ID" in decl.description
    assert '"source_id": "outcome-report_92"' in decl.description
    _, tools, gate = setup(ds, "case_17")
    fill = tools.fill_budget(order=["ad_73@scope_114", "ad_71@scope_63"])
    sub = _submission(tools, fill["allocations"])
    sub["evidence_refs"] = [{"detail": "ad_16 costs $3.94 (delivery_46, outcome-report_92)"}]   # IDs only in text
    res = gate.submit(sub)
    assert not res["accepted"] and any("source_id" in p for p in res["problems"])


def test_option_ids_are_never_citations(ds):
    """option_ids are only for fill_budget; citing one is rejected with a message that says so."""
    from campaign_planner.agent import SYSTEM_PROMPT, TOOLS
    decl = next(d for d in TOOLS[0].function_declarations if d.name == "submit_plan")
    assert "Never cite an option_id" in decl.description and "never cite it" in SYSTEM_PROMPT
    _, tools, gate = setup(ds, "case_17")
    fill = tools.fill_budget(order=["ad_73@scope_114", "ad_71@scope_63"])
    sub = _submission(tools, fill["allocations"])
    sub["evidence_refs"] = [{"source_id": "ad_73@scope_114", "detail": "cheapest passing option in Parbhani"}]
    res = gate.submit(sub)
    assert not res["accepted"]
    assert any("is an option_id, which is only for fill_budget and must never be cited" in p for p in res["problems"])


def test_setup_e_uses_medium_thinking_on_both_routes():
    from campaign_planner import models as M
    assert M.SETUPS["E"]["easy"] == ("gemini-3.5-flash-lite", "MEDIUM")
    assert M.SETUPS["E"]["hard"] == ("gemini-3.5-flash-lite", "MEDIUM")


def test_citation_must_have_been_retrieved_by_a_tool(ds):
    """A real record of this case that no tool returned is rejected; once a tool returns it, it is accepted."""
    _, tools, gate = setup(ds, "case_17")
    fill = tools.fill_budget(order=["ad_73@scope_114", "ad_71@scope_63"])    # returns ad and scope IDs only
    sub = _submission(tools, fill["allocations"])
    sub["evidence_refs"].append({"source_id": "outcome-report_540", "detail": "18 verified purchases for ad_73"})
    res = gate.submit(sub)
    assert not res["accepted"]
    assert any("is a real record but no tool returned it in this case" in p for p in res["problems"])
    tools.call("get_reports", {"delivery_id": "delivery_270"})              # now the agent has seen it
    assert gate.submit(sub)["accepted"]
