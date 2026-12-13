# Contract: MUST list

Sources: `problem_statement.md` (PS), `README.md` (RM), `AGENTS.md` (AG), `SUBMISSION.md` (SUB),
`dataset/output_json.md` (OJ), `dataset/sample_output.csv` + `sample_marketing_requests.csv` (SAMPLE).

Every rule is tagged:
- **[STATED]** written in a source document (source in brackets).
- **[OBSERVED]** holds in all 37 worked samples but is not written down. It's our inference; treat as a strong default, not a guarantee.
- **[VERIFIED n/37]** reproduced by a scratch script over all 37 samples (see section 8). Stronger than OBSERVED.
- **[UNVERIFIED]** the samples never exercise it; rule comes from the scored data's wording. See section 10.

---

## 1. Deliverables

| # | MUST | Tag |
|---|---|---|
| D1 | `output.csv` at the **repository root**, produced by running the solution (no hand edits, no row patching, no post-processing to force a match). If wrong, fix code and rerun. | [STATED SUB, AG] |
| D2 | `code.zip` = contents of `code/` at the zip root (no enclosing folder, no nested archive). Contains runnable agent, evaluator, tools, prompts, dependency manifest, config templates, solution README, **scored agent traces**, `evaluation/evaluation.md`, `evaluation/usage_report.md`. | [STATED RM, SUB] |
| D3 | `code.zip` excludes: venvs, `node_modules`, caches, `__pycache__`, build artifacts, editor files, `.git/`, the supplied dataset, generated submissions, `.env`/keys/credentials. | [STATED SUB] |
| D4 | Solution README: setup, **one command** to reproduce `output.csv`, how comparisons are used, how the evaluator reviews decisions, model costs and nondeterminism. | [STATED SUB, RM] |
| D5 | `chat_transcript.zip` with `log.txt` and `agent-trace.zip` at its root, no enclosing directory. | [STATED SUB] |
| D6 | `log.txt`, `agent-trace/`, and the generated `code.zip` / `output.csv` / `chat_transcript.zip` are kept **out of version control**. | [STATED AG, SUB] |
| D7 | Do not modify kickoff inputs under `dataset/`. | [STATED AG] |
| D8 | No API keys / credentials / sensitive config in any submission file. | [STATED PS] |

## 2. `output.csv` file format

| # | MUST | Tag |
|---|---|---|
| F1 | Header exactly: `case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale` | [STATED PS, RM] |
| F2 | Exactly **500** data records, one per `case_id` in `dataset/marketing_requests.csv`; no missing, no duplicates, no extras (sample IDs are not scored). Count *parsed* CSV records, not lines. | [STATED RM, SUB] |
| F3 | UTF-8, LF line endings. | [STATED SUB] |
| F4 | Every `_json` cell is a JSON **array of objects**, compact and single-line. Empty = `[]`. | [STATED PS, SUB, OJ] |
| F5 | `null` = pending / can't report / undefined. `0` = measured zero. Never swap them. | [STATED RM, OJ, SUB] |
| F6 | `unallocated_budget_usd` = `budget_usd − Σ allocation_usd`, computed from **rollout allocations only** (test cost estimates never reduce it). | [STATED PS] |
| F7 | Amounts are whole-dollar integers (`allocation_usd`, `unallocated_budget_usd`). | [OBSERVED: all 59 allocations are ints] |
| F8 | Sort order: not specified. Plan: same order as `marketing_requests.csv`. | [not stated] |

## 3. JSON shapes per column

### 3.1 `allocations_json`
```json
[{"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_110"}, "allocation_usd": 55}]
```
- One object per funded (ad, scope) placement. [STATED OJ]
- `scope` is a nested object `{"scope_id": ...}`, not a bare string. [STATED OJ]

### 3.2 `decision_metrics_json`
```json
[{"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_110"},
  "spend_usd": 72.0, "qualifying_outcomes": 8,
  "primary":   {"name": "cost_per_outcome", "value": 9.0, "unit": "USD", "status": "confirmed"},
  "secondary": {"name": "seven_day_uninstall_rate", "value": 4.0, "unit": "percent", "status": "confirmed",
                "operator": "<=", "limit": 10, "meets_limit": true}}]
```
- Required keys: `primary{name,value,unit,status}`, `secondary{name,value,unit,status,operator,limit,meets_limit}`. [STATED OJ]
- `status` ∈ {`confirmed`, `pending`, `unavailable`, `partial_window`, `projected`}. [STATED OJ]
  - confirmed = settled by cutoff; pending = still expected; unavailable = no usable value (missing report, zero denominator); partial_window = covers part of the window; projected = forecast.
- `meets_limit` ∈ {`true`, `false`, `null`}; `null` when evidence can't establish pass or fail. [STATED OJ]
- `primary.name` = request `objective`; `secondary.name` = request `secondary_metric`; `operator`/`limit` = request `secondary_operator`/`secondary_limit_pct`. [OBSERVED: 270/270]
- `primary.unit` = `USD` for cost_per_outcome / net_value, `count` for max_confirmed_outcomes. `secondary.unit` = `percent`. [OBSERVED]
- Extra fields `spend_usd`, `qualifying_outcomes` on almost every row (266/270); `secondary.numerator` / `denominator` appear sometimes. Plan: always include them. [OBSERVED]
- Pending secondary → `value: null, status: "pending", meets_limit: null`. [OBSERVED: 64 rows]
- Values rounded to 2 dp (e.g. 3.33, 19.05, 93.75). [OBSERVED]
- **Coverage: one entry per (ad, scope) that delivered in an *eligible* client scope of the case.** Ineligible scopes are left out (256 such pairs omitted, 0 eligible pairs omitted). [OBSERVED]

