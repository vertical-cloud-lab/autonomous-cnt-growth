# Code-level audit of the optimizer, the digital twin and the control software (issue 116, 2026-12-31)

Pinned to `main` at `c0fa957`. Every line number below is at that commit. Everything here is simulated: nothing was
run on hardware or on ORC, and no published row was replaced. Two runs did the work. The first attempt (on fable,
commits `0adbe63` to `fb9a7da`, draft PR 117) checked the sparse GP against BoTorch and wrote the first 10 tests and
7 patches. This run (the retry, on Opus) carried on from there. Each confirmed finding was then handed to a second
agent, with the code and scripts, to try to disprove; its verdict is in the table. Of the 59 findings it checked, it
confirmed 43, called 14 overstated (corrected below) and 2 already documented, and refuted none.

## 1. Does any conclusion change?

1. **The stand-in stall study stands (DEC-627, DEC-628).** None of the optimizer bugs below lay on the path of the 85
   published stall rows (checked for each). Three caveats on how its numbers are reported:
   - The "95 %" intervals are percentile bootstraps, which are too narrow at four seeds (C). With t intervals, the
     tuning-seed changes of `switch30` and `s30_sweep` against the unchanged cell include zero. The confirmation
     result doesn't change: the three fixes are +5.4 points over the unchanged cell on 12 seeds (t interval +1.0 to
     +9.9) and +0.3 over one factor at a time.
   - One factor at a time decides after every 10-run sweep, while the optimizer decides every 7 to 224 runs (A). The
     READMEs don't say so.
   - "Within 5 % by year 5" counts a seed once its recommendation crosses 95 % on any day (S2). One factor at a time
     is 7 of 16 seeds that way, but 3 of 16 hold it on the day.
2. **The twin's sparse arms do not do what the reports say at some seeds (Q, O2, O1).** These arms are
   `twin/policies.py` `SparseArm`, the arm of the STALL_PLAN twin part and of DEC-629. Three faults:
   - **Q: at some seeds the model learns nothing for months.** At 4 of 16 seeds (1, 4, 8 and 14), a fit sends
     lengthscales to 1e-4 (or to the 0.01 floor), and the posterior becomes the prior. At seeds 1, 4 and 8 this is
     the first fit, on two runs; at seed 14 a later refit. Every later refit is warm-started from it, so it stays
     flat: the scores carry no information about height, and the qNIPV and EI picks are arbitrary. At seed 1 that
     lasts 2,857 runs, more than half of a one-year campaign. A cold refit would have been sound from 36 readings.
     The cause is that `fit_hypers` drops BoTorch's default lengthscale prior; with it, seed 1's fits are sound.
     The second agent reproduced Q under the portable pin and found two published rows on this path: the one-year ORC
     rows of `proposed+sparse_hybrid` at seeds 4 and 8 were flat for their first few hundred runs. They end the year
     inside the other seeds' range (0.64 and 0.75 of the tallest, against 0.50 to 0.75), since the flat stretch fell
     in the mapping phase, where arbitrary picks cost little. With the cold-refit patch, their best recipe tested by
     mid-year rises from 0.337 to 0.413 and from 0.296 to 0.420, but seed 8's full year ends lower (0.61 against
     0.75). The patch also acts once at DEC-629's seed 2, where it moves the fix's lead from +7.2 to +15.1 points.
   - **O2: EI re-picks runs still in flight.** The arm ignores runs it has asked for that haven't landed, and its
     repulsion acts only within one call. In the facility, which asks for one or two runs at a time, 66 % and 68 % of
     the EI picks at seeds 0 and 2 landed within 0.01 of a run still in flight. DEC-629's twin check of the chosen
     fix (seeds 0 and 2, +8.4 and +7.3 points) ran this way. Rerun with the patch on both arms, under the same pin
     and seeds, the fix leads by 9.9 points at seed 0 and trails by 2.4 at seed 2, and each of the four rows moves
     by 5 to 15 points. The check still shows no large break on child 2's truth, but it no longer shows the fix
     ahead on both seeds. Either patch alone moves DEC-629's rows by 2 to 17 points, more than the 7 to 8 points the
     check reports, so its two seeds can't size the fix's effect; the plan's 16 seeds, run with both patches, can.
     With both patches applied, the fix leads by 9.9 and 3.0 points
     ([`out/dec629_variants.txt`](out/dec629_variants.txt)).
   - **O1: qNIPV stops being optimized** past about 1,000 runs, because the arm doesn't scale the values the way the
     engine does.

   The published 10-year twin grid runs these arms with a 24-hour decision window. Its first fit comes after 5 to 16
   runs, and it was sound at all 7 seeds checked (0, 1, 2, 4, 8, 14 and 15, to 450 runs), so the grid escapes Q there.
   The stand-in's model starts healthy at all 16 seeds.
3. **The conventional lab costs about 22 % more per tested forest than published (L-A).** The cost-by-year run tests
   every conventional forest, but the weekly shared indenter caps testing at 10 a week. With half tested, as the
   docs define the conventional lab, $204.98 becomes about $251. "11 times as many tested forests for 1.7 times the
   cost" (worklog.md:1184, and card `twin_3` of the v4 and v5 narrated videos) becomes about 15 times for about 2.0
   times. The autonomous cell's case gets stronger. The two-cell throughput is also 5 to 7 % high (L-B).
4. **The twin's decade rows for the conventional lab show an arm that stopped learning (W).** In all 16 seeds of
   `conventional+conventional` (`full_twin`, 10 years), the best recipe tested stops improving between days 100 and
   135 and stays at a median 11.8 % of the maximum for ten years. The sweep-matching bug the twin report documents for
   its one-year rows is much worse here: once the baseline film runs out (sooner with the fill runs these rows use),
   the exact-recipe match finds none of a sweep's own runs and adopts the baseline every time. Matching by tag lifts
   the one-year median to 30.3 %, at every seed. The decade summary isn't published, but any decade comparison with
   the conventional lab drawn from these rows is wrong.
5. **The decade table's model error is capped by its scorer (S1).** The scorer conditions on at most 3,000 stripes,
   half of them the newest (stated in the code). So random and Sobol search's error stays at 46 to 48 % despite 12
   times more data, and the column can't be read as improving with data. Whether the rule also causes the rise for
   arms that concentrate near the optimum (61 to 159 % for `sparse_hybrid-w24`) isn't shown.
6. **Several physics numbers in the narrated videos and `docs/overview.md` are off, but none flips a hardware choice
   (Ph1 to Ph9).**
   - The coupling's "near 300 °C past the O-ring" is an upper bound; as drawn it is about 50 to 55 °C, so the risk
     is overstated, not understated.
   - The stage power for 750 and 950 °C substrates is about 115 to 140 W and 190 to 230 W, not 208 W and 317 W. The
     20 A supply gains margin.
   - The video's coupon spreads (12.1 and 7.5 K) are about 18 and 10 K on ORC's longer runs. "235 W into the water" is
     66 to 78 W in the model (100 to 130 W at a 950 °C substrate). The room's O2 after a cylinder dump is 18.28 %, not
     18.65 %, and the viewport's settled stress 8.3 to 8.4 MPa, not 7.9.
   - The v3 and v4 videos' Lu 2012 match (0.58 MPa "inside 0.50 to 0.60") compares the model at a depth where Lu
     reads about 0.36 MPa; at Lu's plateau depths the model is 4 to 12 % high.
7. **The control software reaches unsafe states in its own simulator that its interlock documents rule out (C1 to
   C11).** No published number depends on it, but these need fixing before a powered test:
   - argon keeps flowing into a tube with both outlets blocked (F24), reaching the quartz rating in 20 to 26 s;
   - the robot loads a sample into a 399 °C tube when one thermocouple reads low;
   - a watchdog trip clears itself, and the run reports "completed" with no fault (the interlock design and REQ-921
     disagree on whether it should latch);
   - nothing in software catches an over-temperature below the 900 °C hardware relay;
   - a recipe that ends on a heat step raises outside the safe stop and leaves heat requested.

## 2. Is `twin/orc/STALL_PLAN.md` safe to run as written?

**No.** Fix these first, most important first:

1. **The twin part (16 rows of `proposed+sparse_hybrid~s30sweeprp`) would measure a broken arm at some seeds.**
   - At seeds 1, 4, 8 and 14 the model is flat for hundreds of runs (Q); at seed 1 for 2,857 runs.
   - At seeds 0 and 2, about two thirds of the EI picks repeat a recipe still in flight, so repulsion, one of the
     three fixes being tested, can't act across the facility's asks (O2).
   - Either patch alone moves DEC-629's rows by 2 to 17 points, more than the effect the plan sets out to measure.

   Apply `engine-cold-refit-after-collapse.patch` and `policies-sparse-pending.patch` (or equivalent), then remake
   the twin part. O1 doesn't touch this arm, which switches to EI at 440 runs, but it does touch every other twin
   sparse plan past about 1,000 runs.
2. **Four stand-in arms would run a different treatment from the one screened (B).** Run from day 0 (`--declog -`,
   as the plan does), `ind_top`, `s30_sweep_m_fit`, `s30_sweep_rl` and `s30_sweep_rp_rlk` switch their model options
   and local recommendation on from the first decision, not at the switch. `ind_top` goes to ten years on 16 seeds.
   Either run them branched from the logs, or label them day-0 treatments and keep them out of the comparison with
   the screen rows (and correct `run_fix.py:11-14`). `standin-branch-by-day.patch` is one way.
3. **The summarize command would print no paired changes (R4).** `summarize.py:167` defaults to `--base base`, but the
   plan makes `default`. Use `--base default`.
4. **No CPU constraint on the stand-in array (R5).** Add `--constraint=zen3` to `stall_standin.sbatch`, or `default`
   can't match `auto` bit for bit, and every comparison becomes cross-CPU.
5. **The pinned commit can't run the commands (R6).** The plan's commit (`9e1d271`) lacks the plan JSON and the plan
   itself, and `orc.sh submit` with no branch fetches `claude/twin-repro`. Run from `cd2a53a3` or `c0fa957` (same code
   tree, `2d5aa62b8a78e94c`) and pass the branch.
6. **The "measured" sweep center barely moves (J).** `sweep_m` and `s30_sweep_m_fit` use `center="measured"`, which
   moves only when a decision ends exactly on an input's last level. Apply `engine-leadersweep-measured-center.patch`
   or drop those arms.
7. **Smaller items:**
   - `nei` sits on a flat floor far below the incumbent (N2; `acqopt-nei-log-space.patch`).
   - Pass `CPUS=1` for the twin part (R8; `orc.sh` defaults to 4).
   - "`default` must match `auto` bit for bit" needs a field-by-field check, since `default` rows carry 9 extra keys
     (R2).

