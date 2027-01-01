# Reproducibility as a lead science theme (draft, issue 122)

**Status (2026-12-31): agent-proposed draft for Rob and Sterling; proposal text comes later.** Written after Sterling's
follow-up on issue 122: "Lean into reproducibility as a big thing we can focus on from the science aspect." The revised
SQ-08 it rests on is in [`requirements/questions.yaml`](../requirements/questions.yaml) and
[`science/questions.md`](../science/questions.md); the measurements behind it are in
[`metrology/pore-structure/`](../metrology/pore-structure/README.md). Every number for this instrument is agent-proposed
or simulated. Rob decides whether reproducibility leads the science case or supports it. PR 124's
[`lead-questions.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/1e24cf6/research/proposal-background/lead-questions.md)
(2026-12-31, also Claude's draft) leads with the same theme but a different study, correction and filling plan; the
differences are listed for Rob in
[`metrology/pore-structure/side-view.md`](../metrology/pore-structure/side-view.md), section 5.

## 1. A lead paragraph the proposal could open with (draft)

> Carbon nanotube forests grown to the same recipe in the same furnace differ from run to run: heights by 15 to 31 %
> and densities by 23 to 63 % in the largest study (Oliver et al. 2013). For a collimator, an ultra-black coating or a
> chromatography plate, the pore structure and the patterned walls and openings matter as much as the height, yet
> nobody has measured how much they vary between runs, or how much of that variation comes from growth and how much
> from the carbon infiltration that follows. We propose an instrument that measures every run's catalyst before it
> sees air, its growth while it happens, and its mass and pore structure afterward, on a plain twin grown beside every
> patterned sample; that holds or logs every condition earlier studies found to matter; and that changes one of them at
> a time on purpose. It will produce the first variance budget for forest geometry and pore structure, and test whether
> correcting each run from its own measurements narrows the spread.

## 2. What earlier work has shown, and what it has not

| Study | What was grown and measured | Runs | Spread between runs | Cause found |
|---|---|---|---|---|
| Oliver et al. 2013, ACS Nano ([doi:10.1021/nn400507y](https://doi.org/10.1021/nn400507y)) | one standard recipe, manual tube furnace; height and density | 280 | height 31 %, density 63 % | humidity, barometric pressure and sample position contributed; isolating the furnace from room air and automating sample placement cut the spread by more than half |
| Oliver et al. 2013, RSI ([doi:10.1063/1.4826275](https://doi.org/10.1063/1.4826275)) | the same recipe, automated furnace | 26 and 29 | height 15 %, density 23 % | (automation) |
| Li et al. 2016 ([doi:10.1021/acs.jpcc.6b02878](https://doi.org/10.1021/acs.jpcc.6b02878)) | moisture and carbon transients | 6 and 10 | height 20 % without, 4 % with moisture controlled | moisture and carbon transients at the start of growth |
| Lee et al. 2019 ([doi:10.1021/acs.iecr.9b01725](https://doi.org/10.1021/acs.iecr.9b01725)) | several recipes, a reactor built to the group's design | 95 forests | height 8 to 69 %, by recipe (Table 1, read by Edison) | baking the reactor cut the spread sixfold; the rest "might be caused by variations in the chemical state of catalyst nanoparticles" |
| Tomaraei et al. 2022 ([doi:10.1115/msec2022-85633](https://doi.org/10.1115/msec2022-85633)) | the same reactor after idling | | forests over ten times taller after 90 idle days than after 1 | water released from the reactor walls |
| Meshot et al. 2020 ([doi:10.1016/j.carbon.2019.12.023](https://doi.org/10.1016/j.carbon.2019.12.023)) | a commercial system, mass and height | 5 wafers | number density 12 %; the height rate drifted while the mass rate stayed steadier | (height misreads density) |

Sources and reading tags: [`science/questions.md`](../science/questions.md) SQ-08 and
[`metrology/pore-structure/literature/spreads-and-sem.md`](../metrology/pore-structure/literature/spreads-and-sem.md).

**Shown:** what moves height and density from run to run (water, reactor history, sample position, the catalyst's
state), and that automation and moisture control narrow the height spread to 4 to 15 %.

**Not shown, as far as two literature searches and four Edison tasks found:**

- the run-to-run spread of pore structure (the gap between tubes, the flow spacing);
- the run-to-run spread of patterned geometry: wall width and opening width between fabrications (BYU's collimator
  papers give spreads within one sample only, for example height varying "as much as 10-15%" in Westover et al. 2022);
- the run-to-run spread of infiltrated carbon, and the split between growth and infiltration;
- whether a plain twin tracks its patterned neighbor from run to run;
- whether correcting each run from its own measurements narrows the spread.

## 3. Causes of run-to-run variation, and what this instrument does about each

| Cause | Evidence it matters | A commercial tube furnace | This instrument |
|---|---|---|---|
| Water and oxygen in the gas | Li et al. 2016; Oliver et al. 2013; Tomaraei et al. 2022 | set points logged; a humidity sensor if someone adds one | water set from 5 to 2,000 ppm and read continuously; no growth starts above 10 ppm (REQ-305) |
| Tube history (wall carbon, idle time, bakes) | Lee et al. 2019 (sixfold); Tomaraei et al. 2022 (tenfold) | not recorded | hours of growth, bakes and infiltration logged per run; infiltration in its own furnace or a burn-off after it (DEC-262), so the growth tube starts each run in a known state |
| Catalyst film (iron thickness, alumina lot, oxidation in air) | Lee et al. 2019 (the residual) | catalyst made elsewhere, not measured per piece | iron read on every coupon in the sputter chamber before air (REQ-205); alumina mapped per lot (REQ-251); minutes in air logged (REQ-204); iron uniform to 2 % and the sample within 1 % of its twin (REQ-206) |
| Preheat (how far the gas has reacted before it reaches the catalyst) | a separately heated gas changed forest growth (Meshot et al. 2009; Plata et al. 2009, 2010, via [`simulation/gas-chemistry/`](../simulation/gas-chemistry/README.md)) | one furnace | a separate preheat furnace, set and logged apart from growth (option C) |
| Position in the tube, handling | Oliver et al. 2013 (sample position) | placed by hand | the robot places every carrier the same way; the twin sits beside its sample, split along the gas flow (REQ-206) |
| Infiltration (time, temperature, wall carbon, the top sealing first) | the infiltration model (`simulation/infiltration/`) | in the growth tube, after growth | in its own furnace, with the carbon added weighed on every run |
| The measurement itself | Meshot et al. 2020 (height misreads density) | a few samples measured afterward | height during growth; mass (C72, REQ-424) and pore structure (REQ-261) after every run, so every run has its own numbers |

## 4. The study

| Phase | Runs | What it measures |
|---|---|---|
| 1. Baseline: one recipe repeated, three a day over two weeks | 30 | the spread of every REQ-262 quantity, with a one-sided 95 % upper bound; drift from day to day |
| 2. One deliberate change at a time, 10 runs each: water (10 against 100 ppm), tube history (straight after a burn-off against after 10 growths without), catalyst lot (two alumina lots), preheat (two settings), position (10 mm upstream), minutes in air (30 against 120) | 60 | each cause's effect; 10 runs against the 30-run baseline detect a shift of about one run-to-run standard deviation (80 % power, 5 % two-sided) |
| 3. The closed loop: the same recipe with correction during the run, and without | 40 | whether correction narrows the spread (the optimizer's repeatability option, off by default, in `twin/repeat_target.py`) |

About 130 runs. At 25 to 42 runs a day the instrument could run them in a week; spread over six to eight weeks,
between other work, they also show drift. Every run infiltrates its twin, so the same runs give the infiltration
spread. The analysis is a variance-components model (day, lot and tube state as random effects, the deliberate changes
as fixed effects), reported against REQ-262's limits; the counts come from
[`metrology/pore-structure/repeatability/n_runs.py`](../metrology/pore-structure/repeatability/n_runs.py).

## 5. Where it fits

SQ-08 is revised to cover geometry and pore structure and to split growth from infiltration (agent-proposed). It
ranked fifth of eight, "moderate" on what only this instrument can answer, because a well-instrumented vendor reactor
can build much of a height and density variance budget. With pore structure, patterned geometry and infiltration in
it, the per-run measurements and the twin are things no vendor system has, and Rob's three applications all depend on
it. SQ-02 (setting porosity) and SQ-07 (infiltration) need the baseline spread before any effect they find can be
trusted.

NSF's Gold Standard Science lists "Reproducible" and "Communicative of error and uncertainty" among its tenets
([NSF page](../reference/policy/2026-12-09-nsf-gold-standard-science-page.md)). Say so once, as
[`national-priorities.md`](national-priorities.md) advises.

## 6. How far to claim

- The instrument measures the spread and its causes, and tests whether correction narrows it.
- The drop gives an absolute pore size only after SEM calibration, and only on filled forests. Between runs of one
  forest type its uptake rate repeats to about 2 % (simulated, instrument only); the geometric gap to 8 to 9 % with an
  assumed 8 % per-run model error ([`side-view.md`](../metrology/pore-structure/side-view.md), section 2).
- No run-to-run data on pore structure were found; the proposal can say so.
- Rob's group's unpublished records go in only if Rob provides them for the proposal.
