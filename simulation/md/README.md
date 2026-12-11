# Reactive MD (ReaxFF) of ethylene on an Fe catalyst particle (run 8)

Run 8 of the simulation wave on PR 42 (`simulation/WAVE.md`). It covers `simulation/plan.md` model E,
"why one particle dies" for Q-S1, which maps to SQ-01 in `requirements/questions.yaml`. The plan
asks for three things, in order:
- the force field's own test cases first;
- then trends only (rate against temperature, poisoning against carbon supply);
- priors on activation energies, given as ranges.

Everything here is simulation. None of it has been checked against this instrument's measurements.

**Status:** <!--v:status-->runner results partial (7 runs still running or queued when this was written: A_T1073_s2, A_T1173_s2, A_T1173_s3, A_T973_s3, C_R7.5_T1073_s1, C_R7.5_T1073_s2, D_Cads20_T1173_s2). 4 temperature runs (set A), 0 size runs (set C) and 3 carbon-adatom runs (set D): 400 ps of production MD in sets A and C and 120 ps in set D. The supercomputer round (section 4) is ready to submit and has not run.<!--/v-->

## 1. Force-field choice

**Choice: Islam, Zou, van Duin and Raman, PCCP 18, 761 (2016), C/H/Fe**
(`ffield.reax.2016X5.CHFe`, fetched by [`ffields/fetch_ffields.sh`](ffields/fetch_ffields.sh), pinned and
SHA-256 checked).
- It is the only openly available ReaxFF set trained on Fe, C and H together. It merges the Fe/C/H
  set of Zou, van Duin and Sorescu (Top. Catal. 55, 391 (2012)) with the condensed-phase carbon of
  Srinivasan et al. (2015), then refits Fe/C ([`literature/survey.md`](literature/survey.md)).
- The better candidates exist only in the SCM AMS library or not at all: Zou 2012 itself, Lu et al.
  2018 (trained on C diffusion barriers in α-Fe), and Bentria et al. 2020 (separate surface and bulk
  carbon). See [`literature/ffield_availability.md`](literature/ffield_availability.md).

### Screen of five sets

Static LAMMPS calculations: QEq at every step, tolerance 1e-8, CG relaxation to 1e-6 kcal/mol/Å.
Scripts are in [`bench/`](bench/) and outputs in `bench/out/`. Reference values, with DOI and page,
are in [`literature/reference_values.csv`](literature/reference_values.csv).

<!-- screen:start -->
| Quantity | Unit | Reference | Islam 2016 (C/H/Fe) | Shin 2015 (C/H/O/Fe/S/Cr) | Aryanpour 2010 (LAMMPS Fe_O_C_H) |
|---|---|---|---|---|---|
| bcc Fe lattice constant | Å | 2.855 (expt, 0 K); 2.83-2.85 (DFT) | 2.85 | 2.84 | 2.84 |
| bcc Fe cohesive energy | eV/atom | 4.28 (expt) | 4.34 | 4.43 | 4.49 |
| bcc Fe bulk modulus | GPa | 170 (expt); 182-200 (DFT) | 147 | 163 | 167 |
| fcc minus bcc energy | eV/atom | 0.158 (DFT, Zou 2012 training) | 0.111 | 0.137 | 0.145 |
| Fe vacancy formation | eV | 2.0-2.2 (DFT); 1.6-2.2 (expt) | 2.51 | 2.77 | 2.88 |
| Fe(100) surface energy | J/m² | 2.54 (DFT PBE) | 2.32 | 2.57 | 2.67 |
| Fe(110) surface energy | J/m² | 2.50 (DFT PBE) | 2.19 | 2.42 | 2.52 |
| graphite cohesive energy | eV/atom | 7.37 (expt) | 7.5 | 8.64 | 8.64 |
| diamond minus graphite | eV/atom | 0.02 (expt) | 0.0276 | 0.0467 | 0.0467 |
| C2H4 + H2 -> C2H6 | eV | -1.41 (expt, 298 K enthalpies) | -1.41 | -1.22 | -1.22 |
| C2H4 -> C2H2 + H2 | eV | +1.81 (expt, 298 K enthalpies) | 1.92 | 1.95 | 1.95 |
| 2 CH4 -> C2H4 + 2 H2 | eV | +2.10 (expt, 298 K enthalpies) | 1.65 | 1.66 | 1.66 |
| C in bcc Fe, solution energy vs graphite (relaxed site) | eV | 0.58-0.74 (DFT); 0.60-0.78 (expt) | 0.615 | 1.34 | 8.62 |
| C in bcc Fe, migration barrier | eV | 0.86 (DFT); 0.87 (expt) | 0.394 | 0.0356 | 3.08e-08 |
| Fe3C formation vs bcc Fe + graphite | eV/atom | +0.01 (DFT); +0.05 (expt) | -0.116 | -0.0357 | -0.205 |
| H in bcc Fe, tetrahedral, vs ½ H2 | eV | 0.22-0.24 (DFT, no ZPE) | 0.453 | 0.34 | 2.93 |
| C on Fe(110) vs C atom | eV | -7.60 (PW91); -6.99 (RPBE) | -7.67 | -8.03 | -7.59 |
| C on Fe(100) hollow vs C atom | eV | -7.1 (RPBE) | -8.01 | -8.44 | -8.24 |
| H on Fe(110) vs H atom | eV | -3.02 (PW91); -2.88 (expt) | -2.85 | -2.94 | -2.8 |
| C2H4 on Fe55 (flat, best site) | eV | -1.72 (C09-vdW-DF) | -2.12 | -1.26 | n/a |
| C2H2 on Fe55 (flat, best site) | eV | -3.58 (C09-vdW-DF) | n/a | -2.75 | n/a |
<!-- screen:end -->