Already fine: nothing published would be overwritten (`out_stall/rows_orc` doesn't exist yet), no twin run id has a
committed row, every variant exists, and the 224 tasks match `--array=0-223`.

## 3. Findings, ranked by their effect on conclusions

C = confirmed (reproduced by a script or test), S = suspected. "Challenged" is the second agent's verdict after
trying to disprove it (section 4 has the details).

| | Finding | Where (c0fa957) | | Challenged | Touches |
|---|---|---|---|---|---|
| Q | Twin sparse model collapses on its first fit; warm-started refits keep it flat (the scores carry no information about height) | `simulation/campaign/engine.py:396-430`, `:132-165`, `:57-62` | C | confirmed under the pin (details corrected); reaches the 1-year ORC rows at seeds 4 and 8 | STALL_PLAN twin part; DEC-626; the 1-year tier-2 `proposed+sparse_hybrid` rows at seeds 4 and 8; twin sparse rows without the window |
| O2 | Twin sparse arm ignores runs in flight; its initial design is indexed by landed runs | `twin/policies.py:1482-1485`, `:1554-1570` | C | confirmed | STALL_PLAN twin part; DEC-629 (fix's lead +8.4 and +7.2 points becomes +9.9 and −2.4 with the patch); every twin sparse row |
| L-A | Conventional cost per tested forest computed with every forest tested ($204.98; about $251 with half) | `twin/econ_campaign.py:40` | C | confirmed ($252.29 on 3 seeds) | `twin/econ_out/facility_cost_by_year.*`; worklog.md:1184; card `twin_3` of the v4 and v5 videos |
| W | Twin conventional arm stops learning in the decade rows: once the baseline film runs out, the exact-recipe match finds none of a sweep's runs | `twin/policies.py:1368-1388` (`_close_sweep`); `:448` (`snap`); fill runs (`fill_idle="auto"`) | C | confirmed (mechanism restated: fill runs act by using up the baseline film; median 11.8 %) | the twin report's planned decade comparison (`conventional+conventional`, `full_twin`, 16 seeds); its 1-year column (documented) |
| B | `--declog -` turns model options and local recommendation on from the first decision, not at the switch | `twin/report/standin.py:497`, `:506-514`, `:570-574`, `:708`; `stall/run_fix.py:11-14` | C | confirmed (latent; no published row) | STALL_PLAN `ind_top`, `s30_sweep_m_fit`, `s30_sweep_rl`, `s30_sweep_rp_rlk`; DEC-627, DEC-628 |
| R3 | DONE.json written before the row exists; a failed scoring step loses the row and the chain calls it done | `twin/checkpoint.py:622`; `twin/bench.py:584-588`; `twin/orc/twin_orc.py:375`, `:426-427`, `:501` | C | overstated (the row shows as left; deleting DONE.json or `CHAIN=0` remakes it) | chained ORC plans (DEC-691, DEC-692) |
| R2 | Rows aren't tied to the code that made them; tools take the first or the last row of a name | `standin.py:741-768`; `run_fix.py:89-91`; `summarize.py:173-176`; `twin/repro.py:296-299`; `twin/bench.py:723` | C | overstated (the 12 duplicate bench rows are identical in their results; the tr pair is documented) | all stall rows; 12 bench run ids with two different rows |
| R4 | STALL_PLAN's summarize uses `--base base`; the plan makes `default` | `twin/report/stall/summarize.py:167` | C | confirmed | STALL_PLAN |
| O1 | Twin sparse qNIPV search unscaled: L-BFGS-B stops at its starts past about 1,000 runs | `twin/policies.py:1554-1570` | C | confirmed (narrower: not the `-w24` or `s30` rows) | twin sparse qNIPV phases (twin-fix-chain, twin-decade, twin-window-1y plans) |
| S1 | Decade scorer's model error is capped (3,000 conditioned stripes, newest half) | `twin/bench.py:447-487` | C | overstated (the cap is stated; its effect on the rise isn't shown) | decade table's model-error column |
| C | Percentile bootstrap intervals under-cover at 4 seeds (0.81) | `twin/report/stall/summarize.py:73` | C | confirmed (0.78 to 0.81 at n = 4) | stall README tuning-seed intervals |
| L-B | Two-cell runs draw per-use robot faults on cell 0 only | `twin/facility.py:346`, `:864-870` | C | confirmed (-6.7 % and -5.4 %; about 1.86 times one cell) | FACILITY.md two-cell table |
| J | "Measured" sweep center moves only when a decision ends on an input's last level | `simulation/campaign/engine.py:322-337` | C | confirmed | `sweep_m`, `s30_sweep_m_fit` (screen and plan) |
| N2 | Noisy log EI underflows to a flat floor about 0.7 ln units below the incumbent | `twin/acqopt.py:569-572` | C | confirmed (floor from about -0.68) | `nei` (4 screen rows, 16 plan rows) |
| A | One factor at a time decides every 10 runs; the optimizer every 7 to 224; unstated | `twin/report/standin.py:559-563`; `engine.py:657-667` | C | confirmed (a documentation gap) | stall READMEs |
| S2 | "Within 5 % by then" counts the first crossing, not the day's recommendation | `twin/report/stall/summarize.py:95-97` | C | documented (`summarize.py:94-95`); the flattering effect is real | stall README, all16 |
| T1 | Stand-in input scatter drawn per stripe, documented per run | `simulation/campaign/virtual_lab.py:287-298`, `:319` | C | confirmed (run-to-run CV unchanged, 0.141 vs 0.142) | cell stand-in rows (negligible near the optimum) |
| T2 | Twin conventional lab never uses the documented optical height | `twin/facility.py:1362`, `:1501`; `twin/truth.py:134-140` | C | confirmed (total scatter 11.1 % vs 10.7 %) | twin conventional arms |
| T4 | Reactor seasoning never switched on | `twin/truth.py:91`; nothing sets `runs_since_clean` | C | confirmed | every twin campaign (easier than documented) |
| C1 | F24 (both outlets blocked): safe stop keeps 1000 sccm argon flowing into the sealed tube | `control/cntctl/supervisor.py:703` | C | confirmed (20 to 26 s to the rating) | RISK-906, REQ-921, DEC-804 |
| C2 | Too-hot-to-open check reads one TC; NaN and stale readings pass | `supervisor.py:526-533` | C | confirmed (NaN and stale need a driver that breaks its contract) | REQ-916, RISK-702 |
| C3 | Purge counted against 1.66 L; option C's tube is 2.44 L | `control/envelope.yaml:38`; `envelope.py:160`, `:182` | C | overstated (a known placeholder; 1.3 % air, and only without argon while heating) | REQ-905, IF-12, DEC-983 |
| C4 | Watchdog trip clears itself | `control/cntctl/interlocks.py:64`; `supervisor.py:351-355` | C | confirmed (the design records disagree) | REQ-921, REQ-802 |
| C5 | No software over-temperature check | `supervisor.py:369-433` | C | confirmed | RISK-913 |
| C6 to C11 | Zero-set-point flow unflagged; errors escape the safe stop; door and supply inputs unchecked; NaN passes limits; level-sensitive reset; tick-based timers | `supervisor.py`, `envelope.py`, `interlocks.py` | C | C7, C11 confirmed; C6, C8, C9, C10 overstated | REQ-803 to REQ-921 |
| Ph1 | Coupling "near 300 °C" is an upper bound; as drawn about 50 to 55 °C | `simulation/coupled-cht/cht/case.py:375` | C | confirmed | video script.md:168, RISK-312 |
| Ph2 | Stage power 208/317 W comes from a ×1.78 scale the coupled models contradict (about 115 to 140 / 190 to 230 W) | `simulation/integration/xcheck-thermal-flow-power/crosscheck.py:516-517` | C | confirmed (range raised from 112 to 130 / 186 to 215) | overview.md:125, 136, 436; DEC-328 |
| Ph3, Ph4 | Coupon spreads don't reproduce on ORC; radiation with 24 directions isn't converged in angle | `coupled-cht/cht/case.py:42` | C | Ph3 confirmed; Ph4 overstated (center 5 to 25 K high, not 25) | script.md:149-150, overview.md:776 |
| Ph5 to Ph8 | "235 W into the water" (66 to 78 W); NTP liters at 86 kPa; viewport 7.9 → 8.3 to 8.4 MPa; residence times at 1 atm | `design/growth/analysis/cooling.py:28`; `design/safety/safety_calcs.py:245-251`; `sizing.py:74-75` | C | Ph6 confirmed; Ph5, Ph7 overstated; Ph8 already documented | script.md:65, 117, 158, 80-82 |
| Ph9 | The videos' Lu 2012 match pairs the model's rising curve (0.58 MPa at depth 0.10, where Lu reads about 0.36) with Lu's plateau; at Lu's plateau depths the model is 4 to 12 % high | `simulation/forest-mechanics/out/indentation/lu2012.json`; `cases/indent_lu2012.py:63-68` | C | overstated (first put at 10 to 19 % high; the 1.41 factor comes from unflagged noise) | v3 script.md:101, v4 script.md:156; sizing's factor 1.41 |
| L-C | `econ.run_cost` counts conventional core-facility fees twice (+14 to +22 %) | `twin/econ.py:823`, `:858`, `:1112-1117` | C | confirmed, narrow (+21.8 % at `final`, +13.9 % at `indent`) | ECON.md API example |
| R5 to R8 | No CPU constraint; pinned commit lacks the plan; truncated rows skipped; minor | `twin/orc/stall_standin.sbatch`; `orc.sh:66`; `standin.py:787` | C | confirmed (R5 too; all low) | STALL_PLAN |
| E | Log EI is the plain formula; loses the tail below z of -8 | `twin/acqopt.py:539-541`; `engine.py:481-483` | C | confirmed (small reach) | none measurable (starts have z ≥ 0) |
| G | `share_runs_forest` reads every fourth reading after readings were dropped | `simulation/campaign/campaign.py:188` | C | confirmed (diagnostic only) | a bench-row field no report reads |
| D, F, K, H | Failed fit leaves no record; noisy EI crashes on one stripe; `ExactGP.lengthscales` raises; "FITC-style" is DTC | `engine.py:157-160`; `acqopt.py:503`; `twin/surrogates.py:360-361`; engine docstrings | C | confirmed (latent, dead code, naming) | latent or documentation |
| L-E to L-I, T3, T5 to T8 | Small cost double counts; ledger window; gas bookkeeping; docstrings | see section 4 | C | confirmed, all small; T6 and T7 overstated | under 0.5 % of a year, or documentation |

## 4. The findings

Scripts are in [`scripts/`](scripts/) and print the numbers quoted; outputs are in [`out/`](out/). Tests are in
[`twin/tests/test_audit_2026_12_31.py`](../../../twin/tests/test_audit_2026_12_31.py) (strict expected failures at
`c0fa957`; each passes with its patch, `--runxfail`). Patches are in [`patches/`](patches/).

### Q. The twin's sparse model collapses on its first fit, and warm starts keep it flat (confirmed)

- **What the code does.** `twin/policies.py` `SparseArm` fits its model once two runs have landed (18 in-situ
  readings). `engine.Model.update` (`engine.py:396-430`) refits on a doubling schedule, always warm-started from the
  last fit (`fit_hypers(..., warm=self.hyp)`, line 407), with no prior on the lengthscales (`fit_hypers`, 132-165). On
  two runs, one of which grew nothing, the marginal likelihood is maximized by lengthscales of 1e-4 on several
  inputs. (That is unpinned. Under the portable pin the rows ran with, seed 1's K(Z, Z) then fails to factorize and
  the floor refit gives 0.01 on five inputs, still flat; seed 8 collapses to 0.0011 with no floor.) Under those, the
  inducing features hold almost none of the prior variance at any new run: the posterior mean is the constant and the
  variance is the prior's, so the scores carry no information about height.
  - The gradient with respect to a collapsed lengthscale is about zero, so the warm-started refits never leave.
  - The root: `fit_hypers` passes a bare `ScaleKernel(MaternKernel)` (147-149), which drops the dimension-scaled
    LogNormal lengthscale prior BoTorch 0.18 puts on `SingleTaskGP`'s default covariance. With that prior on the same
    Matern kernel, seed 1's first fit holds 0.58 of the prior variance (smallest lengthscale 0.53) and stays sound
    through 1,200 readings (0.95) ([`scripts/q_prior.py`](scripts/q_prior.py), [`out/q_prior.txt`](out/q_prior.txt)).
  - Issue 72's fix (DEC-626, comment at `engine.py:57-62`, `build_sparse` 168-182) refits with a floor of 0.01 only
    when K(Z, Z) fails to factorize. It deliberately keeps "a model whose K(Z, Z) factorizes, collapsed lengthscales
    or not". A floor of 0.01 in the unit cube is still flat: seed 1 got it under the pin, seeds 4 and 8 without, and
    all stayed flat.
- **What it should do.** Not carry a collapsed fit forward. A cold refit on the same data is sound from 36 readings.
- **Evidence.**
  - [`scripts/q_collapse.py`](scripts/q_collapse.py) reads the readings the arm passed to its model at seed 1
    ([`data/twin_s1_sparse_fits.npz`](data/twin_s1_sparse_fits.npz)). Warm-started as the code does, the smallest
    lengthscales stay at 1e-4 and the features hold 0 of the prior variance at 36, 72, ..., 1,200 readings. A cold
    fit holds 1.0 at 36 readings and 0.97 at 1,200.
  - [`scripts/twin_flat_model.py`](scripts/twin_flat_model.py), seed 1, 0.3 years: 606 of 619 decisions (2 to 745
    runs, qNIPV and EI) scored their whole list as one value.
  - [`scripts/twin_ei_trace.py`](scripts/twin_ei_trace.py), seed 1: all 230 EI picks had a list with one distinct
    value (log EI -6.285 everywhere), and L-BFGS-B ran 0 iterations at 225. The picks are the first start, so
    consecutive EI picks are 1.26 apart, as far as random points in 10-D. At seed 0 the same trace is healthy: 766
    distinct values and a median of 25 iterations.
  - [`scripts/twin_first_fit.py`](scripts/twin_first_fit.py), all 16 seeds to 450 runs
    ([`out/twin_first_fit.txt`](out/twin_first_fit.txt)):
    - flat at seeds 1, 4 and 8 from the first fit (the last fit checked, at 401, 358 and 391 runs, still flat);
    - at seed 14 the first fit is sound (0.987), but each warm-started refit shrinks two lengthscales further (0.067,
      0.030, 0.0008, 0.0004, ... 0.0001), and 4 of 8 fits are flat, the last at 390 runs. Over 0.45 years, 698 of
      1,104 decisions scored their list as one value, from 113 to 1,376 runs
      ([`out/twin_flat_model_s14.txt`](out/twin_flat_model_s14.txt));
    - seed 15's first fit collapses and its next refit recovers (2 runs); seed 2 is partly flat until 14 runs;
    - sound at the other 10.
  - Seed 1 over a full year ([`out/twin_flat_model_s1_1y.txt`](out/twin_flat_model_s1_1y.txt)): 1,435 of 2,882
    decisions scored their list as one value, from 2 to 2,857 runs. It recovered at the refit at 2,861 runs.
  - With the 24-hour decision window of the published 10-year grid
    ([`out/twin_first_fit_w24.txt`](out/twin_first_fit_w24.txt)), the first fit comes after 5 to 16 runs, and seeds
    0, 1, 2, 4, 8, 14 and 15 have no flat fit to 450 runs.
  - [`scripts/standin_first_fit.py`](scripts/standin_first_fit.py): the stand-in's model (first fit on 60 to 78
    readings) is sound at all 16 seeds.
  - Test `test_a_collapsed_first_fit_does_not_persist` uses seed 1's 18 readings.
  - The second agent, under the pin, as `twin/bench.py` builds the campaign: seed 1 flat at 269 of 269 decisions to
    283 runs (where it stopped), seed 8 at 235 of 235 to 246 runs, seed 4 at 5 of 6 to 27 runs; seeds 0, 2, 3, 5, 6,
    7, 11 and 14 not flat in their first 20 to 29 runs; all 16 first fits with the window healthy. Flat picks aren't
    literally tied: argmax takes the run nearest an inducing point in the collapsed inputs, which says nothing about
    height, and 13 of 269 batches at seed 1 repeat a recipe.
  - With the patch below applied alone to `c0fa957`: at seeds 1, 4 and 8 only the first fit is flat, and the next
    refit is sound ([`out/twin_first_fit_patched.txt`](out/twin_first_fit_patched.txt), without the pin). Under the
    pin, at seed 4 the first cold refit collapses again and a second one holds (below). At seed 14 the refit at 106
    runs goes cold, and no decision over 0.45 years scores its list as one value, against 698 of 1,104 without it
    ([`out/twin_flat_model_s14_patched.txt`](out/twin_flat_model_s14_patched.txt)).
  - At DEC-629's seeds, under the pin ([`out/twin_first_fit_patched_pin.txt`](out/twin_first_fit_patched_pin.txt)): at
    seed 0 the patch doesn't act in the first 450 runs (later in the year wasn't checked). At seed 2 it refits cold
    once, at 123 readings, after a refit whose features held a median 0.04 % of the prior variance. So DEC-629's seed-2
    rows (both arms, which are the same policy before 440 runs) change. Rerun for a year with this patch alone
    ([`scripts/q_dec629_s2.py`](scripts/q_dec629_s2.py), [`out/q_dec629_s2.txt`](out/q_dec629_s2.txt)): the fix arm
    recommends 0.725 of the tallest (published 0.746) and the unchanged arm 0.575 (published 0.673), so the fix's lead
    at seed 2 goes from +7.2 to +15.1 points. The fix arm's best recipe tested rises from 0.769 to 0.942, while its
    recommendation stays near 0.73.