### 3.3 `creative_recommendations_json`
```json
[{"ad_variant_id": "ad_13", "element": "video opening", "proposed_change": "...", "reference": "00:03–00:04",
  "reason": "...", "source_id": "video-segment_02"}]
```
- Required: `ad_variant_id` (`null` for a brand-new idea with no base variant), `element`, `proposed_change`. [STATED OJ]
- `reference` = exact timestamp / image detail / line of copy when it matters, **and** that source must also be cited in `evidence_refs_json`. [STATED OJ, PS]
- `reason` and `source_id` are optional extras. [OBSERVED: 4/7]
- A new creative requested → a usable brief: scene (image or video), headline/copy, CTA, plus the creative details and results that led to it. [STATED PS]
- Video timestamps are measured from the start of the **original linked video**. When the request depends on which portion played, give the window's bounds. [STATED PS]

### 3.4 `comparisons_json`
Analyzed (completed test):
```json
{"status": "analyzed", "comparison_id": "ab-test_01", "arms": ["arm_01","arm_02"],
 "varied": ["..."], "held_fixed": ["..."], "finding": "..."}
```
Proposed (future test):
```json
{"status": "proposed", "comparison_id": null, "arms": ["current opening","order ahead shown first"],
 "varied": ["opening scene"], "held_fixed": ["..."], "decision_rule": "...",
 "estimated_cost_usd": 0, "available_for_test_usd": 0, "fits_budget": true, "fits_deadline": true}
```
- `arms`, `varied`, `held_fixed` are lists of strings. [STATED OJ]
- Analyzed: recorded `comparison_id` and arm IDs; `finding` gives each arm's primary and secondary result, which arms met the limit, what's pending, and the spend + outcomes (or rate counts) needed to check it. If an arm spans several deliveries, list them and pool only when evidence supports pooling. [STATED OJ]
- Proposed: `comparison_id: null`, short arm names, `decision_rule` = the result on **primary AND secondary** that would make you switch. [STATED OJ, PS]
- When the request gives test prices: `estimated_cost_usd` (both arms + one-time fees), `available_for_test_usd` (budget left after the recommended rollout), `fits_budget`. [STATED PS, OJ]
- `fits_deadline` **only** when the request gives a date for using the result; the timing must include **delivery + reporting** time. [STATED PS, OJ]
- Add sample sizes / timing when they affect feasibility. [STATED OJ]

### 3.5 `evidence_refs_json`
```json
[{"source_id": "secondary-report_02", "detail": "Boston text had one uninstall across 25 reviewed installs."}]
```
- `source_id` = a real record ID; `detail` = the specific claim it supports. [STATED OJ]
- ID prefixes seen: `case_`, `scope_`, `delivery_`, `ad_`, `ad-limit_`, `outcome-report_`, `secondary-report_`, `ab-test_`, `video-segment_`. Every sample cites its own `case_id` (budget + limit). [OBSERVED]

### 3.6 `rationale`
- Brief plain text: how the plan fits the goal, budget, and secondary limit. [STATED PS]
- Samples: 127–256 characters, 2–3 sentences, specific numbers and ad/scope names. [OBSERVED]

## 4. Decision rules

### 4.1 Evidence and cutoff
| # | MUST | Tag |
|---|---|---|
| R1 | `as_of` is the hard cutoff. Ignore any record with `reported_on` (or `effective_on` for ad_limits) after `as_of`. A record pending at `as_of` (`settles_on` set, count null) stays **pending**, even if a later report settles it. | [STATED AG, PS] |
| R2 | Join path: `case_id → case_scopes.scope_id → delivery_report (scope_id) → delivery_id → outcome_reports / secondary_reports / ab_tests / video_segment_metrics`; `ad_id → ads`; `(scope_id, ad_id) → ad_limits`; `campaign_id → campaign_briefs/*.md`. | [STATED PS] |
| R3 | Match each ad with **its own** delivery's reports (by `delivery_id`). | [STATED PS] |
| R4 | Count the outcome event that matches the request's `success_event` and the counting rule in the question text / `measurement_definition`. | [STATED PS] |
| R5 | Cite the records behind every claim. | [STATED AG] |

### 4.2 Metrics
| # | MUST | Tag |
|---|---|---|
| M1 | `cost_per_outcome` = spend / qualifying outcomes (lower is better). | [STATED PS, OBSERVED] |
| M2 | `net_value`: per-outcome value from `outcome_value_usd` or the contribution terms in the question; subtract `incentive_cost_usd` when given; net of spend. Samples rank by net value **per dollar of spend** when the question asks for it. | [STATED request fields; OBSERVED case_12, case_27] |
| M3 | `max_confirmed_outcomes`: count of qualifying outcomes (unit `count`). | [OBSERVED case_03] |
| M4 | Secondary rate = numerator / denominator × 100. Denominator 0 or missing report → `unavailable`, `meets_limit: null`. | [STATED OJ] |
| M5 | Operator is applied **as given**, inclusive: `<=` fails above the limit, `>=` fails below the floor. Exactly at the limit **passes** (case_25: 94% vs ≥94). | [STATED request; OBSERVED case_25] |
| M6 | Judge each (ad, scope) separately. The same ad can pass in one scope and fail in another. | [OBSERVED case_01] |
| M7 | Use completed comparisons available by the cutoff. | [STATED AG] |

