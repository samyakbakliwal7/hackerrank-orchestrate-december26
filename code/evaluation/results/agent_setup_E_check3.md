# Agent run

Cases 7 · wall time 14s

| Result | Cases |
|---|---|
| Accepted on the first submission | 6 (85.7%) |
| Accepted after a gate rejection (same model) | 1 |
| Escalated to the backup model (accepted there) | 0 (0) |
| Fallback to the engine row (errors) | 0 (0) |
| Mean model turns / tool calls | 5.1 / 8.4 |

| Model | Input | of which cached | Output | Thinking |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 204,401 | 83,603 | 6,465 | 17,184 |

Agent-turn cost $0.12 · $0.0172 per case (creative descriptions are in the usage ledger)

| Case | Route | Outcome | First try | Escalated | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|---|
| case_01 | hard | accepted | True | False | 4 | 8 |  |
| case_34 | hard | accepted | True | False | 5 | 7 |  |
| case_412 | hard | accepted | True | False | 7 | 11 |  |
| case_68 | hard | accepted | True | False | 5 | 10 |  |
| case_50 | hard | accepted | True | False | 4 | 7 |  |
| case_33 | hard | accepted | True | False | 4 | 8 |  |
| case_91 | hard | accepted | False | False | 7 | 8 | the proposed test compares different ads (ad_58, ad_61): test one change to one ad (its current version against the changed version), holding everythi |