- **What it touches.**
  - The STALL_PLAN twin part (seeds 1, 4, 8 and 14 of its 16; it runs without the window).
  - Published: the one-year tier-2 `proposed+sparse_hybrid` rows (`fix_child6`, ORC, `5efdedb`) at seeds 4 and 8. A
    pinned rerun matches seed 8's published best curve digit for digit through day 98.8, with the model flat from day
    94.85. Their year-end best tested recipes (0.64 and 0.75 of the tallest) are inside the other seeds' 0.50 to 0.75.
    The published `s30sweeprp` rows of DEC-629 (seeds 0 and 2) aren't flat.
  - **How much, on those two rows** ([`scripts/q_rows_s4_s8.py`](scripts/q_rows_s4_s8.py),
    [`out/q_rows_s4_s8.txt`](out/q_rows_s4_s8.txt), rows in [`out/q_rows/`](out/q_rows/)). Rerun for half a year at
    c0fa957 under the pin, the unchanged code gives the published best curves exactly at seeds 4 and 8. With the
    patch, the best recipe tested by day 182.6 goes from 0.337 to 0.413 of the tallest at seed 4 and from 0.296 to
    0.420 at seed 8. At seed 8 one cold refit (66 readings) is enough. At seed 4 the first cold refit (84 readings)
    collapses again and the floor acts; the second (156 readings) holds for the rest of the half year. Over the full
    year at seed 8, though, the patched row ends lower: best tested 0.613 and recommended 0.614 of the tallest,
    against the published 0.750 and 0.755 (still inside the other seeds' 0.50 to 0.75). A change in the path moves a
    seed's year-end by this much either way, so one seed's difference doesn't say which code is better.
  - Collapses also happen late. With both this patch and O2's, DEC-629's seed 2 collapses in both arms at about 7,690
    readings (about 850 runs; smallest lengthscale 1.4e-6), and the patch refits it cold (`out/qo2_rows/*_s2.json`,
    `rerun.fix_log`).
    A collapse late in a run without the window can't be ruled out from rows that don't log their hyperparameters.
  - DEC-626's choice to leave factorizable collapsed models alone.
  - Any twin sparse row run without the decision window. Those include the twin-fix-chain reruns of the four
    Cholesky-failure rows (`stall_plan.py:45`: `proposed+sparse_hybrid` s1 and s15, `conventional+sparse_hybrid` s4
    and s13). With the floor fix, these now run, but at s1 on a flat model.
  - The published 10-year grid uses the 24-hour window and escapes at the seven seeds checked. Its rows don't record
    their hyperparameters, so a collapse later in a decade can't be ruled out from the rows.
- **Fix (a patch, since `engine.py` is frozen for issue 72).**
  [`engine-cold-refit-after-collapse.patch`](patches/engine-cold-refit-after-collapse.patch): before a refit, measure
  the share of the prior variance the last model's features hold at a fixed Sobol set. Under 1 %, refit cold and log
  it. Fits that never collapsed are warm-started exactly as before; the check draws no random numbers. The lengthscale
  prior treats the cause rather than the symptom, but it changes every fit, so it is a method choice; so is waiting for
  seven runs before the first fit, as the stand-in does.

### O2. The twin's sparse arm ignores runs in flight (confirmed)

- **What the code does.**
  - `SparseArm._propose` hands out its initial design as `self.init[self.data.n_runs:...]` (`policies.py:1482-1485`),
    where `n_runs` counts landed runs. Each ask made before results land gets the same rows. At seed 0, 124 requests
    went out over the first ten days, with only 10 distinct recipes.
  - `_search_sparse` (1554-1570) never reads `self.inflight()`. Only `GPArm` conditions on pending runs (line 855).
  - The repulsion of the stall fix (`SparseRun.picks`) resets on every call. The facility asks for one or two runs at
    a time (a queue of two a cell, `twin/facility.py:309`), so repulsion can't act between asks.
- **What it should do.** Count the rows handed out, as `GPArm._first` does. Condition each decision on the runs in
  flight, as earlier picks of the batch (their stripes shrink the variance, and repulsion covers their neighborhood).
- **Evidence.**
  - [`scripts/twin_repeats.py`](scripts/twin_repeats.py) and [`out/twin_repeats.txt`](out/twin_repeats.txt): EI picks
    within 0.01 (unit cube, largest coordinate) of a request still open: seed 0, 181 of 276 (median distance 0.002);
    seed 2, 326 of 479. Seed 1: 0 of 732, because its model is flat (Q) and its picks are random.
  - [`scripts/sparse_pending.py`](scripts/sparse_pending.py): three asks of two with nothing landing. All six
    `sparse_ei` picks fall within 0.001; `GPArm` qNIPV's are 0.64 to 0.71 apart.
  - Tests `test_sparse_arm_initial_design_is_not_repeated` and `test_sparse_arm_conditions_on_runs_in_flight`.
- **What it touches.** Every twin sparse row in the facility. DEC-629's twin check of the chosen fix (seeds 0 and 2)
  ran this way, so repulsion, one of its three parts, couldn't work there. The same holds for the plan's twin part.
  - **How much, on DEC-629's rows.** [`scripts/o2_dec629.py`](scripts/o2_dec629.py) and
    [`out/o2_dec629.txt`](out/o2_dec629.txt): both arms rerun at c0fa957 with the patch, under the portable pin, with
    the stall study's own `rerun_twin.py` (rows in [`out/o2_rows/`](out/o2_rows/)). Recommended recipe, share of the
    tallest:

    | Seed | Fix, published | Fix, with O2 | Unchanged, published | Unchanged, with O2 | Fix's lead |
    |---|---|---|---|---|---|
    | 0 | 0.635 | 0.765 | 0.551 | 0.666 | +8.4 → +9.9 points |
    | 2 | 0.746 | 0.599 | 0.673 | 0.622 | +7.2 → −2.4 points |

    The best recipe tested moves the same way (lead +11.9 → +8.7 and +9.7 → −2.7 points). With the runs in flight
    counted, both arms finish 16 to 734 more results in the year, and the fix arm's model improves (RMSE in ln
    height 0.67 and 0.42 against 0.99 and 0.72; coverage of the 90 % interval 0.76 and 0.84 against 0.64 and 0.59).
    The rows move by 5 to 15 points from a change in how the arm handles runs in flight, so two seeds can't resolve
    an 8-point effect. The plan's 16 seeds are the real test, and they should run with the patch. (The report's 7.3
    comes from the rounded shares; unrounded it is 7.2.)
  - Control: the fix arm at seed 0 rerun at c0fa957 without the patch, on this runner, equals the published row
    field by field (best curve, reports, counts, fits), so the changes above are the patch's.
  - With both this patch and the cold-refit one (Q), the four rows read 0.765 / 0.666 at seed 0 (the same as with O2
    alone; the cold refit never acts there) and 0.764 / 0.735 at seed 2. The fix leads by 9.9 and 3.0 points
    ([`scripts/dec629_variants.py`](scripts/dec629_variants.py), [`out/dec629_variants.txt`](out/dec629_variants.txt),
    rows in [`out/qo2_rows/`](out/qo2_rows/)). The plan's twin part, with both patches, is the configuration these
    two seeds preview.
