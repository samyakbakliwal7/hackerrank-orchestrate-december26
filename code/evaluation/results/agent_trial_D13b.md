# Agent run

Cases 47 · wall time 64s

| Result | Cases |
|---|---|
| Accepted on the first submission | 30 (63.8%) |
| Accepted after a gate rejection (same model) | 13 |
| Escalated to the backup model (accepted there) | 4 (4) |
| Fallback to the engine row (errors) | 0 (0) |
| Mean model turns / tool calls | 4.8 / 6.3 |

| Model | Input | of which cached | Output | Thinking |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 1,777,529 | 865,362 | 34,663 | 60,106 |
| gemini-4-hydrogen | 81,045 | 37,788 | 2,072 | 2,232 |

Agent-turn cost $0.87 · $0.0185 per case (creative descriptions are in the usage ledger)

| Case | Route | Outcome | First try | Escalated | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|---|
| case_01 | hard | accepted | False | False | 8 | 9 | rationale is 611 characters; keep it under 600 |
| case_02 | easy | accepted | True | False | 3 | 4 |  |
| case_03 | easy | accepted | True | False | 6 | 7 |  |
| case_04 | easy | accepted | False | False | 6 | 6 | ad_13@scope_69 is funded but ad_16@scope_69, which is fundable, has a better cost per outcome (6.2 vs 3.94) |
| case_05 | easy | accepted | True | False | 6 | 8 |  |
| case_06 | easy | accepted | False | False | 6 | 8 | citation 'option-metrics' does not exist |
| case_07 | easy | accepted | True | False | 6 | 7 |  |
| case_08 | easy | accepted | False | False | 9 | 10 | contract: CITATION: secondary-report_133 is dated 2026-05-08, after the 2026-05-07 cutoff |
| case_09 | easy | accepted | False | True | 3 | 5 | ad_38@scope_90 is funded but ad_40@scope_90, which is fundable, has a better cost per outcome (4.46 vs 4.29); ad_38@scope_90 is funded but ad_40@scope |
| case_10 | easy | accepted | False | True | 3 | 4 | ad_41@scope_36 is ranked above ad_41@scope_42 but has a worse cost per outcome (4.92 vs 4.57); citation 'ad_41@scope_36' does not exist; citation 'ad_ |
| case_11 | easy | accepted | True | False | 3 | 5 |  |
| case_12 | easy | accepted | False | True | 3 | 3 | ad_53@scope_46 is ranked above ad_53@scope_101 but has a worse net value per dollar of spend (4.699 vs 5.393) |
| case_13 | easy | accepted | True | False | 4 | 4 |  |
| case_14 | easy | accepted | True | False | 3 | 4 |  |
| case_15 | easy | accepted | True | False | 3 | 4 |  |
| case_16 | easy | accepted | True | False | 3 | 4 |  |
| case_17 | hard | accepted | False | False | 6 | 9 | citation 'ad_73@scope_114' does not exist; citation 'ad_71@scope_63' does not exist |
| case_18 | easy | accepted | True | False | 3 | 4 |  |
| case_19 | easy | accepted | True | False | 4 | 6 |  |
| case_20 | easy | accepted | True | False | 6 | 9 |  |
| case_21 | easy | accepted | True | False | 4 | 5 |  |
| case_22 | easy | accepted | False | False | 6 | 6 | ad_99@scope_109 is funded but ad_100@scope_109, which is fundable, has a better cost per outcome (4.35 vs 4.33) |
| case_23 | easy | accepted | True | False | 5 | 5 |  |
| case_24 | easy | accepted | True | False | 3 | 4 |  |
| case_25 | easy | accepted | False | False | 8 | 8 | ad_113@scope_94 is fundable but your plan funds nothing |
| case_26 | easy | accepted | True | False | 4 | 5 |  |
| case_27 | easy | accepted | True | False | 5 | 5 |  |
| case_28 | easy | accepted | True | False | 5 | 6 |  |
| case_29 | easy | accepted | True | False | 5 | 6 |  |
| case_30 | hard | accepted | False | False | 5 | 9 | the proposed test compares different ads (ad_135, ad_136): test one change to one ad (its current version against the changed version), holding everyt |
| case_31 | hard | accepted | False | True | 3 | 5 | schema: ('evidence_refs', 3, 'source_id'): Field required |
| case_32 | hard | accepted | True | False | 4 | 7 |  |
| case_33 | hard | accepted | True | False | 6 | 7 |  |
| case_34 | hard | accepted | False | False | 5 | 8 | schema: ('comparisons', 0): Input should be a valid dictionary or instance of ComparisonIn |
| case_35 | easy | accepted | True | False | 5 | 8 |  |
| case_636 | hard | accepted | False | False | 6 | 8 | citation 'ad_139@scope_327' does not exist; citation 'ad_142@scope_327' does not exist |
| case_637 | hard | accepted | False | False | 8 | 11 | the proposed test compares different ads (ad_139, ad_142): test one change to one ad (its current version against the changed version), holding everyt |
| case_63 | easy | accepted | True | False | 3 | 3 |  |
| case_59 | easy | accepted | True | False | 3 | 4 |  |
| case_189 | easy | accepted | True | False | 3 | 3 |  |
| case_382 | easy | accepted | True | False | 3 | 3 |  |
| case_293 | easy | accepted | False | False | 7 | 7 | the booking-menu items you funded are not the best feasible combination for the objective: price each combination with fill_budget(menu_items=...) and |
| case_412 | hard | accepted | True | False | 5 | 8 |  |
| case_323 | easy | accepted | False | False | 6 | 7 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_91 | hard | accepted | True | False | 6 | 9 |  |
| case_68 | hard | accepted | True | False | 5 | 10 |  |
| case_50 | hard | accepted | True | False | 5 | 8 |  |
