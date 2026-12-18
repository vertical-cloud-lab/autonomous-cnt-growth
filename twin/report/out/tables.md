# Twin report tables (preliminary: stand-in campaigns, not the ORC grid)

Made by `python twin/report/compare.py` from stand-in campaigns (twin/report/standin.py) on PR 70's campaign virtual lab; not the ORC grid. Seeds per arm: auto_ofat 16, auto 16, conv_bo 16, conv_w 16, conv 16. True maximum 2,532 um; the hot-wall furnace's own maximum 419 um.

## 1. Throughput (median over seeds, 10th to 90th percentile)

| Arm | Year 1 forests | Year 1 tested | Year 2 forests | Year 2 tested | Year 5 forests | Year 5 tested |
|---|---|---|---|---|---|---|
| autonomous lab, one factor at a time | 3,012 (2,772 to 3,219) | 3,014 (2,774 to 3,221) | 3,710 (3,392 to 4,045) | 3,710 (3,392 to 4,045) | 3,802 (3,425 to 4,028) | 3,802 (3,425 to 4,028) |
| autonomous lab, qNIPV then log EI | 2,072 (1,862 to 2,232) | 2,406 (2,144 to 2,572) | 3,603 (3,289 to 3,841) | 3,603 (3,289 to 3,841) | 3,598 (3,276 to 3,816) | 3,598 (3,276 to 3,816) |
| conventional lab, qNIPV then log EI | 366 (356 to 370) | 200 (188 to 211) | 503 (496 to 516) | 252 (240 to 264) | 493 (486 to 499) | 245 (228 to 254) |
| conventional lab with water set (bubbler), one factor at a time | 492 (478 to 503) | 250 (237 to 268) | 498 (484 to 518) | 250 (232 to 264) | 492 (479 to 503) | 245 (228 to 256) |
| conventional lab, one factor at a time | 490 (483 to 502) | 249 (240 to 263) | 499 (486 to 516) | 254 (237 to 262) | 492 (481 to 504) | 241 (230 to 254) |

## 2. Dataset quality: model error against the hidden truth (median, interquartile range)

RMSE of ln(height + 1 um) on 2,048 held-out recipes. *All recipes*: the whole 10-input space. *Furnace recipes*: recipes a hot-wall tube furnace can run (no He, water not set, gas heated with the substrate), the like-with-like test set. Coverage: share of held-out truths inside the 90 % interval (0.90 is calibrated).

| Arm | Day 182 all | Day 365 all | Day 730 all | Day 1826 all | Day 365 furnace | Day 1826 furnace | Coverage day 365 | Coverage day 1826 |
|---|---|---|---|---|---|---|---|---|
| autonomous lab, one factor at a time | 1.13 (1.09 to 1.26) | 1.10 (1.00 to 1.24) | 1.08 (0.98 to 1.19) | 1.13 (0.99 to 1.30) | 0.82 (0.75 to 0.99) | 0.80 (0.68 to 0.99) | 0.67 (0.55 to 0.71) | 0.42 (0.40 to 0.54) |
| autonomous lab, qNIPV then log EI | 0.38 (0.37 to 0.38) | 0.38 (0.37 to 0.40) | 0.40 (0.38 to 0.41) | 0.47 (0.42 to 0.49) | 0.41 (0.39 to 0.45) | 0.56 (0.52 to 0.61) | 0.89 (0.89 to 0.91) | 0.64 (0.59 to 0.69) |
| conventional lab, qNIPV then log EI | 2.62 (2.16 to 3.37) | 2.42 (1.96 to 3.85) | 3.02 (2.09 to 3.52) | 2.29 (1.93 to 2.98) | 0.30 (0.29 to 0.33) | 0.34 (0.33 to 0.35) | 0.83 (0.75 to 0.89) | 0.86 (0.80 to 0.89) |
| conventional lab with water set (bubbler), one factor at a time | 1.54 (1.43 to 1.66) | 1.56 (1.46 to 1.74) | 1.73 (1.53 to 1.84) | 1.94 (1.72 to 2.74) | 1.03 (0.78 to 1.17) | 1.43 (1.21 to 1.96) | 0.90 (0.83 to 0.96) | 0.76 (0.40 to 0.91) |
| conventional lab, one factor at a time | 1.43 (1.35 to 1.53) | 1.45 (1.37 to 1.51) | 1.71 (1.49 to 2.08) | 2.16 (1.69 to 2.49) | 0.93 (0.78 to 1.08) | 1.70 (1.21 to 2.07) | 0.92 (0.82 to 0.95) | 0.52 (0.27 to 0.73) |

