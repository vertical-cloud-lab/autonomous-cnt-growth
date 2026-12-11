# Work log: simulation

Newest at the top. Kept here rather than in the root `worklog.md` because nine sibling runs work in
parallel (DEC-SIM-006); merge at integration.

## 2026-12-11: simulation wave, runs 1 to 10 (PR 42), merged at the integration pass

The ten runs kept their logs in their own folders or hand-offs while they worked in parallel; this pass merged
them here, newest work first within the day. Run 11 (machine-learned potentials) keeps its own log in
`simulation/mlip/`. The integration pass itself is in the root `worklog.md`.

### 2026-12-11, run 3: gas-phase chemistry (simulation/gas-chemistry)
- **Did:**
  - Chose CRECK C1-C3 HT and validated it, with AramcoMech 3.0, ABF, GRI-Mech 3.0 and the
    Norinaga-Deutschmann carbon-CVD mechanism (converted from DETCHEM here), against four published
    data sets: Norinaga 2008 with its measured profile, Plata 2009, Nessim 2009 and Nakashio 1972.
  - Ran plug-flow chemistry with wall heat transfer along the CAD gas path (MTI chart wall profile),
    with convergence, sweeps (preheat, flow, H2, water, O2, substrate zone, MFC reference, recipes),
    run 2's field (versions 0 and 1.1), its mesh, wall-shape and gravity variants and its parcel
    statistics, an uncertainty budget and a sensitivity analysis.
  - Mapped Plata's measured preheater output onto this instrument's settings.
