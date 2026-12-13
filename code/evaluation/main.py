"""Evaluator: score plans against the 37 worked samples, field by field, and run the contract checks.

Usage (repo root):
    .venv/bin/python code/evaluation/main.py                 # engine-only plans for the samples
    .venv/bin/python code/evaluation/main.py --pred FILE.csv # score an existing output file instead

Prints a scorecard and per-case diffs, and writes:
    code/evaluation/results/sample_engine_output.csv   (when it generated the plans)
    code/evaluation/results/samples_scorecard.md
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

CODE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE_DIR))

from campaign_planner.data import Dataset  # noqa: E402
from campaign_planner.engine import plan_case  # noqa: E402
from campaign_planner.hidden_rules import load_rules, to_constraints  # noqa: E402
from campaign_planner.output import engine_row, write_output_csv  # noqa: E402
from campaign_planner.paths import DEFAULT_DATA_DIR, REPO_ROOT  # noqa: E402
from campaign_planner.validation import check_row, parse_row  # noqa: E402

RESULTS_DIR = CODE_DIR / "evaluation" / "results"
SAMPLE_REQUESTS = "sample_marketing_requests.csv"

# Fields compared on every decision-metrics row (only when the gold row has them).
METRIC_FIELDS: tuple[tuple[str, ...], ...] = (
    ("spend_usd",), ("qualifying_outcomes",),
    ("primary", "name"), ("primary", "unit"), ("primary", "value"), ("primary", "status"),
    ("secondary", "name"), ("secondary", "value"), ("secondary", "status"),
    ("secondary", "operator"), ("secondary", "limit"), ("secondary", "meets_limit"),
)
_MISSING = object()


def _get(d: dict[str, Any], path: tuple[str, ...]) -> Any:
    for k in path:
        if not isinstance(d, dict) or k not in d:
            return _MISSING
        d = d[k]
    return d


def same(a: Any, b: Any) -> bool:
    """Exact equality; numbers compare by value (6 == 6.0); booleans never equal numbers."""
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < 1e-9
    return a == b


@dataclass
class CaseResult:
    case_id: str
    alloc_exact: bool = False
    unalloc_exact: bool = False
    alloc_diff: str = ""
    gold_pairs: int = 0
    pred_pairs: int = 0
    missing_pairs: list[tuple[str, str]] = field(default_factory=list)
    extra_pairs: list[tuple[str, str]] = field(default_factory=list)
    rows_exact: int = 0
    field_hits: Counter = field(default_factory=Counter)
    field_total: Counter = field(default_factory=Counter)
    field_diffs: list[str] = field(default_factory=list)
    refs_gold: int = 0
    refs_pred: int = 0
    refs_hit: int = 0
    gold_comparisons: tuple[str, ...] = ()
    pred_comparisons: tuple[str, ...] = ()
    gold_creative: int = 0
    pred_creative: int = 0
    violations: list[str] = field(default_factory=list)
    gold_violations: list[str] = field(default_factory=list)


def compare(case_id: str, gold: dict[str, Any], pred: dict[str, Any]) -> CaseResult:
    r = CaseResult(case_id)
    key = lambda a: (a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"]))  # noqa: E731
    g_alloc = sorted(map(key, gold["allocations_json"]))
    p_alloc = sorted(map(key, pred["allocations_json"]))
    r.alloc_exact = g_alloc == p_alloc
    r.unalloc_exact = gold["unallocated_budget_usd"] == pred["unallocated_budget_usd"]
    if not (r.alloc_exact and r.unalloc_exact):
        r.alloc_diff = (f"gold {g_alloc} unalloc {gold['unallocated_budget_usd']} | "
                        f"pred {p_alloc} unalloc {pred['unallocated_budget_usd']}")

    pair = lambda m: (m["ad_variant_id"], m["scope"]["scope_id"])  # noqa: E731
    g_rows = {pair(m): m for m in gold["decision_metrics_json"]}
    p_rows = {pair(m): m for m in pred["decision_metrics_json"]}
    r.gold_pairs, r.pred_pairs = len(g_rows), len(p_rows)
    r.missing_pairs = sorted(set(g_rows) - set(p_rows))
    r.extra_pairs = sorted(set(p_rows) - set(g_rows))
    for k, g in g_rows.items():
        p = p_rows.get(k)
        if p is None:
            continue
        row_ok = True
        for path in METRIC_FIELDS:
            gv = _get(g, path)
            if gv is _MISSING:
                continue
            pv = _get(p, path)
            name = ".".join(path)
            r.field_total[name] += 1
            if pv is not _MISSING and same(gv, pv):
                r.field_hits[name] += 1
            else:
                row_ok = False
                r.field_diffs.append(f"{k[0]}@{k[1]} {name}: gold={gv!r} pred={None if pv is _MISSING else pv!r}")
        r.rows_exact += row_ok

    g_refs = {e["source_id"] for e in gold["evidence_refs_json"]}
    p_refs = {e["source_id"] for e in pred["evidence_refs_json"]}
    r.refs_gold, r.refs_pred, r.refs_hit = len(g_refs), len(p_refs), len(g_refs & p_refs)
    r.gold_comparisons = tuple(c.get("status") for c in gold["comparisons_json"])
    r.pred_comparisons = tuple(c.get("status") for c in pred["comparisons_json"])
    r.gold_creative = len(gold["creative_recommendations_json"])
    r.pred_creative = len(pred["creative_recommendations_json"])
    return r


def read_csv(path: Path) -> dict[str, dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return {row["case_id"]: row for row in csv.DictReader(f)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    ap.add_argument("--pred", type=Path, help="score this CSV instead of generating engine-only plans")
    ap.add_argument("--show", type=int, default=15, help="max diff lines to print per section")
    ap.add_argument("--no-rules", action="store_true", help="ignore the extracted hidden rules (D-3)")
    args = ap.parse_args()

    ds = Dataset.load(args.data_dir)
    case_ids = ds.case_ids(SAMPLE_REQUESTS)
    gold_raw = read_csv(args.data_dir / "sample_output.csv")
    rules = {} if args.no_rules else load_rules()
    plans = {cid: plan_case(ds, cid, to_constraints(rules.get(cid), ds.requests[cid].as_of)) for cid in case_ids}
    if args.pred:
        pred_raw, source = read_csv(args.pred), str(args.pred)
    else:
        rows = [engine_row(plans[cid], ds) for cid in case_ids]
        out = RESULTS_DIR / "sample_engine_output.csv"
        write_output_csv(out, rows)
        pred_raw, source = {r["case_id"]: r for r in rows}, (
            f"engine{' only' if args.no_rules else ' + extracted hidden rules'} ({out.relative_to(REPO_ROOT)})")

    results: list[CaseResult] = []
    for cid in case_ids:
        gold, g_err = parse_row(gold_raw[cid])
        if cid not in pred_raw:
            r = CaseResult(cid, violations=["FORMAT: case missing from predictions"])
            results.append(r)
            continue
        pred, p_err = parse_row(pred_raw[cid])
        r = compare(cid, gold, pred)
        r.violations = p_err + check_row(ds, pred, plans[cid])
        r.gold_violations = g_err + check_row(ds, gold, plans[cid])
        results.append(r)

    report = scorecard(results, source, args.show)
    print(report)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "samples_scorecard.md").write_text(report + "\n", encoding="utf-8")
    return 0


def _pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/{b}"


def scorecard(results: list[CaseResult], source: str, show: int) -> str:
    n = len(results)
    gold_pairs = sum(r.gold_pairs for r in results)
    rows_exact = sum(r.rows_exact for r in results)
    fh, ft = Counter(), Counter()
    for r in results:
        fh.update(r.field_hits)
        ft.update(r.field_total)
    refs_gold = sum(r.refs_gold for r in results)
    refs_pred = sum(r.refs_pred for r in results)
    refs_hit = sum(r.refs_hit for r in results)
    lines = [
        "# Sample evaluation scorecard", "",
        f"Plans scored: {source}  ·  cases: {n}", "",
        "## Decision (graded exactly)", "",
        "| Check | Score |", "|---|---|",
        f"| Allocations exact (ad, scope, amount) | {_pct(sum(r.alloc_exact for r in results), n)} |",
        f"| Unallocated budget exact | {_pct(sum(r.unalloc_exact for r in results), n)} |",
        f"| Decision-metric rows exact (all fields) | {_pct(rows_exact, gold_pairs)} |",
        f"| Metric coverage: missing / extra (ad, scope) pairs | {sum(len(r.missing_pairs) for r in results)} / "
        f"{sum(len(r.extra_pairs) for r in results)} |",
        "", "## Metric fields", "", "| Field | Exact |", "|---|---|",
    ]
    lines += [f"| {k} | {_pct(fh[k], ft[k])} |" for k in ft]
    gc = Counter(s for r in results for s in r.gold_comparisons)
    pc = Counter(s for r in results for s in r.pred_comparisons)
    lines += [
        "", "## Evidence and narrative", "", "| Check | Score |", "|---|---|",
        f"| Evidence recall (gold source_ids we cite) | {_pct(refs_hit, refs_gold)} |",
        f"| Evidence precision (our source_ids that gold cites) | {_pct(refs_hit, refs_pred)} |",
        f"| Comparisons (gold → ours) | analyzed {gc['analyzed']}→{pc['analyzed']}, proposed {gc['proposed']}→{pc['proposed']} |",
        f"| Cases with creative recommendations (gold → ours) | {sum(r.gold_creative > 0 for r in results)}→"
        f"{sum(r.pred_creative > 0 for r in results)} |",
        "", "## Contract checks", "", "| Rows | Cases with violations | Violations |", "|---|---|---|",
        f"| Ours | {sum(bool(r.violations) for r in results)} | {sum(len(r.violations) for r in results)} |",
        f"| Gold (checker calibration) | {sum(bool(r.gold_violations) for r in results)} | "
        f"{sum(len(r.gold_violations) for r in results)} |",
    ]
    diffs = [f"- {r.case_id}: {r.alloc_diff}" for r in results if r.alloc_diff]
    fdiffs = [f"- {r.case_id}: {d}" for r in results for d in r.field_diffs]
    cov = [f"- {r.case_id}: missing {r.missing_pairs} extra {r.extra_pairs}" for r in results
           if r.missing_pairs or r.extra_pairs]
    viol = [f"- {r.case_id}: {v}" for r in results for v in r.violations]
    gviol = [f"- {r.case_id}: {v}" for r in results for v in r.gold_violations]
    for title, items in (("Allocation diffs", diffs), ("Metric field diffs", fdiffs), ("Coverage diffs", cov),
                         ("Contract violations (ours)", viol), ("Contract violations (gold)", gviol)):
        if items:
            lines += ["", f"## {title} ({len(items)})", ""] + items[:show]
            if len(items) > show:
                lines.append(f"- … {len(items) - show} more")
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
