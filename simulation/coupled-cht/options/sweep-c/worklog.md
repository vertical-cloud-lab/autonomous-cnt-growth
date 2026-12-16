# Work log: option C across the settings (issue 84)

All times UTC, 2026-12-16, one agent run ([Actions run 49706293694](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49706293694)).
Runner: 4 vCPU. OpenFOAM v2412 in PR 87's image `cnt-cht:2412-ob`, rebuilt from `../../docker/Dockerfile` on this
runner; Python 3.12 venv with Cantera 3.2, SciPy, Matplotlib, gmsh and Pillow; CalculiX and ffmpeg from Ubuntu. The
twin is PR 76's `claude/twin-truth` at 787867a, checked out beside the repo as `TWIN_ROOT`.

- **Asked for:** (Sterling, issue 84) option C's heat transfer, ethylene breakdown and growth across flow, mixture,
  water, preheat and growth-furnace set point; ORC jobs for the full grid with a brief; growth rate and height with
  uncertainty, against BYU's history and the in-situ literature; response surfaces, the operating window, the
  twin's first campaigns and the tests in Rob's tube furnace; Doumont figures and a short unlisted clip.
- **Changed:** this folder (new); `../c_gas1d.py` and `../c_case.py` (additive hooks for another gas and flow, and
  for a precomputed 1D gas history; defaults unchanged and PR 87's outputs byte-identical); `../README.md` (a pointer
  here); `requirements/risks.csv` (RISK-349's cause, controls and evidence); `decisions/decisions.csv` (DEC-341,
  agent-proposed).
