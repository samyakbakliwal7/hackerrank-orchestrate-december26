# Agent run

Cases 7 · wall time 42s

| Result | Cases |
|---|---|
| Accepted on the first submission | 2 (28.6%) |
| Accepted after a gate rejection (same model) | 1 |
| Escalated to the backup model (accepted there) | 4 (4) |
| Fallback to the engine row (errors) | 0 (0) |
| Mean model turns / tool calls | 5.0 / 7.3 |

| Model | Input | of which cached | Output | Thinking |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 256,749 | 121,395 | 9,098 | 19,834 |
| gemini-4-hydrogen | 97,141 | 42,097 | 7,328 | 5,651 |

Agent-turn cost $0.33 · $0.0475 per case (creative descriptions are in the usage ledger)

| Case | Route | Outcome | First try | Escalated | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|---|
| case_01 | hard | accepted | False | True | 4 | 9 | schema: ('comparisons', 0, 'held_fixed'): Input should be a valid list |
| case_34 | hard | accepted | False | True | 6 | 6 | creative reference text "coffee break? we've got you" is not in the ad copy or in the creative descriptions you read: quote it exactly (call inspect_c |
| case_412 | hard | accepted | True | False | 7 | 10 |  |
| case_68 | hard | accepted | False | False | 5 | 10 | the question asks for a test: add a proposed comparison |
| case_50 | hard | accepted | False | True | 5 | 4 | a creative recommendation with a reference needs its source (video segment or ad) cited in evidence_refs |
| case_33 | hard | accepted | True | False | 5 | 8 |  |
| case_91 | hard | accepted | False | True | 3 | 4 | creative reference text 'schedule a test post\\nopen on the calendar' is not in the ad copy or in the creative descriptions you read: quote it exactly |
