# Architecture

## In one paragraph

For each marketing request, the system decides which ads to fund, where, and with how much money, and
explains why. **Code makes every decision that can be checked exactly**: which reports count, the metrics,
which options are allowed, and the dollar amounts. **The language model reads what code cannot**: the free-text
question, notes inside the data, and the images and videos. It then writes the explanation (comparisons,
creative ideas, evidence notes, rationale). An **agent** gathers that evidence with read-only tools and submits a
plan. A **gate** accepts the plan only if its numbers match the engine and its citations are real.

## Where things live

```
code/
├── main.py                      entry point: runs the agent on all 500 scored requests → output.csv + checks
├── requirements.txt, .env.example
├── campaign_planner/            the solution package
│   ├── paths.py                 where every file lives (relative to the package, no absolute paths)
│   ├── models.py                model IDs, thinking effort, which case types escalate, prices
│   ├── records.py               one typed record per input table (dates parsed, NULL stays None)
│   ├── data.py                  loads the dataset read-only and indexes it; resolves any cited source ID
│   ├── engine.py                THE DECISION MAKER: options, metrics, fundability, allocation (no model calls)
│   ├── output.py                turns an engine plan into the 8 output columns; writes the CSV
│   ├── validation.py            contract checks on one output row (used by the evaluator and the gate)
│   ├── llm.py                   Gemini client: schema-checked calls, disk cache, retries, token ledger
│   ├── usage_ledger.py          one line per model call; per-model token and cost totals
│   ├── labels.py                trust label for each report definition (Decisions API, closed set)
│   ├── hidden_rules.py          the hidden-rules form: extraction, validation, mapping to engine rules
│   ├── limit_terms.py           facts read from ad-limit notes (contribution per order, indivisible booking)
│   ├── media.py                 describes an image or a clipped video window
│   ├── tools.py                 13 read-only tools the agent can call
│   ├── agent.py                 the agent loop (LangGraph): routing, caps, tool calls, gate, per-case trace
│   ├── gate.py                  submit_plan: checks the agent's plan, assembles the row, or falls back
│   ├── runner.py                runs many cases in parallel; outcome, escalation and cost summary
│   ├── prompts/*.md             every prompt, in its own file
│   └── resources/*.json         saved model readings: definition labels, hidden rules, limit-note facts
├── scripts/                     one-time jobs (verify models, label definitions, read limit notes, extract rules)
│                                and run_agent.py (runs the agent on a set of cases)
├── evaluation/
│   ├── main.py                  scores plans against the 37 worked samples and runs the contract checks
│   ├── results/                 scorecards and generated outputs
│   ├── traces/                  one JSON trace per case: model turns, tool calls, gate results, tokens, row
│   └── usage/                   token ledgers (one JSONL line per model call)
├── tests/                       58 tests (engine rules, tools, gate, agent loop with a fake model); no model calls
└── docs/                        CONTRACT.md (rules), INTERVIEW_PREP.md, ARCHITECTURE.md (this file)
```

## One case, from request to output row

```mermaid
flowchart TD
    subgraph once["Run once, saved to resources/ (model reads free text)"]
        L1["Report definitions → trust labels<br/>(Decisions API)"]
        L2["Ad-limit notes → contribution, indivisible<br/>(Hydrogen)"]
        L3["Question → hidden-rules form<br/>(Hydrogen, validated)"]
    end
    R["Request row<br/>(case_id, question, as_of, budget, metrics)"] --> D["data.py<br/>load dataset read-only"]
    once --> E
    D --> E["engine.py<br/>options · metrics · blockers · allocation"]
    E --> A{"Agent (LangGraph)<br/>Flash-Lite medium<br/>(Hydrogen low on escalation)"}
    A -- "read-only tool calls" --> T["tools.py<br/>13 tools, case-scoped, cutoff-enforced"]
    T --> A
    A -- "submit_plan" --> G{"gate.py"}
    G -- "rejected: problems listed" --> A
    G -- "2nd rejection on Flash-Lite:<br/>rerun once on Hydrogen low" --> A
    G -- "accepted" --> W["Row = agent's verified allocation<br/>+ engine metrics + agent narrative"]
    G -- "3rd rejection or step cap" --> F["Fallback row<br/>(engine only, flagged)"]
    W --> O["output.csv + trace per case"]
    F --> O
```