### 4.3 Allocation
| # | MUST | Tag |
|---|---|---|
| A1 | Fund only **campaign** ads in **eligible** (`eligible=1`) scopes of this case. Peer ads and peer scopes (`case_id IS NULL`) are benchmarks only. | [STATED PS, AG; OBSERVED] |
| A2 | Fund only (ad, scope) pairs whose secondary **meets_limit is true** (not false, not null/pending). | [OBSERVED: 0 violations in 59 allocations] |
| A3 | Σ allocations ≤ `budget_usd`. Per scope Σ ≤ `case_scopes.max_spend_usd`. Per (ad, scope) ≤ `ad_limits.max_spend_usd` (and respect `remaining_capacity`) where effective by `as_of`. | [STATED PS, OBSERVED] |
| A4 | Leave unsupported spend **unallocated**; don't force the budget out. Zero allocations is a valid answer. | [STATED PS; OBSERVED case_13 = all $200 unallocated] |
| A5 | **Superseded by V1 (section 8).** Fill pattern in samples: rank passing (ad, scope) pairs by the primary metric; give the best ad in each scope `min(scope remaining, ad limit, budget remaining)`; if an ad limit leaves scope room, the next passing ad in that scope can take it. Partial fills happen only when the budget runs out. | [OBSERVED: case_06/10/12/17/21/24/31 partial fills all = budget exhausted; case_16/26 = 2 ads in one scope after an ad limit] |
| A6 | An ad may be funded in several scopes. | [OBSERVED case_12, case_20, case_31] |
| A7 | Question text can change the order or extra constraints ("book Midwest first", "Twin Cities buy has ended", "account note: use available room in each approved market"). | [OBSERVED] |

### 4.4 Comparisons and creatives
| # | MUST | Tag |
|---|---|---|
| C1 | Credit a specific creative element only when the comparison **isolates** it (audience, placement, offer held fixed). If variants differ in several ways, compare the full ads only. | [STATED PS] |
| C2 | Language comparisons: check **both** ad-copy language and the audience language setting. | [STATED PS] |
| C3 | Analyzed tests: use both arms, explain what changed, how both metrics moved, and whether it changes the recommendation. | [STATED PS] |
| C4 | Propose a test only when more evidence would change the decision; state what changes, what's held fixed, and the switching result on primary + secondary. The proposed test never changes today's allocation. | [STATED PS] |
| C5 | Segment engagement (video_segment_metrics) can choose **what to test**; qualifying outcomes decide **whether to fund**. | [STATED PS] |
| C6 | Peer performance is a benchmark only when goal, audience, and measurement window are comparable. | [STATED PS] |
| C7 | Inspect copy / image / video when a creative detail could change the decision; cite the exact timestamp, image detail, or copy line. | [STATED PS] |
| C8 | Delivery dimensions decide **where** to invest; creative tags decide **what to keep or test**. | [STATED PS] |

## 5. Evaluator and reports (in `code.zip`)

| # | MUST | Tag |
|---|---|---|
| E1 | Evaluator runs on the **whole agent** over the **full scored run**. | [STATED PS, RM] |
| E2 | `evaluation/evaluation.md`: **one verdict per scored `case_id`** (500), with its reason and relevant steps, covering Evidence (right brief, scope, records, cutoff), Reasoning (metrics from the right records, creative claims follow evidence, test design answers the question + cost/timing), Decision (objective, eligibility, budget, secondary limit). | [STATED PS, SUB] |
| E3 | Use the samples + worked plans to develop the checks. | [STATED PS] |
| E4 | `evaluation/usage_report.md` from the **final full run** that produced the submitted CSV: providers, model names, number of calls, input/output tokens, total and average tokens per request, estimated total cost and cost per request (divided by requests in the run); per-model breakdown + overall totals if several models. | [STATED PS] |
| E5 | Include scored agent traces in `code.zip`. | [STATED RM, SUB] |

## 6. Development transcript (`log.txt`)

| # | MUST | Tag |
|---|---|---|
| L1 | One append-only `log.txt` beside `AGENTS.md`, UTF-8, LF; never rewrite earlier entries. | [STATED AG] |
| L2 | `SESSION START` entry per coding session (tool, model, repo root, branch, worktree, parent agent). | [STATED AG] |
| L3 | One entry per user turn with labels in order: `User Prompt`, `Agent Response Summary`, `Actions`, `Context` (with exact `tool=` and `model=`). Mark summaries, omissions, redactions. No secrets. | [STATED AG] |

## 7. Data facts we rely on (from profiling)

- 500 scored requests, 30 campaigns; objectives: cost_per_outcome 418, net_value 52, max_confirmed_outcomes 30.
- Secondary operator: `<=` 490, `>=` 10. 33 distinct secondary metrics.
- `outcome_value_usd` filled on 36 rows; `incentive_cost_usd` on 10 rows. Many net_value rows put contribution terms **only in the question text**.
- Samples are skewed: 34/37 cost_per_outcome, 1 max_confirmed_outcomes, 2 net_value; 2 with zero allocations; 2 analyzed comparisons, 7 proposed, 7 creative recs. → Rare paths need our own test cases.
- 166 distinct `measurement_definition` values; 62 outcome rows pending (`settles_on` set).

## 8. Verified rules (checked across all 37 samples)

Method: a throwaway script (not solution code) recomputed every `decision_metrics_json` entry (270 ad/scope rows) and every allocation from the raw tables, then diffed against `sample_output.csv`.
**Result: 270/270 metric rows match (value, status, meets_limit) and 37/37 allocations match exactly.**