## 3. Time to the optimum (Kaplan-Meier median day; seeds that got there)

| Arm | Within 5 % of the true max | 2 % | 1 % | Within 5 % of the furnace max | 2 % | 1 % | Best at year 1 (um) | year 5 |
|---|---|---|---|---|---|---|---|---|
| autonomous lab, one factor at a time | > day 1,826; 7/16 | > day 1,826; 2/16 | > day 1,826; 0/16 | day 81; 16/16 | day 81; 16/16 | day 81; 16/16 | 2,179 (2,131 to 2,218) | 2,226 (2,151 to 2,293) |
| autonomous lab, qNIPV then log EI | > day 3,652; 6/16 | > day 3,652; 4/16 | > day 3,652; 0/16 | day 77; 16/16 | day 77; 16/16 | day 77; 16/16 | 2,182 (2,135 to 2,207) | 2,240 (2,227 to 2,248) |
| conventional lab, qNIPV then log EI | > day 1,826; 0/16 | > day 1,826; 0/16 | > day 1,826; 0/16 | > day 1,826; 0/16 | > day 1,826; 0/16 | > day 1,826; 0/16 | 371 (320 to 379) | 384 (366 to 386) |
| conventional lab with water set (bubbler), one factor at a time | day 588; 14/16 | > day 3,652; 5/16 | > day 3,652; 0/16 | day 50; 16/16 | day 50; 16/16 | day 50; 16/16 | 2,368 (2,279 to 2,399) | 2,437 (2,387 to 2,459) |
| conventional lab, one factor at a time | > day 3,652; 0/16 | > day 3,652; 0/16 | > day 3,652; 0/16 | > day 3,652; 0/16 | > day 3,652; 0/16 | > day 3,652; 0/16 | 376 (371 to 381) | 379 (375 to 382) |

### Each lab with its own policy (conventional over autonomous)

| Pair | Target | Factor (95 % interval); seeds there, first vs second |
|---|---|---|
| each lab with its own policy | global, within 5 % | neither lab in half the seeds; 6/16 vs 0/16 |
| each lab with its own policy | global, within 2 % | neither lab in half the seeds; 4/16 vs 0/16 |
| each lab with its own policy | global, within 1 % | neither lab in half the seeds; 0/16 vs 0/16 |
| each lab with its own policy | furnace, within 5 % | >= 47.2x; 16/16 vs 0/16 |
| each lab with its own policy | furnace, within 2 % | >= 47.2x; 16/16 vs 0/16 |
| each lab with its own policy | furnace, within 1 % | >= 47.2x; 16/16 vs 0/16 |
| each lab with its own policy, the furnace with water set | global, within 5 % | <= 0.2x; 6/16 vs 14/16 |
| each lab with its own policy, the furnace with water set | global, within 2 % | neither lab in half the seeds; 4/16 vs 5/16 |
| each lab with its own policy, the furnace with water set | global, within 1 % | neither lab in half the seeds; 0/16 vs 0/16 |
| each lab with its own policy, the furnace with water set | furnace, within 5 % | 0.6x (0.5-0.7); 16/16 vs 16/16 |
| each lab with its own policy, the furnace with water set | furnace, within 2 % | 0.6x (0.5-0.7); 16/16 vs 16/16 |
| each lab with its own policy, the furnace with water set | furnace, within 1 % | 0.6x (0.5-0.7); 16/16 vs 16/16 |

### Like with like: the same policy in both labs (conventional over autonomous)