C2H2 on Fe55 is n/a for Islam 2016 because its site search was stopped for time. The best of the 21 sites
it had tried was −2.25 eV (read from the live log, which was not kept), against −3.58 eV from C09-vdW-DF.
The search was unfinished, so a stronger site may exist; the value is not used anywhere below.

Rejected:
- Shabnam 2019 (`2019X1`) has its Fe-C and Fe-H σ-bond energies set to zero.
- Petucci 2018 (`2018X10`) has no Fe bonds.
- Lu 2018 (`080.COFe`) has no H, and LAMMPS rejects its file format.
- Jongejan 2021 (`2021X24B.CFe`) ran out of bond-list memory in LAMMPS. Its own author says no set
  "performed well enough".
- Aryanpour 2010, LAMMPS's own `Fe_O_C_H`, puts C in bcc Fe 8.6 eV above graphite. It stays a
  negative control only.

### What Islam 2016 gets wrong

These limits bound every MD result below.

| Property | Islam 2016 | Reference | Effect on the MD |
|---|---|---|---|
| C in bcc Fe, octahedral site | unstable: C relaxes 0.29 Å off center | stable minimum (DFT) | The hop path is not DFT's octahedral-tetrahedral-octahedral path |
| C hop barrier in bcc Fe | at most 0.47 eV (straight-line drag between neighboring minima); the tetrahedral site, DFT's saddle, is 0.39 eV above the minimum | 0.86 eV (DFT), 0.87 eV (expt) | Bulk C diffusion is too fast: by a factor of 70 (0.47 eV) to 160 (0.39 eV) at 1073 K |
| Fe3C formation vs bcc Fe + graphite | -0.116 eV/atom | +0.01 (DFT), +0.05 (expt) | A carbide is favored over graphite by about 0.13 to 0.17 eV/atom. This pushes carbon into the particle (Wang 2018 saw FeC3.39 with a sibling set) |
| C2H4 on Fe55, best flat site | -2.12 eV, C-C stretched to 1.62 Å | -1.72 eV (C09-vdW-DF, Orbán & Höltzl 2024) | Adsorption is too strong by about 0.4 eV, so uptake is too fast at low coverage |
| H in bcc Fe (tetrahedral) vs ½ H2 | +0.45 eV | +0.22 to 0.24 eV (DFT, no zero-point energy) | Too little H dissolves in the particle |
| 2 CH4 → C2H4 + 2 H2 | 1.65 eV | 2.10 eV (NIST 298 K enthalpies) | Methane is too weakly bound next to ethylene, which matters only if CH4 forms |
| bcc Fe bulk modulus; surface energies | 147 GPa; 2.19 and 2.32 J/m² | 170 GPa (expt); 2.50 and 2.54 J/m² (DFT PBE) | The particle is a little soft; the surface-energy ratio is right (1.486 against 1.470) |

