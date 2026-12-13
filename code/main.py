"""Generate output.csv: run the agent (setup E) on every scored request and check the result.

Usage (repo root):   .venv/bin/python code/main.py [--workers 6] [--out output.csv] [--data-dir dataset]

Needs GOOGLE_API_KEY (environment or repo-root .env) unless every model turn is already in code/.cache/.
Steps: load the dataset read-only -> saved hidden-rules forms (any missing case is extracted now) -> for each
request the LangGraph agent investigates with read-only tools and submits a plan; the gate accepts it or the
engine's row is used -> write output.csv (UTF-8, LF, exact header, one row per scored case) -> contract checks.
Traces: code/evaluation/traces/<label>/<case_id>.json. Summary: code/evaluation/results/agent_<label>.md.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

CODE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE_DIR))

from campaign_planner import models as M  # noqa: E402
from campaign_planner.data import Dataset  # noqa: E402
from campaign_planner.engine import plan_case  # noqa: E402
from campaign_planner.hidden_rules import RULES_PATH, HiddenRules, extract_case, load_rules, to_constraints  # noqa: E402
from campaign_planner.llm import LLM  # noqa: E402
from campaign_planner.output import COLUMNS, write_output_csv  # noqa: E402
from campaign_planner.paths import DEFAULT_DATA_DIR, REPO_ROOT, USAGE_DIR  # noqa: E402
from campaign_planner.runner import outcome_counts, run_cases, summarize  # noqa: E402
from campaign_planner.usage_ledger import UsageLedger  # noqa: E402
from campaign_planner.validation import check_row, parse_row  # noqa: E402

SCORED = "marketing_requests.csv"
SETUP = "E"  # Flash-Lite low/medium with Hydrogen-low escalation (decision D-12)


def ensure_rules(ds: Dataset, cases: list[str]) -> dict[str, HiddenRules]:
    """Use the saved forms; extract (and save) any case that has none."""
    rules = load_rules()
    missing = [c for c in cases if c not in rules]
    if missing:
        print(f"extracting hidden rules for {len(missing)} new cases")
        llm = LLM(UsageLedger(USAGE_DIR / "extract_calls.jsonl"), phase="run")
        payload = json.loads(RULES_PATH.read_text(encoding="utf-8")) if RULES_PATH.exists() else {"cases": {}}
        for cid in missing:
            payload["cases"][cid] = extract_case(llm, ds, cid)
        RULES_PATH.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        rules = load_rules()
    return rules


def check_output(ds: Dataset, path: Path, rules: dict[str, HiddenRules]) -> dict[str, int]:
    """F1-F4 and the contract checks on the written file."""
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        header_ok = tuple(reader.fieldnames or ()) == COLUMNS
        rows = list(reader)
    expected = ds.case_ids(SCORED)
    violations = 0
    for row in rows:
        parsed, fmt = parse_row(row)
        cid = row["case_id"]
        plan = plan_case(ds, cid, to_constraints(rules.get(cid), ds.requests[cid].as_of))
        violations += len(fmt + check_row(ds, parsed, plan))
    return {"rows": len(rows), "header_ok": int(header_ok), "missing_cases": len(set(expected) - {r["case_id"] for r in rows}),
            "duplicate_cases": len(rows) - len({r["case_id"] for r in rows}), "contract_violations": violations,
            "crlf_bytes": path.read_bytes().count(b"\r\n")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    ap.add_argument("--out", type=Path, default=REPO_ROOT / "output.csv")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--label", default="full_E")
    ap.add_argument("--no-media", action="store_true")
    ap.add_argument("--max-cost", type=float, default=None, help="stop scheduling cases once live spend passes this")
    args = ap.parse_args()
    load_dotenv(REPO_ROOT / ".env")
    ds = Dataset.load(args.data_dir)
    cases = ds.case_ids(SCORED)
    rules = ensure_rules(ds, cases)
    print(f"setup {SETUP}: {M.SETUPS[SETUP]} · {len(cases)} cases · {args.workers} workers")
    rows, traces, seconds = run_cases(ds, cases, rules, SETUP, args.label, args.workers, not args.no_media,
                                      max_cost=args.max_cost)
    if len(rows) < len(cases):
        print(f"stopped after {len(rows)} of {len(cases)} cases (cost cap); output.csv not written")
        return 2
    write_output_csv(args.out, [rows[c] for c in cases])
    report = summarize(traces, cases, seconds)
    results = CODE_DIR / "evaluation" / "results"
    (results / f"agent_{args.label}.md").write_text(report + "\n", encoding="utf-8")
    checks = check_output(ds, args.out, rules)
    summary = {**outcome_counts(traces), **checks}
    (results / f"agent_{args.label}_checks.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(report.split("\n| Case |")[0])
    print("output checks:", checks)
    return 0 if checks["header_ok"] and checks["rows"] == len(cases) and not checks["missing_cases"] else 1


if __name__ == "__main__":
    sys.exit(main())