| # | Rule | Evidence |
|---|---|---|
| V1 | **Allocation = one global greedy pass.** Collect every fundable (ad, eligible scope) pair across *all* scopes. Sort by the primary metric (CPO ascending; net value per dollar descending; outcomes descending). Walk the list: `amount = floor(min(scope cap left, ad limit, budget left))`, skip if 0, then reduce the scope room and the budget. A second ad can land in a scope only when the first was stopped by its ad limit. | [VERIFIED 37/37]. Per-scope ordering only gets 34/37. |
| V2 | Fundable = scope `eligible=1` **and** `meets_limit is true` **and** primary value known **and** effective ad limit not 0. | [VERIFIED 37/37] |
| V3 | **Report selection:** for each delivery, take the matching row (`event = success_event`, stage `outcome`; `metric = secondary_metric`) with the **latest `reported_on` ≤ `as_of`**. Use `<=`: the `as_of` day itself counts. If that row's count/numerator is null (has `settles_on`) the status is **pending**, even when a settled row arrives after `as_of`. | [VERIFIED 270/270] (case_01, case_17 pending rows) |
| V4 | **Ad limit selection:** use the limit with `effective_on ≤ as_of` **and** `reported_on ≤ as_of`, latest `effective_on` wins. A limit reported before `as_of` but effective later ("Next release …") is ignored today. | [VERIFIED 10/10 sample limits]. Scored data: 194 ad/scope pairs have 2–3 limits (provisional → signed/updated → next release). |
| V5 | **`remaining_capacity`** never needs converting to dollars: in all 18 rows that have it, `max_spend_usd` is also set. 17 are `0/0` (hard stop) and 1 (case_01: $55, 12 units) is bound by the dollar cap. **Use `max_spend_usd`, treat capacity 0 as a hard stop.** | [VERIFIED: full dataset] |
| V6 | **Metric rounding:** Python `round(x, 2)`, i.e. **half-to-even** on exact ties (5.125 → 5.12, 4.625 → 4.62, 3.125 → 3.12). Half-up fails 10 rows. | [VERIFIED 270/270] |
| V7 | **Allocation rounding:** whole dollars; caps, limits and budgets are integers across the whole dataset, so floor and round agree. Use `floor` so a cap is never exceeded. | [VERIFIED: 0 fractional values in data] |
| V8 | **Primary formulas:** CPO = spend / outcomes (outcomes = 0 → `unavailable`). net_value = outcomes × (unit value − incentive) − spend (case_12: 19 × 26 − 58 = 436). max_confirmed_outcomes = outcome count. | [VERIFIED 270/270] (incentive term: [UNVERIFIED], no sample has one) |
| V9 | **net_value ranking is per dollar of spend**, not total. Ranking by total breaks case_12. With one unit value per case this gives the same order as CPO; it differs only when the value differs per ad (scored cases with per-ad contribution terms in the question). | [VERIFIED 37/37 vs 36/37] |
| V10 | `>=` and `<=` are inclusive: exactly at the limit passes. Compare the **unrounded** rate to the limit. | [VERIFIED] (case_25: 47/50 = 94% ≥ 94) |
| V11 | `decision_metrics_json` = exactly the delivered (ad, scope) pairs in **eligible** scopes: none from ineligible scopes, none missing. | [VERIFIED 270/270] |
| V12 | **Creative recs and proposed tests come together.** `creative_recommendations_json` is non-empty in exactly the same 7 samples that have a `proposed` comparison, and only when the question asks for an edit, test, sentence or opening (01, 30, 32, 33, 34, 636, 637). Video-segment data alone does **not** trigger one (17 samples have segment data; 14 of them have no rec). | [VERIFIED 37/37] |
| V13 | **An `analyzed` comparison appears exactly when the case's deliveries are in `ab_tests`** (01, 32 → `ab-test_*`). | [VERIFIED 2/2] |
| V14 | **evidence_refs citations:** always the `case_id` (37/37); every applicable ad limit (10/10); for **every** decision-metrics row, its outcome report (269/270) and latest secondary report (270/270); eligible scopes (67/68); funded deliveries (57/59). **Never** ineligible scopes (0/60). Ads only when their copy is discussed (10/52 funded ads). `ab-test_*` for analyzed tests, `video-segment_*` when a timestamp is cited. Pending reports are cited ("Expected May 11"); post-cutoff ones never. | [VERIFIED, counts shown] |

## 9. The 37 samples by question type

One main type per sample; flags in brackets show the twist the question adds.

| Type | Count | Cases |
|---|---|---|
| Plain allocation (with a twist) | **25** | 02 [ineligible source], 04 [pending tomorrow], 05 [per-$100 rate], 06 [definition: downloads vs forms], 07 [household vs line count], 08 [stress test +1 return], 10 [room left], 11 [volume leader fails floor, ≥], 13 [nothing fundable → $0], 14 [volume leader fails, ≥], 15 [eligible audience], 16 [ad-limit order], 18 [no-show → attendance], 19 [pending candidate], 20 [funnel share], 21 [pp cushion], 22 [install leader fails], 23 [cancellations], 24 [zero vs blank], 25 [exactly at floor, ≥], 26 [ad cap order], 28 [+1 substitution], 29 [out-of-scope leader, ≥], 31 [install chart vs workflows], 35 [dealer limits] |
| A/B review (completed test, plus a follow-up proposal) | **2** | 01, 32 |
| Test proposal (no completed test) | **4** | 30, 34 (budget $0), 636, 637 (both with per-arm prices) |
| Peer benchmark | **1** | 33 (Meesho → Flipkart, plus a proposal) |
| Creative / placement fit (no test) | **2** | 09 (reuse trade-in copy), 17 (copy names the other city) |
| net_value | **2** | 12, 27 |
| max_confirmed_outcomes | **1** | 03 |

**The scored 500 are not shaped like the samples:**

| Feature | Samples | Scored 500 |
|---|---|---|
| Deliveries in `ab_tests` | 2/37 (5%) | **96/500 (19%)** |
| Question mentions test/propose/experiment/arm | ~7/37 | 183/500 (keyword count, overcounts) |
| Mentions a peer brand or "competitor" | 1/37 | ~20/500 |
| Mentions opening/video/timestamp | ~3/37 | ~86/500 |
| Test prices/fees in the question | 2/37 | ~14/500 |
| (ad, scope) with several deliveries | 0 | 10 pairs |
| Delivery+event with several outcome reports | 0 | 167 |
| Ad/scope with several limits | 0 | 194 |

→ The rare paths need hand-built test cases before we trust them.

## 10. Still uncertain (no sample covers it)