- **Fix (patch).** [`policies-sparse-pending.patch`](patches/policies-sparse-pending.patch).
  - Caveat: for plain `sparse_ei` without repulsion, conditioning alone barely lowers EI at an open recipe. The
    leftover variance is 98 to 100 % of the variance at a log-EI pick, and the update can't reduce it. So `rp` or
    `leftover=False` is still needed; that is a method choice.

### L-A. The conventional lab's published cost tests every forest (confirmed)

- **What the code does.** `twin/econ_campaign.py:40` runs every case with policy `"random"`, so every conventional
  forest asks for an indentation. The throughput grid and the docs define the conventional lab with `"random_mixed"`
  (half tested: `twin/campaign.py:81`, `twin/throughput.py:35`, `:37`, ECON.md).
  - The weekly shared indenter caps testing at 10 forests (`twin/facility.py:121`, `:1396`). So tested counts pin at
    510, 490 and 500 a year in every seed, and about 240 grown forests a year go untested while still charged.
- **Evidence.** [`scripts/lab/conv_policy.py`](scripts/lab/conv_policy.py) and `conv10.py`, 6 seeds × 10 years:
  - `random`: $204.94 per tested forest, reproducing the published $204.98.
  - `random_mixed`: $250.90; $253.8 averaged over years 2 to 5.
- **What it touches.** `twin/econ_out/facility_cost_by_year.{md,csv,png}` (the conventional rows) and worklog.md:1184:
  "11 times as many forests for 1.7 times the cost" becomes about 15 times for about 2.0 times. The same sentence, with
  "31 dollars a tested forest against 205", is card `twin_3` and the spoken `[twin_3]` of the v4 and v5 narrated videos
  (`media/narrated/2026-12-13-v4/script.md:230`, `2026-12-16-v5/script.md:262`, their `twin_numbers.json:65` and
  `media/narrated/2026-12-13-v4/README.md:52`). `twin/report/out_engine_fix/videos.md` lists that card as "not affected"
  by the engine fix, which is true, but this finding does affect it. Not fixed here: a one-word change, but it remakes a
  published table, so it is left for the owner of that table.
- **Second agent: confirmed.** Its own rerun at HEAD (3 seeds, 10 years): $204.93 with `random`, $252.29 with
  `random_mixed`, from the same 7,279 runs; 14.9 times the forests for 1.96 times the cost. The worklog's steady-year
  estimate by hand ("$250", worklog.md:1180-1181) matches the half-tested figure.

### W. The twin's conventional arm stops learning in its decade rows (confirmed; second agent: confirmed)

- **What the code does.** `twin/policies.py` `Conventional` runs one factor at a time: 5 levels, 2 replicates, a span
  halved each round. `_close_sweep` (1368-1388) finds a sweep's results by matching each recorded recipe to the
  sweep's base on every other input (`np.isclose`). That match fails once the baseline film runs out:
  - When the cabinet has no wafer of the baseline film (Fe 3 nm on 30 nm Al2O3), the facility snaps a run to the
    nearest film in stock (`snap`, line 448). The sweep's own runs then differ from the base in Fe or Al2O3, and the
    match finds none of them: 0 of 10 in 34 of seed 0's 38 sweeps.
  - It matches older rows instead: baseline runs from before the stock-out and fill runs, which equal the base and so
    match only the middle level. So nearly every sweep "adopts" the base (37 of 38), and the baseline moves only 4
    times in the year.
  - Fill runs (`fill_idle="auto"`, the default whenever the budget has a clock, as in the `full_twin` decade rows)
    are baseline replicates in idle slots. At seed 0, 166 of them use up the baseline film about 50 days sooner (no
    request is on it after day 150, against day 180 without them), and the film isn't remade within the year.
- **What it should do.** Find a sweep's runs by what it asked for, not by the recorded recipe. The twin report's
  `diag_sweeps.py` already does this: it tags each planned run with its sweep and level. Restocking the baseline film,
  or holding a sweep until it is back, would also stop the drift onto other films.