- **Found:**
  - The published thermal treatment (Plata 860 to 1040 C) lies in a 50 to 80 C window of this
    preheater's setting (744 to 870 C at 1200 sccm).
  - BYU's hot-wall treatment needs 768 to 809 C.
  - The cell barely treats the gas (run 2's 3-D field): the preheater alone sets the treatment.
  - Below 800 C the mechanisms disagree 20 times or more on methane. Two steps carry most of it:
    ethyl + ethylene to 1-butene + H, and 1-butene to allyl + methyl (swap test: 69 to 92 % of the
    log gap). Norinaga-Deutschmann lacks the first step.
  - Dosed O2 mostly becomes CO with ethylene present.
- **Decided (working):** CRECK as the base mechanism (agent-proposed).
- **Unsure / blocked:**
  - Edison returned 403.
  - Google Scholar showed a captcha through the Pi.
  - Norinaga-Deutschmann as published cannot be integrated; five reactions were dropped (checked).
  - Not validated on this instrument.
- **Next:** POC-301 gas sampling (with 1-butene, n-butane and propene); run 2's next field.
- **Time:** agent about 3 h 45 min (05:21 to 09:05 UTC), with two literature helpers and one Pi
  full-text helper; person hands-on 0 h.

### 2026-12-11: run 5 (power and utilities), agent run ([Actions run 48719922406](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48719922406))

- **Asked for:** run 5 of the simulation wave on [PR 42](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/42)
  ([`WAVE.md`](WAVE.md)): every powered device with its nameplate, duty cycles over a run, peak and
  mean power, circuits, breakers and plugs, cooling water, exhaust and room heat with the HVAC load,
  UPS for safe shutdown, a time-resolved plot of one run, the facilities BYU must provide, and a check
  of the totals against an independent estimate.
- **Changed:** `simulation/power-utilities/` only, in commits 7f90b02 (folder, BOM scan, Edison
  queries), fc17091 (stage heater and furnace models, weather), 21a8fce (device table, literature),
  6fc12a8 (run and day model, options), ef99dc9 (figures, animation), 5210804 (cell volume from IF-12),
  32b2ada (README, report), b812712 (facilities table, hand-offs), e405c65 (full rerun, grid check,
  video), bae025e (Z+ datasheet, Edison retry), 0cffa46 (pinned requirements, figure sources, this log,
  `check_outputs.py`), 9fb644f (manifests), and the sensitivity commit after it.
- **Found:**
  - The BOM's stage supply (G84, Z20-10-U, 10 A) cannot hold 750 C in the growth gas: the model needs
    12.9 A (124 W DC); on the REQ-310 recipe the supply stalls at 480 C. A 400 W Z+ fixes it.
  - The REQ-310 cycle takes 41.9 min (Monte Carlo P95 45.9; 10.5 % of samples over 45 min). Purging
    6 cell volumes of IF-12's 2.92 L at 1000 sccm (14.1 min) sets the cool step, not the stage's
    cooling (13.5 min to 50 C). Growth sizing S8's 35 min leaves both out.
  - 28.8 kWh a day and 1.2 kW mean for a running campaign (Monte Carlo 26.2 to 33.3 kWh); every
    120 V 20 A circuit under 16 A; 51 W mean and 105 W peak into the cooling water; 0.9 kW mean to
    the room.
  - The 750 cfm of make-up air (13.4 kW heating and 8.0 kW cooling design loads; $1,650 to $3,000 a
    year) is the largest facility load the instrument creates.
  - The UPS holds the safety loads 3.6 h at end of life; adding the supervisor and switch, 1.9 h.
  - The model's stage penalty for Ar/H2 over Ar agrees with Hart 2006 (+18 % against +15 %); for
    He/H2 it does not (+58 % against +25 %).
  - Rank correlations over the Monte Carlo: the stage's heat capacity (agent-proposed 20 to 35 J/K)
    decides whether a run exceeds 45 min (+0.80); the chiller (+0.73), the furnace's holding power
    (+0.44) and the robot's draw (+0.40) decide the daily energy.
  - ERA5 runs 1.8 C colder than NOAA's normal at Provo (24 % more heating degree days); results are
    given both ways.
  - The control envelope's open-below check reads the furnace, which REQ-310 keeps hot, and its cell
    volume is the old 1.66 L hot-wall tube.
- **Decided (working):** cell volume 2.92 L (IF-12; 4.31 L as a sensitivity); a 20 V 20 A stage supply
  for every result except the stated BOM-supply case; the S8 steps with the recipe's 6-volume
  purge-out and 50 C unload as the REQ-310 cycle; opportunity charging of the robot at half power on
  120 V; a small air-cooled chiller (150 W base, COP 1.5) until IF-13 is settled; ERA5 hours shifted to
  NOAA's annual mean for the cost. All agent-proposed; the decisions for people are in
  [`power-utilities/HANDOFF.md`](power-utilities/HANDOFF.md).
- **Unsure / blocked:** Edison refused the API key at login (05:35 and 06:52 UTC); no Edison output
  exists. The lab-browser route through the Pi was not used; the blocked pages are listed in
  `literature/search-log.csv`. Estimates that a measurement should replace: the preheat furnace's
  holding power, the stage's loss in gas (POC-302), the chiller's draw, the robot's duty, the 400 W
  Z+'s input current (5.0 A derived from its datasheet; 5.5 A budgeted).
- **Next:** the hand-offs H1 to H15; Sterling: a new Edison key, the playlist entry for nUaNSfll3oI,
  and sending the HeatWave and Matheson questions if he agrees with them.
- **Time:** agent about 2 h of wall clock (05:21 to about 07:20 UTC), mostly literature and
  nameplates (with helper agents), modeling and checks; person hands-on 0 h.

### 2026-12-11: agent run, simulation wave Run 7 (carbon infiltration), retry ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48719927874))

- **Asked for:** Run 7 of the simulation and analysis wave on PR 42: a CVI model of CNT forests (Thiele modulus,
  Knudsen diffusion), fill against temperature, pressure and time, the in-situ balance signal, validation, and which
  conditions fill uniformly. Retry after the first attempt ran out of allowance.
- **Changed:** `simulation/infiltration/` only (model, calibration, Monte Carlo, checks, figures, video 6Y7mZ1Fr5BY
  unlisted, `README.md`, `HANDOFF.md`, `out/MANIFEST.json`).
- **Found:** uniform fill (0.9 or more) with the gas preheater off up to about 880 C for forests up to 2 mm, +/-50 C over
  the tortuosity range; the cap that limits BYU's furnace infiltrations matches no gas species in three mechanisms at
  the fitted reaction probability (slow-reacting PAH are the nearest candidate); the balance resolves the deposition
  rate to 3 % in 1 min and, with the preheater off, the forest's tortuosity to 1 % from one run. All simulation.
- **Decided (working):** tortuosity sampled 0.54 to 4.4 until measured; DEC-410 and DEC-411 proposed, not accepted.
- **Unsure / blocked:** the capping precursor's identity; the forest's tortuosity (BYU's data lean to 1 or below);
  Edison returned 403 on every call (the key needs regenerating).
- **Next:** hand-offs H1 to H11 at integration; the preheater on/off experiment on sister chips.
- **Time:** agent about 4 h (this retry) on literature, modeling, checks and write-up; person hands-on 0 h.

### 2026-12-11: agent run 9 of the simulation wave ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48719933493))

- **Asked for:** mesoscale forest compression with LAMMPS `mesocnt`, the supercomputer production
  round, population and collective growth-termination models fitted to published curves, which in-situ
  measurements discriminate them, validation with uncertainty (PR 42, simulation wave hand-off).
- **Changed:** `simulation/mesoscale/` (new: termination models and fits, `mesocnt` validation, forest
  driver, rate test, analysis, animation, LAMMPS patch, digitized data, literature) and
  `simulation/orc/mesocnt-forest/` (rebuilt on the validated driver, two-phase plan, smoke case run).
- **Found:** three bugs in LAMMPS `angle_style mesocnt` (patched; stock 44 times too stiff in a
  cantilever); the old ORC input marked every node as a tube end; runner forest loading is
  rate-dominated; height alone cannot separate a collective from a synchronous stop, height plus areal
  mass separates all six hypotheses (48 of 48); absorbance growth curves track mass, not height; with the
  right punch, REQ-501's 1 N covers 20 of 22 measured as-grown forests; at the sweep's rate, forest stress
  scales linearly with tube density to 2 % strain and as n_A^1.2 at 10 % (seed spread 1 to 8 %); 200 nm
  tubes kink at slow rates and came in at 0.77 times a prediction scaled from 100 nm (written before
  the run), but second seeds moved 16-tube forests' mean stress by 5 to 45 % (the 100 nm one kinked
  where the first did not), so the test is inconclusive; phase 1 now measures each height on 256 tubes, with a second seed, and
  extends the 200 nm series.
- **Decided (working):** forests loaded by damped dynamics (minimizers stall on `mesocnt`); most of the
  sweep's slow, seed, size and temperature runs skipped for a rate test (two sweep and three rate-case
  second seeds run at the end, the slowest stopped for time); waviness dropped from the production grid
  (`agent-proposed`, HANDOFF.md).
