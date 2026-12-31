# How the growth cell chooses its final recipe, and what a better rule gains (issue 72, 2026-12-31)

Simulated and preliminary. These are child 6's stand-in labs (`twin/report/standin.py`) on PR 70's virtual lab
(`simulation/campaign/virtual_lab.py`), with the campaign engine's sparse GP (`simulation/campaign/engine.py`), and
the stall study's fixes ([`out_stall/README.md`](../out_stall/README.md), PR 115). With the three fixes
(`s30_sweep_rp`), the best recipe the cell tested in year one reached a 95.1 % median on seeds 4 to 15 (7 of 12
within 5 % of the tallest possible forest), but the recipe it recommended reached 87.1 % (0 of 12), and one factor at
a time reached 86.3 % (1 of 12). This study asks why, and which rule for the final pick does better.

## In short

**Does the new rule beat one factor at a time? No.** The rule chosen on seeds 0 to 3 spends 1 run in 8 repeating the
6 leading recipes (top-two allocation) and recommends the recipe with the highest corrected mean − 1 sd, with the
one-factor sweep following that pick. On seeds 4 to 15 at year one it recommends 85.9 % (median, 1 of 12 seeds within
5 %), against 86.3 % for one factor at a time (paired −0.8 points, 95 % interval −4.5 to +2.9) and 87.1 % for the
fix as kept (−1.0, −4.4 to +2.3). On 8 fresh seeds (16 to 23, every arm run on this runner from day 0) it does a little better, 88.2 % against
86.8 % (+1.1, −3.9 to +5.7) and 86.4 % for the fix (+1.1, −2.1 to +4.3), well inside the noise; over all 20
confirmation seeds it ties one factor at a time (−0.0 points, −3.0 to +2.9; 11 seeds better, 9 worse) and the fix
(−0.2, −2.5 to +2.2).

**How much of the gap is left: all of it.** Over the 20 confirmation seeds the best recipe the cell tested with the
rule reached 95.9 % (median, 11 of 20 within 5 %), 8.2 points above the one it recommends, and against the fix as
kept the rule gains −0.2 points (−2.5 to +2.2). No rule tried closes any of the gap: not the 14 that spend no runs,
not the five that spend runs. A rule that knew each tested recipe's average reading could close almost all of it
(the noise floor is 0.2 points on average), but getting there takes 7 to 35 repeats of the right recipe on most
seeds, and nothing points the repeats at the right recipe.

**What would.** The recipes that would close the gap sit at the preheat cliff, which the sparse GP rounds off, so
both the search and any repeats it asks for go to the plateau. The next thing to change is the model, not the
recommendation rule: something that can represent the cliff in preheat (a warped preheat input, more inducing points
along the cliff, or a kernel whose length scale can change across it). A first offline look agrees: refitting the
year-end model with 1,024 inducing points instead of 384 moves the pick by +0.4 points on average and still ranks the
cliff recipe around 3,500th, and fitting it on the tallest readings does worse. A model that can bend sharply in
preheat wasn't tried.

**Why the better recipe isn't chosen.** On every seed, the best recipe a rule could find from measurements alone was
read **once**, and that one reading doesn't stand out: it is within 2 standard deviations of the recommended
recipe's readings on all 16 seeds. Telling the two apart takes 7 to 35 repeats of each on 11 seeds and 94 to 1,281 on
the other 5. Measurement noise by itself costs little: if every tested recipe were read many times, the best of them
would reach 94.7 % (median, 7 of 16 within 5 %), against 95.0 % (8 of 16) for the best recipe tested. The sparse GP is
why nothing asks for those repeats. On 14 of 16 seeds that recipe has a preheat of 805 to 860 °C, on the narrow peak
just below the temperature where growth collapses (the height halves 63 to 146 °C hotter). The model
rounds that cliff off and predicts 0.26 to 1.53 ln units too low there on 13 of 16 seeds (seed 9: 490 µm where
readings would average 2,300 µm), so it ranks these recipes 879th to 7,654th of about 8,000 on 15 of 16 seeds.

**Rules that spend no runs don't help.** Replayed on the kept logs of all 16 seeds through the year, no rule beats
the default, the highest sparse-GP mean (86.8 % median, 1 of 16 within 5 %). The lower bound, mean − 1 sd, ties it
(−0.5 points, 95 % interval −1.4 to +0.3) and changes its pick 2 times in the last quarter of the year instead of 7.
Rules that trust each recipe's own readings more do worse (−0.3 to −4.3 points), because one reading is mostly noise.
The local exact GP lost seed 0's peak because almost none of the readings it fits are near the peak, and the sticky
version keeps the old pick as a candidate, not as the answer.

**Rules that spend runs don't help the cell either.** Five versions were screened on seeds 0 to 3 against this
runner's rerun of the fix as kept: top-two with pooled noise +1.5 points, knowledge gradient +1.5, top-two with the
model's noise +1.0, a 16-recipe pool −0.6, and watching the two tallest new sweep readings −1.5. On seeds 4 to
15 the chosen one loses 1.0 point against the fix, on the fresh seeds it gains 1.1, and over all 20 it ties (above). It reads the recommended recipe 3 to 18 times on 13 of 16
seeds, but the leaders it repeats come from the sparse GP, and the best recipe a rule could find was still read once
on 14 of 16. Replayed on its own logs, even the plain highest sparse-GP mean would have picked 86.9 % (its own rule:
85.9 %). The same rule does help the other two searches, which test fewer recipes or have a weaker default pick: on seeds
4 to 15 one factor at a time gains 1.2 points (+0.2 to +2.1, 9 seeds better, 3 worse; over all 20 seeds +1.2, −0.6 to
+3.1), and random search 12.6 points (+5.6 to +19.5). Neither comes near the cell's best recipe tested. With the rule the cell's pick changes 5.5 times in the
last quarter of the year on seeds 4 to 15 (median; that quarter holds 9 decisions, median) and 3 times on the fresh
seeds, against 7 for the fix on both.