- **Evidence.**
  - [`scripts/comparison/q4_twin_conventional.py`](scripts/comparison/q4_twin_conventional.py), seed 0, fill runs on
    ([`out/comparison/q4_twin_conventional_s0_auto.out`](out/comparison/q4_twin_conventional_s0_auto.out)), rerun
    here at `c0fa957` with the first attempt's numbers: the best tested recipe reached 12.1 % of the maximum on day
    128 and never improved again.
  - The committed decade rows (`ea5858e`, `full_twin`; [`out/comparison/q6_conv_arm_two_commits.out`](out/comparison/q6_conv_arm_two_commits.out)):
    the best tested recipe at year 10 equals year 1's in 16 of 16 seeds, at a median of 11.8 % (3.8 to 14.3 %). The
    last improvement is on days 100 to 135.
  - The second agent, with its own harness (which reproduces the decade rows' year-one curves at 16 of 16 seeds):
    matching sweep runs by tag lifts the median best tested recipe at one year from 11.8 % to 30.3 % (22.6 to 43.6 %),
    with fill runs on. Every seed improves; the lowest tagged seed beats the highest coded one. Without fill runs, the
    one-year report's setting, tagging gives 37.3 % against 30.1 %. Even with tagging, the decade arm nearly stops
    after year 1 or 2 (seeds 0 to 3 at 25.7, 31.1, 49.1 and 34.6 % at year 10), since the sweep ranges shrink and the
    film is lost; the freeze at about 12 % is the bug's.
  - [`scripts/comparison/q4_twin_conventional_wafers.py`](scripts/comparison/q4_twin_conventional_wafers.py) (one
    year; [`out/comparison/q4_twin_conventional_wafers_0_5.out`](out/comparison/q4_twin_conventional_wafers_0_5.out)):
    keeping the baseline film in stock lifts seeds 0 to 2 from 30.2, 29.1 and 30.7 % to 38.9, 38.0 and 45.0 % (no fill
    runs), or 38.2, 40.1 and 47.2 % (fill runs).
- **What it touches.** The twin report's one-year conventional column (rows made at `db56787`, before the fill code)
  already carries the documented sweep bug (30 % as run, 37 % fixed; `twin/report/README.md:284-300`). The decade
  comparison the report plans (`compare.py --bench full_twin*`, README:484-492) would take `conventional+conventional`
  as the conventional lab, and there it would be a lab that stops learning in its fourth month. So would any one-year
  row made at today's code: the committed one-year seed-0 row in `twin/out/bench/runs/initial_twin.jsonl` (`3e989d2`)
  already reads 12.1 %. No decade summary is committed yet, and the second agent found no published number, decision
  or script that uses these rows.
- **Fix (a patch, since `policies.py` is frozen for issue 72).**
  [`conventional-sweep-by-tag.patch`](patches/conventional-sweep-by-tag.patch) tags each planned run's request with its
  sweep and level and finds a sweep's runs by that tag, as `diag_sweeps.py` does. At seed 0 (one year, fill runs on)
  the best tested recipe goes from 12.1 to 22.6 % and the baseline moves in 28 of 38 sweeps instead of 4; without fill
  runs it gives `diag_sweeps.py`'s 39.1 %. Test `test_conventional_sweeps_find_their_runs_on_another_film`. Whether to
  restock the baseline film, or let a sweep wait for it, is a method choice. Then remake the conventional rows.

### B. A fix run from day 0 is not the fix that was screened (confirmed; also found independently by the records reader)

- **What the code does.** In `twin/report/standin.py` `run_arm`, `branched` starts True when there is no replay
  (line 497). So `_branch()` (506-514) applies `inducing`, `refit_obs`, `fit_subset` and `refit_at_branch` at the
  first BO decision (570-574), not at the switch on operating day 129 (or 30), and `LocalRecommend` runs from day 0
  (708). `run_fix.py:11-14` says both ways "give the same rows".
- **Evidence.**
  - Test `test_a_fix_run_from_day_0_leaves_the_model_alone_before_its_switch`.
  - [`scripts/records/fd0_arm.py`](scripts/records/fd0_arm.py) and `cmp_rows.py`, seed 12, 0.22 years: from day 0,
    `ind_top` leaves the unchanged arm at its second decision (231 vs 238 runs; 1 of 33 curve points equal).
    `rec_local` makes the same decisions, but its recommendation differs from day 63.3.
  - [`scripts/day0_vs_branch.py`](scripts/day0_vs_branch.py).
- **What it touches.** No published row: all 85 were replayed. The plan's `ind_top` (16 seeds × 10 years),
  `s30_sweep_m_fit`, `s30_sweep_rl` and `s30_sweep_rp_rlk` would be a different treatment; DEC-627 and DEC-628.
- **Fix (patch).** [`standin-branch-by-day.patch`](patches/standin-branch-by-day.patch).

### R3. DONE.json is written before the row exists (confirmed; second agent: overstated)

- **What the code does.** `Journal.finish()` writes DONE.json (`twin/checkpoint.py:622`) when called at
  `twin/bench.py:584`. Scoring (588) and the row append come after it. `twin/orc/twin_orc.py:375` reads DONE.json as
  done, the verdict becomes `done` (426-427), and the chain gate answers "end" (501).
- **Evidence.** [`scripts/records/done_demo/done_before_row.py`](scripts/records/done_demo/done_before_row.py) makes
  the scorer raise: DONE.json is present, there is no row, and the verdict is `done`. `gate.py`'s `todo` lists the
  job, but `chain-gate` ends it.
- **What it touches.** A scoring step killed by a job limit or an error loses its row until someone deletes
  DONE.json (and the ledger's `done`). This applies to chained plans, including the `twin-fix-chain` rows now on ORC
  (DEC-691, DEC-692). Not fixed here: `twin/orc/` is frozen. The fix is to write DONE.json after the row is appended.
- **Second agent: overstated.** The row isn't silently lost: `todo` and the collect summary list it as left, and
  deleting DONE.json or resubmitting with `CHAIN=0` remakes it from the kept checkpoints. What holds: in a chained plan
  it ends the chain as done and blocks automatic and plain resubmission, contrary to `twin_slices.sbatch:179`.

### R2. Rows aren't tied to the code that made them (confirmed in part; second agent: overstated)

- **Stall rows.** Stand-in and stall rows record only `versions` (`standin.py:741-768`): no commit, code tree or CPU.
  `out_stall/rows/screen_tr_off/tr_y1_s0.json` (trust region off, from a bug) and `rows/screen/tr_y1_s0.json` have
  identical `stall`, `tag`, `replay`, `versions` and `standin` fields but different results. (Second agent: the pair is
  documented, `out_stall/README.md:269-271`, and `tr_final` tells them apart. ORC stand-in tasks also write provenance
  files with the commit and CPU, `stall_standin.sbatch:43-63`.)
- **Tools.** `run_fix.py:89-91` skips any file with the row's name. `summarize.py:173-176` lets a later `--rows`
  folder replace an earlier one regardless of horizon: a 1-year row replaced a 10-year row in
  [`scripts/records/summ/plan_summarize.py`](scripts/records/summ/plan_summarize.py).
- **Code tree.** `twin/repro.py:296-299` leaves `twin/report/` out of the code tree, so STALL_PLAN's "code tree
  2d5aa62b8a78e94c" doesn't cover `standin.py`, `run_fix.py` or `summarize.py`.
- **Bench rows.** `twin/bench.py:723` keeps the first row per run id by file order, and 12 run ids (`c70_ei_s0..11_1y`)
  have two rows each (EPYC 9V45 vs 7763, different code trees;
  [`scripts/records/scan_dup_runids.py`](scripts/records/scan_dup_runids.py)). Refuted as a problem by the second
  agent: the two rows' results are identical under `repro.stable()`, as the deliberate reproduction check they are
  (`out_engine_fix/orc/tables.md`: "12 of 12 seeds identical"). What remains is that nothing would catch two
  different rows under one id.

### R4 to R8. The plan's commands (confirmed; second agent: confirmed, all low)

- **R4.** `summarize.py:167` defaults to `--base base`; the plan makes `default`. 0 arms get paired changes; with
  `--base default`, 17 do.
- **R5.** No `--constraint` in `stall_standin.sbatch:13-19` or STALL_PLAN.md:32. The plan's bit-for-bit check of
  `default` would catch a wrong-CPU landing, but only after the compute is spent.
- **R6.** `9e1d271` has neither the plan JSON nor STALL_PLAN.md (added in `cd2a53a3`). `orc.sh:66` fetches
  `claude/twin-repro` by default, whose head has no `stall-twin.json`.
- **R7.** `standin.py:787` writes the row in place, so a truncated row is skipped by `run_fix.one` and breaks
  summarize ([`scripts/records/skip_demo/`](scripts/records/skip_demo/)).
- **R8.**
  - Branched rows count only post-branch `search_picks` (`standin.py:629`).
  - `orc.sh` ignores the plan's `workers`/`mem` (CPUS=4 default).
  - `stall_twin` rows go to `adhoc.slice-*`.
  - The checkpoint environment check leaves out `linear_operator` and `simpy` (suspected).

### O1. The twin's sparse qNIPV search is unscaled (confirmed)

- **What the code does.** `SparseArm._search_sparse` (`policies.py:1554-1570`) passes `SparseRun.score` to
  `optimize_pick` as is. `engine.search_batch` (556-565) divides by the list's largest |value| because qNIPV's
  variance removed falls under L-BFGS-B's gradient tolerance (1e-5) once the model holds thousands of readings; the
  engine's own comment records the same failure from 2026-12-25.
- **Evidence.** [`scripts/qnipv_scale.py`](scripts/qnipv_scale.py):
  - At 15,030 readings, unscaled: 0 joint iterations, and the pick is the list's best. Scaled: 48 to 62 iterations
    and picks worth 1.8 to 3.4 times the list's best.
  - At 588 to 4,374 readings the unscaled search still moves.
  - The record says `src: "optimized"` even with 0 iterations (a tie with the raw value counts as optimized).
  - The exact-GP path is fine ([`scripts/exact_qnipv_scale.py`](scripts/exact_qnipv_scale.py)).
  - Test `test_sparse_arm_optimizes_tiny_qnipv_values`.
- **What it touches.** The qNIPV phase of `sparse_qnipv`, `sparse_qnipv_cost` and `sparse_hybrid` past about 1,000
  runs, in the twin-fix-chain, twin-decade, twin-window-1y and orc-calib-extra plans. Not `s30sweeprp` (it switches
  at 440 runs).
- **Fix (patch).** [`policies-sparse-qnipv-scale.patch`](patches/policies-sparse-qnipv-scale.patch) does what the
  engine does.

### S1. The decade scorer caps the model error's data (confirmed; second agent: overstated)

- **What the code does.** `twin/bench.py` `_score_twin` (447-487) fits `ExactGP(n_fit_max=600, n_cond_max=3000)` on
  the arm's stripes, keeping the newest half plus a seeded sample of the rest.
- **Evidence.** [`out/decade_scorer_flat.txt`](out/decade_scorer_flat.txt), from the committed rows:
  - `sparse_hybrid-w24`: error 61 → 84 → 131 → 159 % at years 1, 2, 5 and 10.
  - `sparse_ucb-w24`: 375 → 4,170 %.
  - Random and Sobol search: flat at 46 to 48 % with 12 times more stripes.
  - The first attempt's check of the cap ([`scripts/comparison/q2_scorer_cap.py`](scripts/comparison/q2_scorer_cap.py),
    outputs `out/comparison/q2_scorer_cap_*.out`): 43.6 to 52.4 % as coded, against 39.4 to 47.0 % for a uniform
    sample.
- **What it touches.** Any reading of the decade table's model-error column as a property of the arm, or as growing
  with data. The recommendations and best-tested columns are unaffected.
- **Second agent: overstated.** The cap is stated in the code (`bench.py:449-450`, `surrogates.py:302-305`), and the
  flat error of random and Sobol search follows from it. The synthetic check shows the newest-half rule adds 2 to 8
  points at one year, but nobody rescored an arm's own decade data, so that the rule causes the rise for targeted
  arms isn't shown.

### C. The stall study's "95 %" intervals are too narrow at four seeds (confirmed; a method proposal)

- **What the code does.** `summarize.py` `boot` (73) is a percentile bootstrap (10,000 resamples, seed 0).
- **Evidence.** [`scripts/recompute_tables.py`](scripts/recompute_tables.py) ([`out/recompute_tables.txt`](out/recompute_tables.txt)):
  - For normal data it covers 0.81 at n = 4, 0.91 at 12 and 0.92 at 16.
  - At n = 4, `switch30 - base` is +0.6 to +8.6 by bootstrap against -2.9 to +12.6 by t. `s30_sweep - base` is +1.5
    to +9.0 against -1.9 to +12.4.
  - The confirmation results hold: +5.4 (t +1.0 to +9.9, sign test p = 0.039), and +0.3 (-2.4 to +3.0) against one
    factor at a time.
- **Proposal.** Report t intervals (or BCa) at n ≤ 16 and say how many seeds each interval rests on.

### L-B. Two-cell faults are drawn on cell 0 only (confirmed)

- **What the code does.** `twin/facility.py:346` gives the shared fault modes to cell 0. For per-transfer F01 and
  per-run F02 that scales with half the robot's work (draws at 864-870). The indenter's calendar-hour F13 gets a clock
  per cell.
- **Evidence.** [`scripts/lab/two_cell_faults.py`](scripts/lab/two_cell_faults.py), 3 seeds × 2 years, paired:
  - `two_cells_hotel144`: 11,350 → 10,601 tested per operating year (-6.6 %).
  - `two_cells`: 10,287 → 9,807 (-4.7 %).
  - F01 faults 58 → 101 and F02 37 → 81 over 2 years.
- **What it touches.** FACILITY.md's two-cell rows: "11,039 a year, 2.0 times one cell" is closer to 1.9.
- **Second agent: confirmed.** Moving only the per-use robot faults to every cell: -6.7 % (`two_cells_hotel144`, 3
  seeds) and -5.4 % (`two_cells`, 2 seeds); about 1.86 times one cell. Both rest on few seeds.

### J. The "measured" sweep center barely moves (confirmed, first attempt)

- **What the code does.** `engine.LeaderSweep.update` (322-337) credits every returned row to the sweep current after
  `take`. It moves the center only when that sweep's queue is empty, that is, when a decision ends exactly on an
  input's last level.
- **Evidence.** [`scripts/sweep_measured.py`](scripts/sweep_measured.py): 10 of 10 inputs move at 11 rows a decision,
  5 at 2, 2 at 4, and 0 at 14 or 28. Test `test_measured_sweep_moves_every_input` (4 cases).
- **What it touches.** `sweep_m` (4 screen rows), `s30_sweep_m_fit`, and their plan rows. Not `s30_sweep_rp` or the
  twin (`center="leader"`).
- **Fix (patch).** [`engine-leadersweep-measured-center.patch`](patches/engine-leadersweep-measured-center.patch).
  Leader mode hands out the same runs as before.

### N2. Noisy log EI sits on a flat floor far below the incumbent (confirmed)

- **What the code does.** `SparseRun._nei` (`acqopt.py:569-572`) computes `tau * softplus(imp / tau)` in linear space
  with tau = 1e-3, then takes the log. Once every draw is more than about 0.68 to 0.745 ln units below the incumbent,
  the value underflows to the 1e-300 clamp (-690.8) with zero gradient. The comment says it "keeps a gradient
  (qLogNEI's idea)". BoTorch does this in log space.
- **Evidence.**
  - [`scripts/nei_flat.py`](scripts/nei_flat.py): 858 to 978 of 1,024 Sobol runs share -690.8 in stand-in decisions,
    while plain log EI tells them apart (-9.5 to -690.8).
  - Test `test_noisy_ei_keeps_a_gradient_far_below_the_incumbent`: 254 of 256 on the floor.
- **What it touches.** The `nei` variant (4 screen rows; 16 plan rows), wherever a start sat on the floor.
- **Fix (patch).** [`acqopt-nei-log-space.patch`](patches/acqopt-nei-log-space.patch): BoTorch's `log_softplus` and
  `logmeanexp`. The value is the same above the floor.

### A. The two compared arms decide at different cadences (confirmed, first attempt)

- **What the code does.** `auto_ofat` sets `B, rep = len(Ub), 1` (`standin.py:559-563`), so it decides after every
  10-run sweep. The optimizer follows `engine.schedule` (657-667): 7 runs a decision to 560 runs, 16 to 2,000, 112 to
  11,708, then 224.
- **Evidence.** In year one, the optimizer made about 181 decisions against one factor at a time's 313; after year
  one, about 21 a year against about 421 ([`scripts/cadence.py`](scripts/cadence.py)).
- **What it touches.** Neither `twin/report/README.md` nor `out_stall/README.md` says so. It favors one factor at a
  time in reacting to data, which is part of the comparison's design but should be stated.

### S2. "Within 5 % by then" is the first crossing (confirmed, first attempt; second agent: documented)

- **What the code does.** `summarize.py:95-97` counts a seed once its recommendation first reaches 95 % (`hits["5"]`).
  The day's count (`within5_now`) is computed but not shown in the README tables.
- **Evidence.** One factor at a time at year 5: 7 of 16 by first crossing, 3 of 16 on the day. After crossing, its
  recommendation falls by a median of 32.1 points.
- **What it touches.** The stall README lines 6 and 63 ("One factor at a time gets within 5 % on 7 of 16 seeds by
  year 5") and all16.md. The conclusion that the optimum is reachable stands.
- **Second agent: documented.** `summarize.py:94-95` defines the count as a first hit and computes `within5_now`
  beside it; the README says "by year 5". The flattering effect is real, but the definition is stated in the code.

### T1, T2, T4. The truth and lab models (confirmed, truth reader)

- **T1.** `virtual_lab.py` `_perturb` (287-298) is called with three rows (one per stripe, line 319). So temperature,
  Fe, Al2O3, water, flow, C2H4 and preheat scatter independently per stripe, while line 320 says "run-level Fe error"
  and line 40 says "each run's real inputs scatter".
  - Within-coupon CV is 8.0 % against 3.7 % with one draw per run.
  - At the optimum the difference is negligible (0.040 vs 0.039 within, 0.119 vs 0.122 for the middle stripe), so it
    can't explain the cell's within-5 % result.
  - Touches every three-stripe stand-in row ([`scripts/truth/standin_perstripe.py`](scripts/truth/standin_perstripe.py)).
- **T2.** The twin's conventional `final` reading is documented as one optical height (`twin/TRUTH.md:56`,
  `twin/noise.py:22`). The facility samples `insitu` or `indent` (`facility.py:1362`) and keeps the camera's last
  reading (`_final_only`, 1501), so `truth.py:134-140` is unreachable.
  - Measurement noise is 5.4 % against 2.2 % documented (the second agent: 6.7 %). The bias is slightly against the
    conventional lab ([`scripts/truth/conv_final.py`](scripts/truth/conv_final.py)). The total scatter barely moves
    (11.1 % against 10.7 %), so the effect is small.
- **T4.** Only `twin/truth.py` reads `runs_since_clean`, which defaults to None ("seasoned", line 91), and nothing sets
  it. Yet `truth_growth.py:17-21` and `TRUTH.md:50` say the facility passes it. So every twin campaign ran without the
  documented drift after a clean, which makes them easier than described. `policy_loop.py:133` also says the truth
  seed fixes the coupon map, but it is one fixed case for every seed (`truth_growth.py:345`).

### C1 to C11. The control software (control reader; second agent: 6 confirmed, 5 overstated)

Demos are in [`scripts/control/`](scripts/control/) (they run on a scratch copy of `control/`), with outputs in
[`out/control_*.txt`](out/). The existing 104 tests pass.

- **C1. F24 (both outlets blocked).** The safe stop sets the argon MFC to 1000 sccm (`supervisor.py:703`), though
  `faults.py:98-103` and `interlocks.md` note 7 say the purge must stop. The hardware closes only bypass V6; the argon
  line through run valve V8 (`io-list.csv:42`) isn't modeled. In demo d2, argon flows into the tube after F24. At 1
  slpm into 2.44 L, the tube reaches the 20.7 kPa quartz rating in 20 to 26 s (the repo's own sizing gives 21.3 s at
  1.99 L). It takes two blockages, but the fix is software only: set argon to zero on F24, and decide what closes V8.
- **C2. The too-hot-to-open check** (526-533) reads one control-TC value: the monitor TC is ignored, the disagreement
  fault needs 10 ticks, and NaN and stale readings pass. Demos:
  - d3: the robot loads into a 399 °C tube when the control TC reads low (one fault; reproduced by the second agent);
  - d7d: the robot opens the tube at 150 °C with a NaN TC, 10 of 10 seeds;
  - d13: a frozen reading does the same.
  - The second agent's narrowing: d7d and d13 patch the driver to return NaN or a cached value, which
    `devices/base.py:7-8` forbids. They show missing defense in depth, not a path the shipped drivers reach.
- **C3 (overstated). Purge volumes** are counted against 1.66 L (`envelope.yaml:38`; `envelope.py:160`, `:182`;
  `supervisor.py:358`, `:438`). Option C's tube is 2.44 L, the cold wall 2.92 L, and DEC-983's bound 4.31 L.
  - The 1.66 L is already listed as a placeholder that should move (`docs/interfaces.md:270`, `envelope.yaml:8`).
  - d6's air fractions came from a simulator that ignores the site pressure. In moles at 86 kPa, a recipe that flows
    no argon while heating leaves 1.3 % air at 2.44 L, 2.7 % at 2.92 L and 8.7 % at 4.31 L when hydrogen starts
    (second agent's correction of d6's 3.1, 5.5 and 14 %).
  - The shipped baseline recipe flows argon through the ramp and is unaffected (14.7 exchanges at 2.44 L).
- **C4. The I/O watchdog doesn't latch** (`interlocks.py:64`), and the heartbeat is sent before sensing (351-355). In
  d4 a 7 s stall drops heat and gas and restores them 3 s later with no reset and no fault, and the run ends
  "completed". REQ-921 says the trip stays until reset on site; the interlock matrix says it doesn't latch
  (`design/safety/interlocks.md:34`, `:69`). The documents disagree, and someone has to choose which moves. The
  second agent reproduced it with a different stall (a 7 s steering callback).
- **C5. No software over-temperature check** on readings (369-433), and `hardware_overtemp_trip_C` is never read. The
  simulated furnace can't overshoot (`sim.py:199-208`). In d1 a runaway stays above 850 °C for 150 s until the 900 °C
  hardware relay.
- **C6 to C11** (C7 and C11 confirmed; C6, C8, C9 and C10 overstated, as noted):
  - C6: flammable flow at a zero set point is never flagged (deviation only if sp > 0, line 423), and the purge counter
    counts flammable readback as purge (d5). Overstated: outside reduce and grow the normally closed flammable valves
    stop the flow, and d5a needs a simulator-only fault. What's left: during a flammable step, an MFC set to zero
    (ethylene in reduce, H2 in grow) can flow undetected.
  - C7: `submit` calls `_results()` and `go(DONE)` outside the `try` (210-214), so errors there escape without a safe
    stop (d8). A recipe that passes the envelope but ends on a heat step leaves heat requested, writes no stop record
    and wedges the supervisor; the hardware watchdog bounds the hazard to about 5 s, if nothing keeps heartbeating.
  - C8: `doors_closed`, `supply_ok`, `purge_supply_ok` and `watchdog_ok` are recorded but not checked (372-376), so the
    robot moves with the door open (d9). Overstated: these are listed with fault code "none yet"
    (`interlocks.md:35-36`, `:121`); in heated or flammable steps they still stop the run, as F19 or F06; the
    simulated robot ignores the door permissive that SF1 enforces in hardware.
  - C9: NaN passes the envelope's `<`/`>` checks (`envelope.py:57-62`) and the runtime checks (d7). Overstated: a NaN in
    a recipe makes `submit` raise before anything moves, and a NaN reading lasts at most one record period (10 s)
    before F20.
  - C10: the reset is level-sensitive (`interlocks.py:63`), so a reset stuck closed re-arms when the trip clears.
    Overstated: that is the Python model; the specified SF1 uses a monitored manual reset. The model's exhaustive check
    can't test reset edges, though.
  - C11: fault timers count ticks, not seconds, so at 0.1 s a reading the TC-disagreement fault takes 20 s instead of
    9 s.
- **C12 (lower):**
  - a stop between runs is discarded (158);
  - steering latency trusts the agent's timestamp (619);
  - the simulated watchdog drops at 5.5 s against REQ-802's 5 s;
  - several envelope entries are never read;
  - the README's counts are stale (80 tests and 2,048 combinations; actually 104 and 65,536).
- **Not fixed here.** These are safety-logic changes to make with the people who own the interlock design. Each demo
  is the test to keep.

### Ph1 to Ph9. Physics numbers behind the videos and the overview (second agent: 4 confirmed, 4 overstated, 1 documented)

- **Ph1.** `simulation/coupled-cht/cht/case.py:375` fixes 750 °C gas at the coupling's inlet face, while the CAD
  (`design/growth/cad/model.py:80`) puts the furnace cap 100 mm upstream of the O-ring.
  - Run 2's tube CFD gives 129 °C gas and 3.0 W into the coupling bore.
  - So "the coupling settles near 300 °C past the O-ring's 204" (`media/narrated/2026-12-16-v5/script.md:168`) is an
    upper bound; as drawn it is about 50 to 55 °C. RISK-312 is overstated, and `cooling.py:29` adds 44 W that doesn't
    apply.
- **Ph2.** `crosscheck.py:516-517` scales run 1's power by 1.78 (its gas loss's lower bound plus run 2's convective
  loss). The coupled models give 120.5 to 130.2 W at the same set point. So 208 W / 16.5 A (750 °C) and 317 W /
  18.1 A (950 °C) in `docs/overview.md:125`, `:136`, `:436` and DEC-328 become about 112 to 130 W and 186 to 215 W.
  The 20 A supply's margin grows from 10 % to 26 to 31 %. The second agent puts the range a little higher, about 115
  to 140 W and 190 to 230 W, once the coupon temperature is matched rather than the set point.
- **Ph3.** The video's coupon spreads (15 mm 12.1 K, 10 mm 7.5 K; script.md:149-150) don't reproduce on ORC's rerun of
  the same case (18.0 K, 9.6 K). The runner's 10 mm case is 12 % out of energy balance against its own 5 % rule, while
  ORC's balance within 1 %. So the spreads are about 18 and 10 K, each uncertain by a couple of kelvin.
- **Ph4 (overstated).** Radiation with 24 directions (`case.py:42`) isn't converged in angle. With 48 and 96
  directions, the coupon center is 752 °C, not 778 °C, the heater 139 W, and the preheater-off C2H2 21 ppm, not 29.
  But the two-way run with exact view factors puts the coupon only about 5 K below the 24-direction value, so the
  coupon-center error is between about 5 and 25 K. The glass is about 23 K low and the heater about 7 % low.
- **Ph5 (overstated).** `design/growth/analysis/cooling.py:28` labels 120.6 W "run 1 (750 °C set point)", but it is
  the 950 °C set-point power. Its rescaling happens to land on run 1's own 191 W for a 950 °C substrate, so the heater
  number isn't doubled in effect. What is wrong is "into the water" (script.md:65): the model sends 66 to 78 W into the
  coil at the 950 °C set point, about 100 to 130 W at a 950 °C substrate, not 235 W. The 235 W is a conservative
  design load, and the 400 W chiller check stands.
- **Ph6.** `design/safety/safety_calcs.py:245-251` divides the cylinder's NTP volume by the room's actual volume. At
  86 kPa the room O2 is 18.28 %, not 18.65 % (script.md:117). Both are below OSHA's 19.5 %, so the O2 monitor is
  still required; no margin flips.
- **Ph7 (overstated).** The viewport's 7.9 MPa is the 15-minute value. The glass ΔT levels off near 44 K after about
  25 minutes, so the settled stress is 8.3 to 8.4 MPa (script.md:158); sapphire is still needed.
- **Ph8 (already documented).** Residence times are computed at 1 atm. At 86 to 88 kPa they are 0.75 s, not 0.88;
  3.6 s, not 4.2; and 1.38 s, not 1.63 (REQ-302's 1 s is still met). But 1 atm is the stated basis, matching REQ-306's
  760 Torr default, and the xcheck README (item 6) and `overview.md:288-289` already flag the conflict.
- **Ph9 (overstated as first stated).** The v3 and v4 narration say the forest model, fitted only to Lu 2012's
  compression test, predicts their flat-punch test: "within a few percent" (`media/narrated/2026-12-12-v3/script.md:101`)
  and "0.58 megapascals, inside the 0.50 to 0.60" (`2026-12-13-v4/script.md:156`).
  - The 0.58 is the model's punch pressure at depth d/2a = 0.10 (`simulation/forest-mechanics/out/indentation/lu2012.json`,
    case G x1), on its rising curve. Lu's curve there reads about 0.36 MPa (the repo's reading of Lu's Fig. 2,
    `simulation/forest-mechanics/literature/pi-fulltext-notes.md:40-44`). The model reaches 0.55 MPa by d/2a 0.09; Lu's
    plateau starts at 0.18 to 0.20.
  - At Lu's plateau depths, the G x1 cases give 0.57 to 0.62 MPa, 4 to 12 % above Lu's 0.55, and the value isn't yet
    steady under mesh refinement or slower loading. So the narration's match depends on the depth chosen; the
    figure (`media/figures-v3/figs/indent_lu2012.py`) draws Lu's band at every depth, including 0.10.
  - I first put the model 10 to 19 % high, from the case script's own window (0.15 to 0.30: plateau 0.607, P_m 0.666,
    P_m / sigma_y 1.41 against Lu's 1.15). The second agent showed that past d/2a 0.26 the G x1 run oscillates by up to
    0.09 MPa between samples, unflagged (the case reads "stable to full depth"), and that this tail drives P_m and the
    ratio. Over 0.15 to 0.26 they are 0.608 and 1.29.
  - What it touches: the v3 and v4 narration and figure. The 1.41 is the upper constraint factor in the forest sizing
    (`simulation/forest-mechanics/cases/sizing.py:40`, `requirements/requirements.yaml:1084-1085`,
    `docs/overview.md:457-458`: 18 of 22 forests covered at 1.41, 20 at 1.15). It is the conservative end, so the
    coverage is if anything understated. The v3 README (line 119) calls Lu's 0.56 the plateau; it is P_m.
  - Evidence: [`scripts/physics/ph9_lu2012.py`](scripts/physics/ph9_lu2012.py) reads the committed curves
    ([`out/physics_ph9_lu2012.txt`](out/physics_ph9_lu2012.txt)); [`ph9_lu_rerun.py`](scripts/physics/ph9_lu_rerun.py)
    reruns the solver's G x1 case on this runner and gets the committed numbers exactly
    ([`out/physics_ph9_lu_rerun.txt`](out/physics_ph9_lu_rerun.txt)).
