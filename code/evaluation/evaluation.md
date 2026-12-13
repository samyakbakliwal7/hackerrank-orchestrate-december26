# Evaluation

All numbers below come from saved traces, ledgers and result files in `code/evaluation/` (regenerate with `code/evaluation/write_reports.py`, no API calls). Final run: `python code/main.py` (setup E, decision D-13), traces in `evaluation/traces/full_E_D13/`.

## Final run (500 scored requests)

| Check | Result |
|---|---|
| Rows, header, encoding | 500 rows, exact header, LF, 0 missing, 0 duplicate |
| Contract violations (budget, eligibility, caps, limits, citations, cutoff, comparisons, creatives) | 0 |
| Gate: accepted on the first submission | 395 (79.0%) |
| Gate: accepted after a rejection (same model) | 94 |
| Escalated to Hydrogen low (accepted) | 11 (11); reasons: {'rejected 2 times': 9, 'reached the 10-turn cap': 2} |
| Fallback to the engine row | 0 |
| First submissions rejected for an allocation reason | 18 of 105 |
| Cost (live calls, estimated from token counts) | $8.95 |
| Verdicts | {'PASS': 395, 'PASS after retry': 94, 'PASS, escalated': 11} |

Allocation agreement: since D-13 no tool returns the engine's amounts or rank order; the agent orders the fundable options itself and `fill_budget` counts the dollars. The gate compares the submitted allocation with the engine's plan; every accepted row matches it, so allocations equal the engine's in 500/500 rows.

## Samples (37 worked answers)

| Plans scored | Allocations + unallocated | Metric rows (all fields) | Evidence recall / precision | Analyzed tests (gold 2) | Proposed tests (gold 7) | Creative (gold 7) |
|---|---|---|---|---|---|---|
| Engine + extracted rules (no model) | 37/37 | 270/270 | 94.4% / 99.4% | n/a | n/a | n/a |
| Agent, trial run 1 (fresh) | 37/37 | 270/270 | 96.3% / 97.3% | 2/2 | 7/7 | 7/7 |
| Agent, trial run 2 (fresh) | 37/37 | 270/270 | 96.0% / 98.0% | 2/2 | 7/7 | 7/7 |

## The 47-case trial runs (37 samples + 10 hard scored cases)

Acceptance conditions were set before each run.

| Run | Change | First pass | Fallbacks | Cost |
|---|---|---|---|---|
| trial_D13 | answer leak removed (D-13), easy route low thinking | 35/47 (74.5%) | 0 | $0.75 |
| trial_D13b | + source_id described in the schema | 30/47 (63.8%) | 0 | $0.87 |
| trial_D13c1 | + option IDs never cited, medium thinking on easy cases | 41/47 (87.2%) | 0 | $0.99 |
| trial_D13c2 | same, second fresh run | 44/47 (93.6%) | 0 | $0.93 |

The two fresh runs of the same configuration differ by 3 cases, and the earlier runs differed by 5: run-to-run variance is a few cases per 47, so the bar was judged on the average of two runs.

## Stress test (100 hardest cases, fresh, before D-13)

The 5 fallbacks, 67 retries and 9 escalations of the first full run plus 19 hard-feature cases, rerun with no cache (`results/stress_comparison.md`): 61 first pass, 33 after a rejection, 6 escalated, 0 fallbacks, $1.87; allocations identical to the main run 100/100; full decisions identical 79/100 (all 21 differences in which ad got the creative recommendation, which led to the creative-target rule).

## Fixes and their measured effect

| Fix | Before | After | Source |
|---|---|---|---|
| Too-strict gate on form (omitted nulls, string for a list, quotes across on-screen lines, uncited quoted ad) | 7-case check: 2/7 first pass, 4 escalations, $0.37 | 6/7 first pass, 0 escalations, $0.12 | results/agent_setup_E_check2.md, agent_setup_E_check3.md |
| Calculator crash (ZeroDivisionError left the graph) | 2 engine fallbacks in the first full run | 0; both cases accepted first try | commit 33e71fe |
| Turn-cap escalation | 3 cases fell back at the 10-turn cap | 0 fallbacks; 2 escalated and accepted | commit 33e71fe |
| Creative-target rule (funded ad or proposed-test ad) | 19 rows targeted an unfunded ad | 0 | commit b107b49 |
| Answer leak removed (D-13) | allocation copied: 500/500 called propose_allocation, 0 of 93 first rejections about allocations | agent orders options itself; 18 of 105 first rejections in the final run are allocation mistakes it then corrected | commits 0272dee, 3721b47 |
| Option IDs never cited | trial_D13b: 3 cases cited option IDs | trial_D13c1/c2: 1 and 0 | commit 3721b47 |
| Medium thinking on easy cases | trial_D13b: 30/47 first pass, 7 allocation rejections | trial_D13c1/c2: 41/47 and 44/47, 1 and 1 allocation rejections | commit 3721b47 (changed together with the citation fix) |

## Claims we do not make

- **No independent ground truth for the 500 scored cases.** Verdicts check the contract, the evidence and agreement with our own engine; the engine is validated only on the 37 samples (37/37, 270/270).
- **Allocation agreement is not independent agreement.** The gate requires the engine's plan; the agent can submit a different one only to be rejected. What is measured is how often the agent's own ordering is right on the first try.
- **Narrative quality is not scored.** The gate verifies citations exist and predate the cutoff, quotes exist verbatim, test costs come from code and tests change one ad; it does not judge whether a finding, test idea or rationale is the best one. 21 of 100 stress cases chose a different creative target.
- **Rules without samples are unverified:** blank scope caps, non-positive net value, booking menus, the latest-with-value rule, extra metric checks, signed-note prices (see CONTRACT.md U10–U13, D-8–D-12).
- **Run-to-run variance:** the same 47 cases gave 41 and 44 first-pass acceptances in two fresh runs; the final run is one run.
- **Costs are estimates** from API-reported token counts and the prices in models.py (see usage_report.md).

## One verdict per scored case

Verdict: PASS = accepted on the first submission and 0 contract violations; PASS after retry; PASS, escalated (rerun on Hydrogen low); FALLBACK = engine row written. Evidence = citations in the row / citation violations (nonexistent, other case, or after as_of). Reasoning = analyzed / proposed tests, creative recommendations. Decision = funded options (each checked fundable, within budget, scope caps and ad limits) and unallocated budget.