U1–U11 and U13 are decided (section 11); U12 was withdrawn.

| # | Question | What the scored data shows | Proposed rule (needs your OK) |
|---|---|---|---|
| U1 | ~~Pooling~~ | **DECIDED → D-1 (section 11).** | |
| U2 | ~~Trap reports~~ | **DECIDED → D-2 (section 11).** | |
| U3 | ~~Randomized-pilot final outcome~~ | **Settled by D-2 (section 11).** | |
| U4 | ~~Funnel-stage definitions~~ | **Settled by D-2 (section 11).** | |
| U5 | ~~Hidden rules in the question~~ | **DECIDED → D-3 (section 11).** | |
| U6 | ~~`incentive_cost_usd`~~ | **DECIDED → D-4 (section 11).** | |
| U7 | ~~max_confirmed_outcomes ranking~~ | **DECIDED → D-5 (section 11). Still [UNVERIFIED]: only 1 sample.** | |
| U8 | ~~evidence_refs for delivery records~~ | **DECIDED → D-6 (section 11).** | |
| U9 | ~~Peer benchmark comparability~~ | **DECIDED → D-7 (section 11).** | |
| U10 | ~~Eligible scope with an empty `max_spend_usd`~~ | **DECIDED → D-8 (section 11).** | |
| U11 | ~~net_value option with net value ≤ 0~~ | **DECIDED → D-9 (section 11).** | |
| U13 | ~~Question-defined booking menu~~ | **DECIDED → D-11 (section 11).** | |
| U12 | ~~Secondary reports over different windows for one delivery~~ | **WITHDRAWN: miscount.** I grouped by delivery instead of by (delivery, metric). No delivery has two windows for the same metric; the 20 deliveries carry two *different* metrics, and the engine reads only the request's. Every selected secondary report (1,311 across samples and scored cases) covers its full window, so nothing in the data produces `partial_window`. See the note under D-9. | |

## 11. Decisions (made by the user, 2026-12-12)

### D-1 Pooling deliveries (was U1)
- **Rule:** add up spend, qualifying outcomes, and secondary numerators and denominators across several deliveries **only when they are the same arm of the same A/B test** (`ab_tests.comparison_id` + `arm_id`). We then compare a whole arm against a whole arm. Deliveries in different places (different scopes) are never pooled.
- **Why:** an arm is the unit the test randomised. Splitting it understates the arm; merging across scopes mixes markets with different caps and eligibility.
- **Coverage check:** all 10 scored multi-delivery (ad, scope) pairs map to exactly one arm (always `arm_02`, the treatment): case_58, 107, 161, 355, 412, 449, 457, 565, 638, 639. So the rule never leaves a pair ambiguous.
- **Output:** the pooled pair gets one `decision_metrics_json` entry built from the summed counts. The `comparisons_json` finding lists the pooled delivery IDs. Each delivery is cited in `evidence_refs_json`.

### D-2 Trustworthy outcome reports (was U2; also settles U3 and U4)
1. **Label once:** an LLM labels each distinct `measurement_definition` (166 in all, 56 on outcome-stage rows) **one time** into a closed set: `official` | `funnel` | `dashboard` | `placeholder`. The labels are saved to a file in the repo, versioned, and reviewed by the user. The run reads the file; it does not call the LLM again for this.
2. **Filter:** drop rows labelled `dashboard` (exports with duplicates), `placeholder`, or `funnel` (planning-deck numbers, clicks, sessions). An empty definition counts as `official`.
3. **Select:** among the remaining rows for the delivery and `success_event`, apply V3: latest `reported_on ≤ as_of`. A null count with `settles_on` means pending.
- **Why:** case_323 shows that latest-wins alone picks a dashboard export (27, with repeat households) over the signed reconciliation (13).
- **Effect on U3:** "Final attributed outcome for the randomized placement pilot" is labelled `official`, so latest-wins selects it.
- **Effect on U4:** funnel-stage definitions are never used for the primary metric.

### D-3 Hidden rules in the question (was U5)
- **Rule:** an LLM reads `question` (and the brief) and fills a **fixed, schema-validated form** of hidden rules. Examples: minimum outcomes before funding ("at least 9"), maximum bookings ("book only one block"), per-ad unit values ("$22 per unit for ad_09"), scopes excluded or prioritised, test prices and fees, the date a result is needed. Unknown fields stay `null`.
- **Code applies the form exactly.** The LLM never does money maths: every amount, rate, cap and ranking is computed by code.
- **Why:** these constraints exist only in free text, which code can't read. Keeping the arithmetic in code keeps it exact and testable.
- **Guardrails (implementation follows):** closed schema, reject unknown fields, validate values against the data (an `ad_id` must exist in the case), cache by input hash.

### D-4 Incentive cost (was U6)
- **Rule:** net_value = outcomes × (unit value − `incentive_cost_usd`) − spend. Incentive is subtracted **per outcome**. Empty = 0.
- **Status:** [UNVERIFIED] (no sample has an incentive; 10 scored rows do).

### D-5 max_confirmed_outcomes ranking (was U7)
- **Rule:** rank by **outcomes per dollar** (projected outcomes for the money), not raw outcome count, because the goal is the most outcomes for the budget. The greedy fill then stops a cheap option from being over-funded: scope caps and ad limits still bind.
- **Question-specific formula wins:** when the question gives its own projection (block quote, historical spend × outcomes, floor, one block), the extraction step (D-3) captures it and code applies it exactly.
- **Tie-break:** the user chose "lower cost per outcome". Note: outcomes per dollar is exactly 1 / CPO, so options that tie on it also tie on CPO. The engine therefore breaks remaining ties by **more confirmed outcomes**, then by scope and ad ID, so the order is deterministic.
- **Status:** [UNVERIFIED] (1 sample, with a single fundable option). Covered by a custom test case (`tests/test_engine.py::test_max_outcomes_ranks_by_outcomes_per_dollar`).

