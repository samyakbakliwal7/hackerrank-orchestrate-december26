# Agent run

Cases 47 · wall time 99s

| Result | Cases |
|---|---|
| Accepted on the first submission | 41 (87.2%) |
| Accepted after a gate rejection (same model) | 5 |
| Escalated to the backup model (accepted there) | 1 (1) |
| Fallback to the engine row (errors) | 0 (0) |
| Mean model turns / tool calls | 4.9 / 7.3 |

| Model | Input | of which cached | Output | Thinking |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 1,806,102 | 884,613 | 33,128 | 117,847 |
| gemini-4-hydrogen | 27,774 | 13,564 | 893 | 1,691 |

Agent-turn cost $0.96 · $0.0204 per case (creative descriptions are in the usage ledger)

| Case | Route | Outcome | First try | Escalated | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|---|
| case_01 | hard | accepted | False | False | 10 | 13 | arms ['delivery_01', 'delivery_02'] are not arm IDs of ab-test_01 |
| case_02 | easy | accepted | True | False | 5 | 6 |  |
| case_03 | easy | accepted | True | False | 5 | 7 |  |
| case_04 | easy | accepted | True | False | 6 | 9 |  |
| case_05 | easy | accepted | True | False | 4 | 6 |  |
| case_06 | easy | accepted | True | False | 5 | 10 |  |
| case_07 | easy | accepted | True | False | 4 | 5 |  |
| case_08 | easy | accepted | True | False | 5 | 6 |  |
| case_09 | easy | accepted | True | False | 3 | 6 |  |
| case_10 | easy | accepted | True | False | 5 | 5 |  |
| case_11 | easy | accepted | True | False | 4 | 5 |  |
| case_12 | easy | accepted | True | False | 6 | 10 |  |
| case_13 | easy | accepted | True | False | 5 | 6 |  |
| case_14 | easy | accepted | True | False | 3 | 4 |  |
| case_15 | easy | accepted | True | False | 3 | 4 |  |
| case_16 | easy | accepted | True | False | 3 | 4 |  |
| case_17 | hard | accepted | True | False | 6 | 12 |  |
| case_18 | easy | accepted | True | False | 5 | 8 |  |
| case_19 | easy | accepted | True | False | 6 | 8 |  |
| case_20 | easy | accepted | True | False | 6 | 10 |  |
| case_21 | easy | accepted | True | False | 4 | 6 |  |
| case_22 | easy | accepted | True | False | 4 | 12 |  |
| case_23 | easy | accepted | True | False | 3 | 4 |  |
| case_24 | easy | accepted | True | False | 5 | 6 |  |
| case_25 | easy | accepted | True | False | 5 | 6 |  |
| case_26 | easy | accepted | True | False | 3 | 4 |  |
| case_27 | easy | accepted | True | False | 7 | 12 |  |
| case_28 | easy | accepted | True | False | 5 | 6 |  |
| case_29 | easy | accepted | True | False | 3 | 4 |  |
| case_30 | hard | accepted | False | False | 5 | 9 | the proposed test compares different ads (ad_135, ad_137): test one change to one ad (its current version against the changed version), holding everyt |
| case_31 | hard | accepted | True | False | 5 | 9 |  |
| case_32 | hard | accepted | True | False | 5 | 7 |  |
| case_33 | hard | accepted | True | False | 6 | 9 |  |
| case_34 | hard | accepted | True | False | 7 | 13 |  |
| case_35 | easy | accepted | True | False | 4 | 7 |  |
| case_636 | hard | accepted | True | False | 6 | 7 |  |
| case_637 | hard | accepted | False | True | 5 | 6 | the proposed test compares different ads (ad_139, ad_142): test one change to one ad (its current version against the changed version), holding everyt |
| case_63 | easy | accepted | True | False | 3 | 4 |  |
| case_59 | easy | accepted | False | False | 6 | 8 | citation 'ad_101@scope_340' is an option_id, which is only for fill_budget and must never be cited: cite the real record IDs you retrieved behind it ( |
| case_189 | easy | accepted | True | False | 4 | 6 |  |
| case_382 | easy | accepted | True | False | 3 | 4 |  |
| case_293 | easy | accepted | False | False | 10 | 10 | the booking-menu items you funded are not the best feasible combination for the objective: price each combination with fill_budget(menu_items=...) and |
| case_412 | hard | accepted | True | False | 5 | 9 |  |
| case_323 | easy | accepted | True | False | 4 | 7 |  |
| case_91 | hard | accepted | False | False | 5 | 8 | the proposed test compares different ads (ad_58, ad_61): test one change to one ad (its current version against the changed version), holding everythi |
| case_68 | hard | accepted | True | False | 6 | 9 |  |
| case_50 | hard | accepted | True | False | 5 | 8 |  |
