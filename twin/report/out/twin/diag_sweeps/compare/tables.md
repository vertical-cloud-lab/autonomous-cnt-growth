# Twin report tables (preliminary: child 5's twin engine)

Made by `python twin/report/compare.py` from child 5's twin engine (children 1, 2 and 4's modules) on child 2's truth. Differences from the stand-in rows: time to the optimum follows the best recipe tested so far, judged by the truth (the stand-ins follow the model's recommendation); model error is over 512 held-out recipes of all inputs at the report years only (no furnace-recipe subset); a forest is any good growth and 'tested' any indented or SEM-measured one; each seed has its own true maximum; rows: twin/report/out/twin/diag_sweeps/rows.jsonl, twin/report/out/twin/rows/initial_twin.slice-child6.jsonl, twin/report/out/twin/rows/adhoc.slice-child6b.jsonl, twin/report/out/twin/rows/initial_twin.slice-child6c.jsonl, twin/report/out/twin/rows/adhoc.slice-child6d.jsonl, twin/report/out/twin/rows/adhoc.slice-child6e.jsonl, twin/report/out/twin/rows/adhoc.slice-child6f.jsonl. Seeds per arm: auto_ofat 12, conv 12, proposed+sobol 12, auto 12, conv_bo 12. True maximum 10,784 um (median over the seeds' truths); no furnace maximum is known. The autonomous lab's arm here is proposed+sparse_hybrid (qNIPV, then EI, on the campaign engine's inducing-point GP): the exact-GP arm runs on ORC for one year only (child 5's DEC-674). The furnace-with-optimizer arm here is conventional+sparse_hybrid, the same sparse-GP policy as the cell's (child 5's conventional+nipv_then_lognei is exact-GP and runs on ORC; DEC-688).

## 1. Throughput (median over seeds, 10th to 90th percentile)

| Arm | Year 1 forests | Year 1 tested | Year 2 forests | Year 2 tested | Year 5 forests | Year 5 tested |
|---|---|---|---|---|---|---|
| autonomous lab, one factor at a time (child 4) | 3,484 (3,268 to 3,796) | 1,743 (1,635 to 1,900) | - | - | - | - |
| conventional lab, one factor at a time (child 4) | 378 (368 to 397) | 188 (183 to 198) | - | - | - | - |
| autonomous lab, Sobol recipes (space-filling) | 4,206 (3,934 to 4,747) | 4,206 (3,934 to 4,747) | - | - | - | - |
| autonomous lab, qNIPV then EI, sparse GP | 3,448 (3,266 to 3,773) | 3,448 (3,266 to 3,773) | - | - | - | - |
| conventional lab, qNIPV then EI, sparse GP | 386 (370 to 406) | 386 (370 to 406) | - | - | - | - |

## 2. Dataset quality: model error against the hidden truth (median, interquartile range)