### D-6 Evidence citations (was U8)
- **Rule:** cite funded deliveries always; cite other deliveries only when a claim relies on them. The rest of V14 stands (case, eligible scopes, applicable ad limits, the outcome and secondary report behind every metric row).

### D-7 Peer comparability (was U9)
- **Rule:** the LLM fills a fixed form for each peer benchmark: `same_goal`, `same_audience`, `same_measurement_window`, each yes/no with a reason. A peer result is used as a benchmark only if all three are yes.
- **Code enforces:** peer ads (`ad_source = 'peer'`) are **never funded**, whatever the form says.

### D-8 Blank scope cap (was U10)
- **Rule:** an eligible scope with an empty `max_spend_usd` has **no scope-level cap**. The budget (and any ad limit) still limits it.
- **Why:** 47 scored cases have only uncapped eligible scopes and ask questions like "Which creative earns the next $145"; reading blank as $0 would fund nothing.
- **Status:** accepted by the user; [UNVERIFIED] by samples (none has a blank cap). Test: `test_uncapped_eligible_scope_takes_the_budget`.

### D-9 Non-positive net value (was U11)
- **Rule:** never fund a net_value option whose net value is ≤ 0: it loses money.
- **Status:** accepted by the user; [UNVERIFIED] by samples. Test: `test_net_value_ranks_per_dollar_and_blocks_losses`.

