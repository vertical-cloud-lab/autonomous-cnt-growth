# Run 11: machine-learned interatomic potentials (MLIPs) for CNT nucleation, growth and catalyst deactivation

**Status (2026-12-11):** run 11's results for Rob and Sterling. The potential choice and the fine-tuning plan
below are proposals: nothing here is decided. Everything ran on the GitHub runner's 4 CPU cores. The GPU
production runs on BYU's ORC are prepared, not run ([`orc/`](orc/)).

The question run 11 serves is Q-S1 in [`../plan.md`](../plan.md): how a forest stops growing. Molecular
dynamics (MD) can say why *one* catalyst particle stops, which the instrument's in-situ height, mass and
Raman signals can then test ([`science_case.md`](science_case.md)). MD is only as good as its potential.
So the first job was to find out which potential, if any, gets Fe-C-H chemistry right at 700 to 900 °C.

## 1. Error table

Each potential was run through the same tests against DFT (PBE unless noted) and experiment. The table
below shows the best of each family plus DeepCNT-22. All 13 potentials are in
[`results/benchmark_table.md`](results/benchmark_table.md) (CSV: [`results/benchmark_table.csv`](results/benchmark_table.csv)),
and the heatmap is [`results/benchmark_heatmap.png`](results/benchmark_heatmap.png).
✗ marks a value outside max(tolerance, reference uncertainty).

