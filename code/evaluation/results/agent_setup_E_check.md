# Agent run

Cases 5 · wall time 35s

| Result | Cases |
|---|---|
| Accepted on the first submission | 4 |
| Accepted after a gate rejection | 1 |
| Fallback to the engine row | 0 |
| Gate acceptance rate | 5/5 (100.0%) |
| Mean model turns / tool calls | 5.4 / 8.8 |

| Model | Cases | Calls | Cache hits | Input | of which cached | Output | Thinking | Cost |
|---|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | 5 | 34 | 0 | 186,047 | 69,695 | 6,138 | 12,860 | $0.13 |

Total $0.13 · $0.0254 per case

| Case | Model | Outcome | Attempts | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|
| case_01 | gemini-3.5-flash-lite | accepted | 1 | 5 | 8 |  |
| case_34 | gemini-3.5-flash-lite | accepted | 1 | 6 | 9 |  |
| case_412 | gemini-3.5-flash-lite | accepted | 1 | 4 | 7 | schema: ('comparisons', 0, 'held_fixed'): Input should be a valid list |
| case_68 | gemini-3.5-flash-lite | accepted | 1 | 5 | 10 |  |
| case_50 | gemini-3.5-flash-lite | accepted | 1 | 7 | 10 |  |