**Note from the U12 review (proposed, needs the user's OK).** The audit-share cases show two places where the question
text overrides how secondary reports are read. Both belong in the D-3 hidden-rules form:
1. **Report rule override** (case_189: "Use its latest published snapshot even if reconciliation is pending"). V3 would
   take the pending row dated 11-12 (pending, not fundable); the question asks for the latest row with a value
   (85/98 on 11-09, 86.7% ≥ 82%). Proposed field `secondary_report_rule`: `latest` (default) | `latest_with_value`.
2. **Extra metric checks** (case_382, case_429: "Spend only if both safety checks pass"). The delivery's second metric
   (`live_mode_misrouting_rate`) must also pass. Proposed field `extra_metric_checks`: list of
   `{metric, operator, limit}`. Today both cases are clean (0 misroutes), so no allocation changes yet.

### D-10 Report-rule override and extra metric checks (user, 2026-12-12)
- **`secondary_report_rule`**: `latest` (default) | `latest_with_value`. With `latest_with_value`, if the latest
  secondary row on or before as_of is pending, the latest row that has a value is used instead. The metric row
  is marked `"basis": "pre_reconciliation_snapshot"` with a `basis_note` ("Latest published snapshot used per the
  client's instruction; the reconciled report is still pending (settles …)"), status `confirmed`, and both rows
  are cited. Applies to the request's secondary metric only. (1 scored case: case_189.)
- **`extra_metric_checks`**: list of `{metric, operator, limit}`. All must pass; pending or missing counts as
  not passing. Results appear in the metric row under `extra_checks` and their reports are cited. (2 scored
  cases: case_382, case_429.)
- Tests: `test_latest_with_value_uses_the_published_snapshot_and_marks_it`,
  `test_extra_metric_check_pending_counts_as_failing`.

### D-3 as built: hidden-rules extraction (2026-12-12)
- **Form fields:** `asks_for` (allocation, ab_review, test_proposal, creative_recommendation, peer_benchmark,
  placement_fit, what_if_calculation), `unit_values` (ad, value, effective_on), `min_confirmed_outcomes`,
  `max_bookings`, `whole_blocks_only`, `projection_rounding`, `secondary_report_rule`, `extra_metric_checks`,
  `test_terms` (media per arm, arm count, one-time fees, result date, test scope), `supporting_quotes`.
- **Model:** gemini-4-hydrogen, LOW thinking, temperature 0, JSON schema output. Prompt:
  `campaign_planner/prompts/extract_rules.md`.
- **Validation:** every ad, scope and metric must exist in the case; the request's own metric may not be
  repeated as an extra check; dates must parse; every supporting quote must appear verbatim in the question.
  Up to 2 repair attempts with the errors, then an empty form, flagged.
- **Caching:** disk cache keyed by model, effort, prompts and schema (`code/.cache/llm/`); the validated forms
  are saved to `campaign_planner/resources/hidden_rules.json`, which the pipeline reads.
- **Result on 537 requests:** 536 valid first time, 1 repaired, 0 failed. Regex cross-check agrees 100/100.
  Applied to the samples: still 37/37 allocations, 270/270 metric rows. Changes 10 of 500 scored allocations.
  Cost $3.87. Summary: `code/evaluation/results/hidden_rules_summary.md`.
- **Signed limit notes:** 10 net_value cases carry the per-order contribution only in the ad-limit note
  ("Contribution is $9.20 per qualifying order… before the per-order incentive"). A one-time read of the 263
  distinct notes (`scripts/read_limit_terms.py`, regex cross-check 29/29 contributions, 39/39 indivisible flags)
  stores contribution and indivisible-booking facts. Unit value order: question (per ad) > signed note in force
  (if approved for the current booking) > request `outcome_value_usd`. An indivisible booking is the full quote
  or nothing; its projected outcomes and projected net value follow the question's formula, and D-9 applies to
  the projected net value.

### Gate (as built)
- Allocations must equal the engine plan; rejections never reveal the correct numbers.
- Citations must exist, belong to the case or its peer benchmarks, and be visible by as_of.
- Analyzed comparisons must be completed tests of this case with real arm IDs and a finding; proposed ones have
  `comparison_id` null and a `decision_rule`.
- Completeness from `asks_for`: a test → a proposed comparison **and** a creative recommendation (V12, 37/37);
  a completed-test question → an analyzed comparison (only if the case has a visible test); peer → a
  peer_comparability entry. On the samples, `asks_for` test_proposal matches gold 7/7 with no false positives.
- Test-cost fields are filled by code (`estimate_test`), matching the two worked samples (50/60/true,
  50/30/false). Max 2 rejections, then the engine row with a fallback flag.

### D-11 Booking menus (was U13; user, 2026-12-12)
- **Form:** `booking_menu` in the hidden-rules form: options (name, lines of ad/scope/spend/projected outcomes/
  projected secondary counts), `exclusive_groups` (options that overlap), `limit_applies_to`
  (`combined` | `each_option` | `each_line`). Validation: every line is a delivered ad/scope pair of the case,
  names unique, groups name real options, numerator ≤ denominator.
- **Solver (general, not case-specific):** `engine.solve_menu` enumerates every combination of options (up to
  12 options), drops combinations that break exclusivity, the budget, scope caps, ad limits in force, or the
  secondary limit on the projected counts (combined, per option or per line), and picks the most projected
  outcomes (lowest projected CPO / highest projected net value for those objectives); ties: lower spend, fewer
  options, names. Historical secondary results do not block menu lines (the question says the limit applies to
  the projected counts); structural blockers (ineligible, peer, $0 caps) still do. Every combination's verdict is
  kept for the explanation (`propose_allocation` returns it).
- **Result:** case_293 and case_442 book both standalone options, $60 + $60, 20 projected orders, combined
  uninstalls 4/40 = 10% (passes ≤ 10%). Samples unchanged (37/37). Tests:
  `test_booking_menu_applies_the_limit_to_combined_counts`, `test_booking_menu_falls_back_to_the_next_best_feasible_combination`.

### D-12 Agent setup for the full run, test-price guard, quoted references, escalation (user, 2026-12-12)
(The user asked for this to be recorded as D-11; D-11 was already used for booking menus, so it is D-12.)
- **Setup E:** Flash-Lite (`gemini-3.5-flash-lite`) low thinking on the easy route, medium on the hard route (A/B
  review, test proposal, peer, creative or placement fit). Setup B was judged too expensive. `gemini-4-neon` is
  never called (`models.BLOCKED_MODELS`); it is kept only to report the earlier trial.
- **Escalation:** if the gate rejects a Flash-Lite plan twice, the case is rerun once, from a fresh conversation
  and gate, on Hydrogen low (`escalate` node in the graph). The first attempt stays in the trace (`attempts`,
  an `escalate` event, `escalated`, `final_model`). If Hydrogen also fails 3 times, the engine row is used.
- **Test-price guard (gate):** test cost fields (`estimated_cost_usd`, `available_for_test_usd`, `fits_budget`,
  `fits_deadline`) only ever come from `estimate_test`, and only when the price is sourced. If no test price is
  sourced, any price, cost or budget-fit claim in a proposed test is rejected and no cost fields are attached.
  With a sourced price, every dollar figure in a cost claim must be one of `estimate_test`'s numbers.
  - *Decided (user):* "given" = stated in the question **or** written in a signed ad-limit note of the case visible
    at `as_of` (case_50: "media floor is $22 for each arm… setup is $6"). A question-only reading would reject
    case_50's correct, data-backed test cost.
- **Prompt rule:** never state a price, cost, count or percentage that did not come from a tool result; creative
  `reference` must quote the exact on-screen text, image detail or copy line from `inspect_creative`, plus the
  window from `get_video_segments` for video.
- **Gate:** a creative recommendation needs a non-empty `reference` (schema minimum 3 characters).
- **Quote check (gate, user decision, tolerant):** lowercase, straight quotes, collapsed whitespace; the quoted
  text (or the whole reference if nothing is quoted, timestamps removed) is split on "/" or "…", and every piece
  must appear in the ad copy/CTA of the case's or its peers' ads, or in a creative description the agent read
  with `inspect_creative` in this run. A reference that quotes no text (only timestamps) is rejected.
- **One-ad test check (gate):** a proposed test's arms may not name two different existing ads. Checked first
  against the gold samples: all 7 gold proposed tests compare the current version of one ad with one changed
  version of the same ad (same ad ID in both arms, or none), so the check matches the expected answers.
- **Check run (5 cases: case_01, case_34, case_412, case_68, case_50):** 5/5 accepted, 0 fallbacks; 4 first try
  on Flash-Lite, case_412 escalated to Hydrogen after two rejections and was accepted first try. Cost $0.146
  ($0.100 Flash-Lite, $0.046 Hydrogen). Projected full 500 run about $8.8.
- **Creative target (gate, user decision):** a creative recommendation must target a funded ad or the ad named in
  the proposed test's arms; when the plan funds nothing, any ad delivered in an eligible scope; `null` (a brand-new
  creative) stays allowed. Message: "must target a funded ad or the ad in your proposed test (…); you targeted Y".
  - *Why not a stricter rule:* of the 6 gold cases whose creative targets a funded ad, 4 fund a single ad (no
    choice). In the 2 with a choice (case_01, case_30) gold picks the larger allocation, but case_01 is equally
    explained by the question (an opening-shot test, and ad_13 is the only video); "weakest creative metric" fails
    (gold picks the higher-CTR ad in both), no question names an ad ID, and both case_01 ads are in its analyzed
    test. The problem statement gives no reason to prefer the largest allocation, so no such rule was fitted.
  - *Calibration:* holds for all 7 gold recommendations, including case_34 ($0 budget: nothing funded, ad_13 under
    review). Tests: `test_creative_target_rule_holds_for_every_gold_recommendation`,
    `test_gate_rejects_creative_on_an_unfunded_ad`.
- **Full-run fixes (user, 2026-12-12):** tool exceptions are returned to the model as errors (`calc` refuses a
  zero denominator); reaching the 10-turn cap on Flash-Lite escalates like two gate rejections. Re-run: 0
  fallbacks, 12 escalations (all accepted).
- **Tests:** `test_reference_quotes_must_exist_tolerantly`, `test_proposed_test_must_change_one_ad`,
  `test_gate_rejects_unsourced_test_price`, `test_gate_requires_a_creative_reference`,
  `test_escalates_once_to_hydrogen_after_two_rejections`, `test_escalation_happens_once_then_falls_back`.

### D-13 The agent decides the order, code counts the dollars (user, 2026-12-12)
- **Why:** `propose_allocation` handed the agent the engine's final plan, so the 100% allocation agreement in the
  full run only proved copying (500/500 called it before the first submission; 0 of 93 first rejections were about
  allocations). The user's principle: the AI decides, code counts.
- **Tools:** `propose_allocation` removed. No tool returns final amounts or the engine's rank order:
  `get_option_metrics` gives evidence only (metrics, `fundable`, `blockers`, projections, `option_id`);
  `estimate_test` uses the money left by the agent's own `fill_budget` (it previously used the engine's leftover).