- **Unsure / blocked:** Edison refused the key (403); ACS, AIP, RSC, Wiley and ScienceDirect full text
  blocked or behind a captcha (not solved); no quasi-static number for 200 nm tubes on a runner (an
  exact three-point fit gives about 0.013 MPa, untested).
- **Next:** Sterling hands `simulation/orc/mesocnt-forest/` phase 1 to a byu-vcl ORC run; Sterling and
  Rob decide the REQ-404 basis and the REQ-501/504 punch rule.
- **Time:** agent about 4.9 h (05:21 to about 10:15 UTC) on literature, validation, simulation and writing; person hands-on 0 h.

### 2026-12-11, run 1 (thermal FEA, CalculiX; simulation/thermal-fea)

- Steady cases at 550 to 950 C with variants, mesh and time-step studies, heat-up and cool-down transients, viewport
  stress, V1 to V6 validations; ray-traced view factors replace CalculiX's. Design variants: Mo carrier, filled
  recess, coil turns on the stage arm, the glass's clear band, a sapphire window and a fused-silica heat-shield
  disc. Results: `simulation/thermal-fea/README.md`; video 9llcqAjKY5E (unlisted).

### 2026-12-11, run 2 (CFD, OpenFOAM; simulation/cfd)

- The preheat tube (axisymmetric, with a 3-D buoyancy check) and the cold-wall cell (3-D): residence and exposure
  statistics, the feed-step response at the coupon, the viewport purge and a purged sleeve, the coupon's conduction
  model, the quartz's gas-driven stress. Validation: Graetz heat-up, laminar residence-time distribution,
  Taylor-Aris dispersion, conservation. Results: `simulation/cfd/README.md`; video UWSB8qE522E (unlisted).

### 2026-12-11, run 4 (structural; simulation/structural)

- Own frame and plate FE, cross-checked in OpenSees: the growth bench's modes as designed and with bracing options,
  gate push, robot collision, tipping, floor vibration to image motion and probe force, the camera bracket; 49
  closed-form checks. Results: `simulation/structural/README.md`; video xIZ3ji1UkRA (unlisted).

### 2026-12-11, run 6 (forest mechanics; simulation/forest-mechanics)

- 05:21 to about 10:00 UTC: four forest classes calibrated (Hutchens, Lu, Raney 50 % and 0 % H2), blind check
  against Lu 2012 flat-punch indentation (0.50 to 0.62 MPa against 0.50 to 0.60 MPa), sizing of the cells, stage
  and frame, CalculiX foil bending and cool-down curl, animation LBn3Eg3URN0 (unlisted). Details in
  `simulation/forest-mechanics/WORKLOG.md`.

### 2026-12-11, run 8 (reactive MD, ReaxFF; simulation/md)

- Screen of five ReaxFF sets and Zou 2012's test cases; Islam et al. 2016 chosen (trends only). 8 temperature
  runs, 2 size runs and 9 carbon-adatom runs (760 ps and 360 ps of production MD); Arrhenius ranges for the
  surface steps; an ORC round of 84 tasks prepared, not run. Results: `simulation/md/README.md`; video
  lNUyHCY8pFQ (unlisted).

