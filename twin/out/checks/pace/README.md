# How fast an exact-GP twin row runs after the memory fix, and where its time goes (issue 72, 2026-12-23)

> **Provisional (issue 72, 2026-12-25).** The Bayesian-optimization arms behind this page (it measures the old code, with both faults) had two faults: runs that had landed stayed pending in the twin's facility (`Policy.inflight()` matched by recipe, not by request), and the acquisition function was scored on a fixed candidate list instead of being optimized. The fixes are in progress on issue 72; until its numbers are redone, treat them as provisional. Status and the full list: [`twin/PROVISIONAL.md`](../../../PROVISIONAL.md).

Sterling asked (issue 72, 2026-12-23) to time UCB and qNIPV rows before and after the memory fix (PR 104) on one CPU,
say where the time goes as the data grow, update the hours a one-year row takes, take any speed-up that leaves rows
bit for bit the same, and list the ones that would change results. Everything here is simulated, on the GitHub
runner (Intel Xeon Platinum 8573C, 2 cores and 4 threads) under the portable pin (Python 3.14.4, torch 2.15.0 CPU,
BoTorch 0.18.1, GPyTorch 1.15.2, one thread a process). "Old" is 7960434 (before the memory fix), "new" is 193202c
(after it). The old and new rows ran side by side on the two cores, with other work on the hyperthreads at times, so
single decisions carry some noise; totals are the better comparison.

## The answer

| One-year row on m12 (AMD EPYC 7763), this code | qNIPV-w24 | UCB-w24 |
|---|---|---|
| m12 hours, the pace model ([`pace_1y.json`](pace_1y.json)) | about 70 | about 21,000 |
| ...of which past day 250 | 53 | 17,100 |
| One decision at day 365, m12 | about 35 min | about 200 h |
| Peak memory at day 200 and day 365 | 2.9 and 9.4 GB | about 130 and 840 GB (extrapolated) |
| Finishes in 72 h jobs with checkpoints | yes (one or two jobs) | no: past about day 258 one decision outgrows a 72 h job |
| If `inflight()` cleared landed runs (changes results) | about 5 | about 7 |

The memory fix made rows faster but is not what decides the hours. **What decides them is a bug in what counts as
"in flight"**: [`twin/policies.py`](../../../policies.py) `Policy.inflight()` matches each run the policy proposed with
the runs that landed, but the history records the catalyst film the lab *measured*, about 0.01 off the proposal in
unit terms in 96 % of runs ([`inflight_why.py`](inflight_why.py): 281 proposed, 278 landed, 267 still counted in
flight at day 110). So almost no run ever leaves the pending set: about 425 runs are "in flight" at day 120, 1,670
at day 200 and 4,230 at day 365, growing by 15.5 a day ([`inflight_survey.py`](inflight_survey.py)), where the lab
really has a few. Every exact-GP decision conditions on all of them, 3 stripes a run. UCB's decision cost grows
with that number to the power 2.1 and its memory with the square; qNIPV's cost to the power 1.8, from a lower start.

**The UCB rows are not practical with this code, with or without checkpoints.** Checkpoints let a row cross job
limits, but no checkpoint can fall inside one decision, and by about day 258 one UCB decision takes longer than a
72 h job, and the row would need well over 100 GB by day 200. Up to day 258 a row would take about
4,300 m12 hours. The qNIPV rows (array 16646278) need about 70 m12 hours by this model, close to their 72 h limit.

This also changes what the arms choose, not only their speed: BoTorch scores a candidate batch together with the
pending points (UCB the expected best of the batch and every pending point; qNIPV the variance left after them), so
thousands of runs that already landed weigh on every pick. That is a question for Sterling before any rerun; see the
options below.

![Exact-GP decisions slow down as runs that already landed stay pending](pace.png)

## Before and after the memory fix, one CPU

| Row (runner) | CPU-s, old | CPU-s, new | Peak memory, old | Peak memory, new | Row hash |
|---|---|---|---|---|---|
| qNIPV-w24 seed 0 to day 128 (425 decisions, 72 fits) | 807 | 690 | 11,304 MB | 1,554 MB | identical, `18fc96ef...` |
| UCB-w24 seed 0, its first three GP decisions (days 101.5, 101.8, 102.2) | 250, 414, 1,252 | 291, 458, 844 | | | same decisions (days, data, stripes) |

- qNIPV's last decision at day 128 took 58.8 s on the old code and 28.0 s on the new one: the leaked models made
  every later decision slower as the heap grew (old 10.8 GB at day 127). Over days 123 to 130 the new code was 1.3 to
  2.0 times faster. Data: [`data/old_qnipv_s0_128d.calls.jsonl`](data/old_qnipv_s0_128d.calls.jsonl),
  [`data/new_qnipv_s0_128d.calls.jsonl`](data/new_qnipv_s0_128d.calls.jsonl) and the rows beside them
  ([`pace_probe.py`](pace_probe.py) logs every decision with its parts).
- UCB's first decisions are on the direct path (fewer than 512 tested stripes) and cost 250 to 1,250 s even with 21
  to 168 stripes of data, because of the pending points (below). The first two were slower on the new code while
  the other cores ran tests; the third, on quieter cores, 1.48 times faster. The new row's fourth decision (day
  102.53, 771 readings, 231 stripes) took 1,693 s; both rows were stopped there, short of day 102.6, to free the
  cores. The memory work already showed UCB rows bit for bit the same before and after
  ([`../memory/README.md`](../memory/README.md), all seven exact-GP arms).

