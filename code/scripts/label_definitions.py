"""One-time job (D-2): label every distinct measurement_definition with the Decisions API.

Usage (repo root):  .venv/bin/python code/scripts/label_definitions.py [--force]

Writes code/campaign_planner/resources/definition_labels.json. Definitions already labelled are not
sent again unless --force. Token usage goes to the ledger with phase="preprocess".
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

CODE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE_DIR))

from campaign_planner import models as M  # noqa: E402
from campaign_planner.labels import LABEL_CRITERIA, classify, decisions_client  # noqa: E402
from campaign_planner.paths import DEFAULT_DATA_DIR, DEFINITION_LABELS_PATH, REPO_ROOT, USAGE_DIR  # noqa: E402
from campaign_planner.usage_ledger import CallRecord, UsageLedger  # noqa: E402

BATCH = 50
REVIEW_BELOW = 0.80  # confidence under this is flagged for manual review


def distinct_definitions(data_dir: Path) -> dict[str, dict]:
    con = sqlite3.connect(f"{(data_dir / 'outcome_reports.sqlite').as_uri()}?mode=ro", uri=True)
    info: dict[str, dict] = defaultdict(lambda: {"rows": 0, "stages": set()})
    for definition, stage in con.execute(
            "SELECT measurement_definition, stage FROM outcome_reports "
            "WHERE measurement_definition IS NOT NULL AND measurement_definition != ''"):
        info[definition]["rows"] += 1
        info[definition]["stages"].add(stage)
    con.close()
    return info


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    ap.add_argument("--force", action="store_true", help="relabel everything")
    args = ap.parse_args()
    load_dotenv(REPO_ROOT / ".env")

    info = distinct_definitions(args.data_dir)
    existing = {}
    if DEFINITION_LABELS_PATH.exists() and not args.force:
        existing = json.loads(DEFINITION_LABELS_PATH.read_text(encoding="utf-8"))["labels"]
    todo = [d for d in sorted(info) if d not in existing]
    print(f"{len(info)} distinct definitions; {len(existing)} already labelled; {len(todo)} to label")

    labels = {d: v for d, v in existing.items() if d in info}
    if todo:
        client = decisions_client()
        ledger = UsageLedger(USAGE_DIR / "preprocess_calls.jsonl")
        for i in range(0, len(todo), BATCH):
            batch = todo[i:i + BATCH]
            out, usage = classify(client, batch)
            labels.update(out)
            ledger.record(CallRecord(
                provider=M.PROVIDER, model=M.DECISIONS_MODEL, model_version=M.DECISIONS_MODEL,
                purpose="label_definitions", phase="preprocess",
                input_tokens=(usage.total_input_tokens or 0) if usage else 0,
                output_tokens=(usage.total_output_tokens or 0) if usage else 0,
                thinking_tokens=(usage.total_thought_tokens or 0) if usage else 0,
                cached_input_tokens=(usage.total_cached_tokens or 0) if usage else 0))
            print(f"  batch {i // BATCH + 1}: {len(batch)} labelled, "
                  f"input tokens {usage.total_input_tokens if usage else '?'}")

    for d, v in labels.items():
        v["rows"] = info[d]["rows"]
        v["stages"] = sorted(info[d]["stages"])
        v.setdefault("reviewed", False)
    payload = {"model": M.DECISIONS_MODEL, "api_version": M.DECISIONS_API_VERSION,
               "created_on": date.today().isoformat(), "criteria": LABEL_CRITERIA,
               "labels": dict(sorted(labels.items()))}
    DEFINITION_LABELS_PATH.parent.mkdir(parents=True, exist_ok=True)
    DEFINITION_LABELS_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("labels:", dict(Counter(v["label"] for v in labels.values())))
    print("by stage:", dict(Counter((v["label"], "/".join(v["stages"])) for v in labels.values())))
    low = [(v["confidence"], v["label"], d) for d, v in labels.items() if v["confidence"] < REVIEW_BELOW]
    for conf, label, d in sorted(low):
        print(f"  REVIEW conf={conf:.2f} {label:11} | {d[:110]}")
    print(f"wrote {DEFINITION_LABELS_PATH.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
