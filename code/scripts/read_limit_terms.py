"""One-time job: read every distinct ad-limit note into typed facts (contribution, indivisible booking).

Usage (repo root):  .venv/bin/python code/scripts/read_limit_terms.py [--force]
Writes code/campaign_planner/resources/limit_terms.json. Calls are cached; usage goes to the ledger.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

CODE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE_DIR))

from campaign_planner import models as M  # noqa: E402
from campaign_planner.data import Dataset  # noqa: E402
from campaign_planner.limit_terms import TERMS_PATH, cross_check, load_terms, read_notes  # noqa: E402
from campaign_planner.llm import LLM  # noqa: E402
from campaign_planner.paths import REPO_ROOT, USAGE_DIR  # noqa: E402
from campaign_planner.usage_ledger import UsageLedger  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    load_dotenv(REPO_ROOT / ".env")
    ds = Dataset.load()
    texts = sorted({lim.reason for lim in ds.limits})
    known = {} if args.force else load_terms()
    todo = [t for t in texts if t not in known]
    print(f"{len(texts)} distinct notes; {len(todo)} to read")
    if todo:
        llm = LLM(UsageLedger(USAGE_DIR / "preprocess_calls.jsonl"), phase="preprocess")
        known.update(read_notes(llm, todo))
    notes = {t: known[t] for t in texts}
    TERMS_PATH.write_text(json.dumps({"model": M.DEFAULT_MODEL, "created_on": date.today().isoformat(),
                                      "notes": notes}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    fired, agree, bad = Counter(), Counter(), []
    for t, facts in notes.items():
        for field, expected, got in cross_check(t, facts):
            fired[field] += 1
            agree[field] += expected == got
            if expected != got:
                bad.append(f"  {field}: regex={expected} model={got} | {t[:100]}")
    print("with contribution:", sum(f["contribution_per_outcome_usd"] is not None for f in notes.values()),
          "| indivisible:", sum(f["indivisible_booking"] for f in notes.values()),
          "| not approved now:", sum(not f["approved_for_current_booking"] for f in notes.values()))
    print("regex cross-check:", {k: f"{agree[k]}/{fired[k]}" for k in fired})
    print("\n".join(bad) or "no disagreements")
    return 0


if __name__ == "__main__":
    sys.exit(main())