- **Found:** in option C the gas chemistry, not the heat transfer, bounds the operating window. The coupon stays
  uniform and the window and seals stay inside their limits in every case; tar and over-cracked ethylene (slow flow,
  or a preheat of 700 °C or more) and slow growth (lean mixtures, 700 °C) rule settings out. Flow is the main lever
  on the window, a preheat costs height in both growth links, and water carries the height through the twin's water
  law. Fixed along the way: draws from the twin's linearized covariance fit its calibration badly (now measured
  widths); the coupon fits' leave-one-out was unstable with too few cases per fit (now at least three spare); the
  1D history overstates tar at low flow (the window's low-flow edge is conservative).
- **Decided (working, for Sterling and Rob):** DEC-341, the starting window and the campaign order; RISK-349's
  control now keeps the preheat off (at most 650 °C) and the flow at 1,000 sccm or more until POC-301 says
  otherwise.
- **Unsure:** the twin's water law (its largest lever, partly assumed constants); which chemistry link holds where
  the gas stays hot for long; the agent-proposed furnace wall profile behind the coupon's offset; the termination
  form (0.5 to 1 times the height); 12 3D cases behind the coupon fits.
- **Next:** the ORC grid ([`orc/BRIEF.md`](orc/BRIEF.md)); the flow series in Rob's tube; POC-301's preheat sweep
  with coupon thermocouples; a water series if a bubbler can be added.

| Time | What | Result |
|---|---|---|
| 03:01 | Read the issue, PR 87's folder, the twin (PR 76), `simulation/growth-kinetics/` and the Edison cold- versus hot-wall synthesis; wrote the 6-hour plan | plan in the issue's progress comment |
| 03:04 | Python 3.12 venv; CalculiX from Ubuntu; PR 87's OpenFOAM image rebuilt; `c_mesh.py` coarse mesh | 213,810 cells, as PR 87 |
| 03:11 | 3D queue started: 12 cases (`doe/c3d_runner.csv`), 3 processes, each case after the first started from `c3_00`'s field | |
| 03:14 | 1D sweep started: 886 cases (`doe/runner_1d.csv`: planes and 512 scrambled Sobol points), one process | |
| 03:15 | Commit e401ea8: driver, design and runners; `c_gas1d.py` and `c_case.py` hooks | PR 87's 1D and chemistry outputs byte-identical with the hooks |
| 03:18 | Twin covariance (`twin_cov.py`) | standard errors match the twin's stored ones (ratio 1.000) |
| 03:21 | Calibration series: Meshot 2009's preheat series through CRECK (`growth.py`) | the species link's BYU anchor: its rate x2.7 and lifetime x0.59 reproduce the calibrated twin at BYU's recipe |
| 03:30 | `c3_00` (recipe A, preheat 750 °C) finished | coupon 737.7 °C, spread 1.9 K, window 615 to 747 °C, 2.85 MPa: PR 87's `c_pre750` exactly |
| 03:35 | Commit 1d54033: growth links, coupon surrogate, ORC jobs; first outputs on 314 1D cases | |
| 03:36 | `c3_01` (700 °C) finished | 687.7 °C, 1.6 K |
| 03:40 | Uncertainty check: draws from the linearized covariance fit the calibration badly (median cost rise 224 against about 40 expected) and put the median height 30 % below the best fit | cause: a few sloppy directions far wider than the cost allows |
| 03:43 | `twin_cov.py scales`: split-normal widths measured along each direction, capped at twice the linear width (79 s) | median ratio to the linear width 0.89; 15 of 78 under 0.5; median cost rise now 38 |
| 03:44 | Importance weights tried | effective sample size 1.7 of 400: recorded in `out/growth/twin_draw_weights.json`, not used |
| 03:45 | Commit 8cdd0de | |
| 03:47 | GitHub token re-minted | |
| 03:46 to 03:49 | BYU's published recipe (311/338 sccm) through option C: 20 1D cases | 5.5 min height 174 µm against BYU's 224 to 633 µm |
| 03:50 | `c3_02` (800 °C) finished | 787.4 °C, 2.3 K |
| 03:58 | Commit 7ece6fa: figures (Doumont checks pass after label and title fixes) | |
| 04:01 | `c3_03` (300 sccm, preheat off) finished | 737.7 °C, 2.0 K |
| 04:09 | Commit a422d77: analysis, clip script, ORC brief | |
| 04:13 | 1D sweep finished | 886 cases, 59 min, 4.0 s per case |
| 04:14 | `c3_11` started on the spare core with one process | failed: OpenFOAM refuses `-parallel` on one process; `run3d.py` now runs serial when `CHT_NP=1`; restarted at 04:16 |
| 04:16 | Growth on all 886 cases, 400 draws | 1.8 s |
| 04:17 | Analysis on all 886 cases | 518 in the window; sensitivities R² 0.55 to 0.95 |
| 04:18 to 04:21 | Figures on the full set: contour labels placed by hand (two overlaps), window labels kept clear of recipe A's dot, the close-up's gaps filled | all nine pass |
| 04:22 | GitHub token re-minted | |
| 04:25 | `c3_04` (2,000 sccm, preheat off) finished after 4,000 iterations (two 1,000-iteration extensions to settle) | 735.1 °C, 2.3 K |
| 04:26 | Commit ea9c31e: all 886 1D cases, `c3_04`, the serial path, figure fixes | |
| 04:29 | `chem3d.py`: CRECK along each 3D case's own growth-zone gas against the 1D history, first 5 cases | within 2 % in height at 1,200 and 2,000 sccm; at 300 sccm the 1D history overstates the hot time (8.6 against 7.3 s) and the tar, so its height is 30 % low |
| 04:30 to 04:40 | The twin's own law judged beside the species link; the BOM's 1 slm controllers as a limit; starting recipe; README results, RISK-349, DEC-341 | 67 pass on the twin's law (all inside the species link's window); 476 of 518 fit the controllers |
| 04:41 | `c3_05` (2,000 sccm, preheat 750 °C) finished after 4,000 iterations | |
| 04:43 | Commit de12d4b: results README, `chem3d.py`, records | |
| 04:45 | ORC brief: the 3D chemistry check moved before packing, with `TWIN_ROOT` named | |
| 04:47 | Commit 25c32e1: README status line and checks, `SOURCES.md` for figures and clip | |
| 04:50 | Chemistry mechanism: the repo's gas-chemistry run (f041611) already compares five mechanisms; cited in Limits rather than rerun (a Norinaga-Deutschmann download was tried, its converter is not in this folder, and the files were deleted) | CRECK underpredicts benzene 2.5 to 17 times at 710 to 770 °C, so the tar here is probably low |
| 04:51 to 04:58 | `profile_check.py`: each furnace's flat zone 50 mm shorter or longer, 1D model and CRECK at six settings, growth at the case's coupon temperature (first try stopped at the growth step, `growth.predict` returns a pair; fixed, the 1D rows now cached) | at 1,500 and 2,000 sccm without preheat the height moves 5 % or less; at 300 sccm or with the 750 °C preheat 1.5 to 1.7 times |
| 04:58 | `c3_11` (C₂H₄:H₂ 4, 2,000 sccm) finished after 4,000 iterations on one core | 731.9 °C, 18 K below the set point |
| 04:59 | Commit 1663b48; GitHub token re-minted | |
| 05:00 | `profile_check.py 3d -50`: recipe A with the 750 °C preheat and both flat zones 50 mm shorter, in 3D, on the free core | see below |
| 05:03 | Close-up and coupon figures: the coupon map's gray scale now runs the same way as the gas scale (darker is hotter; it ran the other way, unlabeled); the tube label raised off the tube | both pass |
| 05:30 | Last 3D case finished (`c3_06` to `c3_10` settled at 2,000 iterations) | offsets 10.7 to 18.1 K, spreads 1.5 to 2.8 K, window tension 2.6 to 3.2 MPa |
| 05:31 | Final pass (`coupon.py` on 12 cases, growth, `chem3d.py`, `profile_check.py`, `analysis.py`, figures, clip) | offset leave-one-out 0.48 K rms (1.2 K at most); 518 of 886 in the window, unchanged; all nine figures and the clip pass |
| 05:33 | `analysis.py` now writes how often the links agree and the Sobol pass rate by flow, which the README had quoted from hand calculations | 90 % at 1,600 to 2,000 sccm (was 92 %); median 3.2 times where the gas stays hot (was 3.4) |
| 05:35 | GitHub token re-minted | |
| 05:52 | Independent cross-check of the README (a second agent read about 240 numbers against `out/`) | 13 mismatches, all small: the summary's 11 to 18 K is the 3D range (the 886 settings give 11 to 16 K); the species figure's 71 % is all alkanes (ethane and methane alone 68 %); benzene "at the outlet" was at the catalyst; 234 for 235 µm; the 92 datasets are run 10's index (the twin fits 27); a wrong style-module path and Docker path; three incomplete statements (band overlap, failure counts overlapping, the profile bracket on the twin's law); `c3_11`'s 42 min |
| 06:05 | Fixed all of them in the README, the species figure (title and label now "alkanes", the split in its notes), the brief and the work logs; `chem3d.py` timed at under 10 s per case (two cases in 10.5 s with start-up) | species figure passes its checks |