Step by step, in plain words:

1. **Read the request.** One row of `marketing_requests.csv`: the question, the cutoff date `as_of`, the budget,
   the objective, and the secondary limit.
2. **Load the evidence.** `data.py` opens the SQLite files read-only and indexes them by case, scope, delivery and ad.
3. **Apply the hidden rules.** The saved hidden-rules form for this case (extracted once from the question)
   becomes engine rules: minimum outcomes, at most N bookings, whole blocks only, per-ad values, extra metric
   checks, the report rule, test prices, or a booking menu.
4. **Run the engine** (no model):
   - list every ad in every scope of the case as an *option*;
   - for each option pick the reports that count: on or before `as_of`, trusted definitions only, latest wins
     (or the latest with a value, if the client said so);
   - pool deliveries that are one A/B arm;
   - compute the primary metric (cost per outcome, net value, or outcomes) and the secondary rate, plus any
     extra checks;
   - mark each option fundable or list its blockers (ineligible scope, peer ad, failed or pending limit, $0 cap…);
   - allocate the budget: best option first up to its caps (greedy); or whole signed blocks only; or the best
     combination from a booking menu the question defines. This reference plan stays private: no tool shows
     its order or amounts (D-13).
5. **Agent investigates and decides.** It calls read-only tools for what the question asks: each option's
   metrics and fundability, report rows, A/B arms, video segments, creative descriptions, peer benchmarks, and the
   calculator or test estimator for any number. It decides which fundable options to fund and in what order for
   the objective (or which booking-menu items), then calls `fill_budget`, where code applies the budget, caps,
   limits, flooring and whole blocks to that order and returns the dollars. It never computes money itself.
6. **Agent submits** with `submit_plan`: allocations (its order, priced by `fill_budget`), comparisons, creative
   recommendations, evidence, rationale.
7. **Gate checks** (next section). Accepted → the row is assembled. Rejected → the agent gets the list of
   problems and tries again (at most 2 more times). Still wrong → the engine's own row is used, flagged.
8. **Write** the row to `output.csv` and save the case's trace (tool calls, gate results, tokens).

## Who decides what

