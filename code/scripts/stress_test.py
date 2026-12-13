"""Stress test: rerun the hardest cases fresh (no cache) and compare with the main run's output.csv.

Usage (repo root):  .venv/bin/python code/scripts/stress_test.py [--workers 6]
Cases: code/evaluation/results/stress_cases.json (fallbacks, retries and escalations of the main run, plus
booking-menu, extra-check, A/B-pooling and whole-block cases up to 100). Every model call (agent turns and creative
descriptions) uses a new, timestamped cache namespace, so nothing is replayed. Writes agent_stress_E.csv/.md and
stress_comparison.md in code/evaluation/results/ and traces in code/evaluation/traces/stress_E/ (never output.csv).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv

CODE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE_DIR))

from campaign_planner.data import Dataset  # noqa: E402
from campaign_planner.hidden_rules import load_rules  # noqa: E402
from campaign_planner.output import write_output_csv  # noqa: E402
from campaign_planner.paths import REPO_ROOT, USAGE_DIR  # noqa: E402
from campaign_planner.runner import outcome_counts, run_cases, summarize  # noqa: E402
from campaign_planner.usage_ledger import call_cost_usd  # noqa: E402

RESULTS = CODE_DIR / "evaluation" / "results"
LABEL = "stress_E"


def decision_view(row: dict[str, str]) -> dict:
    """What counts as 'the same decision': money, metrics, which completed tests are analyzed, whether a test is
    proposed, and which ads get creative recommendations."""
    comps = json.loads(row["comparisons_json"])
    return {
        "allocations": sorted((a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"])
                              for a in json.loads(row["allocations_json"])) + [("unallocated", row["unallocated_budget_usd"])],
        "decision_metrics": json.loads(row["decision_metrics_json"]),
        "analyzed": sorted(c.get("comparison_id") for c in comps if c["status"] == "analyzed"),
        "proposed_test": any(c["status"] == "proposed" for c in comps),
        "creative_ads": sorted({str(c.get("ad_variant_id")) for c in json.loads(row["creative_recommendations_json"])}),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    load_dotenv(REPO_ROOT / ".env")
    ds = Dataset.load()
    sel = json.loads((RESULTS / "stress_cases.json").read_text())
    cases = sel["cases"]
    namespace = f"stress_E_{time.strftime('%Y%m%d%H%M%S')}"        # fresh: bypasses every cached answer
    ledger = USAGE_DIR / f"agent_{LABEL}_calls.jsonl"
    start = len(ledger.read_text().splitlines()) if ledger.exists() else 0
    print(f"stress test: {len(cases)} cases, fresh cache namespace {namespace}")
    rows, traces, seconds = run_cases(ds, cases, load_rules(), "E", LABEL, args.workers, True, namespace=namespace)
    write_output_csv(RESULTS / f"agent_{LABEL}.csv", [rows[c] for c in cases])
    (RESULTS / f"agent_{LABEL}.md").write_text(summarize(traces, cases, seconds) + "\n", encoding="utf-8")

    with (REPO_ROOT / "output.csv").open(newline="", encoding="utf-8") as f:
        main_rows = {r["case_id"]: r for r in csv.DictReader(f)}
    calls = [json.loads(line) for line in ledger.read_text().splitlines()[start:]]
    cost = sum(call_cost_usd(c["model"], c["input_tokens"], c["output_tokens"], c["thinking_tokens"],
                             c.get("cached_input_tokens", 0)) or 0 for c in calls if not c["cached"])
    oc = outcome_counts(traces)
    same_alloc = same_all = 0
    diffs: list[str] = []
    part_counts: Counter = Counter()
    for cid in cases:
        a, b = decision_view(main_rows[cid]), decision_view(rows[cid])
        differing = [k for k in a if a[k] != b[k]]
        same_alloc += a["allocations"] == b["allocations"]
        same_all += not differing
        part_counts.update(differing)
        if differing:
            group = next(g for g in ("fallbacks", "escalations", "retries") if cid in sel[g]) if any(
                cid in sel[g] for g in ("fallbacks", "escalations", "retries")) else "fill"
            lines = [f"### {cid} ({group}) differs in: {', '.join(differing)}"]
            for k in differing:
                if k == "decision_metrics":
                    lines.append("- decision_metrics differ")
                else:
                    lines.append(f"- {k}: main {a[k]} · stress {b[k]}")
            lines.append(f"- stress outcome: {traces[cid]['outcome']}, first try {traces[cid]['first_try_accepted']}, "
                         f"escalated {traces[cid]['escalated']}")
            diffs.append("\n".join(lines))
    n = len(cases)
    report = "\n".join([
        "# Stress test: hardest cases rerun fresh (no cache)", "",
        f"{n} cases ({len(sel['fallbacks'])} fallbacks, {len(sel['retries'])} retries, {len(sel['escalations'])} "
        f"escalations of the main run, {n - len(sel['fallbacks']) - len(sel['retries']) - len(sel['escalations'])} "
        f"hard fill cases). Setup E, fresh cache namespace `{namespace}`, wall time {seconds:.0f}s.", "",
        "| Result | Cases |", "|---|---|",
        f"| Accepted on the first submission | {oc['first_pass']} |",
        f"| Accepted after a rejection (same model) | {oc['accepted_after_retry']} |",
        f"| Escalated to Hydrogen (accepted there) | {oc['escalated']} ({oc['escalated_accepted']}) |",
        f"| Fallback to the engine row (errors) | {oc['fallbacks']} ({oc['errors']}) |",
        f"| Cost (live calls, incl. creative descriptions) | ${cost:.2f} (${cost / n:.4f} per case) |",
        f"| Same allocations + unallocated as the main run | {same_alloc}/{n} |",
        f"| Same decisions (allocations, metrics, analyzed tests, proposed test yes/no, creative ads) | {same_all}/{n} |",
        f"| Differences by part | {dict(part_counts) or 'none'} |", "",
        "## Cases that differ", ""] + (diffs or ["None."]))
    (RESULTS / "stress_comparison.md").write_text(report + "\n", encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