## Where the time goes

- **UCB, direct path (days 101.5 to about 104):** 86 % of the time is in GPyTorch's exact predictive covariance of
  each candidate batch *with the pending points*, recomputed for every one of the 768 candidates at each of the
  plan's 16 picks; 13 % in drawing the Monte Carlo samples (py-spy, 898 samples, new code).
- **UCB, table path (from 512 stripes):** at 400 results (3,867 readings, the conditioning set full) with nothing
  pending, a decision costs 73 s: fit 37 s, candidates 5 s, the joint posterior (`S.tabulate`) 30 s, the greedy
  picks 1.3 s. With 100 runs pending (312 stripes) the picks take 148 s, with 200 (612 stripes) 645 s: each
  candidate's Monte Carlo draw factors a covariance over the batch and every pending stripe, 128 candidates at a time,
  so the picks' time grows with the pending stripes to the power 2.1 and their memory with the square (1.2, 1.5
  and 2.7 GB peak) ([`table_cost.py`](table_cost.py), [`data/cost_ucb_new.json`](data/cost_ucb_new.json)). A 200-run
  point (1,212 stripes) was stopped: it would have taken hours.
- **qNIPV:** the joint posterior over the reference points, candidates and pending stripes and the greedy IPV pick:
  30, 55, 107 and 348 s at 0, 1,500, 3,000 and 6,000 pending stripes, plus a 33 s fit when the data have grown 20 %
  (14 % of decisions late in the row). Peak memory 1.1, 1.5, 2.0 and 3.6 GB
  ([`data/cost_qnipv_new.json`](data/cost_qnipv_new.json)).
- **The data themselves are not the problem:** the conditioning set stops at 4,000 readings (about day 120), the fit
  at 600, and with nothing pending both arms decide in about a minute at any size.

## How the hours were worked out

[`pace_model.py`](pace_model.py): 1.17 costly decisions a simulated day (the qNIPV row's days 110 to 128), each the
scan's steady cost at that day's pending stripes (a power law through the scan's points) plus 14 % of a fit; UCB's
direct-path days from the real rows; runner CPU-seconds times 1.73 for m12 (twin/orc/BRIEF.md). It overstates the
early days (it puts the full conditioning set on every decision: 0.5 m12 hours to day 120 against the real row's
0.2) and is a model past the measured pending counts (qNIPV's largest scan point is the pending set of day 220,
UCB's that of day 104). Treat the UCB total as an order of magnitude; its conclusion (a decision outgrows a job
before day 365) holds for any exponent of 2 or more. Peak memory is a quadratic through the scan's points.

## Speed-ups

**Bit for bit the same:** none beyond the memory fix. The time is in BLAS and LAPACK calls whose inputs the
algorithm fixes (the covariance of each candidate batch with the pending stripes, its Cholesky factor, the samples);
computing them once per pick, in blocks, or with more threads changes the rounding. The chunk size of the greedy
loop (128 candidates) does not change the work.

**Changing the results** (options for Sterling, none applied):

1. **Clear landed runs from the pending set**: match a landed run to its request (the request's id, or the nominal
   recipe the history keeps as `recipe_nominal`), not to the measured film. Pending points fall from thousands to a
   day's plan at most. Both arms' one-year rows drop to about 5 to 7 m12 hours, and the arms stop weighing runs that
   already landed. It changes every exact-GP row (all arms, all experiments), so it needs a rerun of whatever is
   compared, including array 16646278's qNIPV rows.
2. **Cap the pending set** (for example the newest 16 runs): bounds the cost without touching the matching; still
   changes rows.
3. **UCB on the table path from its first decision** (`TABULATE_ABOVE = 0`): the same posterior up to round-off, so
   picks can flip on near ties; saves the direct path's hours at days 101 to 104 but not the later growth.
4. **Fewer Monte Carlo samples or candidates for UCB** (128 to 64 samples, or 768 to 384 candidates): about half the
   pick time.
5. **A longer decision window** (`-w48`): half the decisions.

## Checkpoint size and cost

A qNIPV row's checkpoint near day 103 is 0.07 to 0.15 MB and takes 0.01 s. For a late state (a year of results:
38,991 readings, 4,000 conditioned, 8,000 proposed runs, a journal of 8,000 calls) the policy's state pickles to
11.8 MB in 0.2 s and the compressed checkpoint is 4.0 MB in 0.3 s more ([`ckpt_size.py`](ckpt_size.py)). Resuming
re-simulates the lab with the journal answering the policy: 0.6 CPU-s at day 101. Rows checkpointed but never stopped
are bit for bit the uninterrupted rows, and so are rows stopped and resumed (twin/tests/test_checkpoint.py).

## Files

- `pace_probe.py`: a row with every decision timed by part; `inflight_survey.py`, `inflight_why.py`: the in-flight
  count over a year and why runs stay in it; `table_cost.py`: one decision at k results with m runs pending;
  `ckpt_size.py`: a late checkpoint's size; `pace_model.py`: the one-year hours, `pace_1y.json` and `pace.png`.
- `data/`: the rows' decision logs, the scans and the in-flight survey (day, runs asked, runs counted in flight,
  runs given, at each of 4,023 asks).