### 2026-12-11, run 10 (validation data; simulation/validation-data)

- Published datasets in eight topic folders (growth, gas chemistry, heat, furnace, mechanics, MD and mesoscale,
  CVI, in-situ mass), each with its source, page and reading uncertainty, checked by `check_datasets.py` and spot
  checks against the sources; hand-offs H1 to H16. Results: `simulation/validation-data/README.md`; video
  -cetVXF_L0I (unlisted).

## 2026-12-09: agent run ([Actions run 48254354039](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254354039))

- **Asked for:** task 6 of 10 from the issue 9 kickoff ([issue 22](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/22)):
  simulation plan with a feasibility study for BYU's supercomputer, how each model feeds the loop,
  and one small runnable model with an animation.
- **Changed:** `simulation/` only: `plan.md`; `growth-kinetics/` (data recovery, kinetics fits,
  sensor sizing, closed-loop benchmark, animation); `reactor/` (hand calculations); `orc/` (three
  job scripts with smoke tests and a hand-off note); `literature/` (manual references; Edison
  queries and script); this log and `decisions.csv`.
- **Found:**
  - 25 in-situ growth curves recovered exactly from the vector figure of arXiv:0708.1682v2
    (1,003 of the figure's 1,004 markers; the other is the legend symbol).
  - A spread of catalyst lifetimes beats one lifetime on 24 of 25 curves (k median 0.67).
  - Global model, leave-one-out: 35 % median error on an unseen recipe's final height.
  - Sensor needs ≤ 1 % noise and ≥ 10 samples per lifetime to measure k.
  - Lab-size tube reactors are laminar but buoyancy-dominated at the inlet.
  - LAMMPS's only Fe/C/H ReaxFF file is an Fe/O/water set.
  - ReaxFF costs about 12 katom-steps/s per core and mesocnt about 200 knode-steps/s per core,
    measured on the runner.
  - In-silico closed loop (16 campaigns of 30 runs each): on the fitted model, the best recipe tested
    reached 90 % of the best in 0, 5, 7 and 7 campaigns (grid, random, final-height loop, in-situ
    loop) at full scatter and 0, 5, 7 and 11 at a quarter of it; a deliberately wrong prior got 4
    and 6 and stalled at its own optimum. With a softer cliff the grid got there in 16 of 16. None
    of the loop-vs-random differences is significant at 16 campaigns.
  - The manual reference check found the plan's forest-density range unsupported as written
    (now 10^9 to over 10^13 per cm², sourced) and four wrong details in the citation list given to
    it (Pathak 2009 is about SiC-derived brushes; Fazio 2011 is a conference paper; Ding 2004's
    title; Plata 2010's alkynes were added cold). None of those four was in the plan.
  - BYU's published growth recipe (Sypherd 2019 thesis) is in the reactor cases: 3.4 s residence
    time, Re = 14, Gr/Re² = 130.
- **Decided (working):** DEC-SIM-001 to 006 (all agent-proposed). Tried and dropped: a global fit
  to all points at once (poor local minimum, optimum pressure falling with temperature) and a
  Gaussian ridge of lifetime in ln P (same direction problem); the closed-loop benchmark's first
  run used the highest single observation as the recommendation, replaced by the GP mean plus a
  best-tested score.
- **Unsure / blocked:**
  - Edison refused the repo's API key (403 at login), so no Edison job ran; Sterling needs to
    renew the key.
  - The chemistry the instrument will run is not decided (open question for Rob).
  - ORC allocation and charging are unknown.
  - The global model's cliff sharpness is poorly determined; the benchmark also ran with a
    softer cliff.
- **Checks:** `check_all.py` passes (three output manifests; it found nothing else to check under
  `simulation/`). The manifest check failed as it should on a planted fault (one byte appended to a
  copy of the reactor JSON). cringe-filter: 0 errors on the plan and the READMEs. The closed-loop
  sweep's ORC cost was corrected from "under 50" to about 100 core-hours at most, using the
  runner's measured timings.
- **Next:** POC-S1 (in-situ height in an existing furnace) to test model A on the instrument's
  chemistry; refit on ethylene data; hand the ORC smoke cases to Sterling; rerun Edison's queries
  once the API key works.
- **Time:** agent wall clock about 1 h 25 min (07:43 to about 09:10 UTC), plus a parallel
  reference-check helper for about 45 min, on literature, data recovery, modeling, job scripts and
  writing; person hands-on 0 h.