| Pair | Target | Factor (95 % interval); seeds there, first vs second |
|---|---|---|
| the same optimizer (qNIPV, then log EI) in both labs | global, within 5 % | neither lab in half the seeds; 3/16 vs 0/16 |
| the same optimizer (qNIPV, then log EI) in both labs | global, within 2 % | neither lab in half the seeds; 0/16 vs 0/16 |
| the same optimizer (qNIPV, then log EI) in both labs | global, within 1 % | neither lab in half the seeds; 0/16 vs 0/16 |
| the same optimizer (qNIPV, then log EI) in both labs | furnace, within 5 % | >= 23.6x; 16/16 vs 0/16 |
| the same optimizer (qNIPV, then log EI) in both labs | furnace, within 2 % | >= 23.6x; 16/16 vs 0/16 |
| the same optimizer (qNIPV, then log EI) in both labs | furnace, within 1 % | >= 23.6x; 16/16 vs 0/16 |
| the same one-factor-at-a-time sweeps in both labs | global, within 5 % | neither lab in half the seeds; 7/16 vs 0/16 |
| the same one-factor-at-a-time sweeps in both labs | global, within 2 % | neither lab in half the seeds; 2/16 vs 0/16 |
| the same one-factor-at-a-time sweeps in both labs | global, within 1 % | neither lab in half the seeds; 0/16 vs 0/16 |
| the same one-factor-at-a-time sweeps in both labs | furnace, within 5 % | >= 22.6x; 16/16 vs 0/16 |
| the same one-factor-at-a-time sweeps in both labs | furnace, within 2 % | >= 22.6x; 16/16 vs 0/16 |
| the same one-factor-at-a-time sweeps in both labs | furnace, within 1 % | >= 22.6x; 16/16 vs 0/16 |
| the same sweeps in both labs, water set in both | global, within 5 % | <= 0.3x; 7/16 vs 14/16 |
| the same sweeps in both labs, water set in both | global, within 2 % | neither lab in half the seeds; 2/16 vs 4/16 |
| the same sweeps in both labs, water set in both | global, within 1 % | neither lab in half the seeds; 0/16 vs 0/16 |
| the same sweeps in both labs, water set in both | furnace, within 5 % | 0.6x (0.5-0.7); 16/16 vs 16/16 |
| the same sweeps in both labs, water set in both | furnace, within 2 % | 0.6x (0.5-0.7); 16/16 vs 16/16 |
| the same sweeps in both labs, water set in both | furnace, within 1 % | 0.6x (0.5-0.7); 16/16 vs 16/16 |

### The policy's effect within a lab (sweeps over optimizer)

| Pair | Target | Factor (95 % interval); seeds there, first vs second |
|---|---|---|
| autonomous lab: optimizer over sweeps | global, within 5 % | neither lab in half the seeds; 3/16 vs 7/16 |
| autonomous lab: optimizer over sweeps | global, within 2 % | neither lab in half the seeds; 0/16 vs 2/16 |
| autonomous lab: optimizer over sweeps | global, within 1 % | neither lab in half the seeds; 0/16 vs 0/16 |
| autonomous lab: optimizer over sweeps | furnace, within 5 % | 1.0x (1.0-1.0); 16/16 vs 16/16 |
| autonomous lab: optimizer over sweeps | furnace, within 2 % | 1.0x (1.0-1.0); 16/16 vs 16/16 |
| autonomous lab: optimizer over sweeps | furnace, within 1 % | 1.0x (1.0-1.0); 16/16 vs 16/16 |
| conventional lab: optimizer over sweeps | global, within 5 % | neither lab in half the seeds; 0/16 vs 0/16 |
| conventional lab: optimizer over sweeps | global, within 2 % | neither lab in half the seeds; 0/16 vs 0/16 |
| conventional lab: optimizer over sweeps | global, within 1 % | neither lab in half the seeds; 0/16 vs 0/16 |
| conventional lab: optimizer over sweeps | furnace, within 5 % | neither lab in half the seeds; 0/16 vs 0/16 |
| conventional lab: optimizer over sweeps | furnace, within 2 % | neither lab in half the seeds; 0/16 vs 0/16 |
| conventional lab: optimizer over sweeps | furnace, within 1 % | neither lab in half the seeds; 0/16 vs 0/16 |

## 4. Cost by category, a year and per tested forest (low to high; capital amortized, apart)