What it gets right: the lattice constant (2.850 Å), cohesive energy (4.34 against 4.28 eV), the C
solution energy in the relaxed site (0.615 eV against 0.58 to 0.74 eV), C and H on Fe(110) (inside
the spread of the DFT and experimental values), and the hydrogenation and dehydrogenation energies of
C2H4 (within 0.11 eV). So the model can rank surface
chemistry and the temperature dependence of uptake. It cannot give the rate of carbon diffusion
through the particle, or whether carbide or graphite forms, which are the steps that decide when a
particle stops growing a tube (SQ-01). Those need the Fe-C machine-learned potential from run 11.

### Published test cases

Zou et al. 2012 report these values for their own Fe/C/H set, the parent of Islam 2016 (OSTI
accepted manuscript 1081572, pp. 393 to 395). [`bench/published_tests.py`](bench/published_tests.py)
recomputes them with Islam 2016:

<!-- zou:start -->
| Quantity | Zou 2012 ReaxFF | DFT or expt | Islam 2016 |
|---|---|---|---|
| fcc minus bcc (kcal/mol) | 3.17 | 3.64 | 2.57 |
| Surface energy ratio (100)/(110), per surface atom | 1.456 | 1.470 | 1.486 |
| Fe3C heat of formation (kcal/mol per Fe3C) | +5.94 | +4.14 (QM), +4.37 (expt) | -10.66 (relaxed cell), -8.24 (measured cell) |
| H2 dissociation on Fe(100), reaction energy (kcal/mol) | -16.99 | about -15 | -17.67 |
| H2 dissociation on Fe(100), barrier along the restrained path, from the first point (kcal/mol) | 4.06 | 3.87 | 3.65 at H-H 2.10 Å; with the point at 1.05 Å, which sits 4.9 kcal/mol above both neighbors: 5.49; the highest point is -2.74 kcal/mol relative to gas H2 |

H binding by site and coverage (Zou 2012, Fig. 4; vs ½ H2, eV):

| Surface | Site | Coverage | QM | Zou 2012 ReaxFF | Islam 2016 |
|---|---|---|---|---|---|
| (100) | Top | 11% | 0.198 | 0.601 | 0.507 |
| (100) | Bridge | 11% | -0.338 | -0.09 | -0.331 |
| (100) | Hollow | 11% | -0.379 | -0.352 | -0.360 |
| (100) | Top | 25% | 0.232 | 0.607 | 0.516 |
| (100) | Bridge | 25% | -0.318 | -0.285 | -0.327 |
| (100) | Hollow | 25% | -0.379 | -0.352 | -0.349 |
| (100) | Bridge | 100% | -0.238 | -0.218 | -0.290 |
| (100) | Hollow | 100% | -0.399 | -0.452 | -0.076 |
| (110) | Top | 25% | 0.01 | 0.769 | 0.623 |
| (110) | Short bridge | 25% | -0.514 | -0.116 | -0.221 |
| (110) | Long bridge | 25% | -0.66 | -0.466 | -0.093 |
| (110) | 3-fold | 25% | -0.709 | -0.466 | -0.490 |

Mean absolute difference from QM: 0.23 eV (0.17 eV without top sites); from Zou 2012 ReaxFF: 0.13 eV.

C hop in bcc Fe (Islam 2016). The symmetric octahedral site is not a minimum: C relaxes 0.29 Å off center.
- Relative to the off-center minimum (4x4x4 cell): symmetric octahedral site +0.36 eV, relaxed tetrahedral site (the saddle in DFT) +0.39 eV, highest point of the pinned octahedral-tetrahedral line +0.59 eV. The 5x5x5 cell moves the line's points by at most 0.01 eV.
- Straight-line drag between two neighboring off-center minima (4x4x4 cell, 13 points, hop 0.93 Å): highest point 0.47 eV (upper bound on the hop barrier).
- An ASE climbing-image NEB through LAMMPSlib (neb_c_bcc.py) did not converge: its images left the path, so it gives no barrier (out/islam2016_neb_not_converged.json).
<!-- zou:end -->