**On child 2's truth** (seeds 0 and 2, a year) **there's no gain either.** The rule's own pick reaches 63.0 % and
70.8 % of the tallest forest, the same recipe as the highest sparse-GP mean on seed 0 and 0.5 points below it on seed
2. The data it collects give the twin bench's own pick 66.0 % and 71.0 %, against 63.5 % and 74.6 % for the fix
alone. Two things had to be fixed first: the twin port never matched a repeat to its leader (the twin learns each
run's film as measured), and the bench never scored a policy's own pick, only an exact GP it refits on each arm's
data. These twin rows ran with two bugs the code audit found later (section 6: the twin's sparse arm ignores the
runs still in flight, and on seed 2 a collapsed fit stays flat), so all six change once its patches are in; treat
them as provisional until they're rerun.

**ORC: the plan is not re-cut.** The code audit merged from main found that
[`twin/orc/STALL_PLAN.md`](../../orc/STALL_PLAN.md) isn't safe to run as written, and there wasn't time to apply its
fixes and rerun the rows they change. So the plan files are main's again and nothing was submitted. Section 6 gives
what the re-cut should run (the rule for ten years on 16 seeds beside the fix as kept, the unchanged cell, and one
factor at a time and random search with the rule, plus the rule and the fix alone on child 2's truth: 131 m12
core-hours as estimated at `c042be3`), my review of the audit's two patches (I agree with both), the plan's own
findings, now fixed in its generator (R4, R5, R6, R8, the R2 wording and B's docstring; B and J by dropping their
arms), and the four steps left before the plan can be re-cut.

![The gap per seed](fig/gap.png)

## 1. Why the better recipe isn't chosen

**Sources.** The kept `s30_sweep_rp` rows (`twin/report/out_stall/rows/{screen,confirm}/`) and their decision logs
(pre-release `stall-decision-logs-2026-12-31`), which keep the sparse GP every 10 decisions but not the readings or
the model at each decision. So each row was rebuilt on this runner with the readings and the model's mean and
variance at every decision (a full data log, `recrules.FullLog`). The rebuild replays the first 30 operating days from
the unchanged cell's log, as the kept rows did, and then runs the fix with a "shadow" model synced to each kept GP
snapshot (`recrules.Shadow`), so that the same picks follow despite float32 near-ties that differ between CPUs.
[`rebuild.md`](rebuild.md) compares each rebuilt row with the kept one. On 14 seeds the best recipe tested matches at
every decision and the recommendation matches apart from near-ties (at most 1 point of 117 to 123 differs, except
seed 12, 10 points, largest 0.53 points). Seeds 11 and 15 parted from the kept rows at decisions 99 and 87, when the
inducing points moved; from there each continued on its own model and picks, so their logs describe a run like the
kept one, not the same run.

**The ceiling for any rule.** "Best recipe tested" uses the true height, which a real lab never sees. A rule sees
readings: each is the true height through the lab's input scatter and camera noise (`virtual_lab.Lab.run`). The
ceiling is the tested recipe with the highest *expected* reading (Monte Carlo, 400 draws through the same noise,
`rec/diagnose.py`): what a rule would pick if every tested recipe had been read infinitely often. The difference
between the best recipe tested and the ceiling is the noise floor, out of reach of any rule. The rest, the ceiling
minus the recommended recipe, a rule could close in principle.

| Seed | Best tested | Ceiling (infinite repeats) | Recommended | Gap: noise floor + a rule's part, points | Ceiling recipe: readings, model mean minus expected reading, rank by model mean | Recommended: readings | Readings apart (z) | Repeats of each to tell them apart |
|---|---|---|---|---|---|---|---|---|
| 0 | 99.4 % | 98.4 % | 98.3 % | 0.9 + 0.2 | 2,678 µm, -0.03, 6 of 8,713 | 2,220, 2,389 µm | +0.6 | 224 |
| 1 | 89.1 % | 88.3 % | 84.0 % | 0.9 + 4.2 | 2,238 µm, -0.33, 5,060 of 8,417 | 1,785 µm | +0.6 | 21 |
| 2 | 96.5 % | 96.5 % | 86.8 % | 0.0 + 9.7 | 2,461 µm, -0.57, 5,616 of 8,393 | 1,968 µm | +0.8 | 11 |
| 3 | 94.9 % | 94.9 % | 86.9 % | 0.0 + 8.1 | 1,987 µm, -0.36, 5,933 of 9,024 | 2,149 µm | -0.3 | 22 |
| 4 | 96.0 % | 96.0 % | 85.6 % | 0.0 + 10.4 | 1,999 µm, -0.26, 2,440 of 8,099 | 2,970 µm | -1.2 | 8 |
| 5 | 89.6 % | 89.6 % | 88.3 % | 0.0 + 1.3 | 2,137 µm, -0.67, 5,441 of 7,749 | 1,795 µm | +0.6 | 1281 |
| 6 | 95.2 % | 95.2 % | 87.9 % | 0.0 + 7.3 | 2,258 µm, -0.37, 5,438 of 8,430 | 2,593 µm | -0.5 | 15 |
| 7 | 83.0 % | 81.8 % | 80.4 % | 1.2 + 1.4 | 1,859 µm, -0.12, 879 of 7,774 | 1,686 µm | +0.3 | 213 |
| 8 | 98.2 % | 98.2 % | 86.1 % | 0.0 + 12.1 | 2,565 µm, -0.34, 5,042 of 9,073 | 2,630, 2,030, 3,107 µm | +0.0 | 7 |
| 9 | 94.4 % | 94.4 % | 87.2 % | 0.0 + 7.2 | 1,597 µm, -1.53, 7,125 of 8,396 | 2,436 µm | -1.4 | 32 |
| 10 | 97.5 % | 97.5 % | 85.7 % | 0.0 + 11.8 | 2,482 µm, -0.65, 5,195 of 7,443 | 1,627 µm | +1.7 | 9 |
| 11 | 92.4 % | 92.4 % | 87.9 % | 0.0 + 4.5 | 2,735 µm, -0.75, 6,048 of 7,787 | 1,955 µm | +1.1 | 94 |
| 12 | 96.9 % | 96.9 % | 87.7 % | 0.0 + 9.2 | 2,638 µm, -0.80, 6,169 of 8,030 | 2,160 µm | +0.8 | 12 |
| 13 | 95.0 % | 94.5 % | 87.0 % | 0.5 + 7.5 | 2,140 µm, -0.27, 3,325 of 8,368 | 2,022 µm | +0.2 | 14 |
| 14 | 91.5 % | 91.5 % | 86.1 % | 0.0 + 5.4 | 2,454 µm, -0.91, 7,654 of 9,076 | 2,203 µm | +0.4 | 35 |
| 15 | 90.2 % | 90.2 % | 86.0 % | 0.0 + 4.2 | 2,545 µm, -0.13, 1,756 of 8,696 | 2,438 µm | +0.1 | 94 |

Over the 16 seeds the gap is 7.3 points (median; mean 6.7), of which the noise floor is 0.0 (median; mean 0.2).
Every ceiling recipe was read once, 98 to 99 % of the 7,400 to 9,100 tested recipes were read once, and the
recommended recipe itself was read once on 14 of 16 seeds. A reading's standard deviation near the peak is 0.11 to
0.13 ln units (about 12 %); the sparse GP's own noise estimate is 0.12 to 0.24. On the scale of the gap (the ceiling recipe's expected
reading is 0.01 to 0.13 ln above the recommended one's), one reading of each can't separate them (z from −1.4 to +1.7),
and repeats are what's missing. They are missing because the sparse GP ranks the ceiling recipe low: its mean there
is 0.03 to 1.53 ln below the expected reading, against 0.00 to 0.08 *above* it at the recommended recipe, so neither
the recommendation nor anything that allocates repeats by the model goes there. Ranked by its own single reading, the
ceiling recipe is 36th to 4,643rd (median 466th), so allocating repeats by readings alone would need hundreds of
candidates.

![The cliff the model rounds off](fig/slice.png)

**Where those recipes are.** On 14 of 16 seeds the ceiling recipe has a preheat of 805 to 860 °C (unit value 0.80 to
0.86; most are the sweep's 0.80 level), and raising the preheat a further 63 to 146 °C halves the height. On seeds 1
and 7 the nearest cliff is in water instead. The sparse GP, with 384 inducing points and one length scale per input,
rounds the cliff off, which pulls its mean down for several hundred degrees below it (the figure: seed 9, along the
preheat through its best recipe, every other input fixed). This is the narrow peak of the stall study ("preheat must
be 815 to 910 °C"), seen now from the recipes the fixed search does test. 15 of the 16 ceiling recipes came from the
one-factor sweep, 1 (seed 7) from EI.

**The same on the fresh seeds** (16 to 23, `rec/diagnose.py` and `rec/cliff.py` on their full logs:
[`diagnosis_fresh_s30_sweep_rp.json`](diagnosis_fresh_s30_sweep_rp.json),
[`cliff_fresh_s30_sweep_rp.json`](cliff_fresh_s30_sweep_rp.json) and the same for `rp_c8_top2`). With the fix, the
ceiling reaches 96.3 % (median, 6 of 8 within 5 %) and the noise floor is 0.2 points (median). The ceiling recipe was
read once on all 8 seeds, the model is 0.02 to 0.92 ln too low there (0.49 or more on 5), it ranks that recipe 104th
to 7,480th, and on 7 of 8 seeds the recipe sits at a preheat of 772 to 876 °C, with the height halving 68 to 107 °C
hotter. With the rule, the confirmation runs reach it a little more often (2 to 4 readings on 4 of 8 seeds) and the
model's error there shrinks (0.06 to 0.49 ln), but it still ranks 524th to 5,423rd, at the preheat cliff on all 8
(804 to 875 °C).

**The issue's table.** Each seed that tested a recipe within 5 % of the tallest, the best such recipe beside the
recommended one (heights in µm; model mean and sd and the expected reading in ln(H + 1)):

| Seed | Recipes tested within 5 % | Best of them: true height, readings (repeats), model mean ± sd, corrected mean ± sd, expected reading | Recommended: true height, readings (repeats), model mean ± sd, expected reading |
|---|---|---|---|
| 0 | 359 | 99.4 %, 2,279 (1), 7.74 ± 0.09, 7.74 ± 0.08, 7.80 | 98.3 %, 2,220, 2,389 (2), 7.79 ± 0.05, 7.79 |
| 2 | 1 | 96.5 %, 2,461 (1), 7.22 ± 0.24, 7.57 ± 0.15, 7.79 | 86.8 %, 1,968 (1), 7.70 ± 0.10, 7.68 |
| 4 | 1 | 96.0 %, 1,999 (1), 7.52 ± 0.04, 7.53 ± 0.04, 7.78 | 85.6 %, 2,970 (1), 7.70 ± 0.03, 7.65 |
| 6 | 1 | 95.2 %, 2,258 (1), 7.39 ± 0.18, 7.54 ± 0.13, 7.77 | 87.9 %, 2,593 (1), 7.73 ± 0.11, 7.68 |
| 8 | 2 | 98.2 %, 2,565 (1), 7.46 ± 0.17, 7.60 ± 0.13, 7.79 | 86.1 %, 2,630, 2,030, 3,107 (3), 7.73 ± 0.19, 7.66 |
| 10 | 1 | 97.5 %, 2,482 (1), 7.13 ± 0.20, 7.52 ± 0.13, 7.78 | 85.7 %, 1,627 (1), 7.71 ± 0.24, 7.67 |
| 12 | 1 | 96.9 %, 2,638 (1), 6.98 ± 0.23, 7.56 ± 0.14, 7.78 | 87.7 %, 2,160 (1), 7.72 ± 0.05, 7.67 |
| 13 | 1 | 95.0 %, 2,283 (1), 7.44 ± 0.20, 7.57 ± 0.15, 7.76 | 87.0 %, 2,022 (1), 7.75 ± 0.13, 7.67 |

So the split asked for: measurement noise alone (the noise floor) costs 0.2 points on average; too few repeats is the
direct cause on all 16 seeds; and sparse-GP smoothing over the narrow peak is why the repeats never go there.

## 2. Rules that need no new runs

Each rule was replayed at every decision of each rebuilt log, through the year, from the logged model and readings
(`rec/replay.py`; the three slow rules, which refit a GP, only at the first decision, the half-year and year one,
so their changes in the last quarter aren't counted). Year one, 16 seeds:

| Rule | Recommended recipe at year one, median (IQR) | Within 5 % at year one (ever by then) | Paired change vs the default, points (95 % interval), seeds better / worse | Changes in the last quarter, median (of decisions) | Repeats behind the pick, median |
|---|---|---|---|---|---|
| highest sparse-GP mean (the default) (`mean`) | 86.8 % (85.9 to 87.7) | 1 of 16 (1) |  | 7 (9) | 1 |
| highest sparse-GP lower bound, mean - 1 sd (`lcb1`) | 86.5 % (85.4 to 87.6) | 1 of 16 (1) | -0.5 (-1.4 to +0.3), 5 / 11 | 2 (9) | 1 |
| highest sparse-GP lower bound, mean - 2 sd (`lcb2`) | 85.9 % (83.9 to 87.4) | 1 of 16 (1) | -1.2 (-2.2 to -0.2), 5 / 11 | 0.5 (9) | 1 |
| corrected mean (own repeats, model noise) (`corr`) | 83.4 % (81.0 to 85.5) | 0 of 16 (1) | -4.3 (-7.2 to -1.8), 3 / 13 | 1 (9) | 1 |
| corrected mean - 1 sd (model noise) (`corr_lcb1`) | 83.9 % (81.9 to 86.4) | 0 of 16 (1) | -3.7 (-6.7 to -1.1), 4 / 12 | 1 (9) | 1 |
| corrected mean - 2 sd (model noise) (`corr_lcb2`) | 86.0 % (85.0 to 87.3) | 0 of 16 (1) | -1.3 (-3.6 to +0.2), 5 / 10 | 2 (9) | 1 |
| corrected mean among recipes read at least twice (`corr_min2`) | 86.9 % (85.3 to 87.3) | 1 of 16 (1) | -0.6 (-1.5 to +0.1), 5 / 8 | 2 (9) | 2 |
| corrected mean among recipes read at least 3 times (`corr_min3`) | 86.8 % (85.6 to 87.2) | 1 of 16 (1) | -0.3 (-0.7 to -0.0), 5 / 8 | 2 (9) | 4 |
| tallest single reading (`meas_max`) | 86.4 % (82.3 to 87.6) | 1 of 16 (1) | -1.4 (-3.1 to -0.0), 5 / 11 | 0 (9) | 1 |
| corrected mean (pooled noise) (`corrP`) | 84.7 % (81.0 to 86.6) | 0 of 16 (1) | -3.7 (-6.4 to -1.3), 3 / 12 | 1.5 (9) | 1 |
| corrected mean - 1 sd (pooled noise) (`corrP_lcb1`) | 86.0 % (85.5 to 87.4) | 1 of 16 (1) | -0.3 (-0.6 to +0.1), 4 / 10 | 2.5 (9) | 1 |
| corrected mean - 2 sd (pooled noise) (`corrP_lcb2`) | 85.9 % (83.9 to 87.4) | 1 of 16 (1) | -1.0 (-2.0 to -0.0), 5 / 10 | 0.5 (9) | 1 |
| exact GP around each of 8 leaders, best local mean - 1 sd (`loc8`) | 85.2 % (83.2 to 86.4) | 0 of 16 (0) | -3.1 (-5.5 to -1.1), 2 / 14 | 0 (1) | 1 |
| local exact GP on the 300 readings nearest the leaders (the stall study's) (`lrec`) | 85.4 % (80.3 to 86.4) | 0 of 16 (0) | -4.0 (-6.5 to -1.7), 4 / 12 | 0 (1) | 1 |
| sparse GP refitted with 64 inducing points at the leaders (`sp_lead`) | 84.9 % (81.6 to 87.3) | 1 of 16 (1) | -2.3 (-3.9 to -0.9), 3 / 13 | 0 (1) | 1 |

The corrected mean is the model's mean updated with the recipe's own readings: mean + nλ/(σ² + nλ)·(ȳ − mean), with
variance from the sparse GP's leftover λ (the part its inducing points can't explain) and noise σ² either the model's
or pooled from recipes read more than once (`recrules.corrected`). It trusts a single reading more than the sparse GP
does, and since a single reading is mostly noise, it picks lucky readings on the plateau. Requiring 2 or 3 reads only
moves the pick to recipes that were already repeated, which are plateau recipes. The tallest single reading is worse
still.

**The local exact GP on seed 0.** The stall study's local rule (an exact GP with its own hyperparameters on the 300
readings nearest its candidates, which are the sparse GP's top 32 by mean and the recipes of the top 32 readings) held
98.5 % at most evaluations from day 168 to day 252 (71.5 % on days 181 and 187), then fell to 87.3 % on day 259 and
91.3 % from day 304. The log shows why
([`lrec_trace_s0.json`](lrec_trace_s0.json)). The best recipe tested (99.4 %, one reading, day 154) was never among its
candidates after day 154, and at most 3 % of the 300 readings it fits lie within 0.05 (unit cube, every input) of that
recipe or of its own pick. The fit is redone from scratch at every decision and its preheat length scale swings from
0.10 to 0.75 between decisions, so its ranking of the few peak recipes rests on a handful of single readings and
flips when the fit does. The sticky version adds the previous pick to the candidates but still takes the new fit's
argmax, so it flipped at the same decisions: it made the same picks at every one of the 30 evaluations.

One more try, on seeds 0 to 3 at year one only and not kept: exact GPs around the 8 or 32 recipes with the tallest
readings, instead of around the sparse GP's leaders, did worse on 3 of 4 seeds.

**A first look at the model side** (not a rule; [`model_probe.json`](model_probe.json), `rec/model_probe.py`).
Refitting the cell's sparse GP once on each kept row's year-end data, in four ways, changes little. With the default
384 inducing points the highest mean picks 86.4 % (median, 1 of 16 within 5 %) and ranks the ceiling recipe 4,934th
(median), 0.31 ln too low. With 1,024 inducing points the pick moves by +0.4 points on average (12 seeds better, 4
worse) and the ceiling recipe ranks 3,539th, 0.27 ln too low. Fitting the hyperparameters on a subset half drawn from
the tallest readings, with or without half the inducing points there, does worse (−1.0 and −1.2 points). So neither
more inducing points nor a peak-weighted fit lets this kernel represent the cliff. This refits on data the unchanged
search collected; it says how the model ranks that data, not what a campaign run with another model would find.

**On one factor at a time and random search** (the same rules replayed on their logs, 16 seeds): one factor at a time
gains nothing from any rule (none gains more than 0.1 points over its default, 86.1 %), because it reads few recipes,
many times each. Random search gains up to 6.5 points from the rules that trust readings more (its default picks 52.7 %,
its best tested is 64.4 %), still far below either. Full table: [`replay_ofat_random.md`](replay_ofat_random.md).

## 3. Rules that spend runs

A share of each batch (1 run in 8, about 320 of the 2,950 runs of a year, counted against the same yearly total) repeats one
of the leading few recipes (`recrules.confirm_picks`). The pool is the 6 recipes with the highest corrected mean +
1 sd; each confirmation run goes to one of them by top-two Thompson sampling (one draw from each leader's corrected
posterior picks the top one; with probability 1/2 that one is read again, otherwise the draws are repeated until a
different leader comes out on top and that one is read; Russo 2020) or by knowledge gradient (the expected rise of the
best corrected mean from one more reading; Frazier, Powell and Dayanik 2008). The recommendation is the highest corrected mean −
1 sd (`corr_lcb`), and the one-factor sweep follows it, so when confirmation shows a new leader, the sweep moves there.
Noise σ² is pooled from repeated recipes, or the model's own. Screened on seeds 0 to 3, a year, against this runner's
rerun of the fix as kept (the kept rows differ from it by CPU drift, so the screen pairs rows made here):

| Rule | Seed 0: recommended / best tested | Seed 1: recommended / best tested | Seed 2: recommended / best tested | Seed 3: recommended / best tested | Mean recommended | Paired change, points (seeds better / worse) | Confirmation runs, median of about 3,000 |
|---|---|---|---|---|---|---|---|
| the fix as kept (rerun on this runner) (`s30_sweep_rp`) | 88.5 / 89.5 % | 87.4 / 90.5 % | 87.0 / 90.5 % | 88.7 / 95.2 % | 87.9 % |  | 0 |
| top-two, pooled noise (`rp_c8_top2`) | 92.6 / 97.3 % | 87.7 / 93.4 % | 88.7 / 89.1 % | 88.5 / 92.8 % | 89.4 % | +1.5 (3 / 1) | 331 |
| knowledge gradient, pooled noise (`rp_c8_kg`) | 95.2 / 97.7 % | 86.6 / 93.2 % | 86.5 / 93.4 % | 89.1 / 95.6 % | 89.4 % | +1.5 (2 / 2) | 331 |
| top-two, the model's noise (`rp_c8m_top2`) | 93.3 / 98.4 % | 89.2 / 93.6 % | 85.3 / 89.3 % | 87.6 / 90.6 % | 88.9 % | +1.0 (2 / 2) | 331 |
| top-two, the model's noise, 16 recipes in the pool (`rp_c8m16_top2`) | 97.0 / 97.3 % | 85.4 / 90.4 % | 80.5 / 91.7 % | 86.1 / 95.4 % | 87.3 % | -0.6 (1 / 3) | 331 |
| top-two, the model's noise, plus the 2 tallest new sweep readings (`rp_c8mw_top2`) | 85.3 / 97.2 % | 86.1 / 89.1 % | 87.3 / 89.2 % | 86.9 / 93.6 % | 86.4 % | -1.5 (1 / 3) | 331 |

Chosen for confirmation: **top-two, pooled noise** (`rp_c8_top2`). It ties knowledge gradient on the mean, with a
better median and worst seed, and is the simpler of the two. A wider pool (16 recipes) and watching the two tallest new
sweep readings both did worse: the extra candidates are mostly lucky plateau readings, and the runs spent on them are
taken from the search. The confirmation runs work on the leaders they're given, but the leaders still come from the
sparse GP. In the screened rows the ceiling recipe was again read once on 4 of 4 seeds (ranked 152nd to 5,170th by
corrected mean), while the recommended recipe now had 3 to 7 readings.

## 4. The comparison

The chosen rule on the 12 confirmation seeds (4 to 15), a year, beside the fix as kept (the stall study's rows, with
the rebuilt rows' record of each pick for the late changes), one factor at a time and random search, each with and
without the same rule and confirmation runs. Every row except the fix as kept was made on this runner; the fix's rows
replay the same first 30 operating days from the unchanged cell's log as the rule's rows do. Seeds 4 to 15 already
confirmed the search fixes, so the rule was also run on 8 fresh seeds below.

| Arm | Seeds | Recommended recipe, median (IQR) | Within 5 % | Best recipe tested, median (within 5 %) | Paired change vs one factor at a time, points (95 % interval), seeds better / worse | Paired change vs one factor at a time with the rule and confirmation runs, points (95 % interval), seeds better / worse | Paired change vs the fix as kept, points (95 % interval), seeds better / worse | Pick changes in the last quarter, median |
|---|---|---|---|---|---|---|---|---|
| the fix as kept (`s30_sweep_rp`) | 12 | 87.1 % (86.0 to 88.0) | 0 of 12 | 95.1 % (7) | +0.3 (-2.0 to +2.5), 6 / 6 | -0.9 (-3.5 to +1.4), 6 / 6 |  | 7 |
| the fix with the rule and confirmation runs (`rp_c8_top2`) | 12 | 85.9 % (84.0 to 88.1) | 1 of 12 | 95.0 % (6) | -0.8 (-4.5 to +2.9), 6 / 6 | -1.9 (-5.5 to +1.6), 5 / 7 | -1.0 (-4.4 to +2.3), 5 / 7 | 5.5 |
| one factor at a time (`ofat`) | 12 | 86.3 % (85.1 to 87.6) | 0 of 12 | 86.6 % (1) |  | -1.2 (-2.1 to -0.2), 3 / 9 | -0.3 (-2.5 to +2.0), 6 / 6 | 3.5 |
| one factor at a time with the rule and confirmation runs (`ofat_c8_top2`) | 12 | 86.7 % (86.1 to 88.4) | 1 of 12 | 87.8 % (1) | +1.2 (+0.2 to +2.1), 9 / 3 |  | +0.9 (-1.4 to +3.5), 6 / 6 | 6 |
| random search (`random`) | 12 | 51.8 % (48.8 to 62.5) | 0 of 12 | 64.4 % (0) | -31.8 (-39.7 to -24.5), 0 / 12 | -33.0 (-40.5 to -25.8), 0 / 12 | -32.1 (-40.2 to -24.1), 0 / 12 | 1.5 |
| random search with the rule and confirmation runs (`random_c8_top2`) | 12 | 66.2 % (60.0 to 75.5) | 0 of 12 | 66.4 % (0) | -19.2 (-24.2 to -14.1), 0 / 12 | -20.4 (-25.4 to -15.2), 0 / 12 | -19.5 (-25.4 to -13.1), 0 / 12 | 0 |

![The comparison on seeds 4 to 15](fig/online.png)

With the rule, the cell spends 320 of its 2,952 runs (median) on confirmation. Its pick is read 3 to 18 times on 13 of
16 seeds, so the pick itself is now well measured; it is just not a better recipe. The rule's corrected mean − 1 sd
does worse on its own data than the plain highest mean would (85.9 % against 86.9 %, [`replay_rp_c8_top2.md`](replay_rp_c8_top2.md)),
because the highest of thousands of corrected means tends to be a recipe whose few readings came out high (the
winner's curse). The lower bounds change the pick less often (1.5 to 2 times in the last quarter) but don't raise it. One factor at a time and
random search gain from the same rule because they test a few recipes many times, where the corrected mean has real
repeats to use.

**Fresh seeds 16 to 23**, every arm run on this runner from day 0 (the first 30 operating days computed, not
replayed):

| Arm | Seeds | Recommended recipe, median (IQR) | Within 5 % | Best recipe tested, median (within 5 %) | Paired change vs one factor at a time, points (95 % interval), seeds better / worse | Paired change vs one factor at a time with the rule and confirmation runs, points (95 % interval), seeds better / worse | Paired change vs the fix as kept, points (95 % interval), seeds better / worse | Pick changes in the last quarter, median |
|---|---|---|---|---|---|---|---|---|
| the fix as kept (`s30_sweep_rp`) | 8 | 86.4 % (85.2 to 87.7) | 1 of 8 | 96.5 % (6) | -0.0 (-3.2 to +3.3), 3 / 5 | -1.2 (-4.4 to +1.7), 2 / 6 |  | 7 |
| the fix with the rule and confirmation runs (`rp_c8_top2`) | 8 | 88.2 % (86.6 to 89.6) | 1 of 8 | 96.4 % (5) | +1.1 (-3.9 to +5.7), 5 / 3 | -0.1 (-2.8 to +2.9), 5 / 3 | +1.1 (-2.1 to +4.3), 5 / 3 | 3 |
| one factor at a time (`ofat`) | 8 | 86.8 % (85.7 to 87.4) | 1 of 8 | 88.2 % (1) |  | -1.2 (-5.9 to +3.1), 3 / 5 | +0.0 (-3.3 to +3.2), 5 / 3 | 5 |
| one factor at a time with the rule and confirmation runs (`ofat_c8_top2`) | 8 | 87.3 % (86.7 to 88.8) | 1 of 8 | 88.1 % (1) | +1.2 (-3.1 to +5.9), 5 / 3 |  | +1.2 (-1.7 to +4.4), 6 / 2 | 9.5 |
| random search (`random`) | 8 | 53.2 % (43.9 to 64.1) | 0 of 8 | 67.5 % (0) | -34.1 (-44.9 to -23.4), 0 / 8 | -35.3 (-45.2 to -24.6), 0 / 8 | -34.1 (-44.9 to -22.6), 0 / 8 | 3 |
| random search with the rule and confirmation runs (`random_c8_top2`) | 8 | 68.7 % (64.1 to 70.2) | 0 of 8 | 68.7 % (0) | -19.2 (-22.9 to -15.0), 0 / 8 | -20.3 (-25.6 to -15.4), 0 / 8 | -19.1 (-23.6 to -14.3), 0 / 8 | 0.5 |

On the fresh seeds the rule comes out 1.1 points above both one factor at a time and the fix (5 seeds better, 3
worse each; both intervals span zero), it changes its pick 3 times in the last quarter against the fix's 7, and it
spends 348 of its 3,232 runs (median) on confirmation. Its best recipe tested is the fix's (96.4 % against 96.5 %,
5 and 6 of 8 within 5 %), so the gap is 8 points here too.

**Over seeds 4 to 23** (20 paired seeds): the rule recommends 87.7 % (median; 2 of 20 within 5 %), against 86.5 % for one factor at a time (paired −0.0
points, −3.0 to +2.9; 11 better, 9 worse), 86.7 % for the fix (−0.2, −2.5 to +2.2; 10 / 10) and 86.8 % for one
factor at a time with the same rule (−1.2, −3.6 to +1.2). Its best recipe tested is 95.9 % (11 of 20 within 5 %),
so 8.2 points are left. The rule helps one factor at a time by 1.2 points (−0.6 to +3.1; 14 better, 6 worse), and
random search recommends 68.0 % with it against 51.8 % without. Table: [`compare_s4-23.md`](compare_s4-23.md).

![All 20 confirmation seeds](fig/online_s4-23.png)

## 5. Child 2's truth

The rule and confirmation runs, ported to the twin's sparse arm (`twin/policies.py` `SparseArm` `rec`, `confirm`; tag
`s30sweeprpc8`), on the proposed cell, a year, seeds 0 and 2, beside the stall study's rows of the fix alone and ORC's
tier-2 rows of the unchanged arm (the twin rows reproduce across machines, so these are exact pairs).

**These rows are provisional.** They ran before the code audit's two patches (section 6). Under
`policies-sparse-pending.patch` the twin's sparse arm conditions on the runs still in flight, so all six rows below
change. Under `engine-cold-refit-after-collapse.patch` seed 2 refits cold once at 123 readings, so its three rows
change for that reason as well. The audit's rerun of the stall study's seed-2 rows with that patch alone moved the
fix alone from 74.6 % to 72.5 % and the unchanged arm from 67.3 % to 57.5 %.

Two things about the twin matter here. First, the bench never scored a policy's own recommendation: its "recommended
recipe" is the pick of an exact GP it refits on each arm's data (`twin/bench.py` `_score_twin`), the same for every
arm, so it judges the data an arm collected, not the arm's rule. Rows with the rule on now also carry the policy's
own final pick and the highest sparse-GP mean on the same data, both scored on the truth (`policy_extra["final"]`;
rows with the options off are unchanged). Second, the first run of these rows found a bug in the port: the twin's
policy learns each run's catalyst film as the metrology station measured it, so two runs of one request differ in Fe
and Al2O3, and no confirmation run was matched to its leader (0 of 364 on seed 0). The request now carries its
leader and repeats the leader run's requested design
(`twin/tests/test_recrules.py::test_twin_confirmation_matched_when_the_film_is_measured` fails on the old code and
passes now; proposals with the options off are unchanged). The rows below are the reruns.

| Child 2's truth, proposed cell, year one | Seed 0: rule / fix alone / unchanged | Seed 2: rule / fix alone / unchanged |
|---|---|---|
| The bench's pick (an exact GP refitted on the data), share of the tallest | 66.0 % / 63.5 % / 55.1 % | 71.0 % / 74.6 % / 67.3 % |
| Best recipe tested | 64.6 % / 65.6 % / 53.7 % | 73.0 % / 76.9 % / 67.2 % |
| The bench's exact GP: error, ln height (RMSE) | 0.78 / 0.99 / 0.52 | 0.85 / 0.72 / 0.53 |
| The bench's exact GP: 90 % interval coverage | 0.77 / 0.64 / 0.80 | 0.78 / 0.59 / 0.70 |
| Forests tested in the year | 3,107 / 3,109 / 3,516 | 3,590 / 3,531 / 3,994 |
| Confirmation runs (matched to a leader) | 333 (323) / 0 / 0 | 393 (387) / 0 / 0 |
| The rule's own pick, scored on the truth | 63.0 % (5 readings) / - / - | 70.8 % (7 readings) / - / - |
| The highest sparse-GP mean on the same data | 63.0 % (5 readings) / - / - | 71.3 % (3 readings) / - / - |
| The bench's pick, the first port (no repeat matched) | 80.7 % (364 confirmation runs, 0 matched) | 71.6 % (385 confirmation runs, 0 matched) |

The reruns with the pick scored match the fixed reruns made before them field for field, apart from one more model fit
(the final pick's), so scoring the pick changes nothing else. The rule's pick was read 5 and 7 times. The
confirmation runs cost the search a little: the best recipe tested is 1.0 and 3.9 points below the fix alone's
(64.6 % against 65.6 %, 73.0 % against 76.9 %). The first port, whose 364 and 385 confirmation runs were extra runs
near the leaders that the rule never saw as repeats, gave the bench 80.7 % and 71.6 %. Two seeds can't separate
differences of a few points on child 2: the same arm differs by 5 to 12 points between the two seeds, and the first
port's seed-0 row by 15 points from the fixed one. ORC's 16 seeds can (section 6).

## 6. The ORC plan: not re-cut, waiting on the code audit's fixes

The code audit merged from main ([PR 118](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/118),
`docs/audits/code-2026-12-31/README.md`) found that `twin/orc/STALL_PLAN.md` isn't safe to run as written. Its
follow-up asked for the audit's two patches to be reviewed and applied, the plan's own findings (B, R4, R5, R6 and J)
fixed and the plan re-cut, or, if there wasn't time to do that safely, for the plan to be left alone. There wasn't
time for the patches: either changes committed twin rows (all six rows in section 5 among them), and those would have
to be rerun before the manifests could be honestly re-stamped. The plan's own command findings are fixed in its
generator (below), but the plan wasn't regenerated. So `STALL_PLAN.md` and its two plan files are main's again (the
stall study's cut), nothing was submitted, and `FIX_PLAN.md`, its plan file and the rows running from it were left
alone. The re-cut made earlier on this branch (commit `ae97246`: 131 m12 core-hours at code commit `c042be3`) is
where the next run starts.

What the re-cut should run, once the fixes below are in:

| Part | What | Rows | m12 core-hours, as estimated at `c042be3` |
|---|---|---|---|
| stand-in | `rp_c8_top2` (the rule), `s30_sweep_rp` (the fix as kept) and `default` (unchanged), 10 years, seeds 0 to 15 | 48 | 90.2 |
| stand-in | `ofat`, `ofat_c8_top2` and `random_c8_top2`, 10 years, seeds 0 to 15 | 48 | 7.8 |
| twin | `proposed+sparse_hybrid~s30sweeprpc8` (the rule) and `~s30sweeprp` (the fix alone) on child 2's truth, a year, seeds 0 to 15 | 32 | 30.8 |
| twin | the four tier-2 rows that failed (Cholesky), a year | 4 | 2.1 |

Total 131 m12 core-hours, against 207 in the stall study's cut. The twin part's cost has to be measured again with
the patches in. That cut came from `python3 -P twin/orc/stall_plan.py --variants
rp_c8_top2,s30_sweep_rp,default,ofat,ofat_c8_top2,random_c8_top2 --twin-tags s30sweeprpc8,s30sweeprp --cost-ratio
'{"rp_c8_top2": 1.5, "s30_sweep_rp": 1.5, "ofat_c8_top2": 2.0, "random_c8_top2": 1.2}'` plus a `--dropped` list
giving each dropped arm's reason (the text is in `git show ae97246:twin/orc/STALL_PLAN.md`). The questions: does choosing from repeats still pay at ten years, once the cell has tested far more
recipes (the rule beside the fix as kept, and the unchanged cell, which must match ORC's own `auto` rows before
anything else is compared)? Does the rule still help one factor at a time and random search (ORC's own ten-year
random rows are the comparison without it), and does either then pass the cell? And on child 2's truth, the rule
beside the fix alone on 16 seeds instead of 2. Dropped, as in that cut: `switch30`, `repel`, `ind_top` and the eight
one-year screening arms (`nei`, `tr`, `sweep`, `sweep_m`, `s30_sweep`, `s30_sweep_rl`, `s30_sweep_m_fit`,
`s30_sweep_rp_rlk`). That also removes every arm findings B and J touch. Each stand-in row writes its full data log
(`STANDIN_FULL_LOG`, capped at 2,048 recipes a decision, about 100 MB a ten-year row; `twin/orc/stall_standin.sbatch`
on this branch), enough to replay rules afterward.

### The audit's two patches

I agree with both and would apply both. Neither was applied here, because each changes committed twin rows. Both
apply cleanly to this branch (`git apply --check`; the second with line offsets).

- **`engine-cold-refit-after-collapse.patch` (finding Q).** Before each refit it measures how much of the prior
  variance the last model's inducing features hold at a fixed Sobol set, and refits from a cold start when that share
  is under 1 %. It draws no random numbers, and a fit that never collapsed is warm-started exactly as before, so
  those rows don't change. The cause is real: a collapsed lengthscale has a gradient of about zero, so a warm start
  keeps it (the twin's seed 1 stayed flat through 745 runs). Rows that change: twin sparse rows whose fits collapse
  (in the plan's twin part, seeds 1, 4 and 8 from the first fit and seed 14 at a later refit), the published tier-2
  `proposed+sparse_hybrid` rows at seeds 4 and 8, and DEC-629's seed-2 rows (one cold refit at 123 readings; the
  audit's rerun moves the fix arm's pick from 74.6 % to 72.5 % of the tallest and the unchanged arm's from 67.3 % to
  57.5 %). This branch's three seed-2 rows in section 5 share that early history, so they change too. The stand-in's rows don't change in year one. The audit checked only that all 16 stand-in seeds start healthy, so I
  ran 17 whole stand-in rows with the patch applied in a scratch worktree (`twin/report/rec/q_standin_check.py`,
  [`q_standin_check.json`](q_standin_check.json)). Thirteen ran a full year: the rule at seeds 1, 4 and 6, the fix at
  seeds 0, 3 and 5, the unchanged cell at seed 2, one factor at a time at seeds 0 and 1, and random search at seeds 0
  to 3. Four ran half a year: the rule at seed 2, the fix at seeds 0 and 3, and the unchanged cell at seed 1. None
  logged a cold refit, so the patch changed none of them. Over a full year of the fix at seed 3, the smallest share
  the check saw at any of its 9 refits was 0.97 (median 0.99), against the 0.01 at which it acts. Patched and
  unpatched copies of two rows (random search at seed 0 for a year, the fix at seed 0 for half a year) match in every
  field except `timing`. Ten-year rows weren't checked; on ORC, a "cold" entry in a row's `cholesky_fix_log` would
  show the patch acting.
- **`policies-sparse-pending.patch` (finding O2).** Two changes to the twin's `SparseArm`. The initial design is
  counted by the rows handed out (then space-filling while the first results come back, as `GPArm._first` does)
  instead of by the runs that have landed, and the search treats the runs still in flight as earlier picks of the
  batch. Both are right, and the second matters most: at seed 0 the audit found 66 % of EI picks within 0.01 of a
  request still open. As the patch itself notes, plain `sparse_ei` without `repel` can still re-pick an open recipe.
  This branch's confirmation runs are made outside the search (`SparseArm._confirm_runs`), so the patch shouldn't
  stop them repeating leaders, but the patched rule rows should be checked for that (matched confirmation runs).
  Rows that change: every twin sparse row (`sparse_*`), which includes all six rows of section 5 (the rule, the fix
  alone and the unchanged arm at seeds 0 and 2) and the plan's twin part. The stand-in doesn't use `SparseArm`, so
  its rows don't change.

### The plan's own findings: fixed in the generator, not yet in the plan

`twin/orc/` is outside the code tree (`twin/repro.py` `NOT_CODE`), so these changes touch no code tree, manifest or
row. The plan page itself wasn't regenerated (no re-cut), so it still shows the old commands until the next run
reruns `stall_plan.py`. A trial run of the fixed generator in a scratch worktree gives the same cut as before (96
stand-in tasks, 36 twin rows, 131 m12 core-hours) with the fixed commands.

- **R4:** the summarize command on the page now has `--base default`.
- **R5:** `twin/orc/stall_standin.sbatch` asks for the m12 nodes (`#SBATCH --constraint=zen3`).
- **R6:** the page now says to work at the commit that holds the page and its plan files, whose code tree must match
  the plan's. `stall_plan.py --branch` (default: the current branch) passes that branch to `orc.sh submit`, which
  otherwise fetches `claude/twin-repro`. Every re-cut on this branch pinned the previous code commit, so it had the
  same problem.
- **R8:** the twin part's submit command runs one core a row (`CPUS=1`).
- **R2:** the page now says to compare `default` with ORC's `auto` rows field by field over the keys both have,
  apart from `timing`. That's the wording only; no script does the comparison yet.
- **B:** `twin/report/stall/run_fix.py`'s docstring no longer says both ways give the same rows for every fix. Run
  from day 0, fixes with model options or a local recommendation turn them on from the first decision. The four arms
  B touches are dropped from the re-cut. The audit's `standin-branch-by-day.patch` no longer applies to this branch's
  `twin/report/standin.py`, so if those arms come back it has to be redone by hand. By reading the code, B doesn't
  reach the rule arm: before the switch its rule only records its pick, and its sweep center and confirmation runs
  act only after the switch. One seed run both ways on ORC would confirm that.
- **J:** `sweep_m` and `s30_sweep_m_fit` (the "measured" sweep center) are dropped from the re-cut. If they come
  back, `engine-leadersweep-measured-center.patch` applies cleanly.

No test marker came off. The audit has no tests for R2 to R8. The B and J tests check the engine and stand-in
behavior, which is unchanged here because the arms are dropped instead.

### What's left before the plan can be re-cut

1. Apply the two patches. Rerun section 5's six child-2 rows and the published twin rows they change, then re-stamp
   the twin manifests. Section 5's numbers don't count until then.
2. Re-cut with the fixed generator: the command above, plus `--dropped`, at a commit whose code tree includes the
   patches. The twin part's cost has to be measured again.
3. As each fix lands, remove the strict expected-failure marker from its test in `twin/tests/test_audit_2026_12_31.py`
   (Q: `test_a_collapsed_first_fit_does_not_persist`; O2: `test_sparse_arm_initial_design_is_not_repeated` and
   `test_sparse_arm_conditions_on_runs_in_flight`). On this runner's Intel CPU,
   `test_sparse_arm_conditions_on_runs_in_flight` already passes even at main, so pytest reports it as an unexpected
   pass (a failure). It needs a case that shows the bug on every CPU.
4. A full data log for the twin's sparse arm, so rules can be replayed on the twin rows too (not written yet).

## Reproduce

The downloads are the pre-releases `engine-search-decision-logs-2026-12-25` (the unchanged cell's year-one logs) and
`stall-decision-logs-2026-12-31` (the fix rows' logs); treat them as untrusted data, each in its own folder (`<auto>`
and `<fix>` below, after unpacking).

```
# 1. rebuild the kept rows with full data logs (a few CPU-minutes a seed)
STANDIN_FULL_LOG=/tmp/rec/rebuilt_full python twin/report/rec/rebuild.py --variant s30_sweep_rp --seeds 0-15 \
    --auto-log <auto>/engine-search-decision-logs-2026-12-25/declog \
    --fix-log <fix>/stall-decision-logs-2026-12-31/declog --out /tmp/rec/rebuilt_rows
# 2. the ceiling and the gap, the rules that spend no runs, the local GP's trace on seed 0
PYTHONPATH=twin/report/rec python twin/report/rec/diagnose.py --logs /tmp/rec/rebuilt_full \
    --match s30_sweep_rp_rebuilt_y1 --out /tmp/rec/diag
python twin/report/rec/replay.py --logs /tmp/rec/rebuilt_full --out /tmp/rec/replay.json --slow-every 1000
python twin/report/rec/lrec_trace.py /tmp/rec/rebuilt_full/s30_sweep_rp_rebuilt_y1_s0.npz --from-day 100 --out trace.json
python twin/report/rec/cliff.py --diagnosis /tmp/rec/diag/diagnosis.json \
    --logs "/tmp/rec/rebuilt_full/s30_sweep_rp_rebuilt_y1_s{s}.npz" --out twin/report/out_rec/cliff.json
# the fresh seeds: diagnose.py --logs /tmp/rec/full_fresh --match <arm>_y1, then cliff.py on its diagnosis.json
python twin/report/rec/model_probe.py --logs /tmp/rec/rebuilt_full --match s30_sweep_rp_rebuilt_y1 \
    --diagnosis twin/report/out_rec/diagnosis.json --out twin/report/out_rec/model_probe.json --workers 4
# the code audit's Q patch on the stand-in (scratch worktree with the patch applied; one row per call)
git worktree add --detach /tmp/wt_q 3f36a1f && git -C /tmp/wt_q apply docs/audits/code-2026-12-31/patches/engine-cold-refit-after-collapse.patch
python3 -P twin/report/rec/q_standin_check.py run /tmp/wt_q rp_c8_top2 1 1.0 /tmp/qcheck     # and the other rows
python3 -P twin/report/rec/q_standin_check.py summarize /tmp/qcheck twin/report/out_rec/q_standin_check.json
# 3. rows that spend runs: screen on 0-3, confirm on 4-15 (both branch from the unchanged cell's log), fresh seeds
STANDIN_FULL_LOG=/tmp/rec/full python twin/report/rec/run_rows.py --tasks s30_sweep_rp:0-3 rp_c8_top2:0-15 \
    rp_c8_kg:0-3 rp_c8m_top2:0-3 rp_c8m16_top2:0-3 rp_c8mw_top2:0-3 ofat:0-15 ofat_c8_top2:0-15 random:0-15 \
    random_c8_top2:0-15 --declog <auto>/engine-search-decision-logs-2026-12-25/declog --out /tmp/rec/rows
STANDIN_FULL_LOG=/tmp/rec/full_fresh python twin/report/rec/run_rows.py --tasks s30_sweep_rp:16-23 \
    rp_c8_top2:16-23 ofat:16-23 ofat_c8_top2:16-23 random:16-23 random_c8_top2:16-23 --declog - --out /tmp/rec/rows_fresh
# 4. child 2's truth (portable pin; about 30 to 40 CPU-minutes a row; the row carries the policy's own pick)
PYTHONHASHSEED=0 python twin/report/stall/rerun_twin.py "proposed+sparse_hybrid~s30sweeprpc8" 0 --out <row>.json
# 5. tables and figures
python twin/report/rec/summarize.py --replay /tmp/rec/replay.json --diagnosis /tmp/rec/diag/diagnosis.json \
    --out twin/report/out_rec --seeds 4-15 --kept-base --arms rp_c8_top2,ofat,ofat_c8_top2,random,random_c8_top2 \
    --vs ofat,ofat_c8_top2,random,random_c8_top2
python twin/report/rec/screen.py --rows twin/report/out_rec/rows/screen --out twin/report/out_rec/screen.md
python twin/report/rec/compare.py twin/report/out_rec/online_s4-15.json --out twin/report/out_rec/compare_s4-15.md
python twin/report/rec/summarize.py --rows /tmp/rec/rows_fresh --rebuilt /nonexistent --out twin/report/out_rec \
    --seeds 16-23 --arms s30_sweep_rp,rp_c8_top2,ofat,ofat_c8_top2,random,random_c8_top2 \
    --vs ofat,ofat_c8_top2,random,random_c8_top2
python twin/report/rec/compare.py twin/report/out_rec/online_s16-23.json --out twin/report/out_rec/compare_s16-23.md
python twin/report/rec/compare.py twin/report/out_rec/online_s4-15.json twin/report/out_rec/online_s16-23.json \
    --out twin/report/out_rec/compare_s4-23.md
python twin/report/rec/child2.py --rows twin/report/out_rec/rows/twin --out twin/report/out_rec/child2.json
python twin/report/rec/figures.py --which gap,slice,online --rule lcb1 ...   # titles as in the figures
python twin/report/rec/figures.py --which online --online-src online_s4-15.json,online_s16-23.json \
    --online-name online_s4-23.png --online-arms ofat,ofat_c8_top2,s30_sweep_rp,rp_c8_top2 ...   # labels and title as in the figure
```

The stand-in rows reproduce on one machine; across CPUs the float32 near-ties in the sparse GP's mean make rows
drift (seeds 0 to 3: this runner's rerun of the fix as kept recommends 87.9 % on average, the kept rows 89.0 %), so
compare rows made on one machine, or rows that branch from the same log, as here.

## Files

- [`diagnosis.md`](diagnosis.md), [`diagnosis.json`](diagnosis.json): the gap split per seed and the near-peak table
  (16 rebuilt kept rows, year one); [`cliff.json`](cliff.json): where each ceiling recipe sits (the nearest input where the height halves);
  [`q_standin_check.json`](q_standin_check.json): the code audit's Q patch on 17 stand-in rows (no cold refit).
  `diagnosis_fresh_*.json`, `cliff_fresh_*.json`: the same for the fresh seeds; [`model_probe.json`](model_probe.json): the year-end model refitted four ways; [`rebuild.md`](rebuild.md), [`rebuild.json`](rebuild.json): the rebuilt rows
  against the kept ones.
- [`replay.md`](replay.md), [`replay_table.json`](replay_table.json), [`replay.json`](replay.json): the rules that spend
  no runs on the rebuilt rows; [`replay_ofat_random.md`](replay_ofat_random.md) on one factor at a time and random
  search; [`replay_rp_c8_top2.md`](replay_rp_c8_top2.md) on the rule's own rows; [`lrec_trace_s0.json`](lrec_trace_s0.json):
  the local exact GP on seed 0, every 4 decisions from day 100.
- [`screen.md`](screen.md): the rules that spend runs on seeds 0 to 3; [`compare_s4-15.md`](compare_s4-15.md),
  [`online_s4-15.md`](online_s4-15.md) (with model error and every pairing): seeds 4 to 15;
  [`compare_s16-23.md`](compare_s16-23.md), [`online_s16-23.md`](online_s16-23.md): the fresh seeds 16 to 23;
  [`compare_s4-23.md`](compare_s4-23.md): all 20 confirmation seeds pooled.
- [`child2.md`](child2.md), [`child2.json`](child2.json): child 2's truth.
- `fig/`: [`gap.png`](fig/gap.png), [`slice.png`](fig/slice.png) (with `slice.json`), [`online.png`](fig/online.png) (seeds 4 to 15), [`online_s4-23.png`](fig/online_s4-23.png) (all 20).
- `rows/`: every row this study made (`rebuilt/`, `screen/`, `confirm/`, `fresh/`, `twin/`; the first, unmatched twin
  rows kept as `*.first_port.json`).
- Full data logs and decision logs of every row: the pre-release
  [`rec-logs-2026-12-31`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/tag/rec-logs-2026-12-31)
  (2.8 GB in two bundles, 8,065 files: 1.78 GB for seeds 0 to 15 and 1.01 GB for the fresh seeds 16 to 23; `LOGS_MANIFEST.csv` lists every file with its sha256), not in git.
- Code: `twin/report/recrules.py` (the rules, confirmation picks, full log, shadow model), `twin/report/rec/`
  (rebuild, diagnose, replay, lrec_trace, run_rows, summarize, screen, compare, child2, figures),
  `twin/report/standin.py` (the options in `run_arm`), `twin/report/stall/run_fix.py` (the variants),
  `twin/policies.py` (`SparseArm` `rec`, `confirm`; tags `s30sweeprpc8`, `s30sweeprpc8m`, `s30sweeprpc8m16`,
  `s30sweeprpc8mw`), `twin/tests/test_recrules.py`. Every option is off by default.