<!-- table:start -->
| Quantity | Unit | Reference (unc.) | Tol. | Num. unc. | 7net-mf-ompa-omat | grace-2l-oam | orb-v3-c-inf-omat | mace-mpa-0-m | mattersim-5m | deepcnt-22 | ReaxFF (Zou 2012, published) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bcc Fe lattice constant | A | 2.832 (0.005) | 0.015 |  | 2.85 | 2.84 | 2.84 | 2.88 ✗ | 2.84 | 2.75 ✗ | 2.84 |
| bcc Fe bulk modulus | GPa | 198 (15) | 20 |  | 206 | 157 ✗ | 137 ✗ | 207 | 177 ✗ | 168 ✗ |  |
| fcc - bcc Fe (magnetism-dependent) (not scored) | eV/atom | 0.1 (0.05) | 0.05 |  | 0.116 | 0.117 | 0.119 | 0.118 | 0.149 | 0.00796 | 0.137 |
| Fe3C formation energy vs bcc Fe + graphite | eV/f.u. | 0.2 (0.04) | 0.1 |  | 0.185 | 0.16 | 0.201 | 0.215 | 0.267 | 0.0167 ✗ | 0.258 |
| Fe3C cell volume error vs PBE | % | 0 (0.5) | 2 |  | 0.657 | 0.438 | -0.703 | 0.542 | 0.0416 | -3.83 ✗ |  |
| C solution energy, octahedral site of bcc Fe, vs graphite | eV | 0.74 (0.1) | 0.1 | 0.0577 | 0.86 ✗ | 0.834 | 1.1 ✗ | 1.07 ✗ | 1.37 ✗ | 1.8 ✗ |  |
| C migration barrier in bcc Fe (tetrahedral saddle) | eV | 0.86 (0.05) | 0.1 | 0.00858 | 0.721 ✗ | 0.674 ✗ | 0.688 ✗ | 0.597 ✗ | 0.721 ✗ | 0.398 ✗ |  |
| C solution energy in fcc Fe (magnetism-dependent) (not scored) | eV | 0.2 (0.35) | 0.35 |  | 0.369 | 0.144 | 0.33 | 0.854 | 0.163 | 1.66 |  |
| C vacancy in Fe3C (vs graphene) (not scored) | eV | n/a | 0.2 |  | 0.577 | 0.531 | 0.445 | 0.427 | 0.586 | 0.78 |  |
| Fe(110) surface energy | J/m2 | 2.45 (0.05) | 0.15 |  | 2.45 | 2.71 ✗ | 2.68 ✗ | 2.36 | 2.17 ✗ | 3.09 ✗ |  |
| Fe(100) surface energy | J/m2 | 2.5 (0.05) | 0.15 |  | 2.53 | 2.78 ✗ | 2.44 | 2.51 | 2.3 ✗ | 3.11 ✗ |  |
| C on Fe(110), vs graphite (0.11 ML) | eV | -0.065 (0.1) | 0.15 | 0.0538 | 0.0687 | -0.444 ✗ | -0.534 ✗ | 0.488 ✗ | 0.729 ✗ | -0.0129 |  |
| C on Fe(100) hollow, vs graphite (0.11 ML) | eV | -0.49 (0.1) | 0.15 | 0.0538 | -0.00735 ✗ | -0.642 ✗ | -0.192 ✗ | 0.151 ✗ | 0.391 ✗ | -0.455 |  |
| C subsurface minus surface, Fe(100) | eV | 1.18 (0.1) | 0.15 | 0.0538 | 1.1 | 1.35 ✗ | 1.2 | 1.36 ✗ | 0.995 ✗ | 1.9 ✗ |  |
| H on Fe(110), vs 1/2 H2 | eV | -0.72 (0.05) | 0.1 |  | -0.874 ✗ | -0.809 | -0.961 ✗ | -0.64 | -0.453 ✗ |  | -0.466 ✗ |
| H solution energy, tetrahedral site of bcc Fe, vs 1/2 H2 | eV | 0.2 (0.03) | 0.1 |  | 0.142 | 0.182 | 0.249 | 0.396 ✗ | 1.1 ✗ |  |  |
| C2H2 adsorption on Fe(100) (PW91 + ZPE) | eV | -2.83 (0.3) | 0.3 |  |  |  |  |  |  |  |  |
| C2H4 adsorption on Fe(100) (PW91 + ZPE) | eV | -0.83 (0.3) | 0.3 |  |  | -1.5 ✗ |  |  |  |  |  |
| C2H2* -> 2 CH* barrier, Fe(100) (constrained C-C drag, highest point) | eV | 1.25 (0.1) | 0.15 |  |  |  |  |  |  |  |  |
| C2H2* -> 2 CH* barrier, Fe(100), climbing-image NEB from the drag frames (check) (not scored) | eV | 1.25 (0.1) | 0.15 |  |  |  |  |  |  |  |  |
| C2H2* -> 2 CH* reaction energy, Fe(100) (PW91 + ZPE) | eV | -0.64 (0.15) | 0.2 |  |  |  |  |  |  |  |  |
| C2H2* -> C2H* + H* barrier, Fe(100) (studies disagree) (not scored) | eV | 0.67 (0.29) | 0.3 |  |  |  |  |  |  |  |  |
| C2H4* -> C2H3* + H* barrier, Fe(100) (one study) (not scored) | eV | 0.38 (0.15) | 0.2 |  |  |  |  |  |  |  |  |
| diamond - graphene | eV/atom | 0.128 (0.01) | 0.03 |  | 0.14 | 0.115 | 0.128 | 0.123 | 0.128 | 0.336 ✗ |  |
| C60 - graphene | eV/atom | 0.4 (0.03) | 0.05 |  | 0.38 | 0.37 | 0.44 | 0.368 | 0.403 | 0.507 ✗ |  |
| CNT curvature energy, E = C/d^2 | eV A2/atom | 8.4 (0.4) | 0.8 |  | 8.29 | 7.81 | 8.57 | 8.11 | 7.81 | 8.44 |  |
| graphene zigzag edge (unpassivated) (not scored) | eV/A | n/a | 0.1 |  | 1.17 | 1.02 | 1.27 | 1.2 | 1.15 | 1.1 |  |
| graphene armchair edge (unpassivated) (not scored) | eV/A | n/a | 0.1 |  | 1.03 | 0.96 | 1.11 | 1.16 | 1.04 | 0.995 |  |
| force RMSE on the DeepCNT-22 DFT test subset (optB86b-vdW), structures every model has (not scored) | eV/A | n/a | 0.5 |  |  | 0.42 ± 0.0091 | 0.264 ± 0.0054 |  | 0.494 ± 0.053 | 0.316 ± 0.0074 |  |
| energy RMSE on the DeepCNT-22 test subset, same-composition configurations (means removed), structures every model has (not scored) | meV/atom | n/a | 30 |  |  | 44.2 ± 7.1 | 18.4 ± 1.7 |  | 37.1 ± 4.3 | 13.9 ± 1.9 |  |
| **score (RMS of error/tol.) ± bootstrap SD** | | | | | **1.09** ± 0.28 | **1.36** ± 0.17 | **1.73** ± 0.29 | **2.04** ± 0.35 | **3.55** ± 0.79 | **4.52** ± 0.86 |
| score, Fe-C bulk | | | | | 0.88 (6) | 1.24 (6) | 2.04 (6) | 2.17 (6) | 2.69 (6) | 5.40 (6) |
| score, Fe surfaces and C on Fe | | | | | 1.51 (5) | 1.74 (5) | 1.81 (5) | 2.59 (5) | 3.72 (5) | 3.42 (5) |
| score, H and hydrocarbons | | | | | 1.16 (2) | 1.39 (3) | 1.74 (2) | 1.50 (2) | 6.64 (2) |  |
| score, carbon nanostructures | | | | | 0.34 (3) | 0.61 (3) | 0.48 (3) | 0.43 (3) | 0.43 (3) | 4.19 (3) |
| within tolerance | | | | | 12/16 | 9/17 | 9/16 | 9/16 | 6/16 | 3/14 |
| CPU s per force call, 54-atom Fe | s | | | | 4.04 | 0.27 | 0.59 | 1.11 | 0.40 | 0.02 |

