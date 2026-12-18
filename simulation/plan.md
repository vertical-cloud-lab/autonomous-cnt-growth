# Simulation plan: CNT forest growth and mechanics

**Status (2026-12-09):** first plan, written by an agent run ([issue 22](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/22))
for Rob and Sterling; nothing in it is decided. One model runs and is fitted to published data
([`growth-kinetics/`](growth-kinetics/)); two more are hand calculations ([`reactor/`](reactor/),
[`growth-kinetics/sensor_sizing.py`](growth-kinetics/sensor_sizing.py)); the molecular and mesoscale
models are job scripts that ran as smoke tests on the GitHub runner and wait for BYU's
supercomputer ([`orc/`](orc/)). Every number below is labeled as simulation, hand calculation or
literature. None is a measurement from this instrument, which does not exist yet.

## 1. Short answers

1. **Does CNT growth simulation "fit molecular dynamics" (debrief, 06:58)?** Only for the
   first steps. Reactive MD (ReaxFF) and machine-learned potentials follow one catalyst particle
   of a few hundred atoms for nanoseconds to microseconds: nucleation, carbon uptake, the first
   walls, early deactivation. A forest grows for minutes to hours from 10⁹ to more than 10¹³
   tubes per cm² (multiwall to single-wall forests; Hajilounezhad et al. 2021, p. 1, citing Bedewy
   et al. 2011 and Zhong et al. 2012). MD can say *why* a catalyst
   dies. It can't say how tall a forest gets or how stiff it is. The models that reach the
   instrument's scale are kinetic models (seconds of compute), reactor gas and heat models
   (minutes to hours), mesoscale forest models (hours on a cluster) and finite-element (FE)
   mechanics (minutes to hours).
2. **What runs now** (section 6): a growth-kinetics model with catalyst termination, fitted to
   25 published in-situ height curves (Einarsson et al. 2008, 750 to 825 °C, 340 to 2,900 Pa
   ethanol). Four results:
   - The usual model, one catalyst lifetime (Futaba et al. 2005), leaves systematic residuals on
     all 25 curves. A spread of lifetimes (stretched exponential, Weibull shape k) fits 24 of 25
     curves much better: k = 0.44 to 0.97, median 0.67, ΔAICc median 88.
   - A global model across temperature and pressure predicts the final height of a recipe it
     never saw with a median error of 35 %, against 91 % for "same as the nearest recipe
     measured".
   - Measuring the termination shape from one run needs a height sensor with noise of about 1 %
     of the final height and at least 10 samples per catalyst lifetime. A single ex-situ height
     per run can't measure it at all.
   - In silico (section 6.4), a closed loop using the in-situ curve found a recipe within 90 % of
     the best in 11 of 16 campaigns of 30 runs at low run-to-run scatter, against 7 using final
     heights only, 5 for random recipes and 0 for the published 4 × 7 grid. That depends on a
     narrow optimum: with a softer cliff in the model, every grid campaign got there too. A wrong
     physics prior made the loop worse.
3. **The link to Rob's question.** Each model makes predictions that only same-forest, in-situ
   measurements can test: the shape of termination (in-situ height), density evolution (in-situ
   mass and height together give porosity), and the growth-to-mechanics link (testing the forest
   whose growth was recorded). A commercial CVD system with ex-situ characterization gives one
   height per run. Section 2 maps each model to a candidate question.
4. **Feasible on BYU's supercomputer (ORC):** all of it, at the scale proposed here. The kinetic,
   reactor and FE work runs on a laptop or the runner. A first round of reactive MD (16 trajectories
   of about 1 ns, about 2,000 atoms) and mesoscale compression (12 forests of 25,856 nodes) comes to
   about 8,000 core-hours ([`orc/HANDOFF-orc.md`](orc/HANDOFF-orc.md)). Those costs come from smoke
   runs on the runner. ML-potential MD at microseconds would use ORC's L40S GPUs (not sized here).
5. **How simulation feeds the loop** (section 4):
   - **priors:** kinetic and reactor models give the planner a mean function and plausible ranges;
   - **surrogates:** mesoscale and FE runs train fast maps from growth signals to mechanics;
   - **active learning:** the next run goes where the models disagree or are least certain;
   - **sizing:** sensors, load cells, gas flows.

   The in-silico benchmark also gives a warning (section 6.4): a wrong physics prior can make the
   loop worse, so priors must be checked against the instrument's own runs.