RMSE of ln(height + 1 um) on child 5's 512 held-out recipes over all inputs, from one exact GP fitted to each arm's data at the report years (child 5's scorer); no furnace-recipe set. Coverage: share of held-out truths inside the 90 % interval (0.90 is calibrated).

| Arm | Day 182 all | Day 365 all | Day 730 all | Day 1826 all | Day 365 furnace | Day 1826 furnace | Coverage day 365 | Coverage day 1826 |
|---|---|---|---|---|---|---|---|---|
| autonomous lab, one factor at a time (child 4) | - | 2.70 (2.47 to 2.91) | - | - | - | - | 0.22 (0.19 to 0.26) | - |
| conventional lab, one factor at a time (child 4) | - | 1.84 (1.78 to 1.93) | - | - | - | - | 0.59 (0.56 to 0.62) | - |
| autonomous lab, Sobol recipes (space-filling) | - | 0.38 (0.37 to 0.39) | - | - | - | - | 0.84 (0.83 to 0.85) | - |
| autonomous lab, qNIPV then EI, sparse GP | - | 0.49 (0.45 to 0.51) | - | - | - | - | 0.79 (0.76 to 0.81) | - |
| conventional lab, qNIPV then EI, sparse GP | - | 0.53 (0.52 to 0.57) | - | - | - | - | 0.89 (0.85 to 0.91) | - |

## 3. Time to the optimum (Kaplan-Meier median day; seeds that got there)

| Arm | Within 5 % of the true max | 2 % | 1 % | Within 5 % of the furnace max | 2 % | 1 % | Best at year 1 (um) | year 5 |
|---|---|---|---|---|---|---|---|---|
| autonomous lab, one factor at a time (child 4) | > day 365; 0/12 | > day 365; 0/12 | > day 365; 0/12 | - | - | - | 4,128 (3,863 to 4,376) | - |
| conventional lab, one factor at a time (child 4) | > day 365; 0/12 | > day 365; 0/12 | > day 365; 0/12 | - | - | - | 4,010 (3,771 to 4,228) | - |
| autonomous lab, Sobol recipes (space-filling) | > day 365; 0/12 | > day 365; 0/12 | > day 365; 0/12 | - | - | - | 4,622 (4,202 to 4,891) | - |
| autonomous lab, qNIPV then EI, sparse GP | > day 365; 0/12 | > day 365; 0/12 | > day 365; 0/12 | - | - | - | 6,960 (6,344 to 7,410) | - |
| conventional lab, qNIPV then EI, sparse GP | > day 365; 0/12 | > day 365; 0/12 | > day 365; 0/12 | - | - | - | 2,673 (2,195 to 3,448) | - |

### Each lab with its own policy (conventional over autonomous)

| Pair | Target | Factor (95 % interval); seeds there, first vs second |
|---|---|---|
| each lab with its own policy | global, within 5 % | too few seeds |
| each lab with its own policy | global, within 2 % | too few seeds |
| each lab with its own policy | global, within 1 % | too few seeds |

### Like with like: the same policy in both labs (conventional over autonomous)

| Pair | Target | Factor (95 % interval); seeds there, first vs second |
|---|---|---|
| the same optimizer (qNIPV then EI, sparse GP) in both labs | global, within 5 % | too few seeds |
| the same optimizer (qNIPV then EI, sparse GP) in both labs | global, within 2 % | too few seeds |
| the same optimizer (qNIPV then EI, sparse GP) in both labs | global, within 1 % | too few seeds |
| the same one-factor-at-a-time sweeps in both labs | global, within 5 % | neither lab in half the seeds; 0/12 vs 0/12 |
| the same one-factor-at-a-time sweeps in both labs | global, within 2 % | neither lab in half the seeds; 0/12 vs 0/12 |
| the same one-factor-at-a-time sweeps in both labs | global, within 1 % | neither lab in half the seeds; 0/12 vs 0/12 |

### The policy's effect within a lab (sweeps over optimizer)

| Pair | Target | Factor (95 % interval); seeds there, first vs second |
|---|---|---|
| autonomous lab: optimizer over sweeps | global, within 5 % | too few seeds |
| autonomous lab: optimizer over sweeps | global, within 2 % | too few seeds |
| autonomous lab: optimizer over sweeps | global, within 1 % | too few seeds |
| conventional lab: optimizer over sweeps | global, within 5 % | too few seeds |
| conventional lab: optimizer over sweeps | global, within 2 % | too few seeds |
| conventional lab: optimizer over sweeps | global, within 1 % | too few seeds |

## 4. Cost by category, a year and per tested forest (low to high; capital amortized, apart)

Priced by child 3's `twin/econ.py` (claude/twin-econ at b96507d), each lab's activity scaled to its arm's counts. Calendar-driven parts and hours count from each lab's ready day: in the twin the hand-run lab waits for the facility too.

| Arm | Year | Consumables | Running | Labor | Capital (amortized) | Per tested forest, no capital | with capital | GRA equivalents | Undergraduate h |
|---|---|---|---|---|---|---|---|---|---|
| autonomous lab, one factor at a time (child 4) | 1 | $21,003 to $56,637 | $10,381 to $29,925 | $21,281 to $32,594 | $43,915 to $69,224 | $30.22 to $68.36 | $55 to $108 | 0.15 | 574 |
| conventional lab, one factor at a time (child 4) | 1 | $2,203 to $6,248 | $4,442 to $22,339 | $29,324 to $39,891 | $1,771 to $3,271 | $191 to $364 | $201 to $382 | 0.58 | 316 |
| autonomous lab, Sobol recipes (space-filling) | 1 | $25,586 to $69,209 | $11,182 to $31,355 | $23,306 to $35,764 | $43,915 to $69,224 | $14.28 to $32.41 | $24.72 to $48.87 | 0.15 | 675 |
| autonomous lab, qNIPV then EI, sparse GP | 1 | $21,123 to $56,967 | $10,384 to $29,920 | $21,296 to $32,624 | $43,915 to $69,224 | $15.31 to $34.66 | $28.05 to $54.73 | 0.15 | 576 |
| conventional lab, qNIPV then EI, sparse GP | 1 | $2,245 to $6,366 | $4,496 to $33,890 | $29,785 to $40,498 | $1,771 to $3,271 | $95 to $209 | $99 to $218 | 0.59 | 320 |

## 5. Where the instrument's hours go (child 1's facility states; median, 10th to 90th percentile)

Hours over each row's horizon, by the state child 1's facility logs (`cell_state_h`). The hand-run furnace's log starts on the day the facility is ready; the hours before it are added as "before the facility is ready". A dash: the arm logs no such state. *Group* is the row of `hours.png`.

| State | Group | autonomous lab, one factor at a time (child 4) | conventional lab, one factor at a time (child 4) | autonomous lab, Sobol recipes (space-filling) | autonomous lab, qNIPV then EI, sparse GP | conventional lab, qNIPV then EI, sparse GP |
|---|---|---|---|---|---|---|
| growth run | growing forests | 4,762 (4,360 to 5,210) | 919 (876 to 936) | 4,824 (4,519 to 5,446) | 4,885 (4,611 to 5,246) | 1,301 (1,240 to 1,355) |
| before the facility is ready | before the facility is ready | 1,985 (1,673 to 2,271) | 1,985 (1,673 to 2,271) | 1,985 (1,673 to 2,271) | 2,021 (1,812 to 2,291) | 2,000 (1,673 to 2,291) |
| closed (people's hours) | lab closed (outside people's hours) | - | 5,392 (5,193 to 5,686) | - | - | 5,460 (5,231 to 5,733) |
| waiting for a person (fault) | waiting for a person after a fault | 781 (637 to 907) | - | 904 (680 to 1,071) | 886 (719 to 995) | - |
| waiting for a person (gas cylinder empty) | waiting for a person after a fault | - | - | 0 (0 to 0) | 1 (0 to 31) | - |
| growth run (aborted by a fault) | repairs, recovery and aborted runs | 40 (33 to 46) | - | 87 (80 to 96) | 73 (65 to 85) | - |
| repair by a person | repairs, recovery and aborted runs | 73 (36 to 112) | - | 67 (37 to 97) | 73 (58 to 126) | - |
| automatic recovery | repairs, recovery and aborted runs | 5 (4 to 5) | - | 19 (15 to 21) | 12 (11 to 16) | - |
| no request from the policy | waiting for the next decision | 215 (98 to 626) | 430 (387 to 446) | - | - | 4 (0 to 4) |
| planned maintenance | maintenance, checks, gas and unloading | 272 (254 to 312) | - | 292 (279 to 344) | 269 (260 to 305) | - |
| unload | maintenance, checks, gas and unloading | 127 (119 to 138) | - | 158 (148 to 179) | 130 (123 to 142) | - |
| automated self-test and leak test | maintenance, checks, gas and unloading | 109 (102 to 122) | - | 112 (107 to 121) | 109 (104 to 120) | - |
| gas cylinder change | maintenance, checks, gas and unloading | 51 (40 to 93) | - | 41 (37 to 47) | 53 (44 to 114) | - |
| pump-down, bake and leak test after work | maintenance, checks, gas and unloading | 8 (1 to 13) | - | 8 (1 to 11) | 7 (1 to 13) | - |
| waiting for a part | waiting for parts, coupons or the robot | 54 (0 to 498) | - | 41 (0 to 450) | 71 (0 to 499) | - |
| hotel empty, coupons in stock | waiting for parts, coupons or the robot | 4 (0 to 13) | - | 38 (6 to 65) | 1 (0 to 10) | - |
| no coupons | waiting for parts, coupons or the robot | - | 38 (37 to 40) | - | - | 1 (0 to 1) |
| waiting for the robot | waiting for parts, coupons or the robot | 7 (6 to 7) | - | 0 (0 to 1) | 0 (0 to 1) | - |
| Hours in the horizon | | 8,766 | 8,766 | 8,766 | 8,766 | 8,766 |