Priced by child 3's `twin/econ.py` (claude/twin-econ at b96507d), each lab's activity scaled to its arm's counts.

| Arm | Year | Consumables | Running | Labor | Capital (amortized) | Per tested forest, no capital | with capital | GRA equivalents | Undergraduate h |
|---|---|---|---|---|---|---|---|---|---|
| autonomous lab, one factor at a time | 1 | $18,347 to $49,338 | $9,965 to $29,205 | $20,215 to $30,911 | $43,915 to $69,224 | $16.10 to $36.31 | $30.67 to $59.27 | 0.15 | 517 |
| autonomous lab, one factor at a time | 2 | $22,546 to $60,573 | $11,821 to $33,081 | $24,523 to $37,320 | $43,915 to $69,224 | $15.87 to $35.30 | $27.71 to $53.95 | 0.19 | 641 |
| autonomous lab, one factor at a time | 5 | $23,033 to $61,911 | $11,904 to $33,231 | $24,735 to $37,652 | $43,915 to $69,224 | $15.69 to $34.93 | $27.25 to $53.13 | 0.19 | 651 |
| autonomous lab, qNIPV then log EI | 1 | $19,571 to $52,534 | $10,288 to $29,783 | $21,032 to $32,190 | $43,915 to $69,224 | $21.15 to $47.58 | $39.40 to $76.35 | 0.15 | 557 |
| autonomous lab, qNIPV then log EI | 2 | $21,949 to $58,937 | $11,717 to $32,896 | $24,262 to $36,912 | $43,915 to $69,224 | $16.08 to $35.73 | $28.27 to $54.95 | 0.19 | 628 |
| autonomous lab, qNIPV then log EI | 5 | $21,864 to $58,703 | $11,702 to $32,868 | $24,222 to $36,849 | $43,915 to $69,224 | $16.06 to $35.70 | $28.27 to $54.94 | 0.19 | 626 |
| conventional lab, qNIPV then log EI | 1 | $2,828 to $7,983 | $5,638 to $25,977 | $38,190 to $51,647 | $1,771 to $3,271 | $234 to $429 | $243 to $446 | 0.77 | 419 |
| conventional lab, qNIPV then log EI | 2 | $2,917 to $8,245 | $5,668 to $29,059 | $38,439 to $51,976 | $1,771 to $3,271 | $187 to $355 | $194 to $368 | 0.78 | 422 |
| conventional lab, qNIPV then log EI | 5 | $2,863 to $8,093 | $5,593 to $28,486 | $37,816 to $51,154 | $1,771 to $3,271 | $189 to $358 | $196 to $371 | 0.76 | 415 |
| conventional lab with water set (bubbler), one factor at a time | 1 | $2,870 to $8,112 | $5,605 to $28,775 | $37,910 to $51,277 | $1,771 to $3,271 | $186 to $353 | $193 to $366 | 0.76 | 416 |
| conventional lab with water set (bubbler), one factor at a time | 2 | $2,887 to $8,161 | $5,627 to $28,892 | $38,097 to $51,524 | $1,771 to $3,271 | $186 to $354 | $193 to $367 | 0.77 | 418 |
| conventional lab with water set (bubbler), one factor at a time | 5 | $2,842 to $8,037 | $5,563 to $28,406 | $37,567 to $50,825 | $1,771 to $3,271 | $188 to $356 | $195 to $370 | 0.76 | 413 |
| conventional lab, one factor at a time | 1 | $2,856 to $8,074 | $5,586 to $28,697 | $37,754 to $51,072 | $1,771 to $3,271 | $186 to $353 | $193 to $366 | 0.76 | 415 |
| conventional lab, one factor at a time | 2 | $2,895 to $8,184 | $5,638 to $29,095 | $38,190 to $51,647 | $1,771 to $3,271 | $184 to $351 | $191 to $364 | 0.77 | 419 |
| conventional lab, one factor at a time | 5 | $2,860 to $8,085 | $5,590 to $28,245 | $37,785 to $51,113 | $1,771 to $3,271 | $192 to $363 | $199 to $376 | 0.76 | 415 |