6. **What not to do:**
   - Don't promise a "digital twin" or a CNT foundation model.
   - Don't make ReaxFF a core aim before an Fe-C force field passes a test case. The one LAMMPS
     ships for Fe/C/H was fitted for iron oxyhydroxide and water (section 3, model E).
   - Don't quote the closed-loop speed-up as a property of the instrument: it comes from a model
     fitted to one paper's data.

## 2. Questions that simulation helps answer, and why only this instrument can test the answers

These are candidate questions in simulation's terms. The science-case task (issue 17) owns the SQ
numbers in `requirements/questions.yaml`; at integration each row below should point to one of
its questions or be dropped. Rob accepts or rejects; nothing here is accepted.

| Id | Question | Models that predict it | The measurement only this instrument makes | Why a commercial CVD system can't |
|---|---|---|---|---|
| Q-S1 | How does a forest stop growing: one catalyst lifetime, a spread of lifetimes, or a collective (mechanical) stop? | A (kinetic, done), B (population), E (MD: why one particle dies), G (mesoscale: forces between tubes during growth) | in-situ height at 10 or more samples per catalyst lifetime and noise of 1 % of the final height or less; in-situ mass for density. Run 9: height alone cannot separate a collective from a synchronous stop; areal mass at 13 % of the final areal mass per 10 s separates all six hypotheses | one height per run after cool-down; runs differ by more than the effect (curve-to-curve scatter sd(ln lifetime) = 0.50 about the global model) |
| Q-S2 | How do growth conditions set density, alignment and waviness along the height, and how do these set stiffness, buckling and recovery? | G (mesoscale), H (FE with a density gradient) | indentation or compression of the same forest whose height and mass were logged, before it is moved or cooled through air | testing happens elsewhere, on a different forest or after handling |
| Q-S3 | How does carbon infiltration fill the forest: uniformly, or skin first (and so how do infiltrated and un-infiltrated tests compare)? | I (reaction-diffusion, Thiele modulus) | in-situ mass gain during infiltration, on a forest whose growth was recorded | infiltration and its mass gain are measured after the fact, on separate pieces |
| Q-S4 | How many runs does a closed loop need to find a growth window, compared with a designed grid, and what does the in-situ curve add? | A + F (done in silico) | the closed loop itself, acting on in-situ data | recipe-driven systems run what a person planned |
| Q-S5 | Does preheating or residence time change what reaches the catalyst (Meshot et al. 2009) enough to change growth? | C (gas chemistry), D (heat and flow) | the gas preheat varied independently of the substrate temperature, with in-situ growth rate | a tube furnace couples gas and substrate temperature |

## 3. The simulation ladder: feasibility