Num. unc.: the largest change in any of mattersim-1m, orb-v3-c-inf-omat on going from 54 to 128 Fe atoms, tightening fmax from 0.02 to 0.005 eV/A, or going from a 4- to a 6-layer slab (`bench/convergence.py`). Group scores give the number of quantities in parentheses. Bootstrap SD: 1,000 resamples of the quantities.
<!-- table:end -->

How to read it:

- **Reference (unc.)** is the recommended DFT or experimental value and the spread between studies, from
  [`literature/reference_values.md`](literature/reference_values.md). It has 146 values, 105 of them checked
  in the full text. The ids are in the CSV.
- **Tol.** is how close a potential must be for growth questions. For example, 0.1 eV on a barrier is a
  factor of 3 in rate at 800 °C.
- **Num. unc.** is the numerical uncertainty of the tests themselves (section 3).
- **Score** is the RMS of (error / max(tol., unc.)) over the scored quantities a potential has, so 1 means
  "on average at the edge of tolerance". The ± is a bootstrap over quantities. The group scores show
  which jobs a potential is fit for, and the number of quantities is in parentheses. A potential missing
  a group (DeepCNT-22 has no hydrogen) is scored on the rest only.
- **ReaxFF (Zou 2012, published)** gives the published Fe/C/H ReaxFF numbers that map onto these
  quantities (run 10's transcription in `../validation-data/md-mesoscale/`). It is not computed here:
  run 8 owns the ReaxFF choice and had not committed a force-field result when this run ended.

## 2. The pick, per job

<!-- pick:start -->
A proposal, per job; nothing here is decided. The groups in the table are what each job needs: Fe-C
(carbon in and on iron), Fe, H, and carbon (graphene, nanotubes).

| Job | Proposed potential | Why | What it gets wrong | Check |
|---|---|---|---|---|
| J1 carbon supply (Fe-C, 10 to 160 ns per run) | **DeepCNT-22** | trained on DFT of CNT growth on Fe particles (optB86b-vdW); the lowest energy error on its own test set (13.9 meV/atom, same-composition configurations); in LAMMPS it is cheap enough for 100 ns runs (13 steps/s on one CPU core here) | bulk Fe-C, which it never saw: C solution energy in bcc Fe 1.80 eV (DFT 0.74), migration barrier 0.40 eV (0.86), bcc lattice constant 3 % short; no H. Its partitions are trends, not numbers | J1x: the same carbon supply with ORB-v3-c-inf-MPA (about 3 GPU-hours). Of the foundation potentials it has the best carbon-on-iron values (C on Fe(110) and C below the Fe(100) surface within tolerance; C solution energy in bcc Fe 0.89 eV against 0.74), an energy error on DeepCNT-22's test set second only to DeepCNT-22 (15 meV/atom) and a force error 0.01 eV/Å above the lowest. It is also the J2 candidate, so J1x checks that J2's potential gives J1's partition without H |
| J2 C2H4 + H2 on Fe55 | <!-- j2pick -->pending the scission barriers | | | |
| J3 melting | **DeepCNT-22 and the J2 pick** | two potentials with independent training data; if both put the solid-liquid change at the same temperature, that is the number | DeepCNT-22's Fe surface energies are 25 % high and its bulk modulus 15 % low | the carbon-free particle melts within 100 K of the runner's estimate, and carbon lowers the melting point (`orc/README.md`) |

**Fine-tuning plan** (only if Rob wants a mechanism aim; each stage has a gate before the next):

- **Why it would be needed.** No tested potential handles Fe-C-H at DFT accuracy.
  - The foundation potentials are systematically soft where growth is decided. The best of them put
    the C migration barrier in bcc Fe at 0.67 to 0.73 eV against 0.86 eV, so carbon diffuses 4 to 8
    times too fast at 800 °C. The rest go down to 0.25 eV. Nine of the 16 bulk moduli are 20 to 75 %
    below the 198 GPa reference.
  - This is the pattern Deng et al. found in universal potentials and corrected by fine-tuning on a
    handful of high-energy structures (npj Comput. Mater. 11, 9 (2025), doi:10.1038/s41524-024-01500-6;
    `verified-full-text` in the survey).
  - DeepCNT-22 has no hydrogen at all.
- **Stage 0 (no DFT, now):** J1 and J3 with DeepCNT-22, J1x as the cross-check, and J2 with the
  foundation potential above, all read as trends.
- **Stage 1, pilot** (about 200 structures, about 20,000 core-hours on ORC CPU nodes):
  - Spin-polarized PBE single points of two kinds of structure:
    - the benchmark's own structures where the potentials miss: C at the octahedral and tetrahedral
      sites of bcc Fe, the C2H2 scission drag frames on Fe(100), and C2H2 and C2H4 adsorption;
    - frames from J1x and J2 where the three best potentials disagree most on forces (query by
      committee).
  - Fine-tune the J2 pick, or a MACE model: MACE's multi-head fine-tuning replays pre-training data,
    which guards against forgetting what the model already knew.
  - Rerun the static suite and the drag.
  - Gate: the migration barrier within 0.1 eV, the scission barrier within 0.15 eV, and the force
    error on DeepCNT-22's test set no worse.
- **Stage 2, active learning** (2,000 to 7,000 structures, 0.1 to 0.5 million core-hours):
  - Iterate on J1- and J2-like trajectories at 973 to 1173 K: Fe55 and larger particles, carbon caps,
    CNT-Fe interfaces, H2 and C2H4.
  - Precedents:
    - FT2DP fine-tuned DPA-2 on 30,656 Fe-C-H-O frames (Liu et al. 2025, doi:10.20517/jmi.2024.105).
    - Khazieva et al. fine-tuned an Fe-Cr-C DeePMD model with 600 spin-polarized structures on top
      of about 5,000 (2025, doi:10.1103/913y-p6qf).
- **Stage 3, catalyst loss (M2) only:** Fe on Al2O3. None of the tested potentials has it; it would
  be a separate DFT campaign.
- **One functional:**
  - The new data would be spin-polarized PBE, the foundation models' level.
  - DeepCNT-22's optB86b-vdW data can join only through a multi-head model, as MACE's multi-head
    fine-tuning does.
<!-- pick:end -->

## 3. Uncertainty

<!-- unc:start -->
Four kinds of uncertainty, each shown where it applies:

- **Reference.** The spread between DFT studies, or one study's stated error (the "unc." in the
  table's reference column). A potential is only marked wrong (✗) when it misses by more than the
  larger of that spread and the tolerance.
- **Numerical.** The largest change in a value when the test is tightened: 54 to 128 Fe atoms, fmax
  0.02 to 0.005 eV/Å, a 4- to 6-layer slab (`bench/convergence.py`, run on MatterSim-1M and
  ORB-v3-c-inf-OMAT; "Num. unc." column). It is 0.06 eV for the C solution energy, 0.01 eV for the C
  migration barrier and 0.05 eV for C on Fe(100), all below the tolerances.
- **C-C scission barrier.** The drag gives the highest point along the C-C distance. That is an
  upper bound on the saddle, because the other coordinates relax at each fixed distance and can jump
  between valleys. Near the top the scan steps 0.02 Å, which leaves at most about 0.07 eV of the
  climb unsampled (slopes there are 3 to 4 eV/Å).
- **Statistical.**
  - The ± on each score is a bootstrap over the quantities a potential has (1,000 resamples). It is
    0.2 to 0.3 for the leading potentials, so their order in the table is not significant. The pick
    rests on the groups that matter for each job, not on the overall rank.
  - The ± on the test-set errors is a bootstrap over structures (200 resamples). All potentials are
    compared on the same structures: the slowest SevenNet models ran every second one, and the table
    uses only the structures every model has.
  - For the MD, two seeds per condition. The spread between them is in the MD table (section 4).
<!-- unc:end -->

## 4. Runner MD: what bears on termination

<!-- md:start -->
<!-- md:end -->

## 5. GPU production on ORC (prepared, not run)

[`orc/README.md`](orc/README.md) has the job scripts, inputs, checks and sizing; [`orc/BRIEF.md`](orc/BRIEF.md)
is the ready-to-post brief for the approval-gated ORC session (named in words on purpose). In short:

| Job | What it answers | Potential | L40S GPU-hours |
|---|---|---|---|
| J0 smoke | does every candidate reproduce the runner's energies on the GPU (all 18 in [`orc/ref_energies.json`](orc/ref_energies.json)), and how fast is each on the production systems? Its speeds rescale the rest | the nine candidates for the pick | 1.5 |
| J1 carbon supply (LAMMPS, 20 runs packed 4 per card) | the feed rate per particle above which carbon covers the particle instead of dissolving, k*(T), at 1000 to 1300 K and down to Hedman's 0.5 C per ns | DeepCNT-22 | 170 (j1a 11, j1b 53, j1c 106) |
| J1x cross-check (4 tasks) | does a second potential give the same partition at the runner grid's 1 C per ps and at 0.1 C per ps? | ORB-v3-c-inf-MPA | 3 |
| J2 C2H4/H2 (6 tasks, 0.5 ns) | decomposition, carbon delivered per ns, whether H removes surface carbon | the J2 pick (section 2) | 38 |
| J3 melting (6 tasks) | solid, surface-melted or liquid at growth temperatures, with 0, 10 and 17 at% C | DeepCNT-22 and the J2 pick | 10 |
| **Total** | | | **about 220** |

These are estimates before J0, from the runner's speeds scaled by published GPU speedups
([`orc/size_jobs.py`](orc/size_jobs.py)); `orc_mlip.sh size` redoes the table from J0's measured speeds.
The brief lets the gated session start J0 and then three small slices on its own (J1a, J3 and J1x, about
24 GPU-hours, each only if J0's rescaled cost stays under a cap). J1b, J1c and J2 (about 200 GPU-hours)
wait for Sterling's go-ahead. The LAMMPS input for J1 ran on the runner's CPU with the DeePMD plugin
(10 carbon atoms deposited, 9.4 steps/s), and `orc_mlip.sh pack` was tested on a mock results tree.

## 6. Science case (Q-S1)

[`science_case.md`](science_case.md) lists four ways a particle can stop (encapsulation, catalyst loss,
phase change, collective stop). It gives the mark each leaves on the height curve, mass gain and Raman
D/G, and says which ones these potentials can simulate.

<!-- sci:start -->
What run 11 adds, in short:

- **Encapsulation (M1) is the mechanism these potentials can test now.** DeepCNT-22 was trained on
  carbon on Fe clusters, and on its own DFT test set its energy error is the lowest; three ORB v3 models
  have lower force errors (section 1). A foundation potential cross-checks it on two J1 conditions (J1x). The number
  to compute is k*(T): the carbon feed per particle above which surface carbon forms networks instead of
  dissolving.
- **The runner MD shows the trend M1 needs, at feeds far above experiment** (section 4). Fe55 takes up
  a limited amount of carbon, after which new carbon stays on the surface in C-C bonds; networks of 5 or
  more C appear sooner at the faster feed and later at the higher temperature. That is the direction
  "k* rises with T" predicts, from one seed per condition so far.
- **Phase change (M3)** is partly in reach (J3 melting with DeepCNT-22 and the J2 pick). **Catalyst loss
  (M2)**, Fe on alumina, needs new DFT data (fine-tuning stage 3), and the **collective stop (M4)** is
  mesoscale (run 9).
- **The test only this instrument can run** is a supply sweep at two or three substrate temperatures,
  with in-situ height and mass on the same forest. M1 predicts the lifetime to fall once the supply per
  particle passes k*(T); catalyst loss predicts it flat. Converting the supply to atoms per particle per
  second needs the forest's density, so the in-situ mass is part of the measurement. A timed C2H4 cut
  when the growth rate halves (SQ-01) then separates covered particles (they stay dead) from a supply
  limit (growth recovers).
<!-- sci:end -->

## 7. Visuals

<!-- viz:start -->
Figures (made by [`viz/figures.py`](viz/figures.py) from the committed JSON; colors from the validated
palette, with pass and fail also shown by marker shape):

| Figure | What it shows |
|---|---|
| [`results/benchmark_heatmap.png`](results/benchmark_heatmap.png) | every potential's error on every quantity, in units of max(tol., unc.) |
| [`results/key_quantities.png`](results/key_quantities.png) | eight quantities that matter most for growth (C in bcc Fe, C and H on Fe surfaces, H in Fe, the C2H2 scission barrier, Fe3C, CNT strain), each potential against the reference band |
| [`results/deepcnt22_testset_errors.png`](results/deepcnt22_testset_errors.png) | force and energy errors on DeepCNT-22's DFT test set, on the structures every model was run on, with bootstrap SDs |
| [`results/csupply_grid.png`](results/csupply_grid.png) | the runner MD of section 4: the fraction of carbon dissolved and in networks as it is fed to Fe55 |
| [`results/csupply_partition.png`](results/csupply_partition.png) | the same for the 1 C per ps runs, every class |

![Errors on DeepCNT-22's test set](results/deepcnt22_testset_errors.png)

Videos, unlisted because the results are partial ([`results/videos.md`](results/videos.md), rendered by
[`viz/animate.py`](viz/animate.py); Sterling adds them to the playlist "Autonomous CNT growth instrument:
design progression", which the upload token can't edit):
<!-- videos:start -->
- [FOtW2JpmjLY](https://www.youtube.com/watch?v=FOtW2JpmjLY): carbon fed to Fe55 at 1100 K, 2 C per ps
  (DeepCNT-22).
- [IDQ7El2zPKY](https://www.youtube.com/watch?v=IDQ7El2zPKY): the same at 4 C per ps, where the first
  carbon network forms earliest (37 C).
<!-- videos:end -->
<!-- viz:end -->

## 8. Literature, and what was blocked

- [`literature/survey.md`](literature/survey.md): MLIPs for CNT growth on Fe, Co and Ni (DeepCNT-22 and
  others), Fe-C and Fe-C-H potentials and DFT data sets, the foundation potentials (licenses, training
  data, published benchmarks, fine-tuning results), and GPU throughput. It has 99 references
  ([`literature/references-survey.bib`](literature/references-survey.bib)), each tagged
  `verified-full-text`, `abstract-only` or `model-card`. Queries are logged in
  [`literature/sources-survey.md`](literature/sources-survey.md).
- [`literature/reference_values.md`](literature/reference_values.md) and `.csv`: the 146 reference values
  behind the error table ([`literature/sources-reference-values.md`](literature/sources-reference-values.md)).
- **Edison:** the platform refused the API key (HTTP 403 at login). The four queries are ready to rerun
  ([`literature/edison/`](literature/edison/)).
- **Google Scholar** showed a reCAPTCHA through the lab Pi at 04:56 UTC, so this run stopped using it.
  ACS, ScienceDirect, AIP and RSC pages showed bot checks through the Pi, and the runs stopped at each.
  Those papers are `abstract-only` unless an open copy was found.
- **UMA** (Meta's fairchem models) is gated on Hugging Face (manual approval, sign-in). This run does not
  sign in, so UMA and eSEN are not benchmarked. Sterling could request access and stage the weights.

## 9. Reproduce

```bash
bash env/install_envs.sh                       # one uv venv per family in ~/mlenv/<name>, Python 3.12
cd bench
bash run_static_queue.sh all <model> ...       # static tests  -> out/static/<model>.json
bash run_queue.sh "bench_neb.py --reactions c2h2_cc,c2h2_ch --nimg 3 --steps 200" <model> ...
bash run_queue.sh "bench_dataset.py" <model> ...   # DeepCNT-22 test subset -> out/dataset/<model>.json
bash run_queue.sh "convergence.py" <model>     # cell size, slab, fmax
python3 compare.py                             # -> ../results/benchmark_table.{md,csv}, heatmap
cd ../md
python csupply.py --model deepcnt-22 --T 1100 --interval-ps 1 --total-ps 60
python gas.py --model grace-2l-oam --T 1173 --nfe 38 --n-c2h4 8 --n-h2 6 --box 16 --ps 3
python melt.py --model deepcnt-22 --nc 11 --tmin 700 --tmax 1700 --dT 100 --ps 4
cd ../viz && python figures.py && python animate.py <trajectory.extxyz> <out.mp4>
```

The model names and loaders are in [`bench/calculators.py`](bench/calculators.py). Package versions are
frozen in [`env/`](env/). DeepCNT-22 comes from Zenodo (doi:10.5281/zenodo.10215578, CC BY-SA 4.0) and is
not committed. The `.extxyz` trajectories in `md/out/` are the runner's frames.

## 10. Hand-offs

Run 11 edited only `simulation/mlip/`. [`HANDOFF.md`](HANDOFF.md) lists the changes it proposes elsewhere
(`plan.md` row K, the ORC hand-off table, SQ-01's measurements, a project risk, a decision, a question for
Rob, and run 8's ReaxFF in the same table).
