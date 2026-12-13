"""Write evaluation/evaluation.md and evaluation/usage_report.md from saved traces, ledgers and results.

No API calls. Usage (repo root):  .venv/bin/python code/evaluation/write_reports.py
Final run = traces/full_E_D13 + usage/agent_full_E_D13_calls.jsonl + output.csv at the repo root.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE_DIR))
sys.path.insert(0, str(CODE_DIR / "evaluation"))

from campaign_planner import models as M  # noqa: E402
from campaign_planner.data import Dataset  # noqa: E402
from campaign_planner.engine import plan_case  # noqa: E402
from campaign_planner.hidden_rules import load_rules, to_constraints  # noqa: E402
from campaign_planner.paths import DEFAULT_DATA_DIR, REPO_ROOT  # noqa: E402
from campaign_planner.usage_ledger import UsageLedger, call_cost_usd  # noqa: E402
from campaign_planner.validation import check_row, parse_row  # noqa: E402
from main import compare, read_csv  # noqa: E402  (evaluation/main.py)

EVAL = CODE_DIR / "evaluation"
FINAL = "full_E_D13"
ALLOC_WORDS = ("ranked above", "is blocked", "has a better", "fill_budget computes", "differs from the plan",
               "not the best feasible", "funds nothing", "is not an option")


def traces(label: str) -> dict[str, dict]:
    return {p.stem: json.loads(p.read_text()) for p in (EVAL / "traces" / label).glob("*.json")}


def ledger_cost(name: str, purpose: str | None = None) -> tuple[float, Counter]:
    tok: Counter = Counter()
    cost = 0.0
    for r in UsageLedger(EVAL / "usage" / name).records():
        if r["cached"] or (purpose and r["purpose"] != purpose):
            continue
        cost += call_cost_usd(r["model"], r["input_tokens"], r["output_tokens"], r["thinking_tokens"],
                              r.get("cached_input_tokens", 0)) or 0
        tok.update({"calls": 1, "input": r["input_tokens"], "output": r["output_tokens"],
                    "thinking": r["thinking_tokens"], "cached_input": r.get("cached_input_tokens", 0)})
    return cost, tok


def first_rejections(ts: dict[str, dict]) -> Counter:
    c: Counter = Counter()
    for t in ts.values():
        g = [e for e in t["events"] if e["type"] == "gate"]
        if not g or g[0]["accepted"]:
            continue
        probs = g[0]["problems"]
        c["cases rejected first"] += 1
        c["allocation"] += any(w in p for p in probs for w in ALLOC_WORDS)
        c["option-id citation"] += any("option_id" in p or ("citation '" in p and "@" in p) for p in probs)
    return c


def sample_scores(label_csv: str, ds: Dataset, rules: dict) -> dict:
    gold = read_csv(DEFAULT_DATA_DIR / "sample_output.csv")
    pred = read_csv(EVAL / "results" / label_csv)
    res = [compare(c, parse_row(gold[c])[0], parse_row(pred[c])[0]) for c in ds.case_ids("sample_marketing_requests.csv")]
    pairs = sum(r.gold_pairs for r in res)
    return {"alloc": sum(r.alloc_exact and r.unalloc_exact for r in res), "rows": sum(r.rows_exact for r in res),
            "pairs": pairs, "recall": sum(r.refs_hit for r in res) / sum(r.refs_gold for r in res),
            "precision": sum(r.refs_hit for r in res) / sum(r.refs_pred for r in res),
            "analyzed": sum("analyzed" in r.pred_comparisons for r in res if "analyzed" in r.gold_comparisons),
            "proposed": sum("proposed" in r.pred_comparisons for r in res if "proposed" in r.gold_comparisons),
            "creative": sum(r.pred_creative > 0 for r in res if r.gold_creative)}


def verdict_rows(ds: Dataset, rules: dict, ts: dict[str, dict]) -> tuple[list[str], Counter]:
    out_rows = read_csv(REPO_ROOT / "output.csv")
    counts: Counter = Counter()
    lines = ["| Case | Verdict | Route / model | Gate | Evidence (cited / violations) | Reasoning (A/P tests, creative) "
             "| Decision (funded; unallocated) |", "|---|---|---|---|---|---|---|"]
    for cid in ds.case_ids("marketing_requests.csv"):
        row, t = out_rows[cid], ts[cid]
        req = ds.requests[cid]
        plan = plan_case(ds, cid, to_constraints(rules.get(cid), req.as_of))
        parsed, fmt = parse_row(row)
        viol = fmt + check_row(ds, parsed, plan)
        kinds = Counter(v.split(":")[0] for v in viol)
        comps = parsed["comparisons_json"]
        a = sum(c["status"] == "analyzed" for c in comps)
        p = sum(c["status"] == "proposed" for c in comps)
        funded = "; ".join(f"{x['ad_variant_id']}@{x['scope']['scope_id']} ${x['allocation_usd']}"
                           for x in parsed["allocations_json"]) or "nothing funded"
        gates = [e for e in t["events"] if e["type"] == "gate"]
        if t["outcome"] == "fallback":
            verdict = "FALLBACK (engine row)"
        elif viol:
            verdict = "FAIL (contract)"
        elif t["escalated"]:
            verdict = "PASS, escalated"
        elif t["first_try_accepted"]:
            verdict = "PASS"
        else:
            verdict = "PASS after retry"
        counts[verdict] += 1
        gate_txt = f"{len(gates)} submission(s)" + (f", first rejected: {gates[0]['problems'][0][:70]}"
                                                    if gates and not gates[0]["accepted"] else "")
        lines.append(f"| {cid} | {verdict} | {t['route'].split(':')[0]} / {t['final_model'].replace('gemini-', '')} | "
                     f"{gate_txt.replace('|', '/')} | {len(parsed['evidence_refs_json'])} / "
                     f"{kinds.get('CITATION', 0)} | {a}/{p}, {len(parsed['creative_recommendations_json'])} | "
                     f"{funded}; ${row['unallocated_budget_usd']} |")
    return lines, counts


def main() -> int:
    ds = Dataset.load()
    rules = load_rules()
    final = traces(FINAL)
    lines, counts = verdict_rows(ds, rules, final)
    checks = json.loads((EVAL / "results" / f"agent_{FINAL}_checks.json").read_text())
    final_cost, _ = ledger_cost(f"agent_{FINAL}_calls.jsonl")
    s1 = sample_scores("agent_trial_D13c1.csv", ds, rules)
    s2 = sample_scores("agent_trial_D13c2.csv", ds, rules)
    trial = {lab: (traces(lab), ledger_cost(f"agent_{lab}_calls.jsonl")[0])
             for lab in ("trial_D13", "trial_D13b", "trial_D13c1", "trial_D13c2")}
    fr = {lab: first_rejections(ts) for lab, (ts, _) in trial.items()}
    fr_final = first_rejections(final)
    fp = {lab: sum(t["first_try_accepted"] for t in ts.values()) for lab, (ts, _) in trial.items()}
    esc = Counter(next((e["reason"].split(" by ")[0].split(" on ")[0] for e in t["events"] if e["type"] == "escalate"), "")
                  for t in final.values() if t["escalated"])

    doc = [
        "# Evaluation", "",
        "All numbers below come from saved traces, ledgers and result files in `code/evaluation/` (regenerate with "
        "`code/evaluation/write_reports.py`, no API calls). Final run: `python code/main.py` (setup E, decision D-13), "
        f"traces in `evaluation/traces/{FINAL}/`.", "",
        "## Final run (500 scored requests)", "",
        "| Check | Result |", "|---|---|",
        f"| Rows, header, encoding | {checks['rows']} rows, exact header, LF, {checks['missing_cases']} missing, "
        f"{checks['duplicate_cases']} duplicate |",
        f"| Contract violations (budget, eligibility, caps, limits, citations, cutoff, comparisons, creatives) | "
        f"{checks['contract_violations']} |",
        f"| Gate: accepted on the first submission | {checks['first_pass']} ({100 * checks['first_pass'] / 500:.1f}%) |",
        f"| Gate: accepted after a rejection (same model) | {checks['accepted_after_retry']} |",
        f"| Escalated to Hydrogen low (accepted) | {checks['escalated']} ({checks['escalated_accepted']}); reasons: {dict(esc)} |",
        f"| Fallback to the engine row | {checks['fallbacks']} |",
        f"| First submissions rejected for an allocation reason | {fr_final['allocation']} of {fr_final['cases rejected first']} |",
        f"| Cost (live calls, estimated from token counts) | ${final_cost:.2f} |",
        f"| Verdicts | {dict(counts)} |", "",
        "Allocation agreement: since D-13 no tool returns the engine's amounts or rank order; the agent orders the "
        "fundable options itself and `fill_budget` counts the dollars. The gate compares the submitted allocation with "
        "the engine's plan; every accepted row matches it, so allocations equal the engine's in 500/500 rows.", "",
        "## Samples (37 worked answers)", "",
        "| Plans scored | Allocations + unallocated | Metric rows (all fields) | Evidence recall / precision | "
        "Analyzed tests (gold 2) | Proposed tests (gold 7) | Creative (gold 7) |", "|---|---|---|---|---|---|---|",
        "| Engine + extracted rules (no model) | 37/37 | 270/270 | 94.4% / 99.4% | n/a | n/a | n/a |",
    ]
    for name, s in (("Agent, trial run 1 (fresh)", s1), ("Agent, trial run 2 (fresh)", s2)):
        doc.append(f"| {name} | {s['alloc']}/37 | {s['rows']}/{s['pairs']} | {100 * s['recall']:.1f}% / "
                   f"{100 * s['precision']:.1f}% | {s['analyzed']}/2 | {s['proposed']}/7 | {s['creative']}/7 |")
    doc += [
        "", "## The 47-case trial runs (37 samples + 10 hard scored cases)", "",
        "Acceptance conditions were set before each run.", "",
        "| Run | Change | First pass | Fallbacks | Cost |", "|---|---|---|---|---|",
        f"| trial_D13 | answer leak removed (D-13), easy route low thinking | {fp['trial_D13']}/47 "
        f"({100 * fp['trial_D13'] / 47:.1f}%) | 0 | ${trial['trial_D13'][1]:.2f} |",
        f"| trial_D13b | + source_id described in the schema | {fp['trial_D13b']}/47 ({100 * fp['trial_D13b'] / 47:.1f}%) "
        f"| 0 | ${trial['trial_D13b'][1]:.2f} |",
        f"| trial_D13c1 | + option IDs never cited, medium thinking on easy cases | {fp['trial_D13c1']}/47 "
        f"({100 * fp['trial_D13c1'] / 47:.1f}%) | 0 | ${trial['trial_D13c1'][1]:.2f} |",
        f"| trial_D13c2 | same, second fresh run | {fp['trial_D13c2']}/47 ({100 * fp['trial_D13c2'] / 47:.1f}%) | 0 | "
        f"${trial['trial_D13c2'][1]:.2f} |", "",
        "The two fresh runs of the same configuration differ by "
        f"{abs(fp['trial_D13c1'] - fp['trial_D13c2'])} cases, and the earlier runs differed by 5: run-to-run variance "
        "is a few cases per 47, so the bar was judged on the average of two runs.", "",
        "## Stress test (100 hardest cases, fresh, before D-13)", "",
        "The 5 fallbacks, 67 retries and 9 escalations of the first full run plus 19 hard-feature cases, rerun with no "
        "cache (`results/stress_comparison.md`): 61 first pass, 33 after a rejection, 6 escalated, 0 fallbacks, $1.87; "
        "allocations identical to the main run 100/100; full decisions identical 79/100 (all 21 differences in which ad "
        "got the creative recommendation, which led to the creative-target rule).", "",
        "## Fixes and their measured effect", "",
        "| Fix | Before | After | Source |", "|---|---|---|---|",
        "| Too-strict gate on form (omitted nulls, string for a list, quotes across on-screen lines, uncited quoted ad) "
        "| 7-case check: 2/7 first pass, 4 escalations, $0.37 | 6/7 first pass, 0 escalations, $0.12 | "
        "results/agent_setup_E_check2.md, agent_setup_E_check3.md |",
        "| Calculator crash (ZeroDivisionError left the graph) | 2 engine fallbacks in the first full run | 0; both "
        "cases accepted first try | commit 33e71fe |",
        "| Turn-cap escalation | 3 cases fell back at the 10-turn cap | 0 fallbacks; 2 escalated and accepted | commit 33e71fe |",
        "| Creative-target rule (funded ad or proposed-test ad) | 19 rows targeted an unfunded ad | 0 | commit b107b49 |",
        f"| Answer leak removed (D-13) | allocation copied: 500/500 called propose_allocation, 0 of 93 first rejections "
        f"about allocations | agent orders options itself; {fr_final['allocation']} of {fr_final['cases rejected first']} "
        "first rejections in the final run are allocation mistakes it then corrected | commits 0272dee, 3721b47 |",
        f"| Option IDs never cited | trial_D13b: {fr['trial_D13b']['option-id citation']} cases cited option IDs | "
        f"trial_D13c1/c2: {fr['trial_D13c1']['option-id citation']} and {fr['trial_D13c2']['option-id citation']} | "
        "commit 3721b47 |",
        f"| Medium thinking on easy cases | trial_D13b: {fp['trial_D13b']}/47 first pass, "
        f"{fr['trial_D13b']['allocation']} allocation rejections | trial_D13c1/c2: {fp['trial_D13c1']}/47 and "
        f"{fp['trial_D13c2']}/47, {fr['trial_D13c1']['allocation']} and {fr['trial_D13c2']['allocation']} allocation "
        "rejections | commit 3721b47 (changed together with the citation fix) |", "",
        "## Claims we do not make", "",
        "- **No independent ground truth for the 500 scored cases.** Verdicts check the contract, the evidence and "
        "agreement with our own engine; the engine is validated only on the 37 samples (37/37, 270/270).",
        "- **Allocation agreement is not independent agreement.** The gate requires the engine's plan; the agent can "
        "submit a different one only to be rejected. What is measured is how often the agent's own ordering is right "
        "on the first try.",
        "- **Narrative quality is not scored.** The gate verifies citations exist and predate the cutoff, quotes "
        "exist verbatim, test costs come from code and tests change one ad; it does not judge whether a finding, "
        "test idea or rationale is the best one. 21 of 100 stress cases chose a different creative target.",
        "- **Rules without samples are unverified:** blank scope caps, non-positive net value, booking menus, the "
        "latest-with-value rule, extra metric checks, signed-note prices (see CONTRACT.md U10–U13, D-8–D-12).",
        "- **Run-to-run variance:** the same 47 cases gave 41 and 44 first-pass acceptances in two fresh runs; the "
        "final run is one run.",
        "- **Costs are estimates** from API-reported token counts and the prices in models.py (see usage_report.md).",
        "",
        "## One verdict per scored case", "",
        "Verdict: PASS = accepted on the first submission and 0 contract violations; PASS after retry; PASS, escalated "
        "(rerun on Hydrogen low); FALLBACK = engine row written. Evidence = citations in the row / citation violations "
        "(nonexistent, other case, or after as_of). Reasoning = analyzed / proposed tests, creative recommendations. "
        "Decision = funded options (each checked fundable, within budget, scope caps and ad limits) and unallocated budget.",
        "",
    ] + lines
    (EVAL / "evaluation.md").write_text("\n".join(doc) + "\n", encoding="utf-8")
    print("evaluation.md:", dict(counts))
    write_usage(final)
    return 0


def _row(name: str, calls: int, t: Counter, cost: float) -> str:
    return (f"| {name} | {calls:,} | {t['input']:,} | {t['cached_input']:,} | {t['output']:,} | {t['thinking']:,} | "
            f"${cost:.2f} |")


def write_usage(final: dict[str, dict]) -> None:
    n = len(final)
    per_model: dict[str, Counter] = defaultdict(Counter)
    calls: Counter = Counter()
    for t in final.values():
        for m, u in t["usage_by_model"].items():
            per_model[m].update(u)
        for e in t["events"]:
            if e["type"] == "model" and not e["cache_hit"]:
                calls[e["model"]] += 1
    head = ["| Model | Calls | Input tokens | of which cached | Output tokens | Thinking tokens | Cost (estimated) |",
            "|---|---|---|---|---|---|---|"]
    agent_rows, agent_cost = [], 0.0
    for m, t in sorted(per_model.items()):
        c = call_cost_usd(m, t["input"], t["output"], t["thinking"], t["cached_input"]) or 0
        agent_cost += c
        agent_rows.append(_row(m, calls[m], t, c))
    media_cost, media_tok = ledger_cost(f"agent_{FINAL}_calls.jsonl", "describe_creative")
    media_hits = sum(1 for r in UsageLedger(EVAL / "usage" / f"agent_{FINAL}_calls.jsonl").records()
                     if r["cached"] and r["purpose"] == "describe_creative")
    tot_tok = sum(per_model.values(), Counter()) + media_tok
    run_cost = agent_cost + media_cost
    run_calls = sum(calls.values()) + media_tok["calls"]
    ext_cost, ext_tok = ledger_cost("extract_calls.jsonl")
    lab_cost, lab_tok = ledger_cost("preprocess_calls.jsonl", "label_definitions")
    note_cost, note_tok = ledger_cost("preprocess_calls.jsonl", "read_limit_terms")
    dev = []
    for name in sorted((EVAL / "usage").glob("agent_*_calls.jsonl")):
        if name.name == f"agent_{FINAL}_calls.jsonl":
            continue
        c, t = ledger_cost(name.name)
        dev.append(f"| {name.stem.replace('agent_', '').replace('_calls', '')} | {t['calls']:,} | ${c:.2f} |")
    dev_cost = sum(float(r.split("$")[-1].rstrip(" |")) for r in dev) + ledger_cost("dev_calls.jsonl")[0]
    doc = [
        "# Usage report", "",
        f"Final full-dataset run that produced `output.csv`: `python code/main.py` (setup E: {M.SETUPS['E']}), "
        f"{n} requests, traces `evaluation/traces/{FINAL}/`, ledger `evaluation/usage/agent_{FINAL}_calls.jsonl`.", "",
        "**Exact vs estimated.** Call counts and token counts are exact: they are the `usage_metadata` the API returned "
        "for each live call (cache hits make no call and are not counted). Costs are **estimates**: token counts times "
        "the per-1M prices in `models.PRICES_PER_M` (supplied by the user, 2026-12-12), with thinking tokens billed at the "
        "output rate and context-cached input at the cache-read price where one was supplied; Flash-Lite has no supplied "
        "cache price, so its cached input is billed at the full input price (an upper bound).", "",
        "## Final run: agent turns (from each trace's usage_by_model)", ""] + head + agent_rows + [
        "", "## Final run: creative descriptions (images and video windows, same run)", ""] + head + [
        _row("gemini-3.5-flash-lite / gemini-4-hydrogen", media_tok["calls"], media_tok, media_cost), "",
        f"{media_hits} further description requests in this run were served from the disk cache filled by earlier "
        "runs of the same setup (same model, effort, file and window), so they made no call and cost nothing here; "
        "their original cost sits in the development rows below. A run on a clean cache would add at most "
        f"{media_hits} description calls (fewer, since cases share creatives) at about ${media_cost / max(1, media_tok['calls']):.4f} each.", "",
        "## Final run totals", "", "| | Value |", "|---|---|",
        f"| Model calls | {run_calls:,} |",
        f"| Tokens (input + output + thinking) | {tot_tok['input'] + tot_tok['output'] + tot_tok['thinking']:,} |",
        f"| Average tokens per request | {(tot_tok['input'] + tot_tok['output'] + tot_tok['thinking']) / n:,.0f} |",
        f"| Estimated cost | ${run_cost:.2f} |", f"| Estimated cost per request | ${run_cost / n:.4f} |", "",
        "## One-time preprocessing (reused by every run, saved in `campaign_planner/resources/`)", "",
        "| Job | Model | Calls | Input | Output | Thinking | Cost (estimated) |", "|---|---|---|---|---|---|---|",
        f"| Hidden-rules extraction, 537 requests (two full passes: before and after booking_menu was added) | "
        f"gemini-4-hydrogen | {ext_tok['calls']:,} | {ext_tok['input']:,} | {ext_tok['output']:,} | {ext_tok['thinking']:,} | ${ext_cost:.2f} |",
        f"| Report-definition trust labels (166) | gemini-decision-1 | {lab_tok['calls']} | {lab_tok['input']:,} | "
        f"{lab_tok['output']:,} | {lab_tok['thinking']:,} | ${lab_cost:.2f} |",
        f"| Ad-limit note facts (263) | gemini-4-hydrogen | {note_tok['calls']} | {note_tok['input']:,} | "
        f"{note_tok['output']:,} | {note_tok['thinking']:,} | ${note_cost:.2f} |", "",
        f"Producing `output.csv` from scratch: ${ext_cost / 2 + lab_cost + note_cost + run_cost:.2f} estimated "
        "(one extraction pass + labels + notes + the final run); the second extraction pass was development.", "",
        "## Development and evaluation spend (not part of producing output.csv)", "",
        "| Run | Live calls | Cost (estimated) |", "|---|---|---|"] + dev + [
        "", f"Total development and evaluation spend (these runs plus model checks): about ${dev_cost:.2f}. "
        "`gemini-4-neon` was used only in the early trial (setup A) and is now blocked in code.", ""]
    (EVAL / "usage_report.md").write_text("\n".join(doc) + "\n", encoding="utf-8")
    print(f"usage_report.md: run ${run_cost:.2f}, per request ${run_cost / n:.4f}")


if __name__ == "__main__":
    sys.exit(main())