Cheapest first. "Where": runner = the GitHub runner or a laptop; ORC = BYU's supercomputer.
"Verdict" is agent-proposed: **now** (done or trivially doable), **year 1** (worth doing in the
project's first year), **later**, or **no**.

| | Model | Question | Method, software, license | Scale and cost | Where | Validation | Feeds the loop as | Verdict |
|---|---|---|---|---|---|---|---|---|
| A | Growth kinetics with termination | Q-S1, Q-S4 | Stretched-exponential and single-lifetime fits, global model over T and P; numpy, scipy (BSD) | 25 curves fitted in 30 s | runner | Einarsson et al. curves (fitted); leave-one-out 35 % on final height; unvalidated on this instrument | prior mean; in-run estimate of catalyst lifetime; stop rule for a dying run | **now (done)** |
| B | Population or collective growth kinetics (density decay, mechanical coupling) | Q-S1 | ODE models in the style of Puretzky et al. (2005), Bedewy et al. (2009), Bedewy and Hart (2013) | seconds | runner | needs in-situ height **and** mass (density) on the same run; 40 published curves; Li 2016 height and density of the same growths | discriminating experiments: the run whose outcome best separates the models | **run 9 (done)**: `mesoscale/termination/` |
| C | Gas-phase chemistry in the hot zone | Q-S5 | Cantera (BSD) plug-flow along the measured temperature profile; a validated pyrolysis mechanism (CRECK C1-C3 HT, chosen by run 3; GRI-Mech 3.0 is not one) | 0.1 s per case | runner | exhaust composition if an analyzer is added; growth rate vs preheat | maps controller setpoints to the gas at the catalyst, cutting the loop's input dimensions | **done in silico** (run 3, 2026-12-11; `gas-chemistry/`): CRECK C1-C3 HT chosen and validated against four published data sets, sweeps, run 2 field, uncertainty, sensitivity. Validation on the instrument: POC-301 gas sampling |
| D | Reactor heat and flow | Q-S5; window and seal temperatures; purge of flammable gas | OpenFOAM (GPL) or FEniCSx (LGPL); axisymmetric on the runner, 3D on ORC | hours per case on one node | runner, ORC | thermocouple traverse of the empty reactor | substrate temperature uniformity → recipe envelope; safety | **done in silico** (2026-12-11): tube and cell flow by run 2 (`cfd/`, OpenFOAM), the cell's heat and the window's stress by run 1 (`thermal-fea/`, CalculiX); validation on the instrument: POC-301 and POC-302 |
| E | Reactive MD of nucleation and deactivation | Q-S1 (why one particle dies) | LAMMPS (GPL) with ReaxFF set of Islam et al. 2016 (C/H/Fe), chosen in `md/README.md`; its known faults (bulk C barrier about half of DFT, cementite too stable) bound every result | 50-90 katom-steps/s per core on the runner (273 atoms, 0.25 fs, QEq 1e-6); 1 ns of 273 atoms ≈ 3.4-6.3 core-hours, linear in atoms; first round (84 × 1 ns, 85-857 atoms) ≈ 440 core-hours (300-560) | ORC | the force field's own test cases first; then trends only (rate vs T, poisoning vs C supply) | priors on activation energies, as ranges | runner round done (run 8, `md/`); ORC round ready; ML potentials (run 11) as the alternative |
| F | Closed-loop planning in silico | Q-S4 | Gaussian-process Bayesian optimization (scikit-learn, BSD) on model A; honegumi/Ax for the real loop | minutes per campaign set | runner; sweeps on ORC (about 100 core-hours at most) | the real loop's first campaign against a grid | it *is* the loop, tested before hardware | **now (done)** |
| G | Mesoscale forest structure and compression | Q-S2, Q-S1 | LAMMPS `pair_style mesocnt` (Volkov and Zhigilei's model); FE frame models of growing tubes (Maschmann 2015) if the code is shared | 2.4 to 3.6 million node-steps/s per core with the tube ends declared (run 9; the first input flagged every node as an end); phase 1 about 270 core-hours (up to about 1,100 if kinks slow it fourfold, as on the runner), phase 2 about 2,300 at the runner's speed and possibly ten times that (`orc/mesocnt-forest/README.md`, step 4) | ORC | published compression curves of comparable forests; then the instrument's own indentation. Beam-theory checks V1 to V5 pass with run 9's LAMMPS patch; runner loading was rate-dominated; the 100 nm rate extrapolation held on a held-out case to 0.04 %; 200 nm tubes kink at slow rates and failed a prediction scaled from 100 nm (0.77 times), so each height is measured on its own | surrogate: density, waviness and height → modulus, buckling stress (trained offline) | **year 1** |
| H | Continuum FE of indentation, cyclic loading, three-point bending | Q-S2; load cell and fixture sizing | CalculiX (GPL) or FEniCSx; homogenized, anisotropic, foam-like forest with a density gradient (Hutchens et al. 2011) | minutes per case | runner | flat-punch tests on forests from an existing furnace (POC-S2) | surrogate for the indentation curve; sizing of the mechanical module | **run 6 (done in silico)**: `forest-mechanics/`; validation on the instrument: POC-S2 |
| I | Carbon infiltration (CVI) | Q-S3 | reaction-diffusion in the porous forest (Knudsen diffusion, Thiele modulus); scipy | seconds | runner | mass gain and cross-section density after infiltration | predicts the infiltration time and temperature for a uniform fill. First pass done (Run 7, `infiltration/`): uniform fill (0.9 or more of full) with the preheater off up to about 880 C for forests up to 2 mm (+/-50 C over the tortuosity range); if the cap comes from a species made in the hot zone, it limits fill above about 850 C with the preheater on and in hot-wall furnaces, but no gas-phase species matches the fitted precursor (slowly reacting PAH come closest), and the paired preheater experiment decides; the forest's tortuosity is the largest open input | **run 7 (first pass done)** |
| J | DFT of catalyst surfaces | (mechanism) | VASP or Quantum ESPRESSO | large | ORC | literature | parameters for E at most | **no** (others do this well) |
| K | Machine-learned interatomic potentials (microsecond growth on one particle) | Q-S1 | e.g. the approach of Hedman et al. (2024), on GPUs | GPU-days per trajectory | ORC (L40S) | as E | as E | **later**, if Rob wants a mechanism aim |

## 4. How the models feed the autonomous loop

The loop (instrument-control and autonomy tasks own its software): a person sets the operating
envelope → the planner proposes a recipe and what it expects → the instrument grows, measures in
situ and tests → the run is fitted → the planner updates → next recipe. Simulation enters at five
places:

1. **Prior (before the first run).** Model A's global fit, refitted to the chemistry the
   instrument actually uses, gives the planner a mean function and plausible ranges for growth
   rate, catalyst lifetime and termination shape. Model C maps gas setpoints to the gas at the
   catalyst, so the planner can search in fewer, more physical variables.
2. **In-run estimate.** After a few minutes of in-situ height, model A's fit gives the run's
   initial rate and lifetime with uncertainty (the fit takes milliseconds). This is the input
   for in-run decisions: stop a run that cannot beat the best so far, or change the gas when
   growth slows (only possible with in-situ data).
3. **Surrogates (offline).** Models G and H, run on ORC over the range of densities, waviness and
   heights the instrument makes, train a fast map from in-situ growth signals to predicted
   mechanics. The planner uses it to decide which forests are worth an indentation test: those
   whose predicted mechanics are most uncertain or most informative.
4. **Active learning between models.** Where models B (collective stop) and A (spread of
   lifetimes) predict different curves, the next run goes where they disagree most. This is
   how the loop answers Q-S1, rather than only optimizing height.
5. **Sizing and safety.** Model A's Fisher analysis sizes the in-situ height sensor (done,
   section 6.3). Model H sizes the load cell and stage. Model D gives window and seal
   temperatures, and the purge times for flammable gas (design-for-X, section 8).

**What the national-priorities memo supports here.** NSF ties MRI to OSTP/OMB memo M-26-16
(proposal/national-priorities.md, PR 15). Simulation is not one of the memo's instrumentation
topics, so tie it to the memo only where it is evidence for the closed loop:

- The memo asks for proposals that integrate AI "rather than projects that apply AI for
  incremental gains or without clear justification for why the problem requires AI-specific
  methods" (p. 5). The in-silico benchmark (section 6.4) is that justification, or its absence,
  in numbers.
- It asks for incentives to share "experimental records, negative results, and operational data
  from laboratory procedures" (p. 6). The loop fits every run, including failed and stopped ones,
  and the priors learn from those fits.

Don't cite the memo's "domain-specific scientific foundation models that enable high-fidelity
simulations of natural phenomena" (p. 5): this project builds no foundation model.

## 5. BYU's supercomputer

Job scripts, smoke tests and the hand-off note are in [`orc/`](orc/). Nothing has run on ORC:
this repo's workflow has no credentials. Sterling decides whether to pass the hand-off to byu-vcl's
gated ORC workflow.

| Job | Smoke test on the runner (2026-12-09) | First production round |
|---|---|---|
| [ReaxFF, Fe particle in C2H4/H2](orc/reaxff-fe-ethylene/) | 273 atoms (Fe65 + 28 C2H4 + 20 H2), 1 ps + 2 ps at 1073 K; `smoke/` holds the step-0 energy and performance (run 8, 2026-12-11) | 84 tasks × 1 ns (5 temperatures × 8 seeds, two particle sizes, a C2H4 and H2 grid, and C adatoms at 5 temperatures × 4 seeds), about 440 core-hours, one core per task (4 for the largest particle), 16 h limit per task |
| [Mesoscale forest compression](orc/mesocnt-forest/) | 16 tubes (1,616 nodes), see `orc/mesocnt-forest/smoke/smoke.json` (run 9, 2026-12-11) | phase 1: 11 rate-convergence tasks, two of them second seeds (about 270 core-hours); phase 2: 14 tasks at 200 nm (about 2,300 at the runner's speed; time set from phase 1) |
| [Closed-loop sweep](orc/closed-loop-sweep/) | the runner ran 16 seeds per case | 12 settings × 64 seeds × 40 runs, about 100 core-hours at most |

The runner's LAMMPS was the unofficial PyPI wheel `lammps==2025.7.22.4.0` (REAXFF, QEQ, MESONT,
OPENMP, MC packages, MPICH runtime from apt). ORC should use its own LAMMPS module if it has
these packages; nodes differ from the runner, so each smoke case runs there first.

**The force-field risk.** LAMMPS ships one ReaxFF file with Fe, C and H,
`ffield.reax.Fe_O_C_H` (Aryanpour, van Duin and Kubicki, *J. Phys. Chem. A* 114, 6298 (2010)), but
its header says it was fitted for "Fe/O/water". It was not trained on iron carbide, carbon
dissolution or graphitic carbon on iron, the chemistry that nucleation and deactivation depend on.
The smoke test uses it only to check the workflow and measure cost. A production run needs a set
trained for Fe-C from the literature (candidates are in the reference list), and must first
reproduce that set's published test cases. Run 8 (2026-12-11) chose Islam et al. 2016 after screening five sets and reproducing Zou 2012's test cases; the remaining risk is the set's own faults (`md/README.md`, section 1), which machine-learned potentials (run 11) address for Fe-C.

## 6. Results of the runnable model

All in [`growth-kinetics/`](growth-kinetics/); its [README](growth-kinetics/README.md) has the
commands. These are simulations fitted to one group's alcohol-CVD SWCNT data from 2008, and none is
validated on this instrument. The instrument will probably grow multiwall forests from ethylene on
Fe/Al2O3, so these numbers demonstrate the method; the instrument needs its own parameters.

### 6.1 Data

Einarsson, Murakami, Kadowaki and Maruyama, *Carbon* 46, 923 (2008), measured forest thickness
in situ by optical absorbance every 15 s for 600 s. Their Fig. 3 has 25 curves, at 750, 775, 800 and
825 °C, each at 4 to 7 ethanol pressures. The arXiv preprint (0708.1682v2) draws the figure as vector
graphics, so [`digitize_einarsson2008.py`](growth-kinetics/data/digitize_einarsson2008.py) reads
the 1,003 marker centers from the PDF exactly: axes calibrated on tick marks (residual under
0.001 s and 0.001 µm), curves linked by tracking, and each curve named by its pressure label. The
[check plot](growth-kinetics/data/einarsson2008_fig3_check.png) matches the published figure. The
PDF is not committed (public repo); the script downloads it and checks its hash.

### 6.2 How growth ends

![fits](growth-kinetics/out/fits.png)

| Model | Parameters per curve | RMSE (median over 25 curves) | Verdict |
|---|---|---|---|
| One catalyst lifetime: H = β τ (1 − e^(−t/τ)) | 2 | 0.088 µm | systematic residuals on all 25 curves (the repo's `growth_kinetics_fit.py` flags each one) |
| Spread of lifetimes: H = β ∫ exp(−(s/λ)^k) ds | 3 | 0.023 µm | preferred on 24 of 25 (ΔAICc median 88; the 25th, 825 °C and 860 Pa, has k = 0.97 ± 0.03) |
| One lifetime with an abrupt stop (Meshot and Hart 2008) | 3 | 0.088 µm | the best stop times fall at 556 to 585 s, the end of the record: no curve stops abruptly within 600 s; never better than one lifetime by ΔAICc > 10 |

k below 1 means a falling hazard: many catalysts die early and a minority lives long. That is
what a spread of particle sizes or environments would give. This is the analysis's own reading,
not the source paper's, and a fit doesn't establish a mechanism. Two alternatives fit the same
curves:

- the absorbance-to-thickness conversion bending at early times;
- a fast early transient, such as catalyst reduction or density settling.

Telling these apart needs in-situ height measured directly rather than through absorbance, and
in-situ mass (density). That is Q-S1, and the instrument's case.

The global model (12 parameters) puts a cliff in catalyst lifetime at a pressure P_c(T) that
rises with temperature: 700 Pa at 750 °C, 1,430 Pa at 775 °C and 2,830 Pa at 800 °C. Its 825 °C
value, 5,400 Pa, lies beyond the measured range. This agrees in direction with the source's optimum
pressures (its Fig. 4). The curve-to-curve scatter about it is large: sd(ln β) = 0.24,
sd(ln λ) = 0.50, sd(k) = 0.12. The data don't say how much of that is run-to-run noise and how
much is structure the model misses; they contain no repeated recipes.

### 6.3 What the in-situ height sensor needs

![sensor sizing](growth-kinetics/out/sensor_sizing.png)

Fisher information for the stretched model (Monte Carlo agrees within 5 %): to measure k to
±0.03 (agent-proposed: recipes 0.15 apart in k differ by 3.5 standard errors), at k = 0.7:

| Height noise / final height | Run of 2 lifetimes | 4 lifetimes | 7.5 lifetimes |
|---|---|---|---|
| 0.1 % | sample every 0.5 λ | 0.5 λ | 0.5 λ |
| 0.3 % | 0.1 λ | 0.2 λ | 0.5 λ |
| 1 % | 0.005 λ | 0.02 λ | 0.1 λ |
| 3 % | not reachable | not reachable | 0.01 λ |
| 10 % | not reachable | not reachable | not reachable |

For a forest that ends 1 mm tall with a catalyst lifetime of 5 min, 1 % is 10 µm and 0.1 λ is
30 s. Most in-situ methods should reach that. The in-situ characterization task (issue 20)
should check its shortlist against this table. One height per run, measured after cool-down,
gives no information on k.

### 6.4 Closed loop vs grid, in silico

![closed loop vs grid](growth-kinetics/out/closed_loop_summary.png)

[`closed_loop.py`](growth-kinetics/closed_loop.py) turns the global model of section 6.2 into a
simulated instrument. Each run draws its own β, λ and k around the model and returns the height
every 15 s for 600 s, with 0.05 µm of sensor noise. The run-to-run scatter is the curve-to-curve
scatter of section 6.2 (×1: final heights vary by about 40 %, as a coefficient of variation; an
upper bound, since it includes model misfit) or a fraction of it (×0.5: about 20 %; ×0.25: about
10 %). For scale, Oliver et al. (2013) measured 15 % over 26 identical runs in their automated
Robofurnace and 31 % for manual growth. The best recipe in the window is 23.0 µm at 796 °C and
2,390 Pa, just below the lifetime cliff; recipes within 90 % of it cover 1.3 % of the window. Each
strategy ran 16 campaigns of 30 runs from the same four random starting recipes (the grid
excepted). Two scores, both in true (noise-free) final height: the recipe the planner would
recommend (the highest Gaussian-process mean among the recipes tested), and the best recipe tested
so far.

| Strategy | Campaigns (of 16) whose best recipe tested reaches 90 % of the best within 30 runs | Recommended recipe after 30 runs (median fraction of the best) |
|---|---|---|
| 4 × 7 grid (the source's design), random order | 0 / 0 / 16 | 0.42 / 0.42 / 0.92 |
| Random recipes | 5 / 5 / 10 | 0.64 / 0.70 / 0.89 |
| Closed loop, final height only | 7 / 7 / 14 | 0.72 / 0.83 / 0.92 |
| Closed loop, in-situ curve | 7 / 11 / 14 | 0.76 / 0.87 / 0.93 |
| Closed loop, in-situ curve and a wrong physics prior | 4 / 6 / not run | 0.62 / 0.66 / not run |

Each cell lists three scenarios: cliff as fitted with scatter ×1, cliff as fitted with ×0.25, and a
softer cliff with ×0.5. Data: [`out/closed_loop.json`](growth-kinetics/out/closed_loop.json) and
[`out/closed_loop_softcliff.json`](growth-kinetics/out/closed_loop_softcliff.json).

What the benchmark says, with its limits:

- **A grid can't get there when the optimum is narrow.** The grid's best point reaches 69 % of the
  best, because the best recipes sit in a thin band below the cliff, between the grid's pressures.
  Its recommendation then falls to 42 %: the Gaussian process smooths over the cliff and ranks the
  grid's best point (800 °C, 2,030 Pa, next to a point beyond the cliff) below a safer one at
  1,420 Pa. Waelder et al. (2024) handle such jumps in catalyst activity with a piecewise Gaussian
  process ("jump regression"), and the instrument's planner should allow for them as well.
- **The closed loop gets closer, but 30 runs don't make it reliable.** On the fitted model,
  final-height-only Bayesian optimization found the target in 7 of 16 campaigns at either scatter
  level, against 5 for random recipes. With the in-situ curve and low scatter it found it in 11 of
  16 (median 14 runs). With 16 campaigns these differences are not significant (Fisher's exact
  test: p = 0.29 for 11 vs 7, p = 0.08 for 11 vs 5). The ORC sweep (64 campaigns of 40 runs per
  setting) is sized to settle them.
- **With a softer cliff, the grid does fine.** The data barely constrain how sharp the cliff is.
  When lifetime falls off gradually (exponent 8 instead of the fitted 56), the grid's best point
  reaches 92 % and every grid campaign gets there. The loop's gain shrinks to getting there sooner:
  with the in-situ curve, its recommendation was already at 91 % (median) after 10 runs, against
  75 % for the grid and 86 % for final-height-only optimization.
- **A wrong prior hurts.** A prior with the cliff pressure, initial rate and lifetime each 30 %
  low (standing in for a model from another reactor) led for the first few runs and then stalled
  near 68 % of the best at both scatter levels. In three campaigns checked by hand, the planner kept
  sampling near the prior's optimum, at about 0.7 of the true cliff pressure, while the true
  optimum sits at 0.94 of it.

What this means for the proposal:

1. The in-silico case for closing the loop depends on how narrow the optimum is, and nobody knows
   that yet for this instrument's chemistry. A first campaign should measure it: a pressure sweep
   at a fixed temperature with the catalyst lifetime measured in situ on every run.
2. The in-situ curve improved the loop only when run-to-run scatter was low, as an automated
   instrument should make it. Its stronger case is scientific: Q-S1, the termination shape.
3. A physics prior from another reactor must stay soft: wide uncertainty, tested early, and
   dropped when the instrument's own runs disagree (section 8, "Service").
4. These numbers come from one paper's model. Quote them as a method and a warning, not as the
   instrument's speed.

### 6.5 Reactor hand calculations

[`reactor/reactor_handcalc.py`](reactor/reactor_handcalc.py), six cases: five agent-proposed (1- and
2-inch quartz tubes, 30 cm hot zone, 750 to 800 °C, 1 atm, 500 to 2,000 sccm) and BYU's published
growth recipe (24 mm tube, 750 °C, 338 sccm ethylene and 311 sccm hydrogen; Sypherd 2019, BYU MS
thesis), which gives 3.4 s, Re = 14 and Gr/Re² = 130, inside the ranges below:

| Quantity | Range over the cases | What it means |
|---|---|---|
| Residence time in the hot zone | 1.7 to 16 s | the gas is hot for seconds before the substrate: enough for gas-phase reactions to matter (Q-S5) |
| Reynolds number | 6 to 26 | laminar |
| Thermal entrance length | 5 to 35 mm | the gas reaches wall temperature within a few cm of the hot-zone inlet |
| Gr/Re² at the inlet | 27 to 5,500 | buoyancy dominates: expect recirculation cells, so the temperature and gas the substrate sees depend on where it sits; CFD (model D) is worth running for the chosen reactor |
| Ethylene converted before the substrate (GRI-Mech 3.0) | 15 to 34 % | **qualitative only**: GRI-Mech is a combustion mechanism; its main product here is ethane from hydrogenation, which a pyrolysis mechanism may not confirm |

## 7. Proof-of-concept tests for simulation's riskiest assumptions

Each gets a full plan in the proof-of-concept skill's format at integration (`poc/`); the
pass criteria are set here, before any data.

| Id | Assumption at risk | Test | Pass | Cost |
|---|---|---|---|---|
| POC-S1 | A spread of catalyst lifetimes (k < 1) also describes the chemistry this instrument will use (ethylene, Fe/Al2O3), so model A is the right prior | grow forests in an existing BYU tube furnace and record height in situ with a camera through the tube wall (or, failing that, interrupted growth at 8 times with 3 repeats each); fit both models | k determined to ±0.05 or better; the two models separated by ΔAICc > 10 on at least 3 of 4 runs, either way | a day of furnace time, a USB camera and lens (to be priced by the in-situ task) |
| POC-S2 | A homogenized FE model predicts flat-punch indentation of an as-grown forest within a factor of 2, so model H can size the mechanical module | indent 3 forests from POC-S1 with a flat punch on an existing indenter at BYU; compare with model H using the modulus from a compression test | measured load at 10 % strain within a factor of 2 of the prediction | instrument time on an existing indenter |
| POC-S3 | ORC can run the job scripts as sized | the three smoke cases on ORC (hand-off note) | each finishes; cost per atom-step within a factor of 2 of the runner's | under 5 core-hours |
| POC-S4 | The closed loop works end to end on simulated devices | the instrument-control task's simulated devices driven by the planner, with model A as the simulated furnace | a 20-run campaign finishes without a person, and every run's record opens without vendor software | runner time |

## 8. Design-for-X notes from simulation

Simulation designs no parts, so the design-for-X skill's part-by-part review (process, insertion
path, fasteners, tools) belongs to the subsystem tasks. The rows below are where a simulation or
hand calculation sets a rule or a number for them. Hazards go to the safety task (issue 25), which
keeps `requirements/risks.csv` and sets each BYU risk level; no level is set here.

| Topic | What simulation says | Action, and who owns it |
|---|---|---|
| Gas safety: purge | Residence times of 1.7 to 16 s and Gr/Re² of 27 to 5,500 (section 6.5): buoyancy drives recirculation cells that can hold gas longer than the mean residence time. Five volume changes take a well-mixed tube from 52 % ethylene (BYU's published recipe) or 60 % hydrogen (the richest hydrogen feed in section 6.5) to 0.35 % and 0.40 %, which is 13 % and 10 % of the lower explosive limits (e^−5 = 0.7 %; limits about 2.7 and 4 vol %, to be checked on the supplier's SDS). Dead zones exchange more slowly than that | until model D runs for the chosen reactor: purge at least 5 tube volumes, counted at room temperature (the slower case), before heating and after growth (agent-proposed); an exhaust gas sensor confirms it at commissioning. Growth system (issue 19), safety (issue 25) |
| Gas safety: exhaust | The feeds are far above the lower explosive limits. Gas-phase reactions convert at most about a third of the ethylene (qualitative), and a 1 mm forest on 1 cm² holds 1 to 10 mg of carbon (density 0.01 to 0.1 g/cm³, agent-proposed) against about 2 g of carbon fed as ethylene in BYU's 5.5 min recipe, so nearly all the ethylene and hydrogen leave through the exhaust | the exhaust line is flammable service up to the dilution or burn-off point that BYU EHS approves: metal tubing, leak-tested, no air ingress. Safety (issue 25) |
| Heat: windows and seals | Optical access for in-situ height puts windows and their seals near hot gas | a 1-D conduction estimate, then model D, gives window and seal temperatures before the seal compound is chosen; seals stay below the compound's rating. Growth system (issue 19) |
| In-situ measurement | The height sensor's noise and rate set what the loop can learn (section 6.3). A constant scale error in height changes only the growth rate β, not λ or k; drift during a run (window coating, thermal motion of the optics) biases all three | requirement for the in-situ task (issue 20): noise ≤ 1 % of the final height, ≥ 10 samples per catalyst lifetime, drift over one run below the noise, and a height reference in the field of view checked every run |
| Automation | In-run decisions need a fit in under a second; model A's fit takes milliseconds. The fit needs height, temperature and gas flows on one time base | the fit runs on the instrument's control computer; one log format, time-stamped from one clock. Autonomy and control (issue 24) |
| Test | [`closed_loop.py`](growth-kinetics/closed_loop.py) already drives a simulated furnace built on model A | the control task's simulated devices reuse model A's fitted parameters, so the loop is tested end to end before hardware (POC-S4). Issue 24 |
| Manufacture and assembly | None from simulation yet | model D before fixtures near the hot zone are drawn; model H sizes the load cell and stage of the mechanical module (issue 21) |
| Service | The fitted parameters belong to one catalyst, gas and reactor. Carbon will coat the tube and windows; simulation does not predict how fast | the planner refits model A after every run and drops the prior once the instrument's own data disagree with it; cleaning intervals come from the first runs |
| Cost | First ORC round about 8,000 core-hours; ORC's allocation and charging rules for this project are not checked | Sterling or Rob to confirm with BYU's Office of Research Computing |

**Not checked here:** robot reach and hand-offs at the furnace (robotics task, issue 23); the laser
class of any in-situ sensor (issue 20); electrical layout; BYU risk levels. No proof-of-concept
test has run.

## 9. Open questions for Rob

1. **Which chemistry will the instrument run first?** Ethylene and hydrogen on Fe/Al2O3, as in
   BYU's CNT-templated microfabrication, or something else (water-assisted, other carbon sources)?
   It decides which published curves to fit next and which force field to look for.
2. **Is there in-situ or time-resolved height data from your existing furnace,** published or
   not, that the model could be checked against (privately, in `private/` if unpublished)?
3. **Which mechanical property matters most** for the questions you care about: modulus,
   buckling stress, recovery after compression, energy dissipated per cycle, or the response of
   infiltrated forests? It decides the FE and mesoscale outputs.
4. **Is infiltration part of the instrument** (in situ, after growth) or done elsewhere? If it is
   in, model I and in-situ mass gain belong in year 1.
5. **Is an MD aim worth it** for this proposal? This plan suggests no core MD aim: a small,
   later effort once a validated Fe-C force field or ML potential exists.
6. **ORC:** does your group already have an ORC account and allocation, and is HPC time charged?
   (The debrief mentions you have been doing more computation.)
7. **Collaborators:** would you want to ask Matthew Maschmann's group (mesoscale growth and
   compression models) or the Hart group about using their codes? Any message would be drafted
   under `outreach/` for Sterling to send; none is drafted yet.
8. **How sharp is the growth window in your furnace?** When you change ethylene flow or
   temperature a little away from a good recipe, does forest height fall off gradually or drop
   suddenly? Section 6.4 found that this decides whether a closed loop beats a designed grid.

## 10. Sources

Literature, with verification status, is in [`literature/references.md`](literature/references.md)
(manual search, 2026-12-09; query log in [`literature/sources.md`](literature/sources.md)). Every
paper cited above is there with its DOI, what was read (full text, abstract or metadata only) and
the numbers taken from it. Edison could not run this session: its API refused the repo's key
(403 at login); the queries and script are in [`literature/edison/`](literature/edison/) for a
follow-up once Sterling renews the API key. Policy: OSTP/OMB M-26-16, [`reference/policy/`](../reference/policy/README.md),
quotes checked against the PDF text on the pages cited.
