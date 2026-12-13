"""Cache keys separate models, efforts and setups; blocked models are refused before any call."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from campaign_planner.llm import LLM, LLMError  # noqa: E402
from campaign_planner.usage_ledger import UsageLedger  # noqa: E402


def make(tmp_path: Path, namespace: str = "") -> LLM:
    return LLM(UsageLedger(tmp_path / "ledger.jsonl"), client=object(), cache_dir=tmp_path, namespace=namespace)


def test_cache_key_includes_model_effort_and_setup(tmp_path):
    base = make(tmp_path).cache_key("gemini-4-hydrogen", "LOW", "system", "prompt")
    assert base != make(tmp_path).cache_key("gemini-3.5-flash-lite", "LOW", "system", "prompt")
    assert base != make(tmp_path).cache_key("gemini-4-hydrogen", "MEDIUM", "system", "prompt")
    assert base != make(tmp_path, "setup_B").cache_key("gemini-4-hydrogen", "LOW", "system", "prompt")
    assert make(tmp_path, "setup_B")._path("agent", "k") != make(tmp_path, "setup_C")._path("agent", "k")


def test_blocked_model_is_refused_before_any_call(tmp_path):
    llm = make(tmp_path)
    with pytest.raises(LLMError, match="blocked"):
        llm.chat(model="gemini-4-neon", effort="MEDIUM", system="s", contents=[], tools=[], purpose="agent")
    assert not (tmp_path / "ledger.jsonl").exists()  # nothing was recorded or sent
