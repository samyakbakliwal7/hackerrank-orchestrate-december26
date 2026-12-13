# Stress test: hardest cases rerun fresh (no cache)

100 cases (5 fallbacks, 67 retries, 9 escalations of the main run, 19 hard fill cases). Setup E, fresh cache namespace `stress_E_20261212231823`, wall time 183s.

| Result | Cases |
|---|---|
| Accepted on the first submission | 61 |
| Accepted after a rejection (same model) | 33 |
| Escalated to Hydrogen (accepted there) | 6 (6) |
| Fallback to the engine row (errors) | 0 (0) |
| Cost (live calls, incl. creative descriptions) | $1.87 ($0.0187 per case) |
| Same allocations + unallocated as the main run | 100/100 |
| Same decisions (allocations, metrics, analyzed tests, proposed test yes/no, creative ads) | 79/100 |
| Differences by part | {'creative_ads': 21} |

## Cases that differ

### case_153 (retries) differs in: creative_ads
- creative_ads: main ['ad_54'] · stress ['ad_55']
- stress outcome: accepted, first try True, escalated False
### case_165 (retries) differs in: creative_ads
- creative_ads: main ['None'] · stress ['ad_136']
- stress outcome: accepted, first try False, escalated False
### case_219 (retries) differs in: creative_ads
- creative_ads: main ['None'] · stress ['ad_13']
- stress outcome: accepted, first try False, escalated True
### case_260 (retries) differs in: creative_ads
- creative_ads: main ['ad_46'] · stress ['ad_47']
- stress outcome: accepted, first try False, escalated False
### case_319 (retries) differs in: creative_ads
- creative_ads: main ['ad_37'] · stress ['None']
- stress outcome: accepted, first try False, escalated False
### case_374 (retries) differs in: creative_ads
- creative_ads: main ['ad_34'] · stress ['ad_33']
- stress outcome: accepted, first try True, escalated False
### case_375 (retries) differs in: creative_ads
- creative_ads: main ['ad_114'] · stress ['ad_113']
- stress outcome: accepted, first try False, escalated False
### case_386 (retries) differs in: creative_ads
- creative_ads: main ['ad_108'] · stress ['ad_107']
- stress outcome: accepted, first try False, escalated False
### case_392 (retries) differs in: creative_ads
- creative_ads: main ['None'] · stress ['ad_24']
- stress outcome: accepted, first try False, escalated False
### case_404 (retries) differs in: creative_ads
- creative_ads: main ['None'] · stress ['ad_68']
- stress outcome: accepted, first try True, escalated False
### case_452 (retries) differs in: creative_ads
- creative_ads: main ['ad_72'] · stress ['ad_71']
- stress outcome: accepted, first try True, escalated False
### case_47 (retries) differs in: creative_ads
- creative_ads: main ['ad_162'] · stress ['None', 'ad_162']
- stress outcome: accepted, first try False, escalated False
### case_500 (retries) differs in: creative_ads
- creative_ads: main ['ad_140'] · stress ['ad_139']
- stress outcome: accepted, first try False, escalated False
### case_503 (retries) differs in: creative_ads
- creative_ads: main ['ad_186'] · stress []
- stress outcome: accepted, first try False, escalated True
### case_533 (retries) differs in: creative_ads
- creative_ads: main ['ad_41'] · stress ['ad_42']
- stress outcome: accepted, first try True, escalated False
### case_82 (retries) differs in: creative_ads
- creative_ads: main ['None'] · stress ['ad_136']
- stress outcome: accepted, first try True, escalated False
### case_83 (retries) differs in: creative_ads
- creative_ads: main ['ad_75'] · stress ['ad_75', 'ad_76']
- stress outcome: accepted, first try False, escalated False
### case_143 (escalations) differs in: creative_ads
- creative_ads: main ['ad_114'] · stress ['ad_113']
- stress outcome: accepted, first try False, escalated False
### case_232 (escalations) differs in: creative_ads
- creative_ads: main ['ad_102'] · stress ['ad_101']
- stress outcome: accepted, first try False, escalated False
### case_416 (escalations) differs in: creative_ads
- creative_ads: main ['ad_107'] · stress ['ad_108']
- stress outcome: accepted, first try True, escalated False
### case_58 (escalations) differs in: creative_ads
- creative_ads: main ['ad_131'] · stress ['ad_184']
- stress outcome: accepted, first try False, escalated False
