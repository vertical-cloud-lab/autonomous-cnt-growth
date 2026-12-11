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
below shows the best of each family plus DeepCNT-22. All 18 potentials that load on the runner are in
[`results/benchmark_table.md`](results/benchmark_table.md) (CSV: [`results/benchmark_table.csv`](results/benchmark_table.csv)),
and the heatmap is [`results/benchmark_heatmap.png`](results/benchmark_heatmap.png).
✗ marks a value outside max(tolerance, reference uncertainty).

<!-- table:start -->
| Quantity | Unit | Reference (unc.) | Tol. | Num. unc. | 7net-mf-ompa-omat | grace-2l-omat | orb-v3-c-inf-mpa | mace-matpes-pbe-0 | mattersim-1m | chgnet-0.3 | deepcnt-22 | ReaxFF (Zou 2012, published) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bcc Fe lattice constant | A | 2.832 (0.005) | 0.015 |  | 2.85 | 2.84 | 2.84 | 2.85 ✗ | 2.83 | 2.85 ✗ | 2.75 ✗ | 2.84 |
| bcc Fe bulk modulus | GPa | 198 (15) | 20 |  | 206 | 184 | 144 ✗ | 106 ✗ | 174 ✗ | 92 ✗ | 168 ✗ |  |
| fcc - bcc Fe (magnetism-dependent) (not scored) | eV/atom | 0.1 (0.05) | 0.05 |  | 0.116 | 0.124 | 0.0952 | 0.12 | 0.136 | 0.011 | 0.00796 | 0.137 |
| Fe3C formation energy vs bcc Fe + graphite | eV/f.u. | 0.2 (0.04) | 0.1 |  | 0.185 | 0.181 | 0.136 | 0.155 | 0.241 | -0.0804 ✗ | 0.0167 ✗ | 0.258 |
| Fe3C cell volume error vs PBE | % | 0 (0.5) | 2 |  | 0.657 | -1.43 | 0.0174 | -3.23 ✗ | 0.67 | 0.115 | -3.83 ✗ |  |
| C solution energy, octahedral site of bcc Fe, vs graphite | eV | 0.74 (0.1) | 0.1 | 0.0577 | 0.86 ✗ | 0.848 ✗ | 0.887 ✗ | 0.96 ✗ | 1.39 ✗ | 0.378 ✗ | 1.8 ✗ |  |
| C migration barrier in bcc Fe (tetrahedral saddle) | eV | 0.86 (0.05) | 0.1 | 0.00858 | 0.721 ✗ | 0.734 ✗ | 0.665 ✗ | 0.617 ✗ | 0.684 ✗ | 0.267 ✗ | 0.398 ✗ |  |
| C solution energy in fcc Fe (magnetism-dependent) (not scored) | eV | 0.2 (0.35) | 0.35 |  | 0.369 | 0.00721 | 0.503 | 0.0427 | -0.254 | 0.0892 | 1.66 |  |
| C vacancy in Fe3C (vs graphene) (not scored) | eV | n/a | 0.2 |  | 0.577 | 0.487 | 0.593 | 0.619 | 0.438 | 0.299 | 0.78 |  |
| Fe(110) surface energy | J/m2 | 2.45 (0.05) | 0.15 |  | 2.45 | 2.4 | 2.42 | 2.3 | 1.96 ✗ | 1.16 ✗ | 3.09 ✗ |  |
| Fe(100) surface energy | J/m2 | 2.5 (0.05) | 0.15 |  | 2.53 | 2.44 | 2.45 | 2.4 | 2.09 ✗ | 1.6 ✗ | 3.11 ✗ |  |
| C on Fe(110), vs graphite (0.11 ML) | eV | -0.065 (0.1) | 0.15 | 0.0538 | 0.0687 | 0.197 ✗ | 0.0383 | 0.134 ✗ | 0.843 ✗ | 0.677 ✗ | -0.0129 |  |
| C on Fe(100) hollow, vs graphite (0.11 ML) | eV | -0.49 (0.1) | 0.15 | 0.0538 | -0.00735 ✗ | -0.154 ✗ | -0.24 ✗ | -0.227 ✗ | 0.442 ✗ | -0.145 ✗ | -0.455 |  |
| C subsurface minus surface, Fe(100) | eV | 1.18 (0.1) | 0.15 | 0.0538 | 1.1 | 0.925 ✗ | 1.18 | 1.2 | 1.18 | 0.75 ✗ | 1.9 ✗ |  |
| H on Fe(110), vs 1/2 H2 | eV | -0.72 (0.05) | 0.1 |  | -0.874 ✗ | -0.823 ✗ | -0.773 | -0.649 | -0.299 ✗ | -0.623 |  | -0.466 ✗ |
| H solution energy, tetrahedral site of bcc Fe, vs 1/2 H2 | eV | 0.2 (0.03) | 0.1 |  | 0.142 | 0.173 | 0.141 | 0.285 | 0.847 ✗ | -0.136 ✗ |  |  |
| C2H2 adsorption on Fe(100) (PW91 + ZPE) | eV | -2.83 (0.3) | 0.3 |  |  | -1.98 ✗ | -2.41 ✗ |  | -1.68 ✗ | -3 |  |  |
| C2H4 adsorption on Fe(100) (PW91 + ZPE) | eV | -0.83 (0.3) | 0.3 |  |  | -0.787 | -1.02 |  | -0.613 | -1.63 ✗ |  |  |
| C2H2* -> 2 CH* barrier, Fe(100) (constrained C-C drag, highest point, 0.02 A steps at the top) | eV | 1.25 (0.1) | 0.15 |  |  | 1.32 | 0.676 ✗ |  |  |  |  |  |
| C2H2* -> 2 CH* reaction energy, Fe(100) (PW91 + ZPE) | eV | -0.64 (0.15) | 0.2 |  |  | -0.898 ✗ | -0.786 |  |  |  |  |  |
| C2H2* -> C2H* + H* barrier, Fe(100) (studies disagree) (not scored) | eV | 0.67 (0.29) | 0.3 |  |  |  |  |  |  |  |  |  |
| C2H4* -> C2H3* + H* barrier, Fe(100) (one study) (not scored) | eV | 0.38 (0.15) | 0.2 |  |  |  |  |  |  |  |  |  |
| diamond - graphene | eV/atom | 0.128 (0.01) | 0.03 |  | 0.14 | 0.0902 ✗ | 0.13 | 0.196 ✗ | 0.116 | 0.12 | 0.336 ✗ |  |
| C60 - graphene | eV/atom | 0.4 (0.03) | 0.05 |  | 0.38 | 0.528 ✗ | 0.357 | 0.438 | 0.418 | 0.376 | 0.507 ✗ |  |
| CNT curvature energy, E = C/d^2 | eV A2/atom | 8.4 (0.4) | 0.8 |  | 8.29 | 9.09 | 7.34 ✗ | 8.14 | 7.32 ✗ | 6.1 ✗ | 8.44 |  |
| graphene zigzag edge (unpassivated) (not scored) | eV/A | n/a | 0.1 |  | 1.17 | 1.11 | 1.19 | 1.09 | 1.23 | 1.04 | 1.1 |  |
| graphene armchair edge (unpassivated) (not scored) | eV/A | n/a | 0.1 |  | 1.03 | 1 | 1.06 | 1.05 | 1.05 | 1 | 0.995 |  |
| force RMSE on the DeepCNT-22 DFT test subset (optB86b-vdW), structures every model has (not scored) | eV/A | n/a | 0.5 |  |  | 0.35 ± 0.019 | 0.274 ± 0.0054 |  | 0.429 ± 0.0086 | 0.62 ± 0.0096 | 0.316 ± 0.0074 |  |
| energy RMSE on the DeepCNT-22 test subset, same-composition configurations (means removed), structures every model has (not scored) | meV/atom | n/a | 30 |  |  | 32.1 ± 5.2 | 15.3 ± 1.4 |  | 23.6 ± 2.6 | 28.4 ± 3 | 13.9 ± 1.9 |  |
| **score (RMS of error/tol.) ± bootstrap SD** | | | | | **1.09** ± 0.28 | **1.33** ± 0.18 | **1.37** ± 0.27 | **1.76** ± 0.33 | **3.47** ± 0.56 | **3.81** ± 0.56 | **4.52** ± 0.86 |
| score, Fe-C bulk | | | | | 0.88 (6) | 0.81 (6) | 1.51 (6) | 2.46 (6) | 2.79 (6) | 3.77 (6) | 5.40 (6) |
| score, Fe surfaces and C on Fe | | | | | 1.51 (5) | 1.50 (5) | 0.82 (5) | 1.12 (5) | 4.32 (5) | 5.44 (5) | 3.42 (5) |
| score, H and hydrocarbons | | | | | 1.16 (2) | 1.36 (6) | 1.74 (6) | 0.79 (2) | 4.32 (4) | 2.21 (4) |  |
| score, carbon nanostructures | | | | | 0.34 (3) | 1.72 (3) | 0.92 (3) | 1.39 (3) | 0.84 (3) | 1.69 (3) | 4.19 (3) |
| within tolerance | | | | | 12/16 | 10/20 | 13/20 | 8/16 | 7/18 | 5/18 | 3/14 |
| CPU s per force call, 54-atom Fe | s | | | | 4.04 | 0.29 | 0.58 | 1.69 | 0.15 | 0.75 | 0.02 |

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
  quantities (run 10's transcription in `../validation-data/md-mesoscale/`). It is not computed here.
  Run 8 has since chosen Islam et al. 2016 (C/H/Fe) and screened it against similar references
  ([`../md/README.md`](../md/README.md), section 1). There it gives a C migration barrier in bcc Fe of
  0.39 eV (DFT 0.86), C solution 0.62 eV (0.58 to 0.74) and H in bcc Fe 0.45 eV (0.22 to 0.24), and Fe3C is
  stable against bcc Fe and graphite (−0.12 eV/atom; DFT +0.01). Running it through this benchmark is
  [`HANDOFF.md`](HANDOFF.md) item 9.

## 2. The pick, per job

<!-- pick:start -->
A proposal, per job; nothing here is decided. The groups in the table are what each job needs: Fe-C
(carbon in and on iron), Fe, H, and carbon (graphene, nanotubes).

| Job | Proposed potential | Why | What it gets wrong | Check |
|---|---|---|---|---|
| J1 carbon supply (Fe-C, 10 to 160 ns per run) | **DeepCNT-22** | trained on DFT of CNT growth on Fe particles (optB86b-vdW); the lowest energy error on its own test set (13.9 meV/atom, same-composition configurations); in LAMMPS it is cheap enough for 100 ns runs (13 steps/s on one CPU core here) | bulk Fe-C, which it never saw: C solution energy in bcc Fe 1.80 eV (DFT 0.74), migration barrier 0.40 eV (0.86), bcc lattice constant 3 % short; no H. Its partitions are trends, not numbers | J1x: the same carbon supply with two foundation potentials (about 3 GPU-hours each). ORB-v3-c-inf-MPA has the best carbon-on-iron values of them (C on Fe(110) and C below the Fe(100) surface within tolerance; C solution energy in bcc Fe 0.89 eV against 0.74), an energy error on DeepCNT-22's test set second only to DeepCNT-22 (15 meV/atom) and a force error 0.01 eV/Å above the lowest. GRACE-2L-OMAT is the J2 pick, so its J1x run checks that J2's potential gives J1's partition without H |
| J2 C2H4 + H2 on Fe55 | **GRACE-2L-OMAT** (provisional until this run's last drags are in) | the only potential so far with the C2H2 C-C scission barrier on Fe(100) within tolerance (1.32 eV, DFT 1.25). That step turns adsorbed hydrocarbon into carbon, so it sets J2's carbon delivered per ns. C2H4 adsorption and H in bcc Fe are within tolerance too, and its Fe-C bulk score is the best (0.81); 28 ms per step on the L40S (assumed) | binds C2H2 0.85 eV too weakly (−1.98 against −2.83 eV), which barely matters in 0.5 ns (desorption at 1173 K still takes far longer); binds C on Fe surfaces 0.26 to 0.34 eV too weakly, so it may overstate how much surface carbon H removes; H on Fe(110) 0.10 eV too strong; C60 0.13 eV/atom too high against graphene. Academic Software License (non-commercial) | J1x with GRACE-2L-OMAT (J1's partition without H). The other candidates miss the barrier: the two ORB v3 conservative models (0.66 and 0.68 eV) would break C-C about 500 times too fast at 1073 K, GRACE-2L-OAM (1.62 eV) about 50 times too slowly. GRACE-2L-OAM also binds C on Fe too strongly, so a J2 repeat with it (31 GPU-hours) would bracket the H question from the other side |
| J3 melting | **DeepCNT-22 and the J2 pick (GRACE-2L-OMAT)** | two potentials with independent training data; if both put the solid-liquid change at the same temperature, that is the number | DeepCNT-22's Fe surface energies are 25 % high and its bulk modulus 15 % low | the carbon-free particle melts within 100 K of the runner's estimate, and carbon lowers the melting point (`orc/README.md`) |

**Fine-tuning plan** (only if Rob wants a mechanism aim; each stage has a gate before the next):

- **Why it would be needed.** No tested potential handles Fe-C-H at DFT accuracy.
  - The foundation potentials are systematically soft where growth is decided. The best of them put
    the C migration barrier in bcc Fe at 0.67 to 0.73 eV against 0.86 eV, so carbon diffuses 4 to 8
    times too fast at 800 °C. The rest go down to 0.25 eV. Nine of the 18 bulk moduli are 21 to 73 %
    below the 198 GPa reference.
  - This is the pattern Deng et al. found in universal potentials and corrected by fine-tuning on a
    handful of high-energy structures (npj Comput. Mater. 11, 9 (2025), doi:10.1038/s41524-024-01500-6;
    `verified-full-text` in the survey).
  - The hydrocarbon step that makes carbon is where they disagree most. The C2H2 C-C scission barrier
    on Fe(100) spreads from 0.68 to 1.62 eV (DFT 1.25), and the one potential that gets it right binds
    C2H2 0.85 eV too weakly.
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
- **C-C scission barrier.** The drag's highest point estimates the saddle, with two errors that pull
  opposite ways. Relaxing everything else at each fixed C-C distance can only put the profile at or
  below the true path. Staying on the intact branch past the crossing point (the snap) puts it above.
  Near the top the scan steps 0.02 Å, which leaves at most about 0.07 eV of the climb unsampled (slopes
  there are 3 to 4 eV/Å). The fine steps raised the coarse (0.1 Å) maximum by 0.09 to 0.19 eV.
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
DeepCNT-22 MD of carbon fed to an Fe55 particle, on the runner ([`md/csupply.py`](md/csupply.py)). Every
0.25, 0.5 or 1 ps (4, 2 or 1 C per ps) a carbon atom appears 1.9 Å outside a random surface Fe atom, where
a decomposed C2H4 would leave it, up to 60 atoms. Runs are at 1100 and 1300 K, with a Nose-Hoover chain
thermostat, 2 fs steps and 0.095 s per step on one core. Every 0.5 ps each carbon atom is classed as
dissolved (four or more Fe neighbors, no C neighbor), a surface monomer, C-C bonded, or in a network of five
or more bonded C. Seed 11 is complete. Seed 12 repeats it; rows with fewer than 60 C were still running when
the table was made.

![Carbon partition as carbon is fed to Fe55](results/csupply_grid.png)

<!-- md-table:start -->
| T (K) | feed (C/ps) | seed | C added | dissolved | surface monomer | C-C bonded | in networks ≥5 C | largest C cluster | Fe surface under networks | first network (≥5 C) at | at 30 C: dissolved / networks |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1100 | 4 | 11 | 60 | 15 | 1 | 44 | 16 | 11 | 0.35 | 37 C | 18 / 0 of 30 |
| 1100 | 4 | 12 | 60 | 13 | 2 | 45 | 8 | 8 | 0.17 | 48 C | 9 / 0 of 30 |
| 1100 | 2 | 11 | 60 | 14 | 1 | 45 | 12 | 6 | 0.26 | 52 C | 16 / 0 of 30 |
| 1100 | 2 | 12 | 40 | 20 | 1 | 19 | 0 | 4 | 0.00 | none by 40 C | 17 / 0 of 30 |
| 1100 | 1 | 11 | 60 | 19 | 0 | 41 | 0 | 4 | 0.00 | none by 60 C | 20 / 0 of 30 |
| 1300 | 4 | 11 | 60 | 13 | 4 | 43 | 5 | 5 | 0.12 | 53 C | 20 / 0 of 30 |
| 1300 | 4 | 12 | 60 | 15 | 2 | 43 | 16 | 6 | 0.34 | 51 C | 19 / 0 of 30 |
| 1300 | 2 | 11 | 60 | 15 | 0 | 45 | 10 | 5 | 0.16 | 55 C | 16 / 0 of 30 |
| 1300 | 2 | 12 | 40 | 24 | 3 | 13 | 0 | 3 | 0.00 | none by 40 C | 17 / 0 of 30 |
| 1300 | 1 | 11 | 60 | 15 | 1 | 44 | 5 | 5 | 0.12 | 56 C | 15 / 0 of 30 |
<!-- md-table:end -->

What it shows (one seed per condition so far, so trends only):

- **The particle takes up a limited amount of carbon.** The dissolved count peaks at 18 to 26 atoms and
  ends at 13 to 19 (19 to 26 at% of the particle), whatever the feed. Everything after that stays on the
  surface in C-C bonds.
- **At 1100 K the feed decides when networks form.** The first network of five or more C appears at 37 C
  at 4 C per ps and at 52 C at 2 C per ps. At 1 C per ps none forms by 60 C, and the particle dissolves the
  most (26 atoms at the peak).
- **At 1300 K the feed hardly matters.** Networks appear at 53 to 56 C at all three feeds and stay small
  (5 C). Even at 4 C per ps the particle keeps up, and networks start only once it is saturated.
- This is the pattern a feed threshold k*(T) that rises with temperature would give: between 1 and 4 C
  per ps at 1100 K on this time scale, and above 4 at 1300 K. The feeds are 10^5 to 10^7 times the real
  carbon flux per particle, so these are not the furnace's numbers. J1 on ORC maps k*(T) at 1000 to 1300 K
  down to 0.5 C per ns, and J1x checks the partition with two foundation potentials.
- The first run's Langevin runs (`md/out/csupply_*_s1`, `_s2`, `_s3`) are kept but left out of the grid
  because they use a different thermostat.
<!-- md:end -->

## 5. GPU production on ORC (prepared, not run)

[`orc/README.md`](orc/README.md) has the job scripts, inputs, checks and sizing; [`orc/BRIEF.md`](orc/BRIEF.md)
is the ready-to-post brief for the approval-gated ORC session (named in words on purpose). In short:

| Job | What it answers | Potential | L40S GPU-hours |
|---|---|---|---|
| J0 smoke | does every candidate reproduce the runner's energies on the GPU (all 18 in [`orc/ref_energies.json`](orc/ref_energies.json)), and how fast is each on the production systems? Its speeds rescale the rest | the nine candidates for the pick | 1.5 |
| J1 carbon supply (LAMMPS, 20 runs packed 4 per card) | the feed rate per particle above which carbon covers the particle instead of dissolving, k*(T), at 1000 to 1300 K and down to Hedman's 0.5 C per ns | DeepCNT-22 | 170 (j1a 11, j1b 53, j1c 106) |
| J1x cross-check (4 tasks per potential) | does a second potential give the same partition at the runner grid's 1 C per ps and at 0.1 C per ps? | ORB-v3-c-inf-MPA and GRACE-2L-OMAT | 6 |
| J2 C2H4/H2 (6 tasks, 0.5 ns) | decomposition, carbon delivered per ns, whether H removes surface carbon | GRACE-2L-OMAT (section 2) | 31 |
| J3 melting (6 tasks) | solid, surface-melted or liquid at growth temperatures, with 0, 10 and 17 at% C | DeepCNT-22 and GRACE-2L-OMAT | 9 |
| **Total** | | | **about 220** |

These are estimates before J0 ([`orc/size_jobs.py`](orc/size_jobs.py)). The foundation potentials' GPU
speeds are published per-family throughputs ([`literature/survey.md`](literature/survey.md), section 4).
DeepCNT-22's LAMMPS speed on the L40S (2.5 ms per step for one 65-atom run) is an assumption: the
published DeePMD speeds are for large systems (survey, section 4), and the small-system timings sat
behind a bot check (section 8). `orc_mlip.sh size` redoes the table from J0's measured speeds.
The brief lets the gated session start J0 and then three small slices on its own (J1a, J3 and J1x, about
26 GPU-hours, each only if J0's rescaled cost stays under a cap). J1b, J1c and J2 (about 190 GPU-hours)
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
- **Resume run (2026-12-11):** Edison refused the key again (403 at 10:41 UTC). Manual searches (OpenAlex,
  Semantic Scholar) for DeePMD-kit's GPU speed found DeePMD-kit v3's benchmark (main text read in full). Its
  SI tables, with the small-system timings, sat behind PMC's bot check from the runner and a reCAPTCHA
  through the lab Pi, so this run stopped there. J0 measures the speed instead
  ([`literature/sources-survey.md`](literature/sources-survey.md), last section).
- **UMA** (Meta's fairchem models) is gated on Hugging Face (manual approval, sign-in). This run does not
  sign in, so UMA and eSEN are not benchmarked. Sterling could request access and stage the weights.

## 9. Reproduce

```bash
bash env/install_envs.sh                       # one uv venv per family in ~/mlenv/<name>, Python 3.12
cd bench                                        # each queue runs its models one after another, one thread each
bash queue.sh s "bench_static.py" <model> ...   # static suite -> out/static/<model>.json
bash queue.sh n "bench_neb.py --reactions c2h2_ccd,c2h4_ads" <model> ...   # C-C drag, C2H4 adsorption -> out/neb/
bash queue.sh a "bench_neb.py --reactions c2h2_ads,c2h4_ads" <model> ...   # adsorption only
bash queue.sh d "bench_dataset.py" <model> <slow-model>:--stride\ 2 ...    # DeepCNT-22 test set -> out/dataset/
bash queue.sh c "convergence.py" <model>        # cell size, slab, fmax
~/mlenv/mace/bin/python -I compare.py           # -> ../results/benchmark_table{,_short}.{md,csv}, heatmap
cd ../md && bash run_grid.sh 1100 11 4 2 1      # carbon-supply grid: T, seed, feeds in C per ps
cd ../viz && ~/mlenv/mace/bin/python -I figures.py && ~/mlenv/mace/bin/python -I fill_readme.py
~/mlenv/mace/bin/python -I animate.py ../md/out/<run>.extxyz --title "..." --out <run>.mp4 --dt-ps 1
```

The J2 and J3 scripts (`md/gas.py`, `md/melt.py`) run on ORC through `orc/fm_gas.sbatch` and
`orc/melt.sbatch`; [`orc/README.md`](orc/README.md) has the commands.

The model names and loaders are in [`bench/calculators.py`](bench/calculators.py). Package versions are
frozen in [`env/`](env/). DeepCNT-22 comes from Zenodo (doi:10.5281/zenodo.10215578, CC BY-SA 4.0) and is
not committed. The `.extxyz` trajectories in `md/out/` are the runner's frames.

## 10. Hand-offs

Run 11 edited only `simulation/mlip/`. [`HANDOFF.md`](HANDOFF.md) lists the changes it proposes elsewhere
(`plan.md` row K, the ORC hand-off table, SQ-01's measurements, a project risk, a decision, a question for
Rob, run 8's ReaxFF in the same table, and a root work-log entry from [`worklog.md`](worklog.md)).
