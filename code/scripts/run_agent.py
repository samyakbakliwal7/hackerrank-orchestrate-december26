"""Run the agent on a chosen set of cases (trials, checks). The full run is `python code/main.py`.

Usage (repo root):
    .venv/bin/python code/scripts/run_agent.py --setup E --samples --hard --label trial_E
    .venv/bin/python code/scripts/run_agent.py --setup E --cases case_01 case_34
Writes code/evaluation/results/agent_<label>.csv and .md, and one trace per case in code/evaluation/traces/<label>/.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

CODE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE_DIR))

from campaign_planner import models as M  # noqa: E402
from campaign_planner.data import Dataset  # noqa: E402
from campaign_planner.hidden_rules import load_rules  # noqa: E402
from campaign_planner.output import write_output_csv  # noqa: E402
from campaign_planner.paths import REPO_ROOT  # noqa: E402
from campaign_planner.runner import run_cases, summarize  # noqa: E402

RESULTS = CODE_DIR / "evaluation" / "results"
# Hard scored cases, one per tricky path: whole block, signed-note net value, snapshot rule, extra checks,
# booking menu, pooled A/B arm, dashboard-export trap, test prices, peer creative, test with a result date.
HARD = ["case_63", "case_59", "case_189", "case_382", "case_293", "case_412", "case_323", "case_91",
        "case_68", "case_50"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--setup", required=True, choices=M.RUNNABLE_SETUPS)
    ap.add_argument("--cases", nargs="*", default=[])
    ap.add_argument("--samples", action="store_true", help="add the 37 sample requests")
    ap.add_argument("--hard", action="store_true", help="add the 10 hard scored cases")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--label", default=None, help="output name (default: setup_<setup>)")
    ap.add_argument("--no-media", action="store_true", help="inspect_creative returns copy/CTA only")
    ap.add_argument("--fresh", action="store_true", help="new cache namespace: every model call is made fresh")
    args = ap.parse_args()
    load_dotenv(REPO_ROOT / ".env")
    ds = Dataset.load()
    cases = list(args.cases)
    if args.samples:
        cases += ds.case_ids("sample_marketing_requests.csv")
    if args.hard:
        cases += HARD
    cases = list(dict.fromkeys(cases))
    label = args.label or f"setup_{args.setup}"
    print(f"running setup {args.setup} on {len(cases)} cases with {args.workers} workers")
    namespace = f"{label}_{time.strftime('%Y%m%d%H%M%S')}" if args.fresh else None
    rows, traces, seconds = run_cases(ds, cases, load_rules(), args.setup, label, args.workers, not args.no_media,
                                      namespace=namespace)
    write_output_csv(RESULTS / f"agent_{label}.csv", [rows[c] for c in cases])
    report = summarize(traces, cases, seconds)
    (RESULTS / f"agent_{label}.md").write_text(report + "\n", encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
