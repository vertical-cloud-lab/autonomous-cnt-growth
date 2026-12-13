# Twin report tables (preliminary: child 5's twin engine)

Made by `python twin/report/compare.py` from child 5's twin engine (children 1, 2 and 4's modules) on child 2's truth. Differences from the stand-in rows: time to the optimum follows the best recipe tested so far, judged by the truth (the stand-ins follow the model's recommendation); model error is over 512 held-out recipes of all inputs at the report years only (no furnace-recipe subset); a forest is any good growth and 'tested' any indented or SEM-measured one; each seed has its own true maximum; rows: twin/report/out/twin/rows/initial_twin.slice-child6.jsonl, twin/report/out/twin/rows/adhoc.slice-child6b.jsonl, twin/report/out/twin/rows/initial_twin.slice-child6c.jsonl. Seeds per arm: conv 12, proposed+sobol 12, auto 12. True maximum 10,677 um (median over the seeds' truths); no furnace maximum is known. The autonomous lab's arm here is proposed+sparse_hybrid (qNIPV, then EI, on the campaign engine's inducing-point GP): the exact-GP arm runs on ORC for one year only (child 5's DEC-674). Left out on purpose: proposed+conventional (child 4's hand-run policy never adopts a sweep's result in the cell, because the cell records the deposited film thicknesses and the policy matches runs to its baseline exactly).

## 1. Throughput (median over seeds, 10th to 90th percentile)

| Arm | Year 1 forests | Year 1 tested | Year 2 forests | Year 2 tested | Year 5 forests | Year 5 tested |
|---|---|---|---|---|---|---|
| conventional lab, one factor at a time (child 4) | 378 (368 to 397) | 188 (183 to 198) | - | - | - | - |
| autonomous lab, Sobol recipes (space-filling) | 4,206 (3,934 to 4,747) | 4,206 (3,934 to 4,747) | - | - | - | - |
| autonomous lab, qNIPV then EI, sparse GP | 3,448 (3,266 to 3,773) | 3,448 (3,266 to 3,773) | - | - | - | - |

## 2. Dataset quality: model error against the hidden truth (median, interquartile range)

RMSE of ln(height + 1 um) on child 5's 512 held-out recipes over all inputs, from one exact GP fitted to each arm's data at the report years (child 5's scorer); no furnace-recipe set. Coverage: share of held-out truths inside the 90 % interval (0.90 is calibrated).

| Arm | Day 182 all | Day 365 all | Day 730 all | Day 1826 all | Day 365 furnace | Day 1826 furnace | Coverage day 365 | Coverage day 1826 |
|---|---|---|---|---|---|---|---|---|
| conventional lab, one factor at a time (child 4) | - | 1.84 (1.73 to 1.92) | - | - | - | - | 0.51 (0.42 to 0.53) | - |
| autonomous lab, Sobol recipes (space-filling) | - | 0.38 (0.37 to 0.39) | - | - | - | - | 0.84 (0.83 to 0.85) | - |
| autonomous lab, qNIPV then EI, sparse GP | - | 0.49 (0.45 to 0.51) | - | - | - | - | 0.79 (0.76 to 0.81) | - |

## 3. Time to the optimum (Kaplan-Meier median day; seeds that got there)

| Arm | Within 5 % of the true max | 2 % | 1 % | Within 5 % of the furnace max | 2 % | 1 % | Best at year 1 (um) | year 5 |
|---|---|---|---|---|---|---|---|---|
| conventional lab, one factor at a time (child 4) | > day 365; 0/12 | > day 365; 0/12 | > day 365; 0/12 | - | - | - | 3,196 (2,382 to 3,523) | - |
| autonomous lab, Sobol recipes (space-filling) | > day 365; 0/12 | > day 365; 0/12 | > day 365; 0/12 | - | - | - | 4,622 (4,202 to 4,891) | - |
| autonomous lab, qNIPV then EI, sparse GP | > day 365; 0/12 | > day 365; 0/12 | > day 365; 0/12 | - | - | - | 6,960 (6,344 to 7,410) | - |

### Each lab with its own policy (conventional over autonomous)

| Pair | Target | Factor (95 % interval); seeds there, first vs second |
|---|---|---|
| each lab with its own policy | global, within 5 % | too few seeds |
| each lab with its own policy | global, within 2 % | too few seeds |
| each lab with its own policy | global, within 1 % | too few seeds |

### Like with like: the same policy in both labs (conventional over autonomous)

| Pair | Target | Factor (95 % interval); seeds there, first vs second |
|---|---|---|

### The policy's effect within a lab (sweeps over optimizer)

| Pair | Target | Factor (95 % interval); seeds there, first vs second |
|---|---|---|

## 4. Cost by category, a year and per tested forest (low to high; capital amortized, apart)

Priced by child 3's `twin/econ.py` (claude/twin-econ at b96507d), each lab's activity scaled to its arm's counts.

| Arm | Year | Consumables | Running | Labor | Capital (amortized) | Per tested forest, no capital | with capital | GRA equivalents | Undergraduate h |
|---|---|---|---|---|---|---|---|---|---|
| conventional lab, one factor at a time (child 4) | 1 | $2,203 to $6,248 | $4,677 to $22,777 | $30,216 to $41,123 | $1,771 to $3,271 | $197 to $373 | $207 to $391 | 0.59 | 336 |
| autonomous lab, Sobol recipes (space-filling) | 1 | $25,586 to $69,209 | $11,182 to $31,355 | $23,306 to $35,764 | $43,915 to $69,224 | $14.28 to $32.41 | $24.72 to $48.87 | 0.15 | 675 |
| autonomous lab, qNIPV then EI, sparse GP | 1 | $21,123 to $56,967 | $10,384 to $29,920 | $21,296 to $32,624 | $43,915 to $69,224 | $15.31 to $34.66 | $28.05 to $54.73 | 0.15 | 576 |