| Decision | Made by | Why |
|---|---|---|
| Which reports count (cutoff, trust label, latest, pooling) | Engine | Exact rules; verified 270/270 on the samples |
| Metric values, pass/fail against the limit | Engine | Exact fractions; inclusive limits |
| Which options may be funded | Engine | Hard rules: eligibility, peers never funded, caps, limits |
| Which fundable options to fund, in what order (or which menu items) | Agent, checked by the gate against the engine's private plan (D-13) | Judgment on the objective's metric; the gate explains a mismatch without giving the answer |
| Dollar amounts and unallocated budget for that order | Code (`fill_budget`, same fill as the engine) | Global greedy fill (or whole blocks, or menu); engine 37/37 on the samples |
| Test cost, money left for a test, fits budget or deadline | Code (`estimate_test`) | No model arithmetic |
| What the question asks for and its hidden rules | LLM (Hydrogen), validated | Free text; every rule must quote the question verbatim |
| Which report definitions are trustworthy | LLM (Decisions API), saved | Free text in the data; closed label set |
| Contribution per order in a signed note | LLM (Hydrogen), regex-checked | Free text in the data |
| What an image or video window shows | LLM (the case's agent model, multimodal) | Pixels and audio; timestamps come from the data, never the model |
| Which evidence to cite, the comparison findings, test design, creative ideas, rationale | Agent (Flash-Lite; Hydrogen on escalation) | Judgment and writing; checked by the gate (quotes exist, one-ad tests, sourced prices) |
| Final acceptance | Gate (code) | The model proposes; code accepts |

## The agent loop (`agent.py`, LangGraph)

Generated from the compiled graph (`GRAPH.get_graph().draw_mermaid()`); dotted lines are conditional edges:

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	agent(agent)
	tools(tools)
	gate(gate)
	escalate(escalate)
	finalize(finalize)
	__end__([<p>__end__</p>]):::last
	__start__ --> agent;
	agent -.-> finalize;
	agent -.-> tools;
	escalate --> agent;
	gate -.-> agent;
	gate -.-> escalate;
	gate -.-> finalize;
	tools -.-> agent;
	tools -.-> gate;
	finalize --> __end__;
	agent -.-> agent;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```

- **Nodes.** `agent` makes one model call with the conversation so far and the 14 function declarations
  (13 tools + `submit_plan`). `tools` runs the read-only calls (several per turn are allowed) and returns their
  results. `gate` runs `submit_plan` through the gate. `finalize` takes the accepted row or the fallback row.
- **Model (setup E, D-12).** Every case starts on **Flash-Lite, medium thinking**. The hidden-rules form still
  marks a hard route (A/B review, test proposal, peer benchmark, creative or placement fit), but since the D-13
  trials both routes use medium: at low thinking Flash-Lite made ranking mistakes on easy cases.
- **Escalation.** If the gate rejects a Flash-Lite plan twice, or Flash-Lite reaches the 10-turn cap without an
  accepted plan, the `escalate` node restarts the case once from a fresh conversation and gate on **Hydrogen, low
  thinking**; the first attempt and the reason stay in the trace.
- **Caps.** 10 model turns per attempt, 24 tool calls, 2 submissions on Flash-Lite then 3 on Hydrogen, 8,192
  output tokens per turn, tool results over 14,000 characters truncated. A tool failure is returned to the model
  as an error message; any other error or cap ends in the engine row, never a crash.
- **Caching.** Each model turn is cached by the full conversation, so rerunning a case is free and gives the same
  row. Tokens (including the cached part of each prompt) go to the usage ledger.
- **Traces.** `evaluation/traces/<label>/<case_id>.json`: model, route, every model turn (function calls, short text,
  tokens), every tool call (arguments and a result preview), every gate attempt (submission and problems),
  outcome, stop reason, cost, and the final row. These are the scored agent traces for `code.zip`.

## The gate (`gate.py`)

The agent calls `submit_plan` once it is ready. The gate:

1. **Checks the schema** (closed fields: allocations, comparisons, creative recommendations, evidence,
   rationale, peer comparability).
2. **Requires the agent's allocation to equal the engine's private plan (D-13).** On a mismatch it gives the
   reason (an option is blocked and why, an option ranked above a better one, a better fundable option left out,
   amounts not from `fill_budget`), never the correct order or amounts.
3. **Checks every citation**: it exists, belongs to this case (or its peer benchmarks), was visible by `as_of`,
   is a record ID and not an option ID, and was returned by a tool in this case (D-14).
4. **Checks comparisons**: an analyzed one must be a completed test of this case, with real arm IDs and a
   finding; a proposed one has no comparison ID and has a decision rule.
5. **Checks completeness against the question**: a test → a proposed comparison and its creative
   recommendation; a completed test → an analyzed comparison; a peer → a peer comparability form.
6. **Assembles the row**: the agent's verified allocation, the engine's decision metrics, engine baseline
   evidence plus the agent's citations, the agent's narrative (rationale at most 600 characters). Test-cost fields are filled by code. Then it runs the full contract check.
7. **Test-price guard (D-12)**: test cost fields (`estimated_cost_usd`, `available_for_test_usd`, `fits_budget`,
   `fits_deadline`) come only from `estimate_test`, and only when the price is sourced: stated in the question or
   written in a signed ad-limit note of the case. Without a sourced price, any price, cost or budget claim in a
   proposed test is rejected; with one, every dollar figure in a cost claim must be one of `estimate_test`'s.
8. **Creative quotes (D-12)**: every creative recommendation needs a `reference` whose quoted text exists. The
   check is tolerant (lowercase, collapsed whitespace, pieces split on "/" or "…"); each piece must appear in the
   ad copy/CTA or in a creative description the agent read with `inspect_creative`. The quoted ad or segment is
   cited automatically.
9. **One change, one ad (D-12)**: a proposed test may not compare two different existing ads (no gold sample
   does); it compares an ad's current version with one changed version.
10. **Creative target (D-12)**: a creative recommendation targets a funded ad or the ad in the proposed test
   (any eligible ad when nothing is funded; null for a brand-new creative), as every gold recommendation does.
11. **Lenient on form**: an omitted null field, or a single string where a list is expected, is accepted as
   such; content errors are not.
12. **Retries, escalation and fallback**: rejections are returned to the agent with the problems; after two on
   Flash-Lite the case is rerun once on Hydrogen low; after three on that run, the engine-only row is written
   and the case is flagged in its trace.

## Question types → output columns → tools

The hidden-rules form records what each question asks for (`asks_for`); a case can have several.

| Question type | Cases (of 500) | Output columns it fills | Main tools | Model |
|---|---|---|---|---|
| Allocation | 473 | `allocations_json`, `unallocated_budget_usd`, `decision_metrics_json`, `evidence_refs_json`, `rationale` | `get_option_metrics`, `fill_budget`, `get_reports`, `get_ad_limits` | Flash-Lite, medium |
| A/B review | 105 | `comparisons_json` (status `analyzed`: arms, varied, held fixed, finding with both arms' results) | `list_ab_tests`, `get_ab_test`, `get_reports` | Flash-Lite, medium |
| Test proposal | 142 | `comparisons_json` (status `proposed`, decision rule; cost fields by code) + the `creative_recommendations_json` it tests | `estimate_test`, `get_video_segments`, `inspect_creative` | Flash-Lite, medium |
| Creative | 89 | `creative_recommendations_json` (element, proposed change, reference: timestamp, image detail or copy line) + its source in `evidence_refs_json` | `inspect_creative`, `get_video_segments` | Flash-Lite, medium |
| Placement fit | 75 | `rationale` and evidence on whether copy, language or asset suits a market; may add a creative recommendation | `inspect_creative`, `list_scopes`, `get_ad_limits` | Flash-Lite, medium |
| Peer benchmark | 53 | creative idea from the peer, a proposed test, `peer_comparability` (same goal / audience / window); peers never funded | `get_peer_benchmarks`, `inspect_creative` | Flash-Lite, medium |
| What-if | 16 | numbers in `rationale` or a comparison finding (e.g. "one more return gives 9.1%") | `calc` | Flash-Lite, medium |

Every question gets the allocation columns; the other types add to them.

## Saved model readings and caches

| File | What it holds | Made by |
|---|---|---|
| `resources/definition_labels.json` | trust label for 166 report definitions | `scripts/label_definitions.py` |
| `resources/limit_terms.json` | contribution / indivisible facts for 263 ad-limit notes | `scripts/read_limit_terms.py` |
| `resources/hidden_rules.json` | validated hidden-rules form for all 537 requests | `scripts/extract_rules.py` |
| `code/.cache/llm/` | every model response, keyed by model + prompts + schema (+ media hash) | `llm.py` (reruns are free) |
| `evaluation/usage/*.jsonl` | one line per model call: tokens, thinking, cache hits | `usage_ledger.py` |

## Status

- **Built and tested:** data loading, engine (greedy fill, whole blocks, booking menus), output, contract
  checks, hidden-rules extraction (537/537 valid), definition labels, limit-note facts, creative reader,
  13 tools, gate (D-12 price guard, quote, one-ad and creative-target checks; D-13 allocation reasons; D-14
  retrieved citations), LangGraph agent loop with escalation and traces,
  `main.py` entry point.
- **Engine + extracted rules on the samples:** allocations 37/37, metric rows 270/270.
- **Model choice:** compared on the 47-case trial set (`evaluation/results/model_comparison.md`); the full run
  uses setup E: Flash-Lite medium, Hydrogen low once after two gate rejections or the 10-turn cap.
- **Final run (setup E with D-13, label `full_E_D13`, 500 scored requests):** 500 rows, exact header, LF, no
  missing or duplicate cases, **0 contract violations**; **395 accepted on the first submission (79.0%), 94 after a
  rejection, 11 escalated (all accepted), 0 fallbacks**, $8.95. The agent ordered the options itself (no tool
  shows the engine's plan). Details: `evaluation/results/agent_full_E_D13.md`, `agent_full_E_D13_checks.json`,
  traces in `evaluation/traces/full_E_D13/`, per-case verdicts in `evaluation/evaluation.md`. An earlier run
  (before D-13, when a tool handed the agent the engine's plan) is kept in git history only.
- **Stress test:** the 100 hardest cases rerun fresh (no cache): `evaluation/results/stress_comparison.md`.