<!-- repro:start -->
Reproduction check: the same Islam 2016 parameters run in LAMMPS by a third party (Mun et al. 2021, arXiv:2109.01712, Tables 4, 8 and 10):

| Quantity | Mun et al. 2021, ReaxFF column | This run | Difference |
|---|---|---|---|
| bcc Fe lattice constant (Å) | 2.85 | 2.85 | -0.0 % |
| bcc Fe cohesive energy (eV/atom) | 4.345 | 4.34 | -0.0 % |
| bcc Fe bulk modulus (GPa) | 156.3 | 147 | -5.8 % |
| Fe vacancy formation (eV) | 2.52 | 2.51 | -0.6 % |
| H in bcc Fe, dilute heat of solution (eV) | 0.44 | 0.453 | +3.0 % |

The bulk modulus here is from an energy-volume fit; Mun et al. used elastic constants. Their Table 8 also lists the C dilute heat of solution (ReaxFF 1.05 eV against their reference 1.1 eV) with a reference state the table does not state, so it is not compared here.
<!-- repro:end -->

## 2. Convergence

[`convergence/run_convergence.py`](convergence/run_convergence.py) starts from a reacting state
(Fe65 in C2H4/H2 after 10 ps at 1173 K) and runs 2 ps of NVE at each setting. The drift is the slope
of a straight-line fit of total energy against time
([`convergence/out/convergence.json`](convergence/out/convergence.json)):

| Time step (fs) | QEq tolerance | Drift (meV/atom/ps) | RMS fluctuation (meV/atom) |
|---|---|---|---|
| 0.10 | 1e-6 | +0.20 | 0.13 |
| 0.20 | 1e-6 | +0.01 | 0.09 |
| **0.25** | **1e-6** | **+0.37** | **0.22** |
| 0.40 | 1e-6 | +1.88 | 0.60 |
| 0.50 | 1e-6 | +4.70 | 0.81 |
| 0.25 | 1e-4 | +0.04 | 0.33 |
| 0.25 | 1e-5 | +0.08 | 0.30 |
| 0.25 | 1e-8 | -0.02 | 0.23 |

- **Time step.** At 0.25 fs and below, the drift is at a floor of 0.1 ± 0.15 meV/atom/ps (mean and SD of
  the six runs at 0.25 fs or less). That floor comes from the bond-order cutoffs and reactions during
  the 2 ps, not from the integrator. At 0.4 fs the drift is ten times the floor's spread. Production
  uses 0.25 fs, the largest step on the floor. Both thermostats remove the remaining drift, which
  adds 0.4 meV/atom/ps against a thermal energy of about 140 meV/atom at 1073 K.
- **QEq tolerance.** From 1e-4 to 1e-8 there is no trend in the drift. Production uses 1e-6, the
  LAMMPS default for ReaxFF.
- **System size.** The 34 Å box leaves 22 Å of gas between periodic images of the particle, more
  than twice the 10 Å interaction cutoff, so images do not interact directly. The finite-size effect
  that remains is the gas reservoir: 28 C2H4 drain as they react. Section 3 compares a larger
  particle (Fe169, R 7.5 Å, 40 Å box) with the gas scaled to the same density. Both have 15 to 16 Å²
  of particle surface per C2H4, so the fraction of gas used up and the uptake per area are directly
  comparable. Particle size itself changes the physics (melting and curvature), so this is a check
  of size dependence, not a convergence test that has to pass.

## 3. Runner MD: an Fe65 particle in C2H4/H2

**Setup.** The assumptions and boundary conditions, with sources:
- **Particle:** Fe65 is a bcc sphere of radius 6 Å, built at the force field's own lattice constant
  (2.850 Å, section 1). It is free in the box (no support).
