"""Model choices, agent setups and prices (user decisions, 2026-12-12). IDs confirmed by scripts/verify_models.py.

- DEFAULT_MODEL: one-time readers (hidden rules, limit notes) at low thinking effort.
- DECISIONS_MODEL: closed-set labels (measurement-definition trust labels) via the Decisions API.
- SETUPS: which model and thinking effort the agent uses on the easy route and on the hard route
  (hard = A/B review, test proposal, peer benchmark, creative or placement fit). The full run waits for the
  user's choice of setup (see evaluation/results/model_comparison.md).
- gemini-4-neon is no longer called (user decision, 2026-12-12). It stays in PRICES_PER_M only to report the
  earlier trial (setup A) from its saved results; BLOCKED_MODELS makes any call to it fail.
"""

from __future__ import annotations

PROVIDER = "google"

DEFAULT_MODEL = "gemini-4-hydrogen"
FLASH_LITE_MODEL = "gemini-3.5-flash-lite"
DECISIONS_MODEL = "gemini-decision-1"
DECISIONS_API_VERSION = "v1beta"  # POST /v1beta/decisions; /v1/decisions returns 404

BLOCKED_MODELS = frozenset({"gemini-4-neon"})

# Thinking effort for the one-time readers (google.genai.types.ThinkingLevel names).
EFFORT = {"extract": "LOW"}

# Case types (hidden-rules `asks_for`) that take the hard route.
HARD_CASE_TYPES = frozenset({"ab_review", "test_proposal", "peer_benchmark", "creative_recommendation",
                             "placement_fit"})

# Agent setups: route -> (model, thinking effort). "A" is the earlier Neon trial, reported from saved results only.
SETUPS: dict[str, dict[str, tuple[str, str]]] = {
    "A": {"easy": ("gemini-4-hydrogen", "LOW"), "hard": ("gemini-4-neon", "MEDIUM")},   # saved results only
    "B": {"easy": ("gemini-4-hydrogen", "LOW"), "hard": ("gemini-4-hydrogen", "MEDIUM")},
    "C": {"easy": ("gemini-3.5-flash-lite", "LOW"), "hard": ("gemini-3.5-flash-lite", "MEDIUM")},
    "D": {"easy": ("gemini-3.5-flash-lite", "LOW"), "hard": ("gemini-4-hydrogen", "MEDIUM")},
    # E = chosen for the full run (user, 2026-12-12): Flash-Lite with the D-12 fixes and one escalation to
    # Hydrogen low when Flash-Lite is rejected twice or runs out of turns. Easy cases use medium thinking too
    # (user, 2026-12-13, D-13: the agent now ranks options itself; low thinking made ranking mistakes).
    "E": {"easy": ("gemini-3.5-flash-lite", "MEDIUM"), "hard": ("gemini-3.5-flash-lite", "MEDIUM"),
          "escalate": ("gemini-4-hydrogen", "LOW")},
}
RUNNABLE_SETUPS = ("B", "C", "D", "E")
ESCALATE_AFTER_REJECTIONS = 2

# Closed label set for measurement definitions (decision D-2).
DEFINITION_LABELS = ("official", "funnel", "dashboard", "placeholder")

# USD per 1M tokens. Input/output are the official prices given by the user on 2026-12-12; thinking tokens are
# billed at the output rate. "cache_read" is the context-cache read price where the user supplied one; where it
# is unknown (None), cached input tokens are billed at the full input price (conservative).
PRICES_PER_M: dict[str, dict[str, float | None]] = {
    "gemini-decision-1": {"input": 0.10, "output": 0.00, "cache_read": None},  # no context caching
    "gemini-4-hydrogen": {"input": 1.50, "output": 7.50, "cache_read": 0.075},
    "gemini-3.5-flash-lite": {"input": 0.30, "output": 2.50, "cache_read": None},
    "gemini-4-neon": {"input": 3.00, "output": 15.00, "cache_read": 0.15},     # reporting the old baseline only
}
PRICING_NOTE = ("Official prices per 1M tokens as given by the user on 2026-12-12; thinking tokens billed as output; "
                "cached input at the cache-read price where one was supplied, otherwise at the full input price.")
