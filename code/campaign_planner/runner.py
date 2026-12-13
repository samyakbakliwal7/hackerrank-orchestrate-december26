"""Run the agent over many cases in parallel and summarise gate outcomes, escalations, tokens and cost."""

from __future__ import annotations

import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Callable

from .agent import TRACE_DIR, run_case
from .data import Dataset
from .hidden_rules import HiddenRules
from .llm import LLM
from .paths import USAGE_DIR
from .usage_ledger import UsageLedger, call_cost_usd


def run_cases(ds: Dataset, cases: list[str], rules: dict[str, HiddenRules], setup: str, label: str,
              workers: int = 6, use_media: bool = True, progress: Callable[[str], None] = print,
              namespace: str | None = None, max_cost: float | None = None
              ) -> tuple[dict[str, dict[str, str]], dict[str, dict], float]:
    """Run every case; returns (rows, traces, seconds). One cache namespace per setup (or the given one, e.g. a
    fresh namespace to bypass the cache); one ledger per label."""
    ledger = UsageLedger(USAGE_DIR / f"agent_{label}_calls.jsonl")
    start = len(ledger.records())
    llm = LLM(ledger, phase="run", namespace=namespace or f"setup_{setup}")
    trace_dir = TRACE_DIR / label
    t0 = time.time()
    rows: dict[str, dict[str, str]] = {}
    traces: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(run_case, ds, cid, rules, llm, use_media, setup, trace_dir): cid for cid in cases}
        for i, fut in enumerate(as_completed(futures), 1):
            if fut.cancelled():
                continue
            cid = futures[fut]
            rows[cid], traces[cid] = fut.result()
            t = traces[cid]
            progress(f"  [{i}/{len(cases)}] {cid} {t['outcome']:8} first_try={t['first_try_accepted']} "
                     f"escalated={t['escalated']} turns={t['steps']} tools={t['tool_calls']} ${t['cost_usd']:.4f}"
                     + (f" ERROR {t['error'][:120]}" if t["error"] else ""))
            if max_cost is not None and live_cost(ledger, start) > max_cost:
                progress(f"STOP: live cost passed ${max_cost:.2f}; cancelling the remaining cases")
                for f in futures:
                    f.cancel()
                break
    return rows, traces, time.time() - t0


def live_cost(ledger: UsageLedger, start: int = 0) -> float:
    """Cost of the live (non-cached) calls recorded since line `start`, priced with models.PRICES_PER_M."""
    return sum(call_cost_usd(r["model"], r["input_tokens"], r["output_tokens"], r["thinking_tokens"],
                             r.get("cached_input_tokens", 0)) or 0
               for r in ledger.records()[start:] if not r["cached"])


def outcome_counts(traces: dict[str, dict]) -> dict[str, Any]:
    t = list(traces.values())
    return {
        "cases": len(t),
        "first_pass": sum(x["first_try_accepted"] for x in t),
        "accepted_after_retry": sum(x["outcome"] == "accepted" and not x["first_try_accepted"] and not x["escalated"]
                                    for x in t),
        "escalated": sum(x["escalated"] for x in t),
        "escalated_accepted": sum(x["escalated"] and x["outcome"] == "accepted" for x in t),
        "fallbacks": sum(x["outcome"] == "fallback" for x in t),
        "errors": sum(bool(x["error"]) for x in t),
        "turns": sum(x["steps"] for x in t) / max(1, len(t)),
        "tools": sum(x["tool_calls"] for x in t) / max(1, len(t)),
    }


def summarize(traces: dict[str, dict], cases: list[str], seconds: float) -> str:
    c = outcome_counts(traces)
    n = c["cases"]
    per_model: dict[str, Counter] = {}
    for t in traces.values():
        for m, u in t.get("usage_by_model", {t["model"]: t["usage"]}).items():
            per_model.setdefault(m, Counter()).update(u)
    total = sum(t["cost_usd"] for t in traces.values())
    lines = ["# Agent run", "", f"Cases {n} · wall time {seconds:.0f}s", "",
             "| Result | Cases |", "|---|---|",
             f"| Accepted on the first submission | {c['first_pass']} ({100 * c['first_pass'] / max(1, n):.1f}%) |",
             f"| Accepted after a gate rejection (same model) | {c['accepted_after_retry']} |",
             f"| Escalated to the backup model (accepted there) | {c['escalated']} ({c['escalated_accepted']}) |",
             f"| Fallback to the engine row (errors) | {c['fallbacks']} ({c['errors']}) |",
             f"| Mean model turns / tool calls | {c['turns']:.1f} / {c['tools']:.1f} |", "",
             "| Model | Input | of which cached | Output | Thinking |", "|---|---|---|---|---|"]
    for m, u in per_model.items():
        lines.append(f"| {m} | {u['input']:,} | {u['cached_input']:,} | {u['output']:,} | {u['thinking']:,} |")
    lines += ["", f"Agent-turn cost ${total:.2f} · ${total / max(1, n):.4f} per case (creative descriptions are in "
              "the usage ledger)", "",
              "| Case | Route | Outcome | First try | Escalated | Turns | Tools | First gate problems |",
              "|---|---|---|---|---|---|---|---|"]
    for cid in cases:
        t = traces[cid]
        gates = [e for e in t["events"] if e["type"] == "gate"]
        probs = "; ".join(gates[0]["problems"])[:150] if gates and gates[0]["problems"] else ""
        if t["error"]:
            probs = "ERROR " + t["error"][:140]
        lines.append(f"| {cid} | {t['route'].split(':')[0]} | {t['outcome']} | {t['first_try_accepted']} | "
                     f"{t['escalated']} | {t['steps']} | {t['tool_calls']} | {probs} |")
    return "\n".join(lines)
