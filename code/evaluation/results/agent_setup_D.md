# Agent run

Cases 47 · wall time 113s

| Result | Cases |
|---|---|
| Accepted on the first submission | 45 |
| Accepted after a gate rejection | 2 |
| Fallback to the engine row | 0 |
| Gate acceptance rate | 47/47 (100.0%) |
| Mean model turns / tool calls | 3.7 / 6.4 |

| Model | Cases | Calls | Cache hits | Input | of which cached | Output | Thinking | Cost |
|---|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | 34 | 120 | 0 | 716,868 | 343,474 | 13,371 | 3,164 | $0.26 |
| gemini-4-hydrogen | 13 | 52 | 0 | 338,968 | 168,086 | 19,046 | 44,940 | $0.75 |

Total $1.01 · $0.0214 per case

| Case | Model | Outcome | Attempts | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|
| case_01 | hydrogen | accepted | 1 | 4 | 14 |  |
| case_02 | gemini-3.5-flash-lite | accepted | 1 | 4 | 4 |  |
| case_03 | gemini-3.5-flash-lite | accepted | 1 | 4 | 4 |  |
| case_04 | gemini-3.5-flash-lite | accepted | 1 | 3 | 3 |  |
| case_05 | gemini-3.5-flash-lite | accepted | 2 | 7 | 8 | schema: ('evidence_refs', 1, 'source_id'): Field required |
| case_06 | gemini-3.5-flash-lite | accepted | 1 | 3 | 3 |  |
| case_07 | gemini-3.5-flash-lite | accepted | 1 | 3 | 4 |  |
| case_08 | gemini-3.5-flash-lite | accepted | 1 | 3 | 3 |  |
| case_09 | gemini-3.5-flash-lite | accepted | 1 | 3 | 4 |  |
| case_10 | gemini-3.5-flash-lite | accepted | 1 | 3 | 6 |  |
| case_11 | gemini-3.5-flash-lite | accepted | 1 | 3 | 3 |  |
| case_12 | gemini-3.5-flash-lite | accepted | 1 | 5 | 7 |  |
| case_13 | gemini-3.5-flash-lite | accepted | 1 | 4 | 4 |  |
| case_14 | gemini-3.5-flash-lite | accepted | 1 | 2 | 2 |  |
| case_15 | gemini-3.5-flash-lite | accepted | 1 | 8 | 8 |  |
| case_16 | gemini-3.5-flash-lite | accepted | 1 | 2 | 2 |  |
| case_17 | hydrogen | accepted | 1 | 3 | 13 |  |
| case_18 | gemini-3.5-flash-lite | accepted | 1 | 4 | 5 |  |
| case_19 | gemini-3.5-flash-lite | accepted | 1 | 2 | 2 |  |
| case_20 | gemini-3.5-flash-lite | accepted | 1 | 6 | 8 |  |
| case_21 | gemini-3.5-flash-lite | accepted | 1 | 3 | 4 |  |
| case_22 | gemini-3.5-flash-lite | accepted | 1 | 2 | 2 |  |
| case_23 | gemini-3.5-flash-lite | accepted | 1 | 2 | 2 |  |
| case_24 | gemini-3.5-flash-lite | accepted | 1 | 2 | 2 |  |
| case_25 | gemini-3.5-flash-lite | accepted | 1 | 3 | 5 |  |
| case_26 | gemini-3.5-flash-lite | accepted | 1 | 2 | 2 |  |
| case_27 | gemini-3.5-flash-lite | accepted | 1 | 6 | 11 |  |
| case_28 | gemini-3.5-flash-lite | accepted | 1 | 4 | 5 |  |
| case_29 | gemini-3.5-flash-lite | accepted | 2 | 4 | 3 | citation 'campaign_briefs/linkedin.md' does not exist |
| case_30 | hydrogen | accepted | 1 | 4 | 11 |  |
| case_31 | hydrogen | accepted | 1 | 4 | 15 |  |
| case_32 | hydrogen | accepted | 1 | 4 | 12 |  |
| case_33 | hydrogen | accepted | 1 | 3 | 8 |  |
| case_34 | hydrogen | accepted | 1 | 5 | 8 |  |
| case_35 | gemini-3.5-flash-lite | accepted | 1 | 3 | 4 |  |
| case_636 | hydrogen | accepted | 1 | 4 | 11 |  |
| case_637 | hydrogen | accepted | 1 | 5 | 16 |  |
| case_63 | gemini-3.5-flash-lite | accepted | 1 | 2 | 3 |  |
| case_59 | gemini-3.5-flash-lite | accepted | 1 | 6 | 11 |  |
| case_189 | gemini-3.5-flash-lite | accepted | 1 | 5 | 10 |  |
| case_382 | gemini-3.5-flash-lite | accepted | 1 | 2 | 3 |  |
| case_293 | gemini-3.5-flash-lite | accepted | 1 | 2 | 2 |  |
| case_412 | hydrogen | accepted | 1 | 6 | 15 |  |
| case_323 | gemini-3.5-flash-lite | accepted | 1 | 3 | 3 |  |
| case_91 | hydrogen | accepted | 1 | 3 | 8 |  |
| case_68 | hydrogen | accepted | 1 | 4 | 12 |  |
| case_50 | hydrogen | accepted | 1 | 3 | 8 |  |