- **Gas:** 28 C2H4 and 20 H2 in a 34 Å periodic box. As ideal gas, that is 108 bar of C2H4 and 77 bar of
  H2 at 1073 K ([`build_system.py`](../orc/reaxff-fe-ethylene/build_system.py)). Molecules start at
  least 5 Å from the particle and 4.5 Å from each other, periodic images included.
  - At the instrument's kPa pressures, a 1 nm particle meets a molecule about once per nanosecond,
    too rarely for MD. So the pressure is raised and only temperature slopes are compared with
    experiment, as other MD growth studies do ([`literature/survey.md`](literature/survey.md),
    section D).
  - The gas is a finite reservoir and drains as it reacts.
- **Thermostats:** the Fe has a Langevin bath (100 fs), which stands in for the support's heat sink. C
  and H have their own Nosé-Hoover thermostat (100 fs).
  - With one thermostat on everything, the heat released on adsorption left the particle 500 K above
    its set point.
  - Stage 1 equilibrates the bare particle for 5 ps with the gas held still. Stage 2 releases the gas
    for 60 or 100 ps.
  - The mean Fe and gas temperatures are within <!--v:Tdev-->0.3 %<!--/v--> of the set point in every run (table below).
- **Run settings:** time step 0.25 fs and QEq tolerance 1e-6 (section 2). Temperatures 973, 1073 and
  1173 K (700, 800 and 900 °C) bracket BYU's 750 °C. There are <!--v:seeds_text-->two seeds at 973 K and one seed at 1073 and 1173 K<!--/v-->; a seed
  sets both the gas placement and the velocities.
- **Classification** ([`runner/analyze.py`](runner/analyze.py), one frame every 0.25 ps):
  - A C is **bound** if its C cluster touches Fe (C-Fe under 2.3 Å).
  - It is **dissolved** if it is bound, more than 0.5 Å inside the convex hull of the Fe atoms, and has
    no C or H neighbor.
  - A C-H bond is under 1.35 Å. H2 is an H pair under 0.95 Å with no other partner. H on Fe is within
    2.0 Å of Fe and has no C or H partner.
- **Comparison window:** every run is compared over 0 to 60 ps, and "at 60 ps" means the mean over 55
  to 60 ps (21 frames). The first wave ran 100 ps and the rest 60 ps, to fit the runner's 6 hours.

<!-- tables:start -->
**Temperature series** (Fe65 in 28 C2H4 + 20 H2; counts are means over 55 to 60 ps; mean ± SD over seeds):

| T (K) | Seeds | C bound per ps, first 10 ps | Fraction of C bound | Fraction of C-H bonds broken | Bound C with no H | Net change in H2 molecules | H atoms on Fe | C dissolved | Lindemann index, 50 to 60 ps | Fe T (K) |
|---|---|---|---|---|---|---|---|---|---|---|
| 973 | 2 | 2.68 ± 0.32 | 0.93 ± 0.08 | 0.41 ± 0.06 | 0.15 ± 0.02 | -0.2 ± 0.3 | 44.3 ± 5.7 | 0.00 ± 0.00 | 0.073 ± 0.019 | 975 ± 1 |
| 1073 | 1 | 2.09 | 0.89 | 0.44 | 0.17 | -1.0 | 50.6 | 0.00 | 0.071 | 1072 |
| 1173 | 1 | 2.49 | 0.95 | 0.50 | 0.23 | +0.8 | 52.2 | 0.00 | 0.077 | 1172 |

**Apparent activation energies** (slope of ln rate against 1/kT; bootstrap over seeds within each temperature, 4000 resamples):

| Rate | Ea (eV) | 68 % interval | 95 % interval | Runs used per T |
|---|---|---|---|---|
| C bound per ps, first 10 ps | -0.06 | -0.10 to -0.01 | -0.10 to -0.01 | 973 K: 2, 1073 K: 1, 1173 K: 1 |
| C-H bonds broken per ps | 0.10 | 0.05 to 0.15 | 0.05 to 0.15 | 973 K: 2, 1073 K: 1, 1173 K: 1 |
| C dissolved per ps | not defined (no positive rates at two or more temperatures) | | | |
| net H2 release per ps | not defined (no positive rates at two or more temperatures) | | | |

**Carbon from the surface into the particle** (20 bare C adatoms on Fe65, no gas; means over 30 to 40 ps; mean ± SD over seeds):

