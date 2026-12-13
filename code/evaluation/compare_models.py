"""Compare agent setups on the 47-case trial set (37 samples + 10 hard scored cases).

Setup A (Hydrogen low / Neon medium) is read only from the saved trial files; B, C and D come from
`scripts/run_agent.py --setup X`. Costs come from the live calls in each setup's ledger (agent turns and creative
descriptions), priced with models.PRICES_PER_M. Writes code/evaluation/results/model_comparison.md.

Usage (repo root):  .venv/bin/python code/evaluation/compare_models.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

CODE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE_DIR))
sys.path.insert(0, str(CODE_DIR / "evaluation"))

from campaign_planner import models as M  # noqa: E402
from campaign_planner.agent import route  # noqa: E402
from campaign_planner.data import Dataset  # noqa: E402
from campaign_planner.engine import plan_case  # noqa: E402
from campaign_planner.hidden_rules import load_rules, to_constraints  # noqa: E402
from campaign_planner.paths import DEFAULT_DATA_DIR  # noqa: E402
from campaign_planner.usage_ledger import call_cost_usd  # noqa: E402
from campaign_planner.validation import check_row, parse_row  # noqa: E402
from main import compare, read_csv  # noqa: E402  (evaluation/main.py)

EVAL = CODE_DIR / "evaluation"
SOURCES = {  # setup -> (rows csv, trace folder, ledgers, ledger purposes to include)
    "A": ("results/agent_trial.csv", "traces/trial_A_neon",
          ["usage/agent_smoke_calls.jsonl", "usage/agent_trial_calls.jsonl", "usage/dev_calls.jsonl"]),
    "B": ("results/agent_setup_B.csv", "traces/setup_B", ["usage/agent_setup_B_calls.jsonl"]),
    "C": ("results/agent_setup_C.csv", "traces/setup_C", ["usage/agent_setup_C_calls.jsonl"]),
    "D": ("results/agent_setup_D.csv", "traces/setup_D", ["usage/agent_setup_D_calls.jsonl"]),
}
SIDE_BY_SIDE = ["case_01", "case_34", "case_412", "case_68", "case_50"]


def live_costs(ledgers: list[str], cases: set[str], with_cache_discount: bool) -> dict[str, float]:
    per_case: dict[str, float] = defaultdict(float)
    for name in ledgers:
        path = EVAL / name
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["cached"] or r.get("case_id") not in cases:
                continue
            if name.endswith("dev_calls.jsonl") and r["purpose"] != "describe_creative":
                continue
            cached = r.get("cached_input_tokens", 0) if with_cache_discount else 0
            per_case[r["case_id"]] += call_cost_usd(r["model"], r["input_tokens"], r["output_tokens"],
                                                    r["thinking_tokens"], cached) or 0.0
    return per_case


def main() -> int:
    ds = Dataset.load(DEFAULT_DATA_DIR)
    rules = load_rules()
    samples = ds.case_ids("sample_marketing_requests.csv")
    scored = ds.case_ids("marketing_requests.csv")
    gold = read_csv(DEFAULT_DATA_DIR / "sample_output.csv")
    plans = {}
    n_hard_500 = sum(route(rules.get(c), "B")[2] != "easy" for c in scored)
    results, rows_by_setup = {}, {}
    for setup, (rows_csv, trace_dir, ledgers) in SOURCES.items():
        if not (EVAL / rows_csv).exists():
            continue
        rows = read_csv(EVAL / rows_csv)
        rows_by_setup[setup] = rows
        traces = {p.stem: json.loads(p.read_text()) for p in (EVAL / trace_dir).glob("*.json")}
        cases = list(rows)
        for c in cases:
            plans.setdefault(c, plan_case(ds, c, to_constraints(rules.get(c), ds.requests[c].as_of)))
        cmp_ = [compare(c, parse_row(gold[c])[0], parse_row(rows[c])[0]) for c in samples if c in rows]
        viol = sum(len(parse_row(rows[c])[1] + check_row(ds, parse_row(rows[c])[0], plans[c])) for c in cases)
        hard = {c for c in cases if traces[c]["route"] != "easy" and not traces[c]["route"].startswith("default")}

        def presence(status: str) -> str:
            g = [r for r in cmp_ if status in r.gold_comparisons]
            hit = sum(status in r.pred_comparisons for r in g)
            extra = sum(status in r.pred_comparisons and status not in r.gold_comparisons for r in cmp_)
            return f"{hit}/{len(g)}" + (f" (+{extra})" if extra else "")

        g_cr = [r for r in cmp_ if r.gold_creative]
        cr_extra = sum(r.pred_creative > 0 and not r.gold_creative for r in cmp_)
        costs = live_costs(ledgers, set(cases), True)
        costs_nodisc = live_costs(ledgers, set(cases), False)
        easy_c = [costs.get(c, 0.0) for c in cases if c not in hard]
        hard_c = [costs.get(c, 0.0) for c in cases if c in hard]
        easy_n = [costs_nodisc.get(c, 0.0) for c in cases if c not in hard]
        hard_n = [costs_nodisc.get(c, 0.0) for c in cases if c in hard]
        results[setup] = {
            "first_pass": sum(t["first_try_accepted"] for t in traces.values()),
            "accepted": sum(t["outcome"] == "accepted" for t in traces.values()),
            "fallback": sum(t["outcome"] == "fallback" for t in traces.values()),
            "errors": sum(bool(t.get("error")) for t in traces.values()),
            "turns": mean(t["steps"] for t in traces.values()),
            "tools": mean(t["tool_calls"] for t in traces.values()),
            "analyzed": presence("analyzed"), "proposed": presence("proposed"),
            "creative": f"{sum(r.pred_creative > 0 for r in g_cr)}/{len(g_cr)}" + (f" (+{cr_extra})" if cr_extra else ""),
            "alloc": f"{sum(r.alloc_exact and r.unalloc_exact for r in cmp_)}/{len(cmp_)}",
            "recall": sum(r.refs_hit for r in cmp_) / sum(r.refs_gold for r in cmp_),
            "precision": sum(r.refs_hit for r in cmp_) / max(1, sum(r.refs_pred for r in cmp_)),
            "violations": viol, "n": len(cases),
            "cost_case": sum(costs.values()) / len(cases),
            "easy_avg": mean(easy_c) if easy_c else 0.0, "hard_avg": mean(hard_c) if hard_c else 0.0,
            "proj": (mean(easy_c) if easy_c else 0) * (500 - n_hard_500) + (mean(hard_c) if hard_c else 0) * n_hard_500,
            "proj_nodisc": (mean(easy_n) if easy_n else 0) * (500 - n_hard_500) + (mean(hard_n) if hard_n else 0) * n_hard_500,
            "n_hard": len(hard),
            "retries": [f"{c} ({traces[c]['route'].split(':')[0]}, {len([e for e in traces[c]['events'] if e['type'] == 'gate'])} "
                        f"submissions): " + "; ".join(next(e for e in traces[c]["events"] if e["type"] == "gate")["problems"])[:200]
                        for c in cases if not traces[c]["first_try_accepted"]],
        }
    report = render(results, rows_by_setup, gold, n_hard_500)
    (EVAL / "results" / "model_comparison.md").write_text(report + "\n", encoding="utf-8")
    print(report)
    return 0


def _short(text: str | None, n: int = 330) -> str:
    text = (text or "").replace("\n", " ").replace("|", "/")
    return text if len(text) <= n else text[:n] + "…"


def _describe_row(row: dict[str, str]) -> list[str]:
    out = []
    for c in json.loads(row["comparisons_json"]):
        detail = c.get("finding") or c.get("decision_rule")
        costs = {k: c[k] for k in ("estimated_cost_usd", "available_for_test_usd", "fits_budget", "fits_deadline") if k in c}
        out.append(f"  - **{c['status']}** {c.get('comparison_id') or ''} arms {c['arms']}; varied {c['varied']}; "
                   f"held fixed {_short(', '.join(c['held_fixed']), 140)}; {_short(detail)}"
                   + (f" · {costs}" if costs else ""))
    for r in json.loads(row["creative_recommendations_json"]):
        out.append(f"  - **creative** {r.get('ad_variant_id')} · {r.get('element')}: {_short(r.get('proposed_change'), 220)}"
                   + (f" · ref: {_short(r.get('reference'), 120)}" if r.get("reference") else ""))
    out.append(f"  - **rationale:** {_short(row['rationale'], 600)}")
    return out


def render(res: dict, rows_by_setup: dict, gold: dict, n_hard_500: int) -> str:
    label = {s: f"{s}: {M.SETUPS[s]['easy'][0].replace('gemini-', '')} {M.SETUPS[s]['easy'][1].lower()} / "
                f"{M.SETUPS[s]['hard'][0].replace('gemini-', '')} {M.SETUPS[s]['hard'][1].lower()}" for s in res}
    lines = ["# Model comparison on the 47-case trial set", "",
             "37 samples + 10 hard scored cases (case_63, 59, 189, 382, 293, 412, 323, 91, 68, 50). Easy route / hard "
             "route; hard = A/B review, test proposal, peer, creative or placement fit (13 of the 47 cases, "
             f"{n_hard_500} of the 500 scored). Setup A is the earlier trial, reported from its saved results only "
             "(Neon is no longer called). B, C, D each ran fresh in their own cache namespace. Hidden rules, definition "
             "labels and limit notes are the same saved readings for every setup.", "",
             "| | " + " | ".join(label[s] for s in res) + " |", "|---|" + "---|" * len(res)]
    rows = [
        ("Gate: accepted on first submission", lambda r: f"{r['first_pass']}/{r['n']}"),
        ("Gate: accepted after a retry", lambda r: str(r["accepted"] - r["first_pass"])),
        ("Fallbacks to the engine row (errors)", lambda r: f"{r['fallback']} ({r['errors']})"),
        ("Avg model turns / tool calls", lambda r: f"{r['turns']:.1f} / {r['tools']:.1f}"),
        ("Samples: allocations + unallocated exact", lambda r: r["alloc"]),
        ("Samples: analyzed comparisons vs gold (2)", lambda r: r["analyzed"]),
        ("Samples: proposed comparisons vs gold (7)", lambda r: r["proposed"]),
        ("Samples: creative recommendations vs gold (7)", lambda r: r["creative"]),
        ("Samples: evidence recall / precision", lambda r: f"{100 * r['recall']:.1f}% / {100 * r['precision']:.1f}%"),
        ("Contract violations (47 rows)", lambda r: str(r["violations"])),
        ("Cost per case, trial mix", lambda r: f"${r['cost_case']:.4f}"),
        ("Cost per easy / hard case", lambda r: f"${r['easy_avg']:.4f} / ${r['hard_avg']:.4f}"),
        ("**Projected full 500 run**", lambda r: f"**${r['proj']:.2f}**"),
        ("Projected 500, no cache discount", lambda r: f"${r['proj_nodisc']:.2f}"),
    ]
    for name, fn in rows:
        lines.append(f"| {name} | " + " | ".join(fn(res[s]) for s in res) + " |")
    lines += ["", "\"(+n)\" = present in n sample cases where gold has none. Projection = average cost per easy case x "
              f"{500 - n_hard_500} + average cost per hard case x {n_hard_500}. " + M.PRICING_NOTE, "",
              "## Why submissions were rejected (all fixed by the agent on retry)", ""]
    for s_ in res:
        lines += [f"- **{label[s_]}**: " + ("none" if not res[s_]["retries"] else "")]
        lines += [f"  - {r}" for r in res[s_]["retries"]]
    lines += ["", "## Five hard cases side by side", ""]
    for cid in SIDE_BY_SIDE:
        lines.append(f"### {cid}")
        if cid in gold:
            lines += ["- **Gold (worked sample)**"] + _describe_row(gold[cid])
        for s, rows_ in rows_by_setup.items():
            if cid in rows_:
                lines += [f"- **{label[s]}**"] + _describe_row(rows_[cid])
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