- Scripts: [`scripts/physics/`](scripts/physics/) and [`scripts/physics/reader2/`](scripts/physics/reader2/).

### Smaller findings (confirmed)

- **L-C.** `econ.run_cost` counts the conventional lab's core-facility fees twice: in the time cost (`econ.py:823`,
  fees at 1112-1117) and in `measurement()` (858). That is +21.8 % at `final` and +13.9 % at `indent` for the
  conventional lab (second agent; my +18.0 % mixed the two), and nothing for the autonomous one. It touches ECON.md's
  API example; only `twin/tests/test_econ.py` calls it. The same function's default run length for the conventional
  lab (68 min, the autonomous run's, not 120) errs the other way.
- **L-E.** The BOM's consumables module is capitalized and also charged as supplies, per-task parts and spares: 0.42 %
  of the steady year.
- **L-F.** Planned non-blocking tasks MT-38/39/56/57 book no part, and F15 books none: about $490 a year.
- **L-G.** `Ledger.window` (`facility.py:215`) sums whole days: 8 or 9 extra runs in a 2-year window.
- **L-H.** Aborted runs draw their full gas from the simulated cylinder but book only what they used, about $80 a
  year. The second agent: the cost is right (the used fraction is the real draw); the simulated cylinder is
  over-drawn.
- **L-I.** `supply.py:288-289` says lead times are drawn up front; they come from one sequential generator (340).
- **T3.** `TRUTH.md:64`'s "fast-flow corner" is wrong. The best flow is 200 sccm in 5 seeds and 2000 in 1; with flow
  fixed at 2000 sccm the best height is a median 87 % of the maximum.
- **T5 to T8.**
  - T5: cyclic retention is 0.718929 for every recipe.
  - T6: `final` leaks `terminated` (overstated: no simulation calls that path, only a test; on the path used,
    `sigma["t_term_min"]` survives and no policy reads it).
  - T7: the stand-in's modulus docstring says ρ^2.8 and 14 MPa; the code has 2.4 and 20 MPa (overstated: the code's
    20 MPa at alignment 0.6 is about 14 MPa at 0.5, so only the exponent differs).
  - T8: reported σ adds the camera edge term linearly.