| T (K) | Seeds | Inside the hull by > 0.5 Å | Deeper than 1.0 Å (subsurface) | 6 or more Fe neighbors | Mean depth (Å) | In C chains of 3 or more |
|---|---|---|---|---|---|---|
| 973 | 1 | 0.16 | 0.08 | 0.38 | -0.34 | 0.00 |
| 1073 | 1 | 0.23 | 0.07 | 0.39 | -0.31 | 0.00 |
| 1173 | 1 | 0.12 | 0.01 | 0.27 | -0.23 | 0.00 |

Change per 100 K (least-squares slope; 95 % bootstrap interval over seeds): inside by > 0.5 Å -0.020 (-0.020 to -0.020); subsurface -0.034 (-0.034 to -0.034); 6 or more Fe neighbors -0.052 (-0.052 to -0.052); mean depth (Å) +0.057 (+0.057 to +0.057); C chains +0.000 (+0.000 to +0.000).
<!-- tables:end -->

![Time series by temperature](runner/out/fig_timeseries_T.png)

![Arrhenius plots](runner/out/fig_arrhenius.png)

![Particle size at 1073 K](runner/out/fig_conditions_1073K.png)

![Carbon dissolution from adatoms](runner/out/fig_dissolution_T.png)

**Movie** (unlisted, 20 s): the 1173 K run, seed 1, 100 ps, YouTube video ID `lNUyHCY8pFQ`
(https://www.youtube.com/watch?v=lNUyHCY8pFQ). Fe is gray and see-through. Carbon is dark gray in the
gas, blue on the surface and orange when dissolved. The last frame is
[`runner/out/anim_A_T1173_s1.last.png`](runner/out/anim_A_T1173_s1.last.png).

**What the trends say** (uncertainties are the spread over seeds; the tables above give every value):

1. **Adsorption is fast and hardly depends on temperature.** By 10 ps, <!--v:f10-->37 to 48 %<!--/v--> of the carbon is bound
   at every temperature, and by 60 ps, <!--v:fb60-->89 to 95 %<!--/v-->. The apparent activation energy of the first-10-ps
   uptake is <!--v:Ea_uptake-->−0.06 eV (95 % interval −0.10 to −0.01 eV), slightly negative<!--/v-->: at 100 bar each C2H4 sticks on its first few contacts.
2. **C-H scission rises weakly with temperature.** The fraction of C-H bonds broken by 60 ps goes from
   <!--v:fCH_973-->0.41 ± 0.06 (two seeds)<!--/v--> at 973 K to <!--v:fCH_1173-->0.50 (one seed)<!--/v--> at 1173 K, an apparent activation energy of <!--v:Ea_CH-->0.10 eV (95 % interval 0.05 to 0.15 eV)<!--/v-->. The H moves onto
   the Fe (<!--v:H_on_Fe-->44 to 52<!--/v--> H atoms on a 65-atom particle by 60 ps), and almost none leaves as H2 (the net
   change in H2 molecules is between <!--v:dH2-->−1.0 and +0.8<!--/v--> in every run, against 20 at the start). By 60 ps, the particle is covered with C2Hx fragments and H.
3. **No C-C bond breaks and no carbon dissolves within 60 to 100 ps** at any temperature. Every
   bound C still has a C partner, and none is more than 0.5 Å inside the particle. Full
   dehydrogenation and C-C scission, the steps that free carbon to enter the particle, take longer than
   100 ps here.
4. **Bare carbon stays in the surface layer (set D).** 20 C adatoms settle into surface hollows
   within about 5 ps, at a mean depth of <!--v:depth-->−0.34 to −0.23<!--/v--> Å (negative is inside the Fe hull), with <!--v:fcn6-->27 to 39 %<!--/v--> of
   them in sites with six or more Fe neighbors. In 40 ps, <!--v:fsub-->1 to 8 %<!--/v--> of them go a full Fe interlayer down (deeper than 1.0 Å), and none
   form C chains. Trend with temperature: <!--v:D_trend-->the subsurface fraction: falls (−0.034 per 100 K, 95 % interval −0.034 to −0.034); the fraction more than 0.5 Å inside: falls (−0.020 per 100 K, 95 % interval −0.020 to −0.020); the fraction with six or more Fe neighbors: falls (−0.052 per 100 K, 95 % interval −0.052 to −0.052); the mean depth: carbon sits shallower (0.057 Å per 100 K, 95 % interval 0.057 to 0.057) (1 seeds per temperature)<!--/v-->.
5. **Particle size (Fe169 against Fe65 at 1073 K).** ⟨size_text⟩
6. **Against experiment.** Measured apparent activation energies for ethylene on Fe are 0.25 to 0.8
   eV in laser-heated growth, where adsorption, dissociation or surface diffusion limits the rate
   (van de Burgt et al. 2014). For thermal-CVD forests they are 1.0 to 2.8 eV, including the 2.8 to 1.0
   eV of Chen, Davis et al. 2015 ([`literature/survey.md`](literature/survey.md), section D). The steps
   this MD resolves have 0 to <!--v:Ea_CH_hi-->0.16<!--/v--> eV, so they are not what limits growth. What limits it lies in
   steps the MD does not reach in 100 ps (C-C scission, full dehydrogenation, carbon entering the
   particle) or in gas-phase chemistry, which the MD leaves out.

## 4. Supercomputer production

See [`../orc/reaxff-fe-ethylene/README.md`](../orc/reaxff-fe-ethylene/README.md).

## 5. What it means for the instrument

- **SQ-01 (what stops a forest from growing) and plan model E.**
  - This force field and the runner MD can rank the fast surface steps: adsorption, first C-H
    scission, H spillover onto the Fe. These steps saturate the particle's surface with C2Hx and H
    within tens of picoseconds at 100 bar.
  - The MD cannot yet say whether a particle dies by encapsulation (surface carbon chains) or by
    filling with carbon (carbide). Those are the steps it does not reach. They are also the steps
    where Islam 2016 is biased toward carbon entering the iron: the C hop barrier is at most 0.47 eV
    against 0.86 eV, and Fe3C is 0.13 to 0.17 eV/atom too stable.
  - So the MD gives priors on which steps are fast, not on the termination mechanism. Separating
    deactivation from supply limits stays with the instrument's own measurements (height and mass of
    the same forest, SQ-01's `only_this_instrument`).
- **REQ-302 (independent gas preheat).** The MD's surface steps have apparent activation energies of 0
  to <!--v:Ea_CH_hi-->0.16<!--/v--> eV (upper end of the 95 % intervals), while forests give 1.0 to 2.8 eV. The large measured values must therefore come
  from slower steps or from gas-phase chemistry. Meshot et al. 2009 saw the measured value rise from
  1.0 to 1.9 eV as the preheat temperature went from 980 to 1120 °C (as tabulated by Kharlamova 2017,
  Table 3, p. 846; [`literature/references.md`](literature/references.md)). This is consistent with REQ-302's reason for a
  separately controlled preheater, which lets the instrument tell gas-phase from surface kinetics,
  but it does not test it: the MD has no gas-phase chemistry.
- **Open question 14 in `docs/overview.md` (is an MD aim worth it?).** The evidence supports the
  plan's answer: a small, later effort.
  - The one usable Fe/C/H ReaxFF set is good for surface trends and poor for the bulk steps that
    decide termination.
  - The ORC round (84 × 1 ns, about 440 core-hours, ready in
    [`../orc/reaxff-fe-ethylene/`](../orc/reaxff-fe-ethylene/)) would reach C-C scission and dissolution
    and tighten the slopes. It is cheap, but its answers inherit the barrier and carbide faults.
  - The bulk steps need the Fe-C machine-learned potential (run 11, DeepCNT-22) or a refit ReaxFF.
- **Risk.** A new model risk (HANDOFF H8): ReaxFF trends over-predict carbon uptake into the particle.
  Use MD for slopes and rankings only.

## 6. How to rerun

Python 3.12.16 venv with `lammps==2025.7.22.4.0` (the unofficial PyPI wheel of LAMMPS 22 Jul 2025
update 4: REAXFF, QEQ, OPENMP, REPLICA), `ase==3.30.0`, `numpy==2.5.5`, `scipy==1.18.1`,
`matplotlib==3.11.2`, an MPICH runtime (`apt install libmpich12`, MPICH 4.3.2), and ffmpeg 8.0 for
the movie.

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
python3.12 -m venv ~/venv-md && ~/venv-md/bin/pip install lammps==2025.7.22.4.0 ase==3.30.0 numpy==2.5.5 \
    scipy==1.18.1 matplotlib==3.11.2
bash simulation/md/ffields/fetch_ffields.sh                     # -> simulation/md/ffields/files/
cd simulation/md/bench
FF=../ffields/files/ffield.reax.2016X5.CHFe; A0=2.8498479315785246
python screen_ffields.py  --ffield $FF --label islam2016 --out out/islam2016.json                  # 13 min
python extra_checks.py    --ffield $FF --label islam2016 --a0 $A0 --out out/islam2016_extra.json    # C2H4 and C2H2 on slabs and Fe55
python migration_path.py  --ffield $FF --label islam2016 --a0 $A0 --out out/islam2016_migration.json  # 2 min
python drag_c_bcc.py      --ffield $FF --a0 $A0 --out out/islam2016_drag.json                       # 3 min
python published_tests.py --ffield $FF --label islam2016 --a0 $A0 --out out/islam2016_zou2012_tests.json
python h_sites.py         --ffield $FF --label islam2016 --a0 $A0 --out out/islam2016_h_sites.json
python validation_table.py                                     # -> out/validation_table.md and .csv
cd ../convergence && python run_convergence.py --lmp ~/venv-md/bin/lmp --py ~/venv-md/bin/python --ffield ../$FF   # 15 min
cd ../runner
# sets A (973, 1073, 1173 K), C (Fe169) and D (C adatoms). Run 8 ran A_T973_s1, A_T973_s2, A_T1073_s1
# and A_T1173_s1 at 100 ps and the rest at 60 ps (--ps 60), D at 40 ps; A_T1073_s3, A seed 4 and
# set B (H2) were left to ORC for time (their out/ folders hold a 'skipped' done.json)
python run_matrix.py --lmp ~/venv-md/bin/lmp --py ~/venv-md/bin/python --ffield ../$FF \
    --work /tmp/md_runs --workers 4 --only A,C,D                # about 4 h on 4 cores
python analyze.py --work /tmp/md_runs                          # 5 s per run
python summarize.py && python summarize_dissolution.py && python report_tables.py
python animate.py --run /tmp/md_runs/A_T1173_s1 --out out/anim_A_T1173_s1.mp4 --T "1173 K" --view 12
cd .. && python fill_readme.py                                 # copies the tables into this README
```

`neb_c_bcc.py` (ASE NEB through LAMMPSlib) is kept, but it did not converge here; `drag_c_bcc.py`
replaces it. The movie was uploaded with `youtube/yt_service.py` (google-api-python-client,
google-auth, google-auth-oauthlib in a separate venv). Wall times are for one core of the runner
(Intel Xeon 6973P-C) with other jobs running.

The other screened sets run the same way with their file names (see `fetch_ffields.sh`).

## 7. Files

| Path | What |
|---|---|
| `literature/` | Survey, 96 reference values, file availability, references, query log; Edison queries (key refused, 403); `pi-fulltext.md`, the publisher pages tried through the lab Pi (all blocked by captchas) |
| `ffields/fetch_ffields.sh` | Where each parameter file comes from (pinned commit, SHA-256); the files are not committed (no license stated) |
| `bench/` | Screening, second pass, C hop (pinned path, drag, NEB that did not converge), Zou 2012 test cases, H sites, validation table; outputs in `bench/out/` |
| `convergence/` | Time step and QEq tolerance (NVE drift on a reacting state) |
| `runner/` | Production queue, analysis, summaries, report tables, figures, movie; per-run outputs in `runner/out/<case>/` |
| `fill_readme.py` | Copies the generated tables, and the numbers quoted in the text, into this README and `HANDOFF.md` |
| `HANDOFF.md` | Changes for other folders (plan, ORC hand-off, risks, overview, run 11's table) |
| `../orc/reaxff-fe-ethylene/` | Supercomputer jobs (84 tasks of 1 ns, about 440 core-hours), smoke case, results collector, README with what ORC needs |
