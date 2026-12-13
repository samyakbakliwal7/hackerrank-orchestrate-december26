# Usage report

Final full-dataset run that produced `output.csv`: `python code/main.py` (setup E: {'easy': ('gemini-3.5-flash-lite', 'MEDIUM'), 'hard': ('gemini-3.5-flash-lite', 'MEDIUM'), 'escalate': ('gemini-4-hydrogen', 'LOW')}), 500 requests, traces `evaluation/traces/full_E_D13/`, ledger `evaluation/usage/agent_full_E_D13_calls.jsonl`.

**Exact vs estimated.** Call counts and token counts are exact: they are the `usage_metadata` the API returned for each live call (cache hits make no call and are not counted). Costs are **estimates**: token counts times the per-1M prices in `models.PRICES_PER_M` (supplied by the user, 2026-12-12), with thinking tokens billed at the output rate and context-cached input at the cache-read price where one was supplied; Flash-Lite has no supplied cache price, so its cached input is billed at the full input price (an upper bound).

## Final run: agent turns (from each trace's usage_by_model)

| Model | Calls | Input tokens | of which cached | Output tokens | Thinking tokens | Cost (estimated) |
|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | 2,501 | 15,802,412 | 7,639,707 | 395,745 | 1,103,516 | $8.49 |
| gemini-4-hydrogen | 41 | 237,358 | 100,286 | 13,341 | 11,612 | $0.40 |

## Final run: creative descriptions (images and video windows, same run)

| Model | Calls | Input tokens | of which cached | Output tokens | Thinking tokens | Cost (estimated) |
|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite / gemini-4-hydrogen | 21 | 17,216 | 0 | 4,474 | 3,669 | $0.07 |

578 further description requests in this run were served from the disk cache filled by earlier runs of the same setup (same model, effort, file and window), so they made no call and cost nothing here; their original cost sits in the development rows below. A run on a clean cache would add at most 578 description calls (fewer, since cases share creatives) at about $0.0031 each.

## Final run totals

| | Value |
|---|---|
| Model calls | 2,563 |
| Tokens (input + output + thinking) | 17,589,343 |
| Average tokens per request | 35,179 |
| Estimated cost | $8.95 |
| Estimated cost per request | $0.0179 |

## One-time preprocessing (reused by every run, saved in `campaign_planner/resources/`)

| Job | Model | Calls | Input | Output | Thinking | Cost (estimated) |
|---|---|---|---|---|---|---|
| Hidden-rules extraction, 537 requests (two full passes: before and after booking_menu was added) | gemini-4-hydrogen | 1,076 | 2,612,551 | 137,884 | 474,188 | $8.44 |
| Report-definition trust labels (166) | gemini-decision-1 | 4 | 30,755 | 0 | 0 | $0.00 |
| Ad-limit note facts (263) | gemini-4-hydrogen | 11 | 22,702 | 19,650 | 6,995 | $0.23 |

Producing `output.csv` from scratch: $13.41 estimated (one extraction pass + labels + notes + the final run); the second extraction pass was development.

## Development and evaluation spend (not part of producing output.csv)

| Run | Live calls | Cost (estimated) |
|---|---|---|
| full_E | 2,436 | $7.08 |
| setup_B | 159 | $1.62 |
| setup_C | 199 | $0.49 |
| setup_D | 192 | $1.21 |
| setup_E_check2 | 66 | $0.37 |
| setup_E_check3 | 36 | $0.12 |
| setup_E_check | 46 | $0.15 |
| smoke | 5 | $0.15 |
| stress_E | 563 | $1.87 |
| trial_D13 | 230 | $0.75 |
| trial_D13b | 252 | $0.87 |
| trial_D13c1 | 258 | $0.99 |
| trial_D13c2 | 249 | $0.93 |
| trial | 147 | $2.26 |

Total development and evaluation spend (these runs plus model checks): about $18.88. `gemini-4-neon` was used only in the early trial (setup A) and is now blocked in code.

