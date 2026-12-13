# Agent run

Cases 47 · wall time 83s

| Result | Cases |
|---|---|
| Accepted on the first submission | 44 (93.6%) |
| Accepted after a gate rejection (same model) | 3 |
| Escalated to the backup model (accepted there) | 0 (0) |
| Fallback to the engine row (errors) | 0 (0) |
| Mean model turns / tool calls | 4.9 / 7.7 |

| Model | Input | of which cached | Output | Thinking |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 1,782,285 | 974,069 | 31,357 | 120,319 |

Agent-turn cost $0.91 · $0.0194 per case (creative descriptions are in the usage ledger)

| Case | Route | Outcome | First try | Escalated | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|---|
| case_01 | hard | accepted | False | False | 5 | 10 | arms ['delivery_01', 'delivery_02'] are not arm IDs of ab-test_01 |
| case_02 | easy | accepted | True | False | 4 | 5 |  |
| case_03 | easy | accepted | True | False | 7 | 10 |  |
| case_04 | easy | accepted | True | False | 5 | 9 |  |
| case_05 | easy | accepted | True | False | 5 | 8 |  |
| case_06 | easy | accepted | True | False | 4 | 10 |  |
| case_07 | easy | accepted | True | False | 5 | 7 |  |
| case_08 | easy | accepted | True | False | 4 | 5 |  |
| case_09 | easy | accepted | True | False | 4 | 8 |  |
| case_10 | easy | accepted | True | False | 7 | 12 |  |
| case_11 | easy | accepted | True | False | 5 | 5 |  |
| case_12 | easy | accepted | True | False | 4 | 8 |  |
| case_13 | easy | accepted | True | False | 3 | 4 |  |
| case_14 | easy | accepted | True | False | 3 | 4 |  |
| case_15 | easy | accepted | True | False | 3 | 4 |  |
| case_16 | easy | accepted | True | False | 3 | 4 |  |
| case_17 | hard | accepted | True | False | 5 | 10 |  |
| case_18 | easy | accepted | True | False | 6 | 10 |  |
| case_19 | easy | accepted | True | False | 5 | 6 |  |
| case_20 | easy | accepted | True | False | 5 | 8 |  |
| case_21 | easy | accepted | True | False | 4 | 6 |  |
| case_22 | easy | accepted | True | False | 4 | 12 |  |
| case_23 | easy | accepted | True | False | 3 | 4 |  |
| case_24 | easy | accepted | True | False | 3 | 4 |  |
| case_25 | easy | accepted | True | False | 5 | 6 |  |
| case_26 | easy | accepted | True | False | 3 | 4 |  |
| case_27 | easy | accepted | True | False | 9 | 11 |  |
| case_28 | easy | accepted | True | False | 5 | 8 |  |
| case_29 | easy | accepted | True | False | 4 | 5 |  |
| case_30 | hard | accepted | False | False | 5 | 9 | the proposed test compares different ads (ad_136, ad_137): test one change to one ad (its current version against the changed version), holding everyt |
| case_31 | hard | accepted | True | False | 3 | 5 |  |
| case_32 | hard | accepted | True | False | 7 | 12 |  |
| case_33 | hard | accepted | True | False | 6 | 8 |  |
| case_34 | hard | accepted | True | False | 7 | 11 |  |
| case_35 | easy | accepted | True | False | 5 | 9 |  |
| case_636 | hard | accepted | True | False | 5 | 7 |  |
| case_637 | hard | accepted | True | False | 8 | 14 |  |
| case_63 | easy | accepted | True | False | 3 | 3 |  |
| case_59 | easy | accepted | True | False | 6 | 9 |  |
| case_189 | easy | accepted | True | False | 5 | 8 |  |
| case_382 | easy | accepted | True | False | 4 | 4 |  |
| case_293 | easy | accepted | False | False | 8 | 12 | the booking-menu items you funded are not the best feasible combination for the objective: price each combination with fill_budget(menu_items=...) and |
| case_412 | hard | accepted | True | False | 6 | 11 |  |
| case_323 | easy | accepted | True | False | 5 | 8 |  |
| case_91 | hard | accepted | True | False | 6 | 9 |  |
| case_68 | hard | accepted | True | False | 4 | 8 |  |
| case_50 | hard | accepted | True | False | 6 | 10 |  |