- **T9 (suspected).** Partial pressures assume sea level; BYU is at 85.6 kPa.
- **E.** Log EI is `log(sd (z Φ(z) + φ(z)))` with `torch.special.ndtr` (`acqopt.py:539-541`; float32 in
  `engine.py:481-483`).
  - Below z of about -8 the value drifts from BoTorch's (-50.92 vs -55.55 at z = -10) and the gradient vanishes. In
    float32 it is -inf at z = -5.
  - At the starts of stand-in decisions, z ≥ 0 ([`out/ei_tail_starts.txt`](out/ei_tail_starts.txt)), so picks are
    barely affected.
  - Patch [`log-ei-botorch-helper.patch`](patches/log-ei-botorch-helper.patch) (a proposal).
- **G.** `campaign.py:188` reads `yH[3::4]`, but `Dataset.add` drops readings before 1 minute, so the stride drifts off
  each stripe's last reading: 0.278 vs 0.289 on 98 Sobol runs. Only a bench-row field; no report reads it. The patch
  [`campaign-share-forest.patch`](patches/campaign-share-forest.patch) isn't applied, because it would change row
  hashes the ORC GP check compares.
- **D.** `engine.fit_hypers` swallows a failed fit (157-160) and leaves no record in any row (0 of 30 test fits
  failed). Patch [`engine-record-failed-fits.patch`](patches/engine-record-failed-fits.patch).
- **F.** Noisy EI sizes its draws `3 + nb` (`acqopt.py:503`), so a one-stripe lab crashes. Latent. Patch
  [`acqopt-nei-stripe-count.patch`](patches/acqopt-nei-stripe-count.patch).
- **K.** `surrogates.ExactGP.lengthscales()` (360-361) reads `.base_kernel`, which BoTorch 0.18.1's default covariance
  lacks. Nothing calls it. Patch [`surrogates-exactgp-lengthscales.patch`](patches/surrogates-exactgp-lengthscales.patch).
- **H.** The engine's docstrings call the sparse GP "FITC-style"; it is DTC (projected process).

## 5. Patches and tests

Every patch applies to `c0fa957` with `git apply` from the repo root. Each has a header with the finding, what it
changes, and which rows it would change.

