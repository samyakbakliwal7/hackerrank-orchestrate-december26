# Agent run

Cases 100 · wall time 183s

| Result | Cases |
|---|---|
| Accepted on the first submission | 61 (61.0%) |
| Accepted after a gate rejection (same model) | 33 |
| Escalated to the backup model (accepted there) | 6 (6) |
| Fallback to the engine row (errors) | 0 (0) |
| Mean model turns / tool calls | 4.5 / 7.7 |

| Model | Input | of which cached | Output | Thinking |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 2,670,186 | 1,137,468 | 93,326 | 204,982 |
| gemini-4-hydrogen | 82,225 | 26,485 | 5,641 | 5,837 |

Agent-turn cost $1.72 · $0.0172 per case (creative descriptions are in the usage ledger)

| Case | Route | Outcome | First try | Escalated | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|---|
| case_100 | hard | accepted | True | False | 7 | 12 |  |
| case_189 | easy | accepted | True | False | 4 | 4 |  |
| case_365 | easy | accepted | True | False | 5 | 5 |  |
| case_462 | easy | accepted | False | False | 6 | 7 | citation 'ad_limit_357' does not exist; citation 'ad_limit_355' does not exist |
| case_552 | easy | accepted | True | False | 4 | 7 |  |
| case_101 | hard | accepted | False | False | 7 | 10 | creative reference text 'the participating shops can safely show the da hong pao with cap only. use a single served cocoa-topped cup. an ingredient in |
| case_107 | hard | accepted | True | False | 5 | 8 |  |
| case_138 | hard | accepted | True | False | 5 | 10 |  |
| case_140 | hard | accepted | True | False | 2 | 6 |  |
| case_142 | hard | accepted | True | False | 3 | 6 |  |
| case_153 | hard | accepted | True | False | 3 | 8 |  |
| case_160 | hard | accepted | True | False | 5 | 11 |  |
| case_161 | hard | accepted | False | False | 4 | 8 | the question asks for a test: add a proposed comparison |
| case_165 | hard | accepted | False | False | 4 | 5 | the proposed test compares different ads (ad_135, ad_136): test one change to one ad (its current version against the changed version), holding everyt |
| case_184 | hard | accepted | True | False | 3 | 8 |  |
| case_198 | hard | accepted | True | False | 4 | 6 |  |
| case_207 | hard | accepted | True | False | 7 | 11 |  |
| case_210 | hard | accepted | False | False | 7 | 11 | the question asks for a test: add a proposed comparison |
| case_219 | hard | accepted | False | True | 3 | 6 | the proposed test compares different ads (ad_13, ad_146): test one change to one ad (its current version against the changed version), holding everyth |
| case_228 | hard | accepted | False | False | 7 | 13 | arms ['delivery_2091', 'delivery_2090'] are not arm IDs of ab-test_228 |
| case_233 | hard | accepted | False | False | 4 | 7 | citation 'ad_limit_31' does not exist |
| case_235 | hard | accepted | False | False | 6 | 9 | the question asks for a test: add a proposed comparison |
| case_257 | hard | accepted | False | False | 5 | 6 | creative reference text 'introducing battle royale, want to see how battle royale works? eligible adults can open the draftkings fantasy app and explo |
| case_260 | hard | accepted | False | False | 5 | 10 | the question asks for a test: add a proposed comparison |
| case_263 | hard | accepted | True | False | 3 | 10 |  |
| case_274 | hard | accepted | True | False | 3 | 7 |  |
| case_283 | hard | accepted | False | False | 6 | 8 | the proposed test compares different ads (ad_41, ad_42): test one change to one ad (its current version against the changed version), holding everythi |
| case_294 | hard | accepted | False | False | 4 | 6 | the question asks for a test: add a proposed comparison |
| case_300 | hard | accepted | True | False | 5 | 10 |  |
| case_313 | hard | accepted | False | True | 3 | 5 | the proposed test compares different ads (ad_81, ad_84): test one change to one ad (its current version against the changed version), holding everythi |
| case_319 | hard | accepted | False | False | 6 | 10 | the proposed test compares different ads (ad_154, ad_37): test one change to one ad (its current version against the changed version), holding everyth |
| case_328 | hard | accepted | True | False | 6 | 7 |  |
| case_334 | easy | accepted | True | False | 2 | 2 |  |
| case_337 | hard | accepted | False | True | 3 | 5 | the question asks for a test: add a proposed comparison |
| case_358 | easy | accepted | False | False | 6 | 6 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_359 | hard | accepted | True | False | 5 | 10 |  |
| case_366 | hard | accepted | True | False | 4 | 8 |  |
| case_374 | hard | accepted | True | False | 3 | 8 |  |
| case_375 | hard | accepted | False | False | 7 | 12 | the proposed test compares different ads (ad_113, ad_114): test one change to one ad (its current version against the changed version), holding everyt |
| case_376 | hard | accepted | False | False | 5 | 8 | the question asks for a test: add a proposed comparison |
| case_386 | hard | accepted | False | False | 8 | 12 | the proposed test compares different ads (ad_107, ad_108): test one change to one ad (its current version against the changed version), holding everyt |
| case_392 | hard | accepted | False | False | 4 | 6 | the proposed test compares different ads (ad_24, ad_25): test one change to one ad (its current version against the changed version), holding everythi |
| case_397 | hard | accepted | True | False | 6 | 15 |  |
| case_402 | hard | accepted | False | False | 7 | 14 | the proposed test compares different ads (ad_67, ad_70): test one change to one ad (its current version against the changed version), holding everythi |
| case_404 | hard | accepted | True | False | 6 | 12 |  |
| case_411 | hard | accepted | True | False | 5 | 8 |  |
| case_425 | hard | accepted | True | False | 4 | 7 |  |
| case_427 | hard | accepted | True | False | 5 | 9 |  |
| case_430 | easy | accepted | True | False | 3 | 6 |  |
| case_432 | hard | accepted | False | False | 6 | 11 | the question asks for a test: add a proposed comparison |
| case_442 | easy | accepted | True | False | 2 | 3 |  |
| case_452 | hard | accepted | True | False | 5 | 9 |  |
| case_47 | hard | accepted | False | False | 4 | 7 | the question asks for a test: add a proposed comparison |
| case_490 | hard | accepted | True | False | 8 | 11 |  |
| case_494 | hard | accepted | True | False | 3 | 9 |  |
| case_495 | hard | accepted | False | False | 5 | 9 | the proposed test compares different ads (ad_131, ad_132): test one change to one ad (its current version against the changed version), holding everyt |
| case_500 | hard | accepted | False | False | 7 | 12 | the proposed test compares different ads (ad_139, ad_140): test one change to one ad (its current version against the changed version), holding everyt |
| case_503 | hard | accepted | False | True | 3 | 7 | creative reference text 'run the starter tests before submitting your first agent-change review. (ad_186)' is not in the ad copy or in the creative de |
| case_516 | hard | accepted | True | False | 4 | 8 |  |
| case_523 | hard | accepted | True | False | 5 | 9 |  |
| case_533 | hard | accepted | True | False | 4 | 9 |  |
| case_541 | hard | accepted | False | False | 7 | 8 | arms ['delivery_711', 'delivery_712'] are not arm IDs of ab-test_541; the proposed test compares different ads (ad_139, ad_187): test one change to on |
| case_565 | hard | accepted | False | False | 4 | 7 | the question asks for a test: add a proposed comparison |
| case_588 | hard | accepted | True | False | 5 | 11 |  |
| case_592 | hard | accepted | True | False | 3 | 7 |  |
| case_596 | hard | accepted | False | False | 5 | 8 | the question asks for a test: add a proposed comparison |
| case_607 | hard | accepted | False | False | 5 | 7 | peer_comparability names ad_37, which is not a peer ad of this campaign |
| case_73 | hard | accepted | True | False | 5 | 9 |  |
| case_77 | hard | accepted | True | False | 4 | 10 |  |
| case_82 | hard | accepted | True | False | 4 | 8 |  |
| case_83 | hard | accepted | False | False | 5 | 9 | the question asks for a test: add a proposed comparison |
| case_91 | hard | accepted | False | False | 5 | 7 | the proposed test compares different ads (ad_58, ad_61): test one change to one ad (its current version against the changed version), holding everythi |
| case_143 | hard | accepted | False | False | 5 | 8 | the proposed test compares different ads (ad_113, ad_114): test one change to one ad (its current version against the changed version), holding everyt |
| case_192 | hard | accepted | False | False | 6 | 13 | a proposed comparison must have comparison_id null |
| case_232 | hard | accepted | False | False | 6 | 8 | the question asks for a test: add a proposed comparison |
| case_416 | hard | accepted | True | False | 6 | 10 |  |
| case_465 | hard | accepted | False | True | 3 | 6 | the proposed test compares different ads (ad_154, ad_37): test one change to one ad (its current version against the changed version), holding everyth |
| case_58 | hard | accepted | False | False | 5 | 7 | a proposed comparison must have comparison_id null; the proposed test compares different ads (ad_131, ad_184): test one change to one ad (its current  |
| case_600 | hard | accepted | False | True | 3 | 4 | the proposed test compares different ads (ad_164, ad_63): test one change to one ad (its current version against the changed version), holding everyth |
| case_625 | hard | accepted | True | False | 4 | 8 |  |
| case_80 | hard | accepted | True | False | 6 | 8 |  |
| case_293 | easy | accepted | True | False | 2 | 3 |  |
| case_382 | easy | accepted | True | False | 2 | 2 |  |
| case_429 | easy | accepted | True | False | 3 | 4 |  |
| case_355 | hard | accepted | True | False | 4 | 9 |  |
| case_412 | hard | accepted | True | False | 6 | 9 |  |
| case_449 | hard | accepted | True | False | 4 | 6 |  |
| case_457 | hard | accepted | True | False | 3 | 8 |  |
| case_638 | hard | accepted | True | False | 3 | 7 |  |
| case_639 | hard | accepted | True | False | 5 | 8 |  |
| case_54 | easy | accepted | True | False | 4 | 5 |  |
| case_63 | easy | accepted | True | False | 2 | 3 |  |
| case_197 | easy | accepted | True | False | 2 | 4 |  |
| case_247 | easy | accepted | True | False | 4 | 5 |  |
| case_307 | easy | accepted | True | False | 2 | 2 |  |
| case_308 | easy | accepted | True | False | 3 | 5 |  |
| case_440 | easy | accepted | True | False | 4 | 4 |  |
| case_477 | easy | accepted | True | False | 3 | 4 |  |
| case_520 | easy | accepted | True | False | 4 | 7 |  |
| case_586 | easy | accepted | True | False | 4 | 6 |  |
