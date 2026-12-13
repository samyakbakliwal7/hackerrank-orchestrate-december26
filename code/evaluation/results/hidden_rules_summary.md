# Hidden-rules extraction (D-3)

Cases: 537 · status: {'ok': 536, 'repaired': 1} · attempts: {1: 536, 2: 1}

## What the questions ask for

| asks_for | Cases |
|---|---|
| allocation | 479 |
| test_proposal | 153 |
| creative_recommendation | 100 |
| ab_review | 97 |
| placement_fit | 72 |
| peer_benchmark | 59 |
| what_if_calculation | 15 |

## Extracted rules

| Field | Cases | Values |
|---|---|---|
| unit_values | 6 | 12 ad values; with effective date: 12 |
| min_confirmed_outcomes | 40 | {8: 8, 9: 10, 10: 10, 11: 12} |
| max_bookings | 27 | {1: 27} |
| whole_blocks_only | 11 | |
| projection_rounding | 20 | {'down': 20} |
| secondary_report_rule = latest_with_value | 1 | |
| extra_metric_checks | 2 | {'live_mode_misrouting_rate <= 0': 2} |
| test_terms | 22 | per-arm media: {24.0: 4, 27.0: 4, 32.0: 2, 20.0: 2, 28.0: 2, 25.0: 2}; fees: {6.0: 2, 12.0: 2, 16.0: 2}; result date: 6; test scope: 17 |
| no rule at all | 438 | |

## Cross-check against regex detectors

| Field | Regex fired | Model agrees |
|---|---|---|
| unit_values | 6 | 6/6 |
| min_confirmed_outcomes | 40 | 40/40 |
| whole_blocks_only | 10 | 10/10 |
| max_bookings | 10 | 10/10 |
| projection_rounding | 10 | 10/10 |
| test_terms.media_per_arm_usd | 15 | 15/15 |
| test_terms.one_time_fees_usd | 6 | 6/6 |
| secondary_report_rule | 1 | 1/1 |
| booking_menu | 2 | 2/2 |
| extra_metric_checks | 2 | 2/2 |

## Repaired or failed cases (1)

- case_442 [repaired, 2 attempts]: extra_metric_checks repeats the request's own metric seven_day_uninstall_rate; remove it

## Usage this run

Live calls 538, cache hits 0; tokens in 1,525,436, out 72,576, thinking 232,596; cost $4.5103 (Prices per 1M tokens as supplied by the user on 2026-12-12; thinking tokens billed as output.)
