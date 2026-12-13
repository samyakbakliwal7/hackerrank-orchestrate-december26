# Campaign budget planner

For each marketing request, the system decides which ads to fund, where, and how much, and explains why.
**The language model decides; code counts and checks.** A deterministic engine computes every metric and the
reference plan; a LangGraph agent (Gemini 3.5 Flash-Lite) reads the evidence with read-only tools, decides which
options to fund and in what order, and writes the comparisons, creative recommendations and rationale; a gate
accepts the plan only if its allocation matches the engine's plan and its citations, quotes and test prices check
out. See `docs/ARCHITECTURE.md` for the full flow and `docs/CONTRACT.md` for every rule and decision.

## Setup

Python 3.12. From the repository root (the folder that contains `code/` and `dataset/`). If you received this
as `code.zip`, extract it into a folder named `code/` beside the `dataset/` folder first.

```bash
python3 -m venv .venv
.venv/bin/pip install -r code/requirements.txt
cp code/.env.example .env        # then put your key in .env
```

## Environment variables

| Variable | Needed for | Notes |
|---|---|---|
| `GOOGLE_API_KEY` | any model call (agent, creative descriptions, re-extracting hidden rules) | read from the environment or the repo-root `.env`; never logged or written to any output |

## Run

```bash
.venv/bin/python code/main.py                 # all 500 scored requests -> output.csv at the repo root
```

Options: `--data-dir PATH` (dataset folder, default `dataset/`; images and videos are read from `PATH/media/`),
`--out PATH` (default `output.csv` at the repo root), `--workers N` (default 6), `--max-cost USD` (stop scheduling
new cases once live spend passes this; `output.csv` is then not written), `--label NAME` (names the traces and
results, default `full_E`).

## Expected outputs

| File | Content |
|---|---|
| `output.csv` (repo root) | 500 rows, header `case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale`, UTF-8, LF |
| `code/evaluation/traces/<label>/<case_id>.json` | one trace per case: model turns, tool calls, gate attempts and problems, escalation, tokens, cost, final row |
| `code/evaluation/results/agent_<label>.md` and `_checks.json` | gate outcomes and the output checks (row count, header, contract violations) |
| `code/evaluation/usage/agent_<label>_calls.jsonl` | one line per model call: model, tokens, cache hit |

The final submitted run: 500 rows, 0 contract violations, 79.0% accepted on the first submission, 11 escalations,
0 fallbacks, about $8.95 (`evaluation/evaluation.md`, `evaluation/usage_report.md`).

## How it handles comparisons

Completed A/B tests visible at the cutoff are read with `get_ab_test` (arms pooled only when they are the same arm
of the same test, D-1); the agent reports each arm's primary and secondary result and credits a single element
only when the arms are otherwise identical. Proposed tests change one element of one ad; their cost fields come only
from `estimate_test` with a price from the question or a signed note (D-12).

## How the evaluator reviews decisions

`code/evaluation/main.py` scores plans against the 37 worked samples field by field and runs the contract checks
(`campaign_planner/validation.py`) on every row: budget reconciliation, eligibility, caps and limits, metric
consistency, citations that exist and predate `as_of`, comparison and creative structure. `evaluation/write_reports.py`
writes `evaluation.md` (one verdict per scored case) and `usage_report.md` from the saved traces, with no API calls.

```bash
.venv/bin/python code/evaluation/main.py      # sample scorecard (engine + extracted rules)
.venv/bin/python -m pytest code/tests -q      # 58 tests, no API calls
```

## Cache and reproducibility

- Every model response is cached on disk in `code/.cache/llm/`, keyed by model, thinking effort, prompts, tool
  declarations, input and setup namespace. Re-running with an intact cache makes no API calls and reproduces the
  same rows. Changing any prompt, tool description or gate message changes the conversation and therefore the key,
  so affected cases run live again.
- Model readings that every run reuses are saved files: `campaign_planner/resources/hidden_rules.json` (the hidden
  rules of all 537 requests), `definition_labels.json` and `limit_terms.json`. A case missing from
  `hidden_rules.json` is extracted at run time (needs the key).
- **Nondeterminism:** model calls use temperature 0, but outputs still vary between fresh runs. Two fresh runs of
  the same 47 cases gave 41 and 44 first-pass acceptances. Allocations are fixed by the engine and the gate; the
  narrative (which test, which creative target, wording) can differ.
- Costs: about $0.018 per request for the agent run on a warm description cache; one-time extraction about $4.2
  per full pass (see `evaluation/usage_report.md`).