| Patch | Finding | Changes published rows? |
|---|---|---|
| `engine-cold-refit-after-collapse.patch` | Q | No stand-in row; the 1-year ORC rows at seeds 4 and 8 (best tested by day 182.6: 0.337 → 0.413 and 0.296 → 0.420; seed 8's year end 0.750 → 0.613) and any twin sparse row at a collapsed seed; DEC-629's seed-2 rows (one cold refit at 123 readings; the fix's lead +7.2 → +15.1 points); not its seed-0 rows through 450 runs |
| `policies-sparse-pending.patch` | O2 | Every twin sparse row in the facility. DEC-629's four rows move by 5 to 15 points; the fix's lead goes from +8.4 and +7.2 to +9.9 and −2.4 points (`out/o2_dec629.txt`) |
| `policies-sparse-qnipv-scale.patch` | O1 | Twin sparse rows past about 1,000 runs in the qNIPV phase |
| `standin-branch-by-day.patch` | B | None (published rows are replayed) |
| `engine-leadersweep-measured-center.patch` | J | `sweep_m`, `s30_sweep_m` rows; not leader mode |
| `acqopt-nei-log-space.patch` | N2 | `nei` rows where a start sat on the floor |
| `acqopt-nei-stripe-count.patch` | F | None |
| `log-ei-botorch-helper.patch` | E (proposal) | Possibly EI picks deep in the tail |
| `engine-record-failed-fits.patch` | D | None (adds a record) |
| `campaign-share-forest.patch` | G | The `share_runs_forest` field of new bench rows |
| `surrogates-exactgp-lengthscales.patch` | K | None |
| `conventional-sweep-by-tag.patch` | W | Every twin `conventional+conventional` row (decade and one-year) |

- Tests: `python -m pytest twin/tests/test_audit_2026_12_31.py twin/tests/test_campaign_diagnostics.py -q` gives
  16 xfailed at `c0fa957`.
- With the five new patches applied together (Q, O1, O2, N2, W), their six tests pass with `--runxfail`; the three
  `policies.py` patches apply one after the other.

### Where a library built-in would be safer

| Our code | Built-in | Why |
|---|---|---|
| `fit_hypers` passes a bare `ScaleKernel(MaternKernel)`, with no lengthscale or outputscale prior (`engine.py:147-149`) | The dimension-scaled LogNormal lengthscale prior of `SingleTaskGP`'s default covariance (BoTorch 0.18.1: RBF, loc sqrt(2) + ln(d)/2, scale sqrt(3)), put on the Matern kernel | Without a prior, two runs can drive lengthscales to 1e-4: the root of Q. With it, seed 1's fits are sound from the first (`q_prior.py`). The floor and the cold refit treat the symptom. |
| `except Exception: pass` around `fit_gpytorch_mll` (`engine.py:157-160`) | `fit_gpytorch_mll`'s own retries and rollback | They already handle optimizer warnings; swallowing the final error hides a failed fit (D). |
| Log EI as `log(sd (z Phi(z) + phi(z)))` (`acqopt.py:539-541`, `engine.py:481-483`) | `botorch.acquisition.analytic.log_ei` | Accurate and differentiable in the far tail (E). |
| Noisy EI's softplus in linear space (`acqopt.py:569-572`) | `botorch.utils.safe_math.log_softplus` and `logmeanexp`, as in `qLogNoisyExpectedImprovement` | No flat floor (N2). |
| `SparseArm` ignores pending runs (`policies.py:1554-1570`) | `X_pending` in BoTorch's acquisitions (the exact-GP `GPArm` passes it) | The sparse path has no equivalent; `SparseRun.add` is the analog, and the O2 patch uses it. |

Our own sparse GP, qNIPV, greedy conditioning and repulsion checked out (section 6) and have no BoTorch equivalent at
this speed (local penalization isn't in BoTorch), so they can stay.

No code under `twin/` or `simulation/campaign/` is changed in this PR. Every change there alters the code tree that
plans and checkpoints are tied to (`twin/repro.py:291-299`), and ORC rows and the issue-72 run depend on it.

## 6. Checked and found correct

So nobody has to repeat these:

- **The sparse GP's scores equal BoTorch's on a problem where the answer is known** (`scripts/acq_check.py`). With
  every point in the inducing set, the model is the exact GP:
  - posterior mean and variance to 1e-11;
  - qNIPV to 1e-12 against `qNegIntegratedPosteriorVariance`;
  - greedy conditioning against BoTorch's joint value;
  - log EI, UCB (beta 4) and noisy log EI against BoTorch;
  - autograd gradients of all five scores against central differences to 1e-9;
  - the torch stripe maps to 3e-16.
- **The engine's sparse GP is textbook DTC** to 5e-8 in the mean (`scripts/dtc_fitc.py`).
- **Repulsion does what its docstring says** ([`scripts/repel_check.py`](scripts/repel_check.py),
  [`out/repel_check.txt`](out/repel_check.txt)). The penalty equals the sum over earlier picks of
  log(1 - exp(-d^2 / 2r^2)) to 4e-16, and its gradient matches central differences to 4e-9. With r = 0.1, a greedy
  batch of four log-EI picks stays apart (smallest distance 0.56), where without it two of the four coincide. Its
  penalizer is a fixed-radius Gaussian hole, not Gonzalez et al.'s Lipschitz-based one, whose reach shrinks around a
  pick the model already knows is poor: a method choice, stated in the docstring.
- **Output and input scaling.** Heights enter as ln(H + 1), `fit_hypers` standardizes them for the fit and returns the
  hyperparameters in the original units, and log EI's incumbent is the best posterior mean at the tested stripes, on
  the same scale as the scores.
- **qNIPV's greedy update without the leftover in K_c** is the right DTC update, since the training model is
  y = φᵀw + ε.
- **The twin's exact-GP path equals BoTorch's** (`scripts/exact_path.py`): `Table`, `cached_gp`, qLogNEI, qUCB,
  `ExactIPV` and `greedy_ipv` to 1e-13 or better. Its qNIPV search moves at 4,017 readings
  (`scripts/exact_qnipv_scale.py`).
- **Float32 list scores pick what float64 picks** (16 of 16 at 3,003 and 25,008 readings).
- **Seeds (`twin/seeding.py`).** Every stream is `default_rng([master, stream id])`, independent of the arm, so arms
  with the same seed share the facility, failure and truth streams (common random numbers, as documented). Named
  seeds come from sha256, not Python's salted `hash()`, and each fit's torch seed is drawn in order inside
  `fork_rng`, so a fit never moves the global generator.
- **BoTorch's fit fallback** accepts a maxiter stop, retries other optimizer warnings with `sample_all_priors`, and
  rolls back to the starting state before raising.
- **The stand-in comparison.**
  - No policy reads the true heights: truth is used only to score (`best_tested`, `recommend`, `_quality`).
  - Quality is measured before a batch's results are added (no look-ahead).
  - Every arm gets the same lab, calendar, policy, Sobol and reference seeds.
  - Random search follows the optimizer's schedule, replicates included.
  - One factor at a time and random search are scored by the same recommendation (the argmax of the posterior mean
    over tested stripes) as the optimizer: a design choice, stated here.
  - One factor at a time has no head start: its baseline grows 3.0 % of the maximum.
  - The largest recommended share in the 85 rows is 0.983, and the largest tested 0.994.
- **The published stall tables reproduce from the committed rows** (`scripts/recompute_tables.py`): medians, shares
  within 5 %, paired means and intervals.
- **Truth.**
  - The twin's true maxima are global at all 16 seeds (60 L-BFGS-B starts plus differential evolution); so are the
    stand-in's 2,531.5 µm and the furnace's 418.8 µm.
  - Every scorer evaluates in-box recipes (share ≤ 1, worst +4e-6).
  - Units and Arrhenius signs are right, the closed forms check, the field SDs match their docs, and noise is drawn
    per reading, run and stripe as documented.
  - `twin/tests/test_truth.py` passes (25).
- **Lab and costs.**
  - Autonomous run cost × runs equals the steady year to -0.02 %.
  - Per-coupon costs and capital ($67,877) reproduce, and stock never goes negative (16 seeds × 5 years).
  - The cycle time is 65.28 min against the operations model's 65.29.
  - The random streams are independent per mode and cell.
  - `report/compare.py` `_econ_c3` (lines 380-401) scales the conventional lab's by-hand tests with runs rather than
    tested forests, but the published rows test a share of their runs (0.49) close to the default activity's
    (0.485). The labor moves by 1 to 4.5 hours a year, under 0.7 % of it
    ([`scripts/lab/econ_c3_test_labor.py`](scripts/lab/econ_c3_test_labor.py),
    [`out/lab_econ_c3_test_labor.txt`](out/lab_econ_c3_test_labor.txt)). It would matter for a row that tests a
    very different share, such as one with the weekly indenter cap binding.
- **Records.**
  - A resumed twin row equals the uninterrupted one (`proposed+qnipv~recipe-w24`, stopped at calls 60, 140 and 200;
    row hash `079a544a` matches).
  - Checkpoints are atomic, sha256-checked, and refuse other code, plans, CPUs or environments.
  - The branched replay is exact on the same CPU (33 of 33 points), and `default` equals plain `auto`.
  - The published stall rows' options match `VARIANTS`, and the screen and confirmation folders share no arm and seed.
  - Published twin rows rerun exactly on this runner under the portable pin, as DEC-629 assumes: the seed-0 fix row
    field by field ([`out/o2_dec629.txt`](out/o2_dec629.txt)), and ORC's seed-4 and seed-8 tier-2 rows (made at
    `5efdedb`) to mid-year ([`out/q_rows_s4_s8.txt`](out/q_rows_s4_s8.txt)). So the patch reruns above are exact pairs.
- **Control.**
  - The exhaustive interlock-chain check (65,536 cases) holds, and no software path arms the chain.
  - All 25 faults end in STOPPED with heat and gas off.
  - Flammable gas flows only in reduce and grow, and purge-before-flammable and furnace-in-band are checked at the
    recipe and at runtime.
  - Agents can't acknowledge faults, and steering refuses out-of-range and NaN values.
- **Physics.** The quartz stress (2.09 vs 6.8 MPa), gate-valve torque, coupon temperatures, the 65.3-minute cycle,
  C2H2 29/576 ppm, option C's 455.6 to 951.7 ppm, run 1's energy balance (0.2 W), REQ-306's leak rate and the bellows
  77 N all check.

## 7. Not reached

- **Optimizer.**
  - UCB and qNIPV-cost picks were checked only against BoTorch's values, not in campaigns.
  - `twin/seeding.py` was read (section 6) but its seed designs (`designs`, `imse_picks`) weren't tested.
  - The engine's scaling of log EI by the list's largest |value| is harmless at today's floor; not studied further.
- **Twin.**
  - O2's and Q's effects were measured on DEC-629's two seeds (each patch and both together) and Q's on the two
    published rows it reaches, not on the plan's 16 seeds or on the published 10-year grid.
  - Q at 10 years without the window wasn't checked. The published `-w24` rows were checked only to 450 runs at
    seeds 0, 1, 2, 4, 8, 14 and 15 (the rows don't record their hyperparameters).
- **Truth.** `calibrate_truth.py` stage B, literature constants against their papers, campaign reruns for T1 and T2,
  and the figure scripts.
- **Lab.** `twin/sizing.py` (skimmed), `battery.py`, `records.py`, the econ sensitivity and discounted capital.
- **Records.** A UCB resume test (too slow), 10-year horizons, `twin_slices.sbatch`, `brief.py`, `split_plan.py`,
  `engine_plan.py` and `fix_plan.py` in depth.
- **Control.** Visualization, `analysis.py` and `raman.py` numerics, `dataio`, CI.
- **Physics.** Forest mechanics beyond the Lu 2012 check (Ph9), structural run 4, the option B window, chemistry at
  86 kPa.

## 8. How to rerun

```bash
export OMP_NUM_THREADS=1 PYTHONPYCACHEPREFIX=/tmp/pyc
python -m pytest twin/tests/test_audit_2026_12_31.py twin/tests/test_campaign_diagnostics.py -q   # 16 xfailed
cd docs/audits/code-2026-12-31/scripts
python q_collapse.py                      # finding Q, about 1 min
python twin_first_fit.py 450 0 1 2 3      # finding Q across seeds, 1 to 5 min a seed
python twin_repeats.py sparse_hybrid~s30sweeprp 0 0.42 /tmp/s0.json && python twin_repeats_summary.py /tmp/s0.json   # O2
python qnipv_scale.py                     # O1
python nei_flat.py                        # N2
python lab/conv_policy.py                 # L-A
python comparison/q4_twin_conventional.py 0 auto   # W, about 10 s
python o2_dec629.py                       # O2 on DEC-629's rows (reads out/o2_rows/)
python q_rows_s4_s8.py                    # Q on the published seed-4 and seed-8 rows (reads out/q_rows/)
python physics/ph9_lu2012.py              # Ph9, from the committed curves
```

The rows in `out/o2_rows/` and `out/q_rows/` come from the stall study's own rerun script, in a worktree at c0fa957
with the O2 (or Q) patch applied, 35 to 40 minutes a one-year row with four at once:

```bash
git worktree add --detach /tmp/wto2 c0fa957 && cd /tmp/wto2
git apply "$OLDPWD/docs/audits/code-2026-12-31/patches/policies-sparse-pending.patch"
PYTHONHASHSEED=0 python twin/report/stall/rerun_twin.py "proposed+sparse_hybrid~s30sweeprp" 0 --out fix_s0.json
PYTHONHASHSEED=0 python twin/report/stall/rerun_twin.py "proposed+sparse_hybrid" 0 --out base_s0.json   # and seed 2
```

Each script's docstring says what it shows and how long it takes. The twin scripts (`twin_*.py`) run without the
portable pin by default, as the committed outputs did; `AUDIT_PIN=1` applies `twin.repro.apply()`, as the bench and ORC
rows do. The second agent reproduced Q under the pin at seeds 1, 4 and 8, with different lengthscales (at seed 1 the
first fit failed to factorize and the 0.01 floor refit, still flat). The control demos copy `control/` to
`$AUDIT_SCRATCH` (default `/tmp/audit-control`) before running.
