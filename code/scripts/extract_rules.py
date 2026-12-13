"""D-3: extract the hidden-rules form for every request (500 scored + 37 samples).

Usage (repo root):  .venv/bin/python code/scripts/extract_rules.py [--force] [--workers 8] [--cases case_1 ...]

Writes code/campaign_planner/resources/hidden_rules.json (the reviewed artifact the pipeline reads) and
code/evaluation/results/hidden_rules_summary.md. Model calls are cached on disk; a rerun is free.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

CODE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE_DIR))

from campaign_planner import models as M  # noqa: E402
from campaign_planner.data import Dataset  # noqa: E402
from campaign_planner.hidden_rules import (PROMPT_PATH, RULES_PATH, HiddenRules, cross_check,  # noqa: E402
                                           extract_case)
from campaign_planner.llm import LLM  # noqa: E402
from campaign_planner.paths import REPO_ROOT, USAGE_DIR  # noqa: E402
from campaign_planner.usage_ledger import UsageLedger, call_cost_usd  # noqa: E402

SUMMARY_PATH = CODE_DIR / "evaluation" / "results" / "hidden_rules_summary.md"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--force", action="store_true", help="re-validate every case (model calls still cached)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--cases", nargs="*", help="only these case_ids")
    args = ap.parse_args()
    load_dotenv(REPO_ROOT / ".env")

    ds = Dataset.load()
    case_ids = args.cases or (ds.case_ids("marketing_requests.csv") + ds.case_ids("sample_marketing_requests.csv"))
    payload = json.loads(RULES_PATH.read_text(encoding="utf-8")) if RULES_PATH.exists() else {"cases": {}}
    done = payload["cases"]
    todo = [c for c in case_ids if args.force or c not in done]
    ledger_path = USAGE_DIR / "extract_calls.jsonl"
    start_line = len(ledger_path.read_text().splitlines()) if ledger_path.exists() else 0
    llm = LLM(UsageLedger(ledger_path), phase="run")

    print(f"{len(case_ids)} cases; {len(todo)} to extract with {M.DEFAULT_MODEL} ({M.EFFORT['extract']} effort)")
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(extract_case, llm, ds, cid): cid for cid in todo}
        for i, fut in enumerate(as_completed(futures), 1):
            cid = futures[fut]
            try:
                done[cid] = fut.result()
            except Exception as e:  # one bad case never stops the run
                done[cid] = {"status": "failed", "attempts": 0, "errors": [f"{type(e).__name__}: {e}"],
                             "form": HiddenRules().model_dump(mode="json")}
            if i % 50 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} done ({time.time() - t0:.0f}s)")

    payload = {"model": M.DEFAULT_MODEL, "effort": M.EFFORT["extract"], "prompt": PROMPT_PATH.name,
               "created_on": date.today().isoformat(),
               "cases": {c: done[c] for c in sorted(done, key=lambda x: int(x.split("_")[1]))}}
    RULES_PATH.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    new_calls = [json.loads(line) for line in ledger_path.read_text().splitlines()[start_line:]] \
        if ledger_path.exists() else []
    report = summarize(ds, {c: done[c] for c in case_ids}, new_calls)
    print(report)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(report + "\n", encoding="utf-8")
    return 0


def summarize(ds: Dataset, entries: dict[str, dict], calls: list[dict]) -> str:
    forms = {c: HiddenRules.model_validate(e["form"]) for c, e in entries.items()}
    status = Counter(e["status"] for e in entries.values())
    asks = Counter(a for f in forms.values() for a in f.asks_for)
    n = len(forms)
    lines = ["# Hidden-rules extraction (D-3)", "",
             f"Cases: {n} · status: {dict(status)} · attempts: {dict(Counter(e['attempts'] for e in entries.values()))}",
             "", "## What the questions ask for", "", "| asks_for | Cases |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in asks.most_common()]
    mins = Counter(f.min_confirmed_outcomes for f in forms.values() if f.min_confirmed_outcomes is not None)
    extra = Counter(f"{c.metric} {c.operator} {c.limit_pct:g}" for f in forms.values() for c in f.extra_metric_checks)
    tests = [f.test_terms for f in forms.values() if f.test_terms is not None]
    lines += [
        "", "## Extracted rules", "", "| Field | Cases | Values |", "|---|---|---|",
        f"| unit_values | {sum(bool(f.unit_values) for f in forms.values())} | "
        f"{sum(len(f.unit_values) for f in forms.values())} ad values; with effective date: "
        f"{sum(1 for f in forms.values() for u in f.unit_values if u.effective_on)} |",
        f"| min_confirmed_outcomes | {sum(mins.values())} | {dict(sorted(mins.items()))} |",
        f"| max_bookings | {sum(f.max_bookings is not None for f in forms.values())} | "
        f"{dict(Counter(f.max_bookings for f in forms.values() if f.max_bookings is not None))} |",
        f"| whole_blocks_only | {sum(f.whole_blocks_only for f in forms.values())} | |",
        f"| projection_rounding | {sum(f.projection_rounding is not None for f in forms.values())} | "
        f"{dict(Counter(f.projection_rounding for f in forms.values() if f.projection_rounding))} |",
        f"| secondary_report_rule = latest_with_value | "
        f"{sum(f.secondary_report_rule == 'latest_with_value' for f in forms.values())} | |",
        f"| extra_metric_checks | {sum(bool(f.extra_metric_checks) for f in forms.values())} | {dict(extra)} |",
        f"| test_terms | {len(tests)} | per-arm media: "
        f"{dict(Counter(t.media_per_arm_usd for t in tests if t.media_per_arm_usd is not None))}; fees: "
        f"{dict(Counter(t.one_time_fees_usd for t in tests if t.one_time_fees_usd))}; result date: "
        f"{sum(t.result_needed_by is not None for t in tests)}; test scope: {sum(t.test_scope_id is not None for t in tests)} |",
        f"| no rule at all | {sum(not f.has_rules() for f in forms.values())} | |",
    ]
    agree, disagree, fired = Counter(), [], Counter()
    for cid, f in forms.items():
        for field, expected, got in cross_check(ds.requests[cid].question, f):
            fired[field] += 1
            if expected == got:
                agree[field] += 1
            else:
                disagree.append(f"- {cid} {field}: regex={expected!r} model={got!r}")
    lines += ["", "## Cross-check against regex detectors", "", "| Field | Regex fired | Model agrees |", "|---|---|---|"]
    lines += [f"| {k} | {fired[k]} | {agree[k]}/{fired[k]} |" for k in fired]
    if disagree:
        lines += ["", f"Disagreements ({len(disagree)}):", ""] + disagree[:40]
    problems = [f"- {c} [{e['status']}, {e['attempts']} attempts]: {'; '.join(e['errors'])[:300]}"
                for c, e in entries.items() if e["status"] != "ok"]
    lines += ["", f"## Repaired or failed cases ({len(problems)})", ""] + (problems or ["None."])
    live = [c for c in calls if not c["cached"]]
    tok_in = sum(c["input_tokens"] for c in live)
    tok_out = sum(c["output_tokens"] for c in live)
    tok_think = sum(c["thinking_tokens"] for c in live)
    cost = sum(call_cost_usd(c["model"], c["input_tokens"], c["output_tokens"], c["thinking_tokens"],
                             c.get("cached_input_tokens", 0)) or 0 for c in live)
    lines += ["", "## Usage this run", "",
              f"Live calls {len(live)}, cache hits {len(calls) - len(live)}; tokens in {tok_in:,}, out {tok_out:,}, "
              f"thinking {tok_think:,}; cost ${cost:.4f} ({M.PRICING_NOTE})"]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
