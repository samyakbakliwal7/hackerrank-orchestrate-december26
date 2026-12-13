"""Token ledger: one JSONL line per model call, summarised per model for usage_report.md.

Every call site records here (including cache hits, with zero tokens and cached=True), so the
usage report is built from what actually ran, not from estimates.
"""

from __future__ import annotations

import json
import threading
import time
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .models import PRICES_PER_M


@dataclass
class CallRecord:
    provider: str
    model: str            # model ID we requested
    model_version: str    # model version the API says it served (may be more specific)
    purpose: str          # e.g. "agent", "extract_rules", "label_definitions", "model_check"
    phase: str            # "dev" for checks/experiments, "preprocess" for one-time labels, "run" for a scored run
    input_tokens: int     # all prompt tokens, including any context-cached ones
    output_tokens: int    # visible output tokens
    thinking_tokens: int  # billed as output by Gemini; kept separate for transparency
    cached_input_tokens: int = 0  # part of input_tokens served from context cache (cheaper rate)
    cached: bool = False  # served from our disk cache: no API call, zero tokens
    case_id: str | None = None
    ts: float = field(default_factory=time.time)


def call_cost_usd(model: str, input_tokens: int, output_tokens: int, thinking_tokens: int,
                  cached_input_tokens: int = 0) -> float | None:
    """Cost of one call. Thinking tokens are billed at the output rate. None if the price is unknown."""
    p = PRICES_PER_M.get(model)
    if p is None:
        return None
    cache_rate = p["cache_read"] if p["cache_read"] is not None else p["input"]
    fresh_input = input_tokens - cached_input_tokens
    return (fresh_input * p["input"] + cached_input_tokens * cache_rate
            + (output_tokens + thinking_tokens) * p["output"]) / 1_000_000


class UsageLedger:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()  # calls run in a thread pool

    def record(self, rec: CallRecord) -> None:
        if rec.cached:
            rec.input_tokens = rec.output_tokens = rec.thinking_tokens = rec.cached_input_tokens = 0
        line = json.dumps(asdict(rec)) + "\n"
        with self._lock, self.path.open("a", encoding="utf-8") as f:
            f.write(line)

    def records(self, phase: str | None = None) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        rows = [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line]
        return [r for r in rows if phase is None or r["phase"] == phase]

    def summary(self, phase: str | None = None) -> dict[str, dict[str, Any]]:
        per: dict[str, dict[str, Any]] = defaultdict(lambda: {
            "calls": 0, "cache_hits": 0, "input": 0, "cached_input": 0, "output": 0, "thinking": 0,
            "cost_usd": 0.0})
        for r in self.records(phase):
            s = per[r["model"]]
            s["cache_hits" if r["cached"] else "calls"] += 1
            s["input"] += r["input_tokens"]
            s["cached_input"] += r.get("cached_input_tokens", 0)
            s["output"] += r["output_tokens"]
            s["thinking"] += r["thinking_tokens"]
            cost = call_cost_usd(r["model"], r["input_tokens"], r["output_tokens"],
                                 r["thinking_tokens"], r.get("cached_input_tokens", 0))
            s["cost_usd"] = None if cost is None or s["cost_usd"] is None else s["cost_usd"] + cost
        return dict(per)
