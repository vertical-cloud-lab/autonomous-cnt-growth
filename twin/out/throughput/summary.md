# Twin facility throughput (written by `python -m twin.throughput report`)

Stub policy (random recipes in the full box, indentation on every forest; `random_sem`: the SEM too) and stub truth. Per operating year: from the ready day (triangular, day 60 to 100) to the horizon. 'Tested by year N' counts from day 0, so year 1 loses the days before the facility is ready.

| Case | Seeds | Tested a year (mean, P5 to P95) | Grown a year | Tested by year 1 | by year 2 | by year 5 | by year 10 | Busiest station | Cell lost most to | Person-h a week |
|---|---|---|---|---|---|---|---|---|---|---|
| Two growth cells, evaporator, 144-pocket hotel (5 y) | 16 | 11,039 (10,678 to 11,334) | 11,039 | 8,615 | 19,579 | 52,672 | - | growth (72 %) | held by a shared fault or task | 27.6 |
| Two growth cells, evaporator, 72-pocket hotel (5 y) | 16 | 10,086 (9,832 to 10,281) | 10,086 | 7,820 | 17,775 | 48,124 | - | growth (66 %) | hotel empty, coupons in stock | 26.2 |
| Operations model's case (ops recipe, ready on day 0) (1 y) | 16 | 5,773 (5,442 to 6,074) | 5,773 | 5,773 | - | - | - | growth (76 %) | waiting for a person (fault) | 23.7 |
| Proposed with the in-cell evaporator (5 y) | 16 | 5,546 (5,195 to 5,825) | 5,546 | 4,310 | 9,858 | 26,462 | - | growth (75 %) | waiting for a person (fault) | 19.4 |
| Evaporator, benchtop SEM on every forest (5 y) | 16 | 5,495 (5,234 to 5,707) | 5,495 | 4,326 | 9,896 | 26,220 | - | growth (74 %) | waiting for a person (fault) | 19.3 |
| Proposed: 1 cell, 72-pocket hotel, cleanroom coupons, metrology, indenter (10 y) | 16 | 5,459 (5,233 to 5,614) | 5,459 | 4,262 | 9,657 | 25,972 | 53,336 | growth (74 %) | waiting for a person (fault) | 22.5 |
| Proposed: 1 cell, 72-pocket hotel, cleanroom coupons, metrology, indenter (5 y) | 16 | 5,443 (5,001 to 5,713) | 5,443 | 4,262 | 9,657 | 25,972 | - | growth (74 %) | waiting for a person (fault) | 21.9 |
| 24-pocket hotel as drawn (5 y) | 16 | 4,412 (4,167 to 4,630) | 4,412 | 3,457 | 7,839 | 21,053 | - | growth (61 %) | hotel empty, coupons in stock | 19.7 |
| Unattended on weeknights only (5 y) | 16 | 3,513 (3,356 to 3,639) | 3,513 | 2,762 | 6,263 | 16,761 | - | growth (49 %) | not allowed to run (policy) | 17.6 |
| Runs only in staffed hours (5 y) | 16 | 1,389 (1,345 to 1,441) | 1,389 | 1,066 | 2,456 | 6,630 | - | growth (21 %) | not allowed to run (policy) | 12.6 |
| Proposed, 70 % of requests outside the approved envelope (sign-off at 8:30) (5 y) | 16 | 1,044 (992 to 1,082) | 1,044 | 812 | 1,852 | 4,980 | - | growth (17 %) | waiting for a decision window (sign-off) | 11.8 |
| Conventional lab (hot-wall furnace by hand, half the forests indented on a shared indenter) (10 y) | 16 | 371 (365 to 376) | 742 | 282 | 655 | 1,755 | 3,624 | furnace (19 %) | closed (people's hours) | 27.8 |
| Conventional lab (hot-wall furnace by hand, half the forests indented on a shared indenter) (5 y) | 16 | 368 (358 to 376) | 740 | 282 | 655 | 1,755 | - | furnace (19 %) | closed (people's hours) | 27.1 |
