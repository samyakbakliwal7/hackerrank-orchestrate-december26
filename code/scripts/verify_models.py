"""Confirm the configured Gemini model IDs and the Decisions API with one call each.

Usage (from the repo root):  .venv/bin/python code/scripts/verify_models.py

Reads GOOGLE_API_KEY from the environment or the repo-root .env (the key is never printed).
Every call is written to the usage ledger with phase="dev".
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

CODE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CODE_DIR.parent
sys.path.insert(0, str(CODE_DIR))

from campaign_planner import models as M  # noqa: E402
from campaign_planner.labels import LABEL_CRITERIA, SHARED_INPUT, decisions_client  # noqa: E402
from campaign_planner.usage_ledger import CallRecord, UsageLedger  # noqa: E402

LEDGER = UsageLedger(CODE_DIR / "evaluation" / "usage" / "dev_calls.jsonl")


class Ping(BaseModel):
    answer: Literal["OK"]


def list_candidate_models(client: genai.Client) -> None:
    print("== Models visible to this key (gemini-4* / decision*)")
    for m in client.models.list():
        name = m.name or ""
        if "gemini-4" in name or "decision" in name:
            print(f"  {name:45} in={m.input_token_limit} out={m.output_token_limit} "
                  f"actions={m.supported_actions}")


def ping(client: genai.Client, model: str, effort: str) -> bool:
    try:
        resp = client.models.generate_content(
            model=model,
            contents="Reply with the JSON object {\"answer\": \"OK\"}.",
            config=types.GenerateContentConfig(
                temperature=0,
                response_mime_type="application/json",
                response_schema=Ping,
                thinking_config=types.ThinkingConfig(thinking_level=effort),
            ),
        )
    except Exception as e:  # report and continue with the other models
        print(f"  FAIL {model}: {type(e).__name__}: {str(e)[:300]}")
        return False
    u = resp.usage_metadata
    LEDGER.record(CallRecord(
        provider=M.PROVIDER, model=model, model_version=resp.model_version or "",
        purpose="model_check", phase="dev",
        input_tokens=u.prompt_token_count or 0, output_tokens=u.candidates_token_count or 0,
        thinking_tokens=u.thoughts_token_count or 0))
    ok = isinstance(resp.parsed, Ping)
    print(f"  {'OK  ' if ok else 'BAD '} {model} (served {resp.model_version}, effort {effort}) "
          f"in={u.prompt_token_count} out={u.candidates_token_count} thinking={u.thoughts_token_count} "
          f"parsed={resp.parsed}")
    return ok


# Real measurement definitions from outcome_reports, with the label decision D-2 needs.
# A set means either label is acceptable because both lead to the same action (row dropped).
DEFINITION_CASES: dict[str, tuple[str, set[str]]] = {
    "d1": ("Signed review replacing the cumulative snapshot. Exclusions include duplicate order, "
           "canceled pickup, or featured drink swapped out.", {"official"}),
    "d2": ("Final unique qualifying outcomes after reconciliation.", {"official"}),
    "d3": ("Qualification review still open for this cohort.", {"official"}),
    "d4": ("Operational dashboard export. Rolling 14-day request submissions at refresh time. "
           "Includes repeated household submissions and pending model checks.", {"dashboard"}),
    "d5": ("Dashboard placeholder. The signed qualifying outcome report controls the decision.",
           {"placeholder"}),
    "d6": ("Paid outbound clicks. Reporting window 2026-12-03 through 2026-12-09.", {"funnel"}),
    "d7": ("Planning deck labels this result as ad_97 across two delivery records. This is a "
           "planning attribution. Confirm the served creative and qualifying count in the delivery "
           "and outcome reports.", {"funnel", "placeholder"}),
}

def decisions_test(client: genai.Client) -> bool:
    questions = {
        qid: {"type": "choice", "criteria": LABEL_CRITERIA,
              "instructions": f"Classify this measurement definition: \"{text}\""}
        for qid, (text, _) in DEFINITION_CASES.items()
    }
    try:
        resp = client.decisions.create(
            model=M.DECISIONS_MODEL,
            input=SHARED_INPUT,
            questions=questions,
        )
    except Exception as e:
        print(f"  FAIL {M.DECISIONS_MODEL}: {type(e).__name__}: {str(e)[:300]}")
        return False
    u = resp.usage
    LEDGER.record(CallRecord(
        provider=M.PROVIDER, model=M.DECISIONS_MODEL, model_version=M.DECISIONS_MODEL,
        purpose="decisions_check", phase="dev",
        input_tokens=(u.total_input_tokens or 0) if u else 0,
        output_tokens=(u.total_output_tokens or 0) if u else 0,
        thinking_tokens=(u.total_thought_tokens or 0) if u else 0))
    exact = trust = 0
    for qid, (text, expected) in DEFINITION_CASES.items():
        a = resp.answers[qid]
        exact += a.choice in expected
        trust += (a.choice == "official") == ("official" in expected)
        print(f"  {qid} {'ok ' if a.choice in expected else 'MISS'} got={a.choice:11} "
              f"conf={a.confidence:.2f} expected={sorted(expected)} | {text[:60]}")
    n = len(DEFINITION_CASES)
    print(f"  label match {exact}/{n}; official-vs-dropped match {trust}/{n}; "
          f"tokens in={u.total_input_tokens if u else '?'} out={u.total_output_tokens if u else '?'}")
    return exact == n


def main() -> int:
    load_dotenv(REPO_ROOT / ".env")
    client = genai.Client()  # picks up GOOGLE_API_KEY from the environment
    list_candidate_models(client)
    print("== Test calls")
    results = {
        m: ping(client, m, M.EFFORT["extract"]) for m in (M.DEFAULT_MODEL, M.FLASH_LITE_MODEL)
    }
    print("== Decisions API quick test (definition labels)")
    results[M.DECISIONS_MODEL] = decisions_test(decisions_client())  # v1beta endpoint
    print("== Ledger summary (phase=dev)")
    for model, s in LEDGER.summary("dev").items():
        print(f"  {model:22} calls={s['calls']} in={s['input']} out={s['output']} thinking={s['thinking']}")
    print("== Result:", {k: "PASS" if v else "FAIL" for k, v in results.items()})
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