| Case | Verdict | Route / model | Gate | Evidence (cited / violations) | Reasoning (A/P tests, creative) | Decision (funded; unallocated) |
|---|---|---|---|---|---|---|
| case_36 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_09@scope_1379 $125; $0 |
| case_37 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/0, 0 | ad_98@scope_655 $65; ad_98@scope_656 $35; $30 |
| case_38 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_67@scope_329 $145; $0 |
| case_41 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_147@scope_140 $135; $0 |
| case_43 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_41@scope_333 $160; $0 |
| case_44 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_50@scope_1380 $125; $0 |
| case_46 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_58, which is not a peer ad of this campaig | 9 / 0 | 0/0, 0 | ad_58@scope_1082 $135; $0 |
| case_47 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/1, 1 | ad_162@scope_177 $135; $0 |
| case_48 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_593', 'delivery_594'] are not arm IDs of ab-test_48 | 9 / 0 | 1/1, 1 | ad_160@scope_173 $130; $0 |
| case_49 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_72@scope_666 $150; $0 |
| case_50 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_01@scope_287 $47; ad_05@scope_288 $68; $51 |
| case_52 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 14 / 0 | 1/0, 1 | ad_71@scope_191 $150; $0 |
| case_54 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_41@scope_336 $150; $10 |
| case_55 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: creative reference text "planning an ai factory? read the nvidia dgx g | 9 / 0 | 0/1, 1 | ad_47@scope_338 $60; $60 |
| case_57 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_28@scope_1085 $145; $0 |
| case_58 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 10 / 0 | 1/1, 1 | ad_131@scope_241 $120; $0 |
| case_59 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_101@scope_340 $135; $0 |
| case_60 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_71@scope_343 $150; $0 |
| case_61 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 8 / 0 | 0/0, 1 | ad_63@scope_1087 $140; $0 |
| case_62 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_136@scope_675 $62; $63 |
| case_63 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_28@scope_345 $131; $14 |
| case_64 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 8 / 0 | 0/0, 1 | ad_131@scope_1089 $120; $0 |
| case_65 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_58@scope_347 $135; $0 |
| case_67 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_124@scope_349 $155; $0 |
| case_68 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_92@scope_1092 $125; $0 |
| case_70 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_92@scope_351 $125; $0 |
| case_71 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a proposed comparison must have comparison_id null | 10 / 0 | 1/1, 1 | ad_201@scope_1094 $150; $0 |
| case_72 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/1, 1 | ad_85@scope_1097 $120; $0 |
| case_73 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_135@scope_1100 $125; $0 |
| case_74 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_127@scope_352 $160; $0 |
| case_75 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 10 / 0 | 0/0, 1 | ad_54@scope_1102 $130; $0 |
| case_76 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_23@scope_353 $135; $0 |
| case_77 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/1, 1 | ad_158@scope_167 $120; $0 |
| case_78 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_219@scope_1104 $125; $0 |
| case_80 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/1, 1 | ad_178@scope_221 $140; $0 |
| case_81 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_123@scope_355 $155; $0 |
| case_82 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/1, 1 | ad_135@scope_1381 $72; ad_136@scope_1382 $53; $0 |
| case_83 | PASS, escalated | hard / 4-hydrogen | 5 submission(s), first rejected: the question asks for a test: add a proposed comparison | 10 / 0 | 0/1, 1 | ad_76@scope_356 $77; $78 |
| case_85 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_654', 'delivery_655'] are not arm IDs of ab-test_85 | 9 / 0 | 1/0, 1 | ad_97@scope_213 $130; $0 |
| case_86 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_208@scope_1106 $160; $0 |
| case_87 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_12@scope_360 $65; $65 |
| case_88 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_01@scope_289 $81; ad_05@scope_290 $68; $17 |
| case_89 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 8 / 0 | 1/0, 1 | ad_33@scope_154 $150; $0 |
| case_90 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_09@scope_683 $125; $0 |
| case_91 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the proposed test compares different ads (ad_58, ad_61): test one chan | 13 / 0 | 0/1, 1 | ad_58@scope_313 $83; ad_61@scope_314 $64; $27 |
| case_93 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_1998', 'delivery_1999'] are not arm IDs of ab-test_93 | 12 / 0 | 1/1, 1 | ad_215@scope_1108 $155; $0 |
| case_94 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_71@scope_692 $150; $0 |
| case_99 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_67@scope_1111 $145; $0 |
| case_100 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/1, 1 | ad_127@scope_1383 $95; ad_128@scope_1384 $65; $0 |
| case_101 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 10 / 0 | 0/0, 1 | ad_101@scope_1113 $135; $0 |
| case_102 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_13@scope_361 $130; $0 |
| case_103 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 10 / 0 | 0/0, 1 | ad_54@scope_1115 $130; $0 |
| case_106 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/1, 1 | ad_117@scope_1118 $150; $0 |
| case_107 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 1/1, 1 | ad_156@scope_160 $160; $0 |
| case_109 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 9 / 0 | 0/1, 1 | ad_61@scope_366 $67; $68 |
| case_111 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_140@scope_370 $130; $0 |
| case_112 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 1/0, 0 | ad_172@scope_204 $120; $0 |
| case_113 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_58@scope_311 $45; ad_61@scope_312 $64; $65 |
| case_114 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_81@scope_372 $160; $0 |
| case_115 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_09@scope_704 $125; $0 |
| case_116 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_72@scope_373 $150; $0 |
| case_117 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_21@scope_706 $135; $0 |
| case_118 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_38@scope_376 $77; $78 |
| case_119 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_55@scope_377 $65; $65 |
| case_121 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: schema: ('allocations', 0, 'ad_variant_id'): Field required | 13 / 0 | 0/1, 1 | ad_92@scope_319 $52; ad_93@scope_320 $70; $62 |
| case_122 | PASS, escalated | hard / 4-hydrogen | 3 submission(s), first rejected: schema: ('allocations', 0, 'ad_variant_id'): Field required | 13 / 0 | 0/1, 1 | ad_102@scope_325 $68; ad_101@scope_326 $71; $37 |
| case_123 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_176@scope_217 $135; $0 |
| case_124 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_114@scope_381 $72; $73 |
| case_126 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_199@scope_1120 $145; $0 |
| case_127 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_197@scope_1122 $145; $0 |
| case_128 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 10 / 0 | 1/0, 1 | ad_09@scope_133 $125; $0 |
| case_129 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_25@scope_383 $70; $70 |
| case_131 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/1, 1 | ad_09@scope_1125 $125; $0 |
| case_132 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 1 | ad_09@scope_1127 $125; $0 |
| case_133 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_54, which is not a peer ad of this campaig | 8 / 0 | 0/0, 0 | ad_54@scope_1130 $130; $0 |
| case_134 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_148@scope_142 $135; $0 |
| case_135 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_61@scope_384 $135; $0 |
| case_138 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the proposed test compares different ads (ad_21, ad_23): test one chan | 13 / 0 | 0/1, 1 | ad_21@scope_295 $58; ad_23@scope_296 $77; $46 |
| case_139 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_42@scope_386 $80; $80 |
| case_140 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_113, which is not a peer ad of this campai | 9 / 0 | 0/0, 0 | ad_113@scope_1133 $145; $0 |
| case_141 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_101@scope_387 $135; $0 |
| case_142 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_127@scope_1136 $160; $0 |
| case_143 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/1, 1 | ad_113@scope_1385 $82; ad_114@scope_1386 $63; $0 |
| case_145 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_92@scope_389 $125; $0 |
| case_147 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_55@scope_391 $130; $0 |
| case_148 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_47@scope_722 $60; $60 |
| case_149 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_131@scope_393 $120; $0 |
| case_150 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_50@scope_723 $62; ad_51@scope_724 $35; $28 |
| case_151 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_124@scope_394 $155; $0 |
| case_152 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_33@scope_1139 $150; $0 |
| case_153 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_54@scope_309 $80; ad_55@scope_310 $73; $43 |
| case_155 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_123@scope_398 $155; $0 |
| case_156 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_09@scope_725 $62; ad_11@scope_726 $35; $28 |
| case_157 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 1 | ad_97@scope_1141 $130; $0 |
| case_158 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_123@scope_1387 $155; $0 |
| case_160 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_21@scope_1144 $135; $0 |
| case_161 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 10 / 0 | 1/1, 1 | ad_92@scope_208 $125; $0 |
| case_162 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 1 | ad_75@scope_1146 $155; $0 |
| case_164 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_01@scope_400 $120; $0 |
| case_165 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/1, 1 | ad_135@scope_1388 $72; ad_136@scope_1389 $53; $0 |
| case_166 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: citation 'list_scopes' does not exist | 9 / 0 | 1/0, 1 | ad_179@scope_223 $145; $0 |
| case_168 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 9 / 0 | 0/1, 1 | ad_29@scope_404 $72; $73 |
| case_169 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_47@scope_733 $120; $0 |
| case_170 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/1, 1 | ad_107@scope_1149 $140; $0 |
| case_171 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 8 / 0 | 0/0, 1 | ad_67@scope_1151 $145; $0 |
| case_172 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_76@scope_406 $77; $78 |
| case_173 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_68@scope_736 $145; $0 |
| case_175 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_140@scope_742 $130; $0 |
| case_176 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the proposed test compares different ads (ad_41, ad_42): test one chan | 11 / 0 | 0/1, 1 | ad_41@scope_1154 $160; $0 |
| case_177 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_50@scope_408 $125; $0 |
| case_178 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_46@scope_744 $120; $0 |
| case_179 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_09@scope_409 $125; $0 |
| case_180 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_50@scope_411 $125; $0 |
| case_182 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_54@scope_307 $60; ad_55@scope_308 $73; $63 |
| case_183 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_50@scope_749 $125; $0 |
| case_184 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_169@scope_196 $155; $0 |
| case_188 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 1 | ad_33@scope_1156 $150; $0 |
| case_189 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_140@scope_415 $130; $0 |
| case_190 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_102@scope_1159 $135; $0 |
| case_191 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_118@scope_757 $75; $75 |
| case_192 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_201@scope_1161 $150; $0 |
| case_193 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_102@scope_1164 $135; $0 |
| case_195 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 14 / 0 | 0/1, 1 | ad_127@scope_1390 $60; ad_128@scope_1391 $90; $10 |
| case_196 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_170@scope_198 $160; $0 |
| case_197 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_76@scope_417 $142; $13 |
| case_198 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_81@scope_1167 $160; $0 |
| case_199 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_51@scope_419 $125; $0 |
| case_200 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 8 / 0 | 1/0, 1 | ad_81@scope_200 $160; $0 |
| case_201 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_41@scope_760 $80; ad_42@scope_761 $35; $45 |
| case_202 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_09@scope_421 $125; $0 |
| case_205 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the proposed test compares different ads (ad_164, ad_63): test one cha | 14 / 0 | 0/1, 1 | ad_63@scope_1392 $85; ad_64@scope_1393 $55; $0 |
| case_207 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_131@scope_1394 $70; ad_132@scope_1395 $50; $0 |
| case_208 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_28@scope_766 $145; $0 |
| case_209 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_55@scope_425 $130; $0 |
| case_210 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 9 / 0 | 0/1, 1 | ad_136@scope_427 $62; $63 |
| case_211 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_51@scope_770 $125; $0 |
| case_212 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_123@scope_772 $77; ad_124@scope_773 $35; $43 |
| case_213 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_58@scope_774 $135; $0 |
| case_214 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_86@scope_778 $120; $0 |
| case_215 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_82@scope_781 $160; $0 |
| case_216 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_2084', 'delivery_2083'] are not arm IDs of ab-test_216 | 11 / 0 | 1/1, 1 | ad_195@scope_1169 $160; $0 |
| case_217 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_131@scope_1172 $120; $0 |
| case_218 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_81@scope_429 $160; $0 |
| case_219 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 11 / 0 | 1/1, 1 | ad_13@scope_137 $130; $0 |
| case_221 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_139@scope_1396 $75; ad_140@scope_1397 $55; $0 |
| case_222 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 9 / 0 | 1/0, 1 | ad_50@scope_171 $125; $0 |
| case_224 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/1, 1 | ad_97@scope_1398 $45; ad_98@scope_1399 $75; $10 |
| case_225 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_71@scope_432 $75; $75 |
| case_226 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_76@scope_433 $155; $0 |
| case_227 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_124@scope_435 $77; $78 |
| case_228 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_199@scope_1174 $145; $0 |
| case_229 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/1, 1 | ad_21@scope_1177 $135; $0 |
| case_231 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_25@scope_438 $140; $0 |
| case_232 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_101@scope_440 $67; $68 |
| case_233 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_28@scope_301 $96; ad_29@scope_302 $75; $44 |
| case_234 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_114@scope_788 $145; $0 |
| case_235 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_55@scope_442 $65; $65 |
| case_236 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 1 | ad_12@scope_1179 $130; $0 |
| case_237 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 9 / 0 | 0/0, 0 | ad_21@scope_1181 $135; $0 |
| case_238 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_97@scope_444 $130; $0 |
| case_240 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_135@scope_1184 $125; $0 |
| case_241 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: ad_211@scope_1186 is funded but ad_210@scope_1186, which is fundable,  | 11 / 0 | 1/1, 1 | ad_210@scope_1186 $140; $0 |
| case_242 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 1 | ad_97@scope_1188 $130; $0 |
| case_243 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_123@scope_447 $155; $0 |
| case_244 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/1, 1 | ad_150@scope_146 $140; $0 |
| case_245 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_33@scope_449 $150; $0 |
| case_246 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_207@scope_1190 $125; $0 |
| case_247 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_132@scope_451 $107; $13 |
| case_249 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 1/1, 1 | ad_193@scope_792 $130; $0 |
| case_250 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/1, 1 | ad_161@scope_175 $130; $0 |
| case_251 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_183@scope_235 $160; $0 |
| case_253 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_67@scope_453 $145; $0 |
| case_254 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_128@scope_454 $80; $80 |
| case_255 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_61@scope_798 $135; $0 |
| case_256 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_86@scope_800 $60; ad_86@scope_801 $35; $25 |
| case_257 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 1 | ad_63@scope_1192 $140; $0 |
| case_258 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_108@scope_802 $70; ad_108@scope_803 $35; $35 |
| case_260 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 9 / 0 | 0/1, 1 | ad_47@scope_457 $60; $60 |
| case_261 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_05@scope_804 $60; ad_05@scope_805 $35; $25 |
| case_263 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 10 / 0 | 0/1, 1 | ad_61@scope_459 $67; $68 |
| case_264 | PASS, escalated | hard / 4-hydrogen | 3 submission(s), first rejected: the proposed test compares different ads (ad_24, ad_25): test one chan | 12 / 0 | 0/1, 1 | ad_24@scope_1400 $80; ad_25@scope_1401 $60; $0 |
| case_265 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_33@scope_808 $75; ad_34@scope_809 $35; $40 |
| case_266 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/0, 0 | ad_54@scope_810 $65; ad_55@scope_811 $35; $30 |
| case_267 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 8 / 0 | 0/0, 2 | ad_46@scope_1194 $120; $0 |
| case_268 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_203@scope_1196 $130; $0 |
| case_270 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_102@scope_812 $135; $0 |
| case_272 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_11@scope_463 $125; $0 |
| case_273 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_50@scope_1199 $125; $0 |
| case_274 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_01@scope_1202 $120; $0 |
| case_275 | PASS, escalated | hard / 4-hydrogen | 3 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 11 / 0 | 0/0, 2 | ad_76@scope_257 $130; $25 |
| case_276 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 1 | ad_46@scope_1204 $120; $0 |
| case_277 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: rationale is 648 characters; keep it under 600 | 10 / 0 | 0/0, 0 | ad_139@scope_1207 $130; $0 |
| case_281 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_136@scope_469 $62; $63 |
| case_282 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_34@scope_471 $150; $0 |
| case_283 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/1, 1 | ad_41@scope_1210 $160; $0 |
| case_285 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_123, which is not a peer ad of this campai | 8 / 0 | 0/0, 0 | ad_123@scope_1213 $155; $0 |
| case_287 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 0/0, 0 | ad_72@scope_1216 $150; $0 |
| case_288 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_28@scope_1220 $145; $0 |
| case_289 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_136@scope_822 $125; $0 |
| case_290 | PASS after retry | easy / 3.5-flash-lite | 2 submission(s), first rejected: schema: ('rationale',): Field required | 10 / 0 | 0/0, 0 | ad_128@scope_825 $80; $80 |
| case_291 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_128@scope_475 $160; $0 |
| case_293 | PASS after retry | easy / 3.5-flash-lite | 2 submission(s), first rejected: the booking-menu items you funded are not the best feasible combinatio | 12 / 0 | 0/0, 0 | ad_12@scope_292 $60; ad_13@scope_291 $60; $0 |
| case_294 | PASS, escalated | hard / 4-hydrogen | 3 submission(s), first rejected: the question asks for a test: add a proposed comparison | 9 / 0 | 1/1, 1 | ad_152@scope_150 $145; $0 |
| case_295 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_01@scope_828 $120; $0 |
| case_296 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_124@scope_1402 $155; $0 |
| case_297 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_127@scope_831 $160; $0 |
| case_298 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_34@scope_477 $75; $75 |
| case_299 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_135@scope_478 $125; $0 |
| case_300 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/1, 1 | ad_107@scope_1223 $140; $0 |
| case_302 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 9 / 0 | 1/0, 1 | ad_117@scope_229 $150; $0 |
| case_303 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: creative reference text 'swipe inventory is signed for the full stack  | 10 / 0 | 0/0, 1 | ad_33@scope_1225 $150; $0 |
| case_304 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 8 / 0 | 0/0, 1 | ad_123@scope_1227 $155; $0 |
| case_305 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_213@scope_1229 $120; $0 |
| case_306 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_63@scope_1232 $140; $0 |
| case_307 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_42@scope_480 $151; $9 |
| case_308 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_131@scope_482 $112; $8 |
| case_309 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_38@scope_484 $155; $0 |
| case_311 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_132@scope_486 $60; $60 |
| case_312 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_67@scope_838 $145; $0 |
| case_313 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/1, 1 | ad_81@scope_1403 $95; ad_82@scope_1404 $65; $0 |
| case_314 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_139@scope_1235 $130; $0 |
| case_315 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_117@scope_487 $150; $0 |
| case_316 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 0/0, 0 | ad_25@scope_843 $140; $0 |
| case_317 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 8 / 0 | 1/1, 1 | ad_151@scope_148 $145; $0 |
| case_318 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_154@scope_156 $155; $0 |
| case_319 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the proposed test compares different ads (ad_154, ad_37): test one cha | 14 / 0 | 0/1, 1 | ad_37@scope_1405 $92; ad_38@scope_1406 $63; $0 |
| case_320 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/1, 1 | ad_117@scope_1407 $55; ad_118@scope_1408 $85; $10 |
| case_322 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_102@scope_488 $135; $0 |
| case_323 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_05@scope_490 $120; $0 |
| case_325 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_46@scope_1238 $120; $0 |
| case_326 | PASS, escalated | hard / 4-hydrogen | 3 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 9 / 0 | 0/0, 1 | ad_58@scope_1240 $135; $0 |
| case_327 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_86@scope_492 $60; $60 |
| case_328 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/1, 1 | ad_117@scope_1409 $90; ad_118@scope_1410 $60; $0 |
| case_329 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_72@scope_493 $150; $0 |
| case_330 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_21@scope_848 $67; ad_23@scope_849 $35; $33 |
| case_331 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_85@scope_1243 $120; $0 |
| case_332 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: citation 'ad_limit_546' does not exist | 12 / 0 | 0/1, 1 | ad_46@scope_1411 $70; ad_47@scope_1412 $50; $0 |
| case_333 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_72@scope_1413 $85; ad_71@scope_1414 $65; $0 |
| case_334 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/0, 0 | ad_23@scope_850 $67; ad_23@scope_851 $35; $33 |
| case_335 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_34@scope_853 $75; $75 |
| case_336 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_63@scope_1246 $140; $0 |
| case_337 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/1, 1 | ad_149@scope_144 $140; $0 |
| case_339 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_50@scope_498 $125; $0 |
| case_340 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_113@scope_854 $145; $0 |
| case_342 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_101@scope_860 $135; $0 |
| case_343 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_82@scope_500 $160; $0 |
| case_346 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_93@scope_504 $125; $0 |
| case_347 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 1/0, 1 | ad_155@scope_158 $155; $0 |
| case_348 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_33@scope_506 $150; $0 |
| case_349 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_25@scope_507 $140; $0 |
| case_350 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_81@scope_1249 $160; $0 |
| case_351 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_38@scope_865 $155; $0 |
| case_352 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/1, 1 | ad_28@scope_299 $69; ad_29@scope_300 $75; $71 |
| case_353 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_107@scope_867 $70; ad_108@scope_868 $35; $35 |
| case_354 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_54@scope_1252 $130; $0 |
| case_355 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_187@scope_248 $130; $0 |
| case_358 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_140@scope_509 $130; $0 |
| case_359 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_117@scope_1255 $150; $0 |
| case_360 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_68@scope_511 $145; $0 |
| case_361 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_85@scope_513 $120; $0 |
| case_362 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_37@scope_874 $155; $0 |
| case_364 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_123@scope_1258 $155; $0 |
| case_365 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_127@scope_877 $160; $0 |
| case_366 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_29@scope_517 $72; $73 |
| case_367 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_12@scope_880 $65; $65 |
| case_370 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_42@scope_884 $80; $80 |
| case_371 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/1, 1 | ad_75@scope_1261 $155; $0 |
| case_372 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_118@scope_886 $150; $0 |
| case_374 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_33@scope_305 $88; ad_34@scope_306 $82; $37 |
| case_375 | PASS, escalated | hard / 4-hydrogen | 3 submission(s), first rejected: the proposed test compares different ads (ad_113, ad_114): test one ch | 12 / 0 | 0/1, 1 | ad_113@scope_1415 $82; ad_114@scope_1416 $63; $0 |
| case_376 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_205@scope_1263 $140; $0 |
| case_377 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/1, 1 | ad_13@scope_1266 $130; $0 |
| case_378 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_175@scope_215 $135; $0 |
| case_379 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a proposed comparison must have comparison_id null | 10 / 0 | 1/1, 1 | ad_207@scope_1268 $125; $0 |
| case_380 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_21@scope_521 $135; $0 |
| case_382 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_107@scope_525 $140; $0 |
| case_383 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/1, 1 | ad_85@scope_1417 $70; ad_86@scope_1418 $50; $0 |
| case_384 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_92@scope_1271 $125; $0 |
| case_385 | PASS after retry | easy / 3.5-flash-lite | 2 submission(s), first rejected: schema: ('rationale',): Field required | 10 / 0 | 0/0, 0 | ad_98@scope_891 $65; $65 |
| case_386 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/1, 1 | ad_107@scope_1419 $80; ad_108@scope_1420 $60; $0 |
| case_387 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_81@scope_892 $160; $0 |
| case_388 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_216@scope_1273 $120; $0 |
| case_389 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_54@scope_527 $130; $0 |
| case_390 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_118@scope_529 $75; $75 |
| case_391 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_220@scope_1275 $160; $0 |
| case_392 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: creative reference text "building apis in financial services? get the  | 12 / 0 | 0/1, 1 | ad_24@scope_1421 $80; ad_25@scope_1422 $60; $0 |
| case_393 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the proposed test compares different ads (ad_01, ad_144): test one cha | 9 / 0 | 1/1, 1 | ad_144@scope_129 $120; $0 |
| case_394 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_1690', 'delivery_1689'] are not arm IDs of ab-test_394 | 12 / 0 | 1/1, 1 | ad_193@scope_896 $130; $0 |
| case_395 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_86@scope_530 $120; $0 |
| case_396 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_46@scope_898 $60; ad_47@scope_899 $35; $25 |
| case_397 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_208@scope_1277 $160; $0 |
| case_398 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_135@scope_900 $125; $0 |
| case_399 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 9 / 0 | 1/0, 1 | ad_123@scope_233 $155; $0 |
| case_400 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_46@scope_902 $120; $0 |
| case_401 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_46@scope_1423 $70; ad_47@scope_1424 $50; $0 |
| case_402 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/1, 1 | ad_67@scope_1425 $52; ad_68@scope_1426 $83; $10 |
| case_404 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 15 / 0 | 0/1, 1 | ad_67@scope_1427 $87; ad_68@scope_1428 $58; $0 |
| case_406 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 9 / 0 | 0/1, 1 | ad_114@scope_534 $72; $73 |
| case_407 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 8 / 0 | 0/0, 1 | ad_50@scope_1279 $125; $0 |
| case_408 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_114@scope_536 $145; $0 |
| case_409 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_2238', 'delivery_2239'] are not arm IDs of ab-test_409 | 11 / 0 | 1/1, 1 | ad_213@scope_1281 $120; $0 |
| case_411 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/1, 1 | ad_171@scope_202 $120; $0 |
| case_412 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 12 / 0 | 1/1, 1 | ad_146@scope_135 $130; $0 |
| case_413 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_127, which is not a peer ad of this campai | 7 / 0 | 0/0, 0 | ad_127@scope_1284 $160; $0 |
| case_414 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_92@scope_321 $73; ad_93@scope_322 $70; $41 |
| case_415 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_166@scope_185 $145; $0 |
| case_416 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/1, 1 | ad_107@scope_1429 $80; ad_108@scope_1430 $60; $0 |
| case_417 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_24@scope_540 $140; $0 |
| case_418 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_72@scope_542 $150; $0 |
| case_419 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_01@scope_906 $60; ad_05@scope_907 $35; $25 |
| case_421 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_24@scope_546 $140; $0 |
| case_422 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_01@scope_547 $120; $0 |
| case_423 | PASS after retry | easy / 3.5-flash-lite | 2 submission(s), first rejected: schema: ('rationale',): Field required | 11 / 0 | 0/0, 0 | ad_64@scope_909 $70; $70 |
| case_424 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 9 / 0 | 1/0, 1 | ad_157@scope_165 $120; $0 |
| case_425 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_97, which is not a peer ad of this campaig | 9 / 0 | 0/0, 0 | ad_97@scope_1287 $130; $0 |
| case_426 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_21@scope_297 $58; ad_23@scope_298 $77; $46 |
| case_427 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_185@scope_244 $125; $0 |
| case_429 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | nothing funded; $140 |
| case_430 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_67@scope_913 $72; ad_68@scope_914 $35; $38 |
| case_431 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_24@scope_550 $140; $0 |
| case_432 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 9 / 0 | 0/1, 1 | ad_23@scope_552 $67; $68 |
| case_433 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/1, 1 | ad_24@scope_253 $110; $30 |
| case_434 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_64@scope_918 $140; $0 |
| case_435 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_220@scope_1289 $160; $0 |
| case_436 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_68@scope_920 $72; $73 |
| case_437 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the creative recommendation must target a funded ad or the ad in your  | 9 / 0 | 1/0, 1 | ad_127@scope_237 $160; $0 |
| case_438 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the proposed test compares different ads (ad_163, ad_61): test one cha | 11 / 0 | 1/1, 2 | ad_163@scope_179 $135; $0 |
| case_440 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_29@scope_556 $138; $7 |
| case_441 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_47@scope_921 $60; ad_47@scope_922 $35; $25 |
| case_442 | PASS after retry | easy / 3.5-flash-lite | 2 submission(s), first rejected: the booking-menu items you funded are not the best feasible combinatio | 12 / 0 | 0/0, 0 | ad_13@scope_293 $60; ad_12@scope_294 $60; $0 |
| case_443 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_63@scope_923 $140; $0 |
| case_444 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/0, 0 | ad_85@scope_925 $60; ad_86@scope_926 $35; $25 |
| case_446 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_102@scope_323 $51; ad_101@scope_324 $71; $54 |
| case_447 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_05@scope_930 $120; $0 |
| case_448 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_97, which is not a peer ad of this campaig | 9 / 0 | 0/0, 0 | ad_97@scope_1292 $130; $0 |
| case_449 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_173@scope_206 $125; $0 |
| case_450 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_128@scope_933 $160; $0 |
| case_451 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 1 | ad_50@scope_1294 $125; $0 |
| case_452 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 9 / 0 | 0/0, 1 | ad_71@scope_1296 $150; $0 |
| case_453 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_98@scope_558 $130; $0 |
| case_454 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: creative reference text 'iphone-trade-in-1446205074020714.jpg: silver  | 11 / 0 | 1/1, 1 | ad_215@scope_1299 $155; $0 |
| case_455 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_216@scope_1301 $120; $0 |
| case_456 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 2 | ad_195@scope_1303 $160; $0 |
| case_457 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 1/0, 1 | ad_167@scope_189 $150; $0 |
| case_458 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_159@scope_169 $125; $0 |
| case_459 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 9 / 0 | 0/1, 1 | ad_24@scope_1306 $110; $30 |
| case_460 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_123@scope_935 $155; $0 |
| case_461 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_97@scope_560 $130; $0 |
| case_462 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_11@scope_939 $62; $63 |
| case_463 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_92@scope_940 $62; ad_93@scope_941 $35; $28 |
| case_464 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_11@scope_943 $125; $0 |
| case_465 | PASS, escalated | hard / 4-hydrogen | 3 submission(s), first rejected: the proposed test compares different ads (ad_154, ad_37): test one cha | 14 / 0 | 0/1, 1 | ad_37@scope_1431 $57; ad_38@scope_1432 $88; $10 |
| case_466 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_11@scope_562 $125; $0 |
| case_467 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_13@scope_945 $130; $0 |
| case_468 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_123@scope_947 $155; $0 |
| case_469 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_37@scope_1309 $155; $0 |
| case_470 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | nothing funded; $135 |
| case_471 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_561', 'delivery_562'] are not arm IDs of ab-test_471 | 9 / 0 | 1/0, 1 | ad_153@scope_152 $150; $0 |
| case_472 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_51@scope_949 $62; ad_51@scope_950 $35; $28 |
| case_473 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_38@scope_952 $77; $78 |
| case_474 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_182@scope_231 $155; $0 |
| case_477 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_12@scope_568 $116; $14 |
| case_479 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_181@scope_227 $150; $0 |
| case_480 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_58@scope_955 $135; $0 |
| case_481 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_107@scope_572 $140; $0 |
| case_482 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_101@scope_574 $67; $68 |
| case_483 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_67, which is not a peer ad of this campaig | 8 / 0 | 0/0, 0 | ad_67@scope_1312 $145; $0 |
| case_484 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_63@scope_957 $140; $0 |
| case_485 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_46@scope_1315 $120; $0 |
| case_486 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 10 / 0 | 1/1, 1 | ad_165@scope_183 $140; $0 |
| case_487 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_05@scope_576 $60; $60 |
| case_488 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_75@scope_961 $155; $0 |
| case_490 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_75@scope_317 $85; ad_76@scope_318 $78; $41 |
| case_491 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_132@scope_964 $120; $0 |
| case_492 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_124@scope_967 $77; $78 |
| case_494 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/1, 1 | ad_09@scope_1318 $125; $0 |
| case_495 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the amounts are not what fill_budget computes for your order: submit f | 12 / 0 | 0/1, 1 | ad_131@scope_1433 $70; ad_132@scope_1434 $50; $0 |
| case_497 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_113@scope_581 $145; $0 |
| case_498 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_68@scope_583 $72; $73 |
| case_499 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_41@scope_970 $160; $0 |
| case_500 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_139@scope_1435 $75; ad_140@scope_1436 $55; $0 |
| case_501 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_164@scope_181 $140; $0 |
| case_502 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 0/0, 0 | ad_01@scope_1321 $120; $0 |
| case_503 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_186@scope_246 $125; $0 |
| case_505 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_117@scope_975 $75; ad_118@scope_976 $35; $40 |
| case_507 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_37@scope_586 $155; $0 |
| case_510 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_132@scope_590 $120; $0 |
| case_512 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_11@scope_980 $62; ad_11@scope_981 $35; $28 |
| case_513 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: creative reference text "tiramisu-teas-1-1714832280077078-02.jpg, 1 te | 10 / 0 | 0/0, 1 | ad_102@scope_1323 $135; $0 |
| case_514 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_93@scope_983 $62; $63 |
| case_515 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_72@scope_1437 $85; ad_71@scope_1438 $65; $0 |
| case_516 | PASS, escalated | hard / 4-hydrogen | 3 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 8 / 0 | 0/0, 1 | ad_09@scope_1325 $125; $0 |
| case_517 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_33, which is not a peer ad of this campaig | 9 / 0 | 0/0, 0 | ad_33@scope_1328 $150; $0 |
| case_518 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_127@scope_594 $160; $0 |
| case_519 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 0/0, 0 | ad_24@scope_984 $140; $0 |
| case_520 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_13@scope_596 $123; $7 |
| case_521 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_75@scope_598 $155; $0 |
| case_522 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_93@scope_600 $62; $63 |
| case_523 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_85@scope_1439 $70; ad_86@scope_1440 $50; $0 |
| case_525 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_108@scope_601 $70; $70 |
| case_526 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_97@scope_990 $65; ad_98@scope_991 $35; $30 |
| case_528 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_174@scope_211 $130; $0 |
| case_529 | PASS after retry | easy / 3.5-flash-lite | 2 submission(s), first rejected: schema: ('allocations', 0, 'ad_variant_id'): Field required | 13 / 0 | 0/0, 0 | ad_93@scope_994 $62; ad_93@scope_995 $35; $28 |
| case_531 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_177@scope_219 $140; $0 |
| case_532 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_11@scope_1441 $125; $0 |
| case_533 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/1, 1 | ad_41@scope_1442 $60; ad_42@scope_1443 $90; $10 |
| case_534 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names delivery_2308, which is not a peer ad of this | 8 / 0 | 0/0, 0 | ad_131@scope_1331 $120; $0 |
| case_535 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_63@scope_605 $140; $0 |
| case_536 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_2310', 'delivery_2309'] are not arm IDs of ab-test_536 | 10 / 0 | 1/1, 1 | ad_205@scope_1333 $140; $0 |
| case_537 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_55@scope_996 $65; ad_55@scope_997 $35; $30 |
| case_538 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_23@scope_999 $135; $0 |
| case_539 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 1/0, 1 | ad_143@scope_127 $120; $0 |
| case_541 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_139@scope_250 $130; $0 |
| case_542 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_108@scope_606 $140; $0 |
| case_543 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_85@scope_1003 $120; $0 |
| case_544 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_117@scope_1006 $150; $0 |
| case_545 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_98@scope_608 $65; $65 |
| case_546 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_29@scope_1008 $72; ad_29@scope_1009 $35; $38 |
| case_547 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_124@scope_1011 $155; $0 |
| case_548 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_113@scope_609 $145; $0 |
| case_550 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_529', 'delivery_530'] are not arm IDs of ab-test_550 | 8 / 0 | 1/0, 1 | ad_145@scope_131 $125; $0 |
| case_551 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_136@scope_613 $125; $0 |
| case_552 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_63@scope_1013 $70; ad_64@scope_1014 $35; $35 |
| case_553 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_139@scope_615 $130; $0 |
| case_554 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_114@scope_617 $145; $0 |
| case_555 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_64@scope_619 $70; $70 |
| case_556 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/0, 0 | ad_28@scope_1015 $72; ad_29@scope_1016 $35; $38 |
| case_557 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_51@scope_1018 $62; $63 |
| case_559 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_51@scope_622 $62; $63 |
| case_561 | PASS, escalated | hard / 4-hydrogen | 3 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 10 / 0 | 1/0, 1 | ad_67@scope_187 $145; $0 |
| case_562 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_54@scope_623 $130; $0 |
| case_565 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the question asks for a test: add a proposed comparison | 12 / 0 | 1/1, 1 | ad_184@scope_239 $120; $0 |
| case_567 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_37@scope_1025 $155; $0 |
| case_568 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_09@scope_627 $125; $0 |
| case_569 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_51@scope_1444 $125; $0 |
| case_570 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 1 | ad_12@scope_1335 $130; $0 |
| case_571 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: creative reference text 'a man dressed in a postal uniform stands insi | 9 / 0 | 0/1, 1 | ad_23@scope_628 $67; $68 |
| case_572 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the question asks for a creative change or a test: add the creative re | 8 / 0 | 0/0, 1 | ad_131@scope_1337 $120; $0 |
| case_573 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_113@scope_1340 $145; $0 |
| case_574 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_33@scope_1027 $150; $0 |
| case_575 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/0, 0 | ad_34@scope_1029 $75; ad_34@scope_1030 $35; $40 |
| case_576 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_61@scope_1032 $67; $68 |
| case_577 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_51@scope_630 $125; $0 |
| case_578 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/1, 1 | ad_108@scope_632 $70; $70 |
| case_579 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_210@scope_1342 $140; $0 |
| case_580 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_82@scope_634 $160; $0 |
| case_581 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 1 | ad_67@scope_1344 $145; $0 |
| case_582 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_72, which is not a peer ad of this campaig | 9 / 0 | 0/0, 0 | ad_72@scope_1347 $150; $0 |
| case_584 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_42@scope_1033 $80; ad_42@scope_1034 $35; $45 |
| case_585 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_118@scope_1035 $75; ad_118@scope_1036 $35; $40 |
| case_586 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_75@scope_638 $139; $16 |
| case_587 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_58@scope_1351 $135; $0 |
| case_588 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/1, 1 | ad_219@scope_1353 $125; $0 |
| case_589 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_50@scope_1037 $125; $0 |
| case_590 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_131@scope_640 $120; $0 |
| case_591 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_124@scope_1039 $77; ad_124@scope_1040 $35; $43 |
| case_592 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/1, 1 | ad_75@scope_315 $69; ad_76@scope_316 $78; $57 |
| case_593 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_139@scope_1041 $130; $0 |
| case_595 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 1 | ad_71@scope_1355 $150; $0 |
| case_596 | PASS, escalated | hard / 4-hydrogen | 3 submission(s), first rejected: the proposed test compares different ads (ad_156, ad_41): test one cha | 9 / 0 | 1/1, 1 | ad_41@scope_162 $160; $0 |
| case_597 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_11@scope_642 $62; $63 |
| case_598 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: citation 'estimate_test' does not exist | 13 / 0 | 0/1, 1 | ad_33@scope_303 $60; ad_34@scope_304 $82; $65 |
| case_599 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 1 | ad_58@scope_1358 $135; $0 |
| case_600 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the proposed test compares different ads (ad_164, ad_63): test one cha | 14 / 0 | 0/1, 1 | ad_63@scope_1445 $50; ad_64@scope_1446 $80; $10 |
| case_601 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: a creative recommendation with a reference needs its source: set sourc | 10 / 0 | 0/0, 1 | ad_13@scope_1361 $130; $0 |
| case_602 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_131@scope_1047 $120; $0 |
| case_603 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_67@scope_1050 $145; $0 |
| case_604 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_71@scope_644 $150; $0 |
| case_605 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_68@scope_1053 $72; ad_68@scope_1054 $35; $38 |
| case_606 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: peer_comparability names ad_50, which is not a peer ad of this campaig | 9 / 0 | 0/0, 0 | ad_50@scope_1364 $125; $0 |
| case_607 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_37@scope_1367 $155; $0 |
| case_608 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_29@scope_1056 $145; $0 |
| case_609 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_140@scope_646 $65; $65 |
| case_610 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 1 | ad_123@scope_1369 $155; $0 |
| case_611 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 0/0, 0 | ad_135@scope_1058 $125; $0 |
| case_612 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_2361', 'delivery_2360'] are not arm IDs of ab-test_612 | 10 / 0 | 1/1, 1 | ad_197@scope_1371 $145; $0 |
| case_613 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 1/0, 1 | ad_180@scope_225 $145; $0 |
| case_614 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 11 / 0 | 0/0, 1 | ad_21@scope_1373 $116; ad_23@scope_1373 $19; $0 |
| case_617 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_92@scope_1066 $125; $0 |
| case_618 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the proposed test compares different ads (ad_41, ad_45): test one chan | 14 / 0 | 0/1, 1 | ad_41@scope_1447 $95; ad_42@scope_1448 $65; $0 |
| case_619 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_82@scope_647 $80; $80 |
| case_620 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 13 / 0 | 0/0, 0 | ad_64@scope_1068 $70; ad_64@scope_1069 $35; $35 |
| case_621 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_85@scope_648 $120; $0 |
| case_622 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_97@scope_1070 $130; $0 |
| case_624 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_117@scope_1074 $150; $0 |
| case_625 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: your allocation differs from the plan the evidence supports for this o | 10 / 0 | 0/0, 1 | ad_75@scope_1375 $155; $0 |
| case_626 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 9 / 0 | 0/0, 0 | ad_81@scope_649 $160; $0 |
| case_627 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/1, 1 | ad_203@scope_1377 $130; $0 |
| case_628 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: the proposed test compares different ads (ad_81, ad_84): test one chan | 14 / 0 | 0/1, 1 | ad_81@scope_1449 $60; ad_82@scope_1450 $90; $10 |
| case_629 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 10 / 0 | 0/0, 0 | ad_76@scope_1078 $77; $78 |
| case_631 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 14 / 0 | 0/1, 1 | ad_97@scope_1451 $80; ad_98@scope_1452 $50; $0 |
| case_632 | PASS after retry | hard / 3.5-flash-lite | 2 submission(s), first rejected: arms ['delivery_625', 'delivery_626'] are not arm IDs of ab-test_632 | 9 / 0 | 1/0, 1 | ad_168@scope_194 $155; $0 |
| case_634 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_37@scope_653 $155; $0 |
| case_635 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 0/0, 0 | ad_139@scope_654 $130; $0 |
| case_638 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 12 / 0 | 1/0, 1 | ad_188@scope_1453 $150; $0 |
| case_639 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 11 / 0 | 1/0, 1 | ad_188@scope_1455 $150; $0 |
| case_640 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 1/0, 0 | ad_189@scope_1458 $120; $0 |
| case_641 | PASS | hard / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 1/0, 0 | ad_190@scope_1460 $120; $0 |
| case_642 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 7 / 0 | 0/0, 0 | ad_107@scope_1462 $140; $0 |
| case_643 | PASS | easy / 3.5-flash-lite | 1 submission(s) | 8 / 0 | 1/0, 0 | ad_107@scope_1464 $140; $0 |
