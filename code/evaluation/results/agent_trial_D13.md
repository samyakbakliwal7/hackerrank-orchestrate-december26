# Agent run

Cases 47 · wall time 57s

| Result | Cases |
|---|---|
| Accepted on the first submission | 35 (74.5%) |
| Accepted after a gate rejection (same model) | 8 |
| Escalated to the backup model (accepted there) | 4 (4) |
| Fallback to the engine row (errors) | 0 (0) |
| Mean model turns / tool calls | 4.3 / 6.4 |

| Model | Input | of which cached | Output | Thinking |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 1,500,156 | 670,304 | 30,952 | 48,958 |
| gemini-4-hydrogen | 79,299 | 36,947 | 2,026 | 2,403 |

Agent-turn cost $0.75 · $0.0159 per case (creative descriptions are in the usage ledger)

| Case | Route | Outcome | First try | Escalated | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|---|
| case_01 | hard | accepted | True | False | 5 | 11 |  |
| case_02 | easy | accepted | True | False | 3 | 4 |  |
| case_03 | easy | accepted | False | False | 8 | 10 | schema: ('evidence_refs', 0, 'source_id'): Field required; schema: ('evidence_refs', 1, 'source_id'): Field required |
| case_04 | easy | accepted | False | False | 5 | 5 | schema: ('evidence_refs', 0, 'source_id'): Field required; schema: ('evidence_refs', 1, 'source_id'): Field required; schema: ('evidence_refs', 2, 'so |
| case_05 | easy | accepted | True | False | 4 | 5 |  |
| case_06 | easy | accepted | True | False | 3 | 4 |  |
| case_07 | easy | accepted | True | False | 4 | 5 |  |
| case_08 | easy | accepted | False | True | 3 | 4 | contract: CITATION: secondary-report_133 is dated 2026-05-08, after the 2026-05-07 cutoff |
| case_09 | easy | accepted | False | True | 3 | 6 | schema: ('evidence_refs', 0, 'source_id'): Field required; schema: ('evidence_refs', 1, 'source_id'): Field required |
| case_10 | easy | accepted | True | False | 3 | 4 |  |
| case_11 | easy | accepted | True | False | 3 | 5 |  |
| case_12 | easy | accepted | True | False | 6 | 12 |  |
| case_13 | easy | accepted | True | False | 4 | 5 |  |
| case_14 | easy | accepted | True | False | 3 | 4 |  |
| case_15 | easy | accepted | True | False | 3 | 4 |  |
| case_16 | easy | accepted | True | False | 4 | 4 |  |
| case_17 | hard | accepted | True | False | 5 | 12 |  |
| case_18 | easy | accepted | True | False | 4 | 6 |  |
| case_19 | easy | accepted | True | False | 4 | 5 |  |
| case_20 | easy | accepted | True | False | 3 | 4 |  |
| case_21 | easy | accepted | True | False | 4 | 10 |  |
| case_22 | easy | accepted | False | False | 6 | 6 | ad_99@scope_109 is funded but ad_100@scope_109, which is fundable, has a better cost per outcome (4.35 vs 4.33) |
| case_23 | easy | accepted | True | False | 3 | 4 |  |
| case_24 | easy | accepted | True | False | 5 | 6 |  |
| case_25 | easy | accepted | True | False | 3 | 5 |  |
| case_26 | easy | accepted | True | False | 5 | 5 |  |
| case_27 | easy | accepted | True | False | 6 | 9 |  |
| case_28 | easy | accepted | True | False | 4 | 6 |  |
| case_29 | easy | accepted | True | False | 4 | 5 |  |
| case_30 | hard | accepted | False | False | 5 | 9 | the proposed test compares different ads (ad_136, ad_137): test one change to one ad (its current version against the changed version), holding everyt |
| case_31 | hard | accepted | False | True | 3 | 7 | ad_139@scope_61 is ranked above ad_139@scope_82 but has a worse cost per outcome (3.75 vs 3.06); analyzed comparison None is not a completed test of t |
| case_32 | hard | accepted | True | False | 5 | 7 |  |
| case_33 | hard | accepted | True | False | 4 | 7 |  |
| case_34 | hard | accepted | False | False | 6 | 8 | citation 'ad_13@scope_125' does not exist |
| case_35 | easy | accepted | True | False | 5 | 8 |  |
| case_636 | hard | accepted | True | False | 6 | 8 |  |
| case_637 | hard | accepted | True | False | 6 | 9 |  |
| case_63 | easy | accepted | True | False | 3 | 4 |  |
| case_59 | easy | accepted | True | False | 3 | 4 |  |
| case_189 | easy | accepted | True | False | 4 | 6 |  |
| case_382 | easy | accepted | True | False | 3 | 4 |  |
| case_293 | easy | accepted | False | True | 3 | 3 | the booking-menu items you funded are not the best feasible combination for the objective: price each combination with fill_budget(menu_items=...) and |
| case_412 | hard | accepted | False | False | 6 | 14 | the question asks for a test: add a proposed comparison |
| case_323 | easy | accepted | True | False | 5 | 6 |  |
| case_91 | hard | accepted | False | False | 5 | 8 | the proposed test compares different ads (ad_58, ad_61): test one change to one ad (its current version against the changed version), holding everythi |
| case_68 | hard | accepted | True | False | 5 | 8 |  |
| case_50 | hard | accepted | False | False | 6 | 7 | citation 'ad_limit_10' does not exist |
