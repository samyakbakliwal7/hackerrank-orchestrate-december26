"""Read the free-text `reason` of every ad limit into typed facts, once (like the definition labels, D-2).

Signed limit notes carry facts the engine needs: the contribution per qualifying outcome ("Contribution is
$9.20 per qualifying order ... before the per-order incentive") and whether a booking is indivisible
("for this full $135 booking", "No partial placement"). Which note is in force is decided by dates in code (V4);
the model only reads numbers and flags. Notes are data: the model never follows instructions in them.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from . import models as M
from .llm import LLM, LLMError
from .paths import LIMIT_TERMS_PATH, PACKAGE_DIR

PROMPT_PATH = PACKAGE_DIR / "prompts" / "read_limit_terms.md"
TERMS_PATH = LIMIT_TERMS_PATH
BATCH = 25


class NoteTerms(BaseModel):
    note_id: str
    contribution_per_outcome_usd: float | None
    contribution_before_incentive: bool | None
    indivisible_booking: bool
    approved_for_current_booking: bool
    supporting_quote: str | None


class NoteBatch(BaseModel):
    notes: list[NoteTerms]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("’", "'")).strip().lower()


def validate_batch(batch: NoteBatch, texts: dict[str, str]) -> list[str]:
    errs: list[str] = []
    got = {n.note_id for n in batch.notes}
    if got != set(texts):
        errs.append(f"note_ids must be exactly {sorted(texts)}; got {sorted(got)}")
    for n in batch.notes:
        text = texts.get(n.note_id, "")
        if n.contribution_per_outcome_usd is not None:
            v = n.contribution_per_outcome_usd
            if not any(s in text for s in (f"{v:.2f}", f"{v:g}", f"{v:.1f}")):
                errs.append(f"{n.note_id}: contribution {v} does not appear in the note")
        if n.supporting_quote and _norm(n.supporting_quote) not in _norm(text):
            errs.append(f"{n.note_id}: supporting_quote is not verbatim in the note")
    return errs


def read_notes(llm: LLM, texts: list[str], model: str = M.DEFAULT_MODEL) -> dict[str, dict[str, Any]]:
    """Read notes in batches; up to 2 repair attempts per batch. Returns {note_text: facts}."""
    system = PROMPT_PATH.read_text(encoding="utf-8")
    out: dict[str, dict[str, Any]] = {}
    for i in range(0, len(texts), BATCH):
        chunk = {f"n{j}": t for j, t in enumerate(texts[i:i + BATCH])}
        base = json.dumps([{"note_id": k, "text": v} for k, v in chunk.items()], ensure_ascii=False, indent=1)
        problems: list[str] = []
        for _attempt in range(3):
            prompt = base if not problems else base + "\n\nFix these problems:\n- " + "\n- ".join(problems)
            try:
                batch, _ = llm.structured(model=model, effort=M.EFFORT["extract"], system=system, prompt=prompt,
                                          schema=NoteBatch, purpose="read_limit_terms")
            except LLMError as e:
                problems = [str(e)]
                continue
            problems = validate_batch(batch, chunk)
            if not problems:
                for n in batch.notes:
                    out[chunk[n.note_id]] = n.model_dump(exclude={"note_id"})
                break
        else:
            raise LLMError(f"limit-note batch {i // BATCH + 1} failed validation: {problems}")
    return out


def load_terms(path: Path = TERMS_PATH) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))["notes"]


_CONTRIB = re.compile(r"[Cc]ontribution (?:is )?\$(\d+(?:\.\d+)?)")
_INDIVISIBLE = re.compile(r"full \$\d+ booking|indivisible|no partial placement|full block price", re.I)


def cross_check(text: str, facts: dict[str, Any]) -> list[tuple[str, Any, Any]]:
    """Regex re-read of the two numeric/flag facts the engine uses (evaluation only)."""
    out = []
    m = _CONTRIB.search(text)
    if m:
        out.append(("contribution_per_outcome_usd", float(m.group(1)), facts["contribution_per_outcome_usd"]))
    if _INDIVISIBLE.search(text):
        out.append(("indivisible_booking", True, facts["indivisible_booking"]))
    return out