- **New tool `fill_budget(order=[option_id, …])`:** code applies budget, scope caps, ad limits, whole-dollar
  flooring, max bookings and whole blocks to the agent's order (`engine.fill_in_order`, the same routine the engine
  uses with its own order) and returns the dollars and what was not funded and why. For a question-defined booking
  menu, `fill_budget(menu_items=[…])`: the agent picks the items, code checks and prices them
  (`engine.price_menu_items`).
- **Gate:** still requires the submitted allocation to equal the engine's plan. On a mismatch it names the reason,
  never the correct order or amounts: a blocked option ("option X is blocked: secondary_fails_limit"), an order that
  contradicts the objective's metric ("X is ranked above Y but has a worse cost per outcome (3.4 vs 3.11)"), a
  better fundable option left out, amounts not from `fill_budget`, or a menu choice that is not the best feasible
  combination. An accepted plan writes the agent's own (verified) allocation.
- **Prompt:** no "copy" instruction; the agent ranks fundable options by the objective (ties: more confirmed
  outcomes, then lower scope and ad numbers) and calls `fill_budget`.
- **Also in this change:** gate messages no longer mention `propose_allocation`; rationale limit 600 characters in
  both the prompt and the gate; `langgraph`/`langchain-core` pinned; `--data-dir` reaches the creative reader.
- **Acceptance, set before running:** on the 47 trial cases ≥ 75% first pass, 0 fallbacks, 37/37 sample
  allocations, cost under $1; then the full 500 with a $12 stop.

### D-14 Citations must have been retrieved (2026-12-13)
- **Gate:** an evidence ref must cite a record ID that a tool returned in this case (`CaseTools.retrieved_ids`,
  every record ID found in a tool result). A real record of the case that no tool returned is rejected: "is a real
  record but no tool returned it in this case". Existence, case membership and the cutoff are still checked.
- **Measured before the change:** replaying the final run's tool calls (no API), 0 of the 2,133 agent-submitted
  evidence refs cite an unretrieved record, so no final row changes. Test:
  `test_citation_must_have_been_retrieved_by_a_tool`.

## 12. Implementation map (engine v1, 2026-12-12)

The production engine (`code/campaign_planner/engine.py`) reproduces the samples: **allocations 37/37,
unallocated 37/37, decision-metric rows 270/270 (every field)**. Check it with
`.venv/bin/python code/evaluation/main.py`. It also plans all 500 scored cases with 0 errors and 0
contract violations (engine-only rows).

| Rule | Where |
|---|---|
| V3 latest report on or before as_of; pending stays pending | `engine.select_outcome_report`, `engine.select_secondary_report` |
| D-2 drop funnel/dashboard/placeholder outcome rows | `engine.TRUSTED_DEFINITION_LABELS`, labels in `resources/definition_labels.json` (from `scripts/label_definitions.py`) |
| V4 ad limit in force | `engine.select_ad_limit` |
| D-1 pool same-arm deliveries | `engine._pooling_groups` |
| V6/V8/V9/D-4/D-5 metric values and ranking values | `engine.compute_primary` |
| V10 exact, inclusive limit check | `engine.compute_secondary` |
| V2/A1/U10/U11 fundability | `engine._blockers` |
| V1/V7 global greedy fill, whole dollars | `engine.allocate`, `engine._rank_key` |
| V11/V14/D-6 output shapes and citations | `output.decision_metrics_json`, `output.evidence_refs_json` |
| Contract checks (evaluator verdicts, later the gate) | `validation.parse_row`, `validation.check_row` |
| Rule tests on synthetic cases (incl. D-5 custom case, D-10) | `code/tests/test_engine.py` (15 tests) |
| D-3 extraction, validation, repair, cross-check | `hidden_rules.py`, `scripts/extract_rules.py` |
| Signed limit-note facts | `limit_terms.py`, `scripts/read_limit_terms.py`, `engine.unit_value_for`, `engine._projection` |
| Agent tools (13, read-only, case-scoped, cutoff-enforced) | `tools.py` |
| submit_plan gate | `gate.py`; tests in `code/tests/test_tools_gate.py` (11 tests) |
| D-11 booking menu | `engine.solve_menu`, `engine._menu_verdict`, `hidden_rules.BookingMenuIn` |
| Agent loop (LangGraph) | `agent.py` (graph, routing, caps, traces), `prompts/agent_system.md`, `scripts/run_agent.py`; tests `code/tests/test_agent_loop.py` (3, scripted fake model) |
| Creative reader (images, clipped video windows) | `media.py` |

Closed gap: the 16 net_value cases without a request value now get their unit values from the question (6) or the
signed limit notes (10). Open gap: U13 (2 booking-menu cases).
