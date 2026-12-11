# Cross-check: forest mechanics, infiltration, MD and growth kinetics (Runs 6 to 10)

This folder checks five simulation runs of the simulation wave (Runs 6 to 9 and growth-kinetics)
against each other and against the published data that Run 10 compiled in [`../../validation-data/`](../../validation-data/):

| Pair | Compared | Tables |
|---|---|---|
| (d) | Run 6 forest mechanics FEA ([`../../forest-mechanics/`](../../forest-mechanics/)) against Run 9 mesoscale ([`../../mesoscale/`](../../mesoscale/)) against published forest mechanics, REQ-501, REQ-504, REQ-505 and the mechanical BOM | D1 to D6 |
| (e) | Run 7 infiltration ([`../../infiltration/`](../../infiltration/)) against the BYU and published growth data, REQ-404 and Kane 2018's site density | E1 to E4 |
| (f) | Run 8 ReaxFF MD ([`../../md/`](../../md/)) against the growth-kinetics fits ([`../../growth-kinetics/`](../../growth-kinetics/)), carbon in iron, Run 9's termination fits, the pressures and the compositions | F1 to F5 |

Every number in the tables is read by [`crosscheck.py`](crosscheck.py) from the committed JSON, CSV,
YAML or Markdown file that holds it. A number that exists only in prose is a named constant in
the script, which checks that it is still on the cited line and stops if it moved. Nothing was rerun:
no LAMMPS, no FEA, no mesocnt. Only short hand calculations are done here (areas, ratios, the density
of a forest from its tube count, an Arrhenius slope, interpolations).

**Labels.** [sim] simulation output; [sim fit] a model fitted to published data; [sim input] a
number a simulation assumed; [pub] published data, as compiled or digitized by Run 10 or by the run
named; [hand] a hand calculation, done in `crosscheck.py` unless another file is cited; [design] a
number from the design files. Combinations such as [pub, hand] mean a hand calculation on published
data. Citations are `path:line` with the leading `simulation/` dropped; a path without a line means
the number was computed from the whole file.

**Version checked.** The worktree base, `4f49204` on `claude/simulation-wave`. Four commits landed
on that branch afterwards (tip `ae90604`); three of them are integration commits that copy several
of the numbers checked here into `requirements/requirements.yaml`, `decisions/decisions.csv` and
`docs/overview.md`. Where the tip quotes a number that moves, the ranked list below says so and
cites the tip's line.

**Re-run on the integration branch (2026-12-11, after the records were updated):** only the line numbers of citations into `requirements/` and `docs/` moved; no value changed. The forest script now cites REQ-302 by its id line, since the integration pass re-wrapped that requirement's text.

**Each pair is split into topic tables** (D1 to D6, E1 to E4, F1 to F5) with the requested columns:
quantity, run X value (file:line), run Y or data value (file:line), difference, within stated
uncertainty, and which result should move (with the corrected value where it was cheap to get).
The ranked list of inconsistencies, the list of what agrees and what was not checked follow the
tables.

Rerun (about 10 s). The second line rewrites the tables in this README from the new output and
checks that every generated row is here:

```bash
/path/to/python simulation/integration/xcheck-forest-growth-md/crosscheck.py
/path/to/python simulation/integration/xcheck-forest-growth-md/crosscheck.py --no-figure --sync-readme --check-readme
```

It needs numpy, pandas and matplotlib, and writes [`out/tables.md`](out/tables.md) (the tables
below), [`out/crosscheck.json`](out/crosscheck.json) (every computed number) and
[`fig_crosscheck.png`](fig_crosscheck.png).

![Cross-check summary: punch forces, modulus and stress against density, REQ-404 margins, activation energies, BYU recipe flows](fig_crosscheck.png)

*Figure.* Top row, pair (d). (a) Force at buckling onset against flat-punch diameter: Run 6's four
classes as a band [simulation], Run 9's and Run 10's published stress ranges times the punch area
[published], and Yaglioglu 2012's fixed-catalyst forests, the closest published match to BYU's
[published]; dashed lines at 1 mN (20 times the 1 N cell's noise), 1 N and 10 N. (b) Modulus and (c)
buckling, peak or flow stress against forest density, with BYU's estimated density range (4 to 18
kg/m3) shaded; Run 9's mesocnt points are simulated at 5 m/s and are upper bounds, not comparable in
value with the published points. Bottom row, pairs (e) and (f). (d) The margin of REQ-404's 10 ug
for telling the termination hypotheses apart: Run 9's two stated cases [simulation] against BYU
forests under Run 9's own 13 % rule [hand]. (e) Activation energies: Run 8's MD steps and carbon hop
[simulation], the growth-kinetics and Run 7 fits [simulation fit] and the published values Run 10
compiled [published]. (f) Total flow of the BYU recipes in Run 10's file by year [published],
against REQ-302's 1200 sccm and the flow below which the MTI tube gives REQ-302's 1 s at 750 C
[hand]. Each panel's colors pass the dataviz palette validator for color vision deficiency; several
are below 3:1 contrast on white, so every series also has its own marker shape and a legend entry,
and the tables give the values.

<!-- tables:start (written by crosscheck.py --sync-readme; do not edit by hand) -->

## Pair (d): forest mechanics (Run 6) against mesoscale (Run 9) against published data

### D1. Modulus and buckling stress against density (Run 6 classes, Run 9 mesocnt, published)

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| stress-density exponent, peak and mean 1-2 % [sim] | Run 9 n_A^0.983 to n_A^1.04 (waviness 40 A), n_A^1.02 (10 A); 5 m/s, rate-dominated (mesoscale/out/forest/summary.json:419) | [pub, hand fit] Yaglioglu 2012 yield 1.9 (validation-data/forest-mechanics/yaglioglu2012_fixed_vs_floating_catalyst.csv); Misra 2011 stress at 50 % 1.8 (mesoscale/data/forest_modulus_literature.csv); Brieland-Shoultz strength 2.9 (coating, validation-data/forest-mechanics/brieland2014_ald_modulus_strength_vs_density.csv); [sim] Run 6 onset M to D 0.95 (forest-mechanics/out/sizing/sizing.json:542, forest-mechanics/out/sizing/sizing.json:806) | exponent 1.0 against 1.8 to 2.9 (published); Run 6's M to D pair 0.95 | no for the published sets; yes for Run 6's pair (Raney's H2 series also changes tube diameter, so it is not a pure density series) | neither: Run 9's exponent holds at 5 m/s only (README 4.2 says so); compare after ORC phase 1. Do not extrapolate Run 6 classes along n_A^1 |
| modulus-density exponent [sim] | Run 9 E_initial n_A^0.93 (40 A), n_A^1.02 (10 A) (mesoscale/out/forest/summary.json:413); Run 6 M to D 1.99 | [pub, hand fit] Cebeci 2014 1.4 (spherical) to 2.1 (Berkovich) (validation-data/forest-mechanics/cebeci2014_modulus_vs_volume_fraction.csv); Yaglioglu fixed catalyst 2.2; Misra 1.5; Brieland-Shoultz 2.6 | Run 9 about 1 against 1.5 to 2.8; Run 6 2 inside the published range | Run 6: yes. Run 9: no (rate-dominated) | Run 9 (phase 1 quasi-static values); Run 6 unchanged |
| modulus of a dense floating-catalyst forest at 0.2 to 0.26 g/cm3 [sim against pub] | Run 6 class D 37 MPa at 0.23 g/cm3 (Raney 2012) (forest-mechanics/out/sizing/sizing.json:807) | [pub] Yaglioglu 2012 floating 138 MPa at 0.2 g/cm3 (validation-data/forest-mechanics/yaglioglu2012_fixed_vs_floating_catalyst.csv:18); Misra 2011 2.3 to 6.9 MPa at 0.143 to 0.26 g/cm3 (mesoscale/data/forest_modulus_literature.csv:7) | class D x0.27 Yaglioglu, x5.4 Misra's stiffest; published spread x60 over 0.14 to 0.26 g/cm3 | yes: inside the published spread (x60); the sources disagree, not Run 6 | none (calibration matches its own source); Run 6's +/-30 % class spread is narrower than the published scatter |
| first-buckle / yield stress of a dense floating-catalyst forest [sim against pub] | Run 6 class D onset 2.02 MPa (forest-mechanics/out/sizing/sizing.json:808) | [pub] Yaglioglu 2012 floating yield 10 MPa at 0.2 g/cm3 (validation-data/forest-mechanics/yaglioglu2012_fixed_vs_floating_catalyst.csv:18) | -7.97 (-80 %), x4.9 | no (Run 6 states +/-30 % class spread) | Run 6: add Yaglioglu's forest as an upper bound for floating-catalyst forests: with c_f 1.15 to 1.41 it needs 9 to 11 N at onset on the 1 mm punch (class D: 1.3 to 2.9 N), so the 10 N cell limit moves from the 2 mm to the 1 mm punch for such forests |
| softest class against low-density fixed-catalyst forests like BYU's [sim against pub] | Run 6 class S 0.11 g/cm3, E 10 MPa, onset 0.177 MPa (softest of four) (forest-mechanics/out/sizing/sizing.json:24) | [pub] Yaglioglu 2012 fixed catalyst 0.008 to 0.015 g/cm3: E 1.86 to 7.44 MPa, yield 0.021 to 0.117 MPa (validation-data/forest-mechanics/yaglioglu2012_fixed_vs_floating_catalyst.csv:16); BYU forests 0.004 to 0.018 g/cm3 (table E1) | class S is 6 to 28x denser than BYU forests; its onset is x8.4 Yaglioglu's weakest | no: the instrument's own forests are below Run 6's calibrated range | Run 6: add a low-density fixed-catalyst class (Yaglioglu 2012). Onset force at 0.021 MPa, c_f 1.15 to 1.41: 0.1 mm 0.19 to 0.23 mN; 0.25 mm 1.2 to 1.5 mN; 0.5 mm 4.7 to 5.8 mN (20x the 1 N cell's noise is 1 mN), so BYU-like forests need the 0.25 mm punch or larger at room temperature |

### D2. Punch forces per diameter on one basis (Run 6 sizing, Run 9 punch table, Run 10 table C)

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| onset / buckling force, 0.1 mm flat punch (N) | [sim] Run 6, four classes, c_f sigma A (1 +/- 0.3): 0.0011 to 0.029; same stresses as sigma A: 0.0014 to 0.016 (forest-mechanics/out/sizing/tables.md:12) | [pub, hand] Run 9 sigma A 0.0067 to 0.02 (mesoscale/out/forest/punch_forces.csv:5); Run 10 sigma A 0.0018 to 0.01 (validation-data/synthesis/out/requirement_checks.md:96, validation-data/synthesis/out/requirement_checks.md:93) | basis: Run 6 = c_f (1 +/- 0.3) = 0.80 to 1.83 x sigma A; stress ranges differ (below) | the bases differ by 0.80 to 1.83; the stress ranges overlap only between 0.85 and 1.3 MPa | all three: state F = c_f sigma A with c_f = 1.15 (Lu 2012, measured) for a punch on a continuous forest; sigma A for pillars |
| onset / buckling force, 0.25 mm flat punch (N) | [sim] Run 6, four classes, c_f sigma A (1 +/- 0.3): 0.007 to 0.18; same stresses as sigma A: 0.0087 to 0.099 (forest-mechanics/out/sizing/tables.md:13) | [pub, hand] Run 9 sigma A 0.042 to 0.12 (mesoscale/out/forest/punch_forces.csv:13); Run 10 sigma A 0.011 to 0.064 (validation-data/synthesis/out/requirement_checks.md:96, validation-data/synthesis/out/requirement_checks.md:93) | basis: Run 6 = c_f (1 +/- 0.3) = 0.80 to 1.83 x sigma A; stress ranges differ (below) | the bases differ by 0.80 to 1.83; the stress ranges overlap only between 0.85 and 1.3 MPa | all three: state F = c_f sigma A with c_f = 1.15 (Lu 2012, measured) for a punch on a continuous forest; sigma A for pillars |
| onset / buckling force, 0.5 mm flat punch (N) | [sim] Run 6, four classes, c_f sigma A (1 +/- 0.3): 0.028 to 0.73; same stresses as sigma A: 0.035 to 0.4 (forest-mechanics/out/sizing/tables.md:14) | [pub, hand] Run 9 sigma A 0.17 to 0.49 (mesoscale/out/forest/punch_forces.csv:21); Run 10 sigma A 0.044 to 0.26 (validation-data/synthesis/out/requirement_checks.md:96, validation-data/synthesis/out/requirement_checks.md:93) | basis: Run 6 = c_f (1 +/- 0.3) = 0.80 to 1.83 x sigma A; stress ranges differ (below) | the bases differ by 0.80 to 1.83; the stress ranges overlap only between 0.85 and 1.3 MPa | all three: state F = c_f sigma A with c_f = 1.15 (Lu 2012, measured) for a punch on a continuous forest; sigma A for pillars |
| onset / buckling force, 1 mm flat punch (N) | [sim] Run 6, four classes, c_f sigma A (1 +/- 0.3): 0.11 to 2.9; same stresses as sigma A: 0.14 to 1.6 (forest-mechanics/out/sizing/tables.md:15) | [pub, hand] Run 9 sigma A 0.67 to 2 (mesoscale/out/forest/punch_forces.csv:29); Run 10 sigma A 0.18 to 1 (validation-data/synthesis/out/requirement_checks.md:96, validation-data/synthesis/out/requirement_checks.md:93) | basis: Run 6 = c_f (1 +/- 0.3) = 0.80 to 1.83 x sigma A; stress ranges differ (below) | the bases differ by 0.80 to 1.83; the stress ranges overlap only between 0.85 and 1.3 MPa | all three: state F = c_f sigma A with c_f = 1.15 (Lu 2012, measured) for a punch on a continuous forest; sigma A for pillars |
| onset / buckling force, 2 mm flat punch (N) | [sim] Run 6, four classes, c_f sigma A (1 +/- 0.3): 0.45 to 12; same stresses as sigma A: 0.56 to 6.4 (forest-mechanics/out/sizing/tables.md:16) | [pub, hand] Run 9 sigma A 2.7 to 7.9 (mesoscale/out/forest/punch_forces.csv:37); Run 10 sigma A 0.71 to 4.1 (validation-data/synthesis/out/requirement_checks.md:96, validation-data/synthesis/out/requirement_checks.md:93) | basis: Run 6 = c_f (1 +/- 0.3) = 0.80 to 1.83 x sigma A; stress ranges differ (below) | the bases differ by 0.80 to 1.83; the stress ranges overlap only between 0.85 and 1.3 MPa | all three: state F = c_f sigma A with c_f = 1.15 (Lu 2012, measured) for a punch on a continuous forest; sigma A for pillars |
| buckling / plateau stress range used (MPa) | [sim] Run 6 class onsets 0.177 to 2.02 (forest-mechanics/out/sizing/sizing.json:26, forest-mechanics/out/sizing/sizing.json:808) | [pub] Run 9 0.85 to 2.5 (median 1.8, 6 forests; mesoscale/out/forest/summary.json:487); Run 10 0.225 to 1.3 (4 as-grown rows; validation-data/synthesis/out/requirement_checks.md:96) | lower ends differ x3.8 (Run 9 against Run 10); union of all three runs' sources 0.021 (Yaglioglu) to 2.5 MPa | no: each run's table misses sources the others have (Run 9 drops Pathak 2013, no height in its table; Run 10 lacks Gheitaghy 2020 and Misra 2011; neither run's punch table uses Yaglioglu's yields) | Run 9 and Run 10: use the union 0.021 to 2.5 MPa (and Misra's 10 to 30 MPa at 50 % strain) for the REQ-504 rule |

### D3. Constraint factor and Run 9's coverage of 22 measured forests

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| force basis for a flat punch on a continuous forest | [sim] Run 6 c_f = 1.15 to 1.41 (forest-mechanics/out/sizing/sizing.json:3); model 1.3 to 1.4 in the blind Lu 2012 check (forest-mechanics/README.md:59) | Run 9 F = sigma A (punch_forces.csv reproduces sigma pi a^2 exactly, e.g. 0.85 MPa on 0.5 mm = 0.1669 N, mesoscale/out/forest/punch_forces.csv:21); Run 10 the same (validation-data/synthesis/out/requirement_checks.md:89); [pub] Lu 2012 measured 1.15 (forest-mechanics/literature/calibration-data.csv:125) | +15 to +41 % on every Run 9 and Run 10 punch force | no for a continuous forest (Lu 2012's 1.15 is measured); yes for pillars (Poelma 2014, F proportional to A^1.02, Run 6 README:61) | Run 9 and Run 10 (multiply by 1.15 for punches on continuous forests); Run 6's model 1.3 to 1.4 is 20 % high and should use 1.15 as its central value |
| forests covered within 1 N by at least one REQ-504 punch (Run 9's rule) | [hand on pub] Run 9: 20 of 22 (reproduced here; mesoscale/out/forest/summary.json:519) | [hand] with c_f 1.15: 20 of 22; with 1.41: 18 of 22; with 1.41 x 1.3 (Run 6's upper basis): 17 of 22 | 3 forests lost at Run 6's upper basis (lost: misra2011_green_0.5, misra2011_red_0.5, misra2011_red_3e-3) | partly: 20 of 22 holds at the measured 1.15 | Run 9's HANDOFF REQ-504 evidence: quote the coverage at c_f = 1.15 next to the sigma A number |

### D4. Load cells and the softest forest

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| softest published as-grown forest modulus (MPa) | [pub] Run 9: 0.225 (Tong 2005, 500 um; mesoscale/out/forest/punch_coverage.csv:20); median 4.6, 21 forests | [pub] Run 10: 1.7 (Cebeci 2014 Berkovich; validation-data/synthesis/out/requirement_checks.md:105); Run 10's own Yaglioglu CSV has 1.86 | x7.6 | no: Run 10's check does not include Tong 2005/2008 (0.23 to 0.25 MPa), which Run 9 has | Run 10: add Tong or state why it is excluded. Force at 1 % strain, 0.1 mm punch: 0.018 mN (Run 9) against 0.134 mN (Run 10); for E = 0.225 MPa only the 1 and 2 mm punches reach 1 mN (1.77 and 7.07 mN), not 'the 0.25 mm punch or larger' (Run 10 H10) |
| detection rule and noise | [sim] Run 6: 20x the cell noise, 1 N cell 0.05 mN, 10 N cell 0.5 mN (forest-mechanics/out/sizing/sizing.json:8) | Run 9: smallest signal 1 mN = 20 steps of 0.05 mN (mesoscale/README.md:342); REQ-501: 0.05 mN resolution (requirements/requirements.yaml:748) | same (1 mN) | yes | none |
| which punch in situ (1 N cell) | [sim] Run 6: onset within the 1 N cell for punches up to 1 mm (soft, LPCVD) and 0.5 mm (floating catalyst) (forest-mechanics/README.md:18) | Run 9: 1 or 2 mm for soft forests, 0.1 to 0.5 mm for 0.85 to 2.5 MPa (mesoscale/HANDOFF.md:13); Run 10: 0.1 to 1 mm in situ, 2 mm at-line only (validation-data/HANDOFF.md:198) | Run 9 keeps the 2 mm punch in situ for soft forests; Run 10 moves it at-line | yes once Run 9's coverage is read per punch: no forest needs the 2 mm punch alone (per-punch counts 0.1 mm 7, 0.25 mm 14, 0.5 mm 13, 1 mm 12, 2 mm 10) | none needed; say in REQ-504 that 1 mm covers the softest forests in situ (1.77 mN at 1 % strain on E = 0.225 MPa) |
| onset-stress range the load cells and punches were sized on (MPa) | [hand, design] design/mechanical calc: 0.005 to 5 (E 0.25 to 47 MPa x onset strain 2 to 5 %; design/mechanical/calc/sizing.py:35) | [sim] Run 6 classes 0.177 to 2.02; [pub] union of Run 9's and Run 10's sources and Yaglioglu 0.021 to 2.5 (table D2) | all inside: the design range is x4.2 below the softest and x2.0 above the stiffest onset | yes | none: the cells and punch set still bracket every run; only the punch-picking rule moves (D2, D4, D6) |
| in-situ flat punch in the BOM against the punches the runs recommend | [design] one in-situ tip: M25 alumina rod 1.98 mm, 'the in-situ 1 mm punch (ground on the end)' (design/mechanical/bom.csv:31); no BOM line for the 0.1, 0.25 or 0.5 mm flat punches, the square punches, the wedge or the needle of REQ-504 (0 found) | [sim, hand] Run 6: 0.25 mm or larger at 750 C on soft forests; Run 9: 0.1 to 0.5 mm for 0.85 to 2.5 MPa forests; Run 10: 0.1 to 1 mm in situ; here: a BYU-like forest needs 1 mm at 750 C (3.5 to 4.4 mN at onset, c_f 1.15, knock-down 0.18 to 0.23; the 0.5 mm punch gives 0.87 to 1.3 mN with c_f 1.15 to 1.41, marginal) | the BOM's 1 mm tip is the size BYU-like forests need hot; on Run 9's dense forests it needs 0.67 to 2.3 N at 25 C (over the 1 N cell) and 0.15 to 0.52 N at 750 C | n/a (design against simulation) | mechanical BOM: keep the 1 mm in-situ tip; add 0.25 and 0.5 mm in-situ tips (or a tip-change step) only if dense forests are to be tested in situ near room temperature, and give the at-line 0.1 to 0.5 mm punches, square punches, wedge and needle of REQ-504 their own lines |

### D5. Recovery and loss coefficient

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| dissipated fraction of the loading work (Run 9 calls it loss coefficient) | [sim] Run 9 0.84 to 0.94 at 5 m/s to 15 % strain (mesoscale/out/forest/summary.json:29); Run 6 calibrated S 0.88, L 0.74, M 0.6, D 0.57 (forest-mechanics/out/calibration/summary.json:17) | [pub] Lu 2012 70 to 80 % to strain 0.133 (forest-mechanics/literature/calibration-data.csv:127); Pathak 2013 JMR 'loss coefficient' 0.05 (different definition; forest-mechanics/literature/calibration-data.csv:102) | Run 9 x1.05 to x1.34 Lu's; Run 6 L x0.99 (fitted to it) | not testable: Run 9's values are rate effects at 5e6 times the published speeds (its README 4.2) | none; do not use Run 9's loss coefficient for REQ-506 damping |
| recovery after unloading | [sim] Run 9 0.23 to 0.65 (5 m/s, 15 %); 0.80 to 0.96 for 100 nm tubes at 0.5 to 0.125 m/s to 2 % (mesoscale/README.md:208); Run 6 S9c prediction, zero-force strain 0.21, 0.27, 0.28 (forest-mechanics/out/cyclic/pathak2013.json:67) | [pub] Pathak 2013 S9c 0.17, 0.28, 0.3 at max strain 0.34, 0.53, 0.71 (forest-mechanics/out/cyclic/pathak2013.json:131); Pathak 2013 recovery 0.58, 0.4 (validation-data/forest-mechanics/forest_mechanics_compiled.csv:22) | Run 6 within 0.01 to 0.04 of strain on three cycles; first cycle 0.13 against 0.05 (README:60) | Run 6: three of five cycles; Run 9: not comparable (rate) | none; Run 6's cyclic model stays 'not validated' for damping (tan delta 0.02 to 0.12 measured, README:78) |

### D6. In situ at 750 C, and one Run 6 internal check

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| ratio of 750 C to 25 C properties | [sim input] Run 6 knock-down 0.23 to 0.3 on modulus and onset (forest-mechanics/cases/sizing.py:219) | [pub, hand] Bhowmick 2018: E 0.234, first buckle 0.23, flow stress 0.18 to 0.44 (validation-data/forest-mechanics/forest_mechanics_temperature.csv); Run 10 uses the 750 C stresses directly (validation-data/synthesis/out/requirement_checks.md:99); Run 9: no temperature run | 0.23 matches E and first buckle; the 0.30 upper end has no source; flow stress spans 0.18 to 0.44 | lower end yes; upper end not traceable | Run 6: use 0.23 for onset and 0.18 to 0.44 for flow. At 0.18 the smallest punch at 20x noise is S 0.25 mm, L 0.25 mm, M 0.1 mm, D 0.1 mm (unchanged from Run 6's table); a BYU-like forest (Yaglioglu fixed catalyst) needs 1 mm |
| Run 6 internal: 1.5 mm dense pillar at 80 % strain (N) | [sim] README: 37 to 70 N (forest-mechanics/README.md:17) | [sim] sizing.json / tables.md: nan (forest-mechanics/out/sizing/tables.md:63); calibration point 30.3 MPa at strain 0.7996 (forest-mechanics/out/calibration/summary.json:75) | [hand] 30.3 MPa x A(1.5 mm) x (1 +/- 0.3) = 37.5 to 69.6 N: the README is right | yes (README) / table blank because the curve stops at strain 0.7996 | Run 6: evaluate sigma_at at the last calibrated strain (0.7996) so the table shows 37 to 70 N |

## Pair (e): infiltration (Run 7) against the growth data, REQ-404 and Kane 2018's site density

### E1. Forest structure and density (Run 7 against the growth data)

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| areal tube density of BYU forests (per um2) | [sim input] Run 7: 51 (150 nm hex spacing; infiltration/params.py:33) | [pub] Kane 2018 120 (validation-data/growth/byu_forest_density.csv:20); Noyce 2019 FIB 70 to 152 (quoted in infiltration/params.py:33) | Run 7 x0.43 Kane, x0.34 to x0.73 Noyce | no for the central value; Run 7's Monte Carlo range (90 to 160 nm, 45 to 143 per um2) covers the counts | Run 7 (central spacing): its own V3 fit to Song 2011 is why it chose 150 nm; see E4 for what the counts do to k_s |
| as-grown density of a BYU forest (kg/m3) | [sim] Run 7 4.06 (infiltration/out/cases.json:7); reproduced here as 4.06 from 8/4 nm tubes, 2100 kg/m3 walls | [pub] cited BYU 9 (Hutchison 2010 via Jensen 2012, validation-data/growth/byu_forest_density.csv:23); [hand] Kane's 120 per um2 x 11 nm: 18; Noyce counts x Run 7's tubes: 5.5 to 12 | Run 7 x0.45 cited, x0.23 Kane-based | no BYU thesis measures it (Run 10's CSV says so); Run 7 is at the low end | Run 7 for any use of absolute mass (as-grown areal mass, mass fraction added); carry 4 to 18 kg/m3 as the BYU range |
| forest density used by other runs and in published forests (kg/m3) | [sim input] Run 9's termination discrimination: rho0 = 30 (mesoscale/out/termination/discrimination.json:6; base 'about 1 mm at 0.03 g/cm3', mesoscale/termination/discriminate.py:29) | [pub] Li 2016 12 to 72 (validation-data/growth/li2016_fig8.csv); Bedewy 2009 2.4 to 25 (validation-data/growth/bedewy2009_fig3_mass_density_kinetics.csv); growth-kinetics: Einarsson SWCNT forests, heights only (no density) | Run 9 x1.7 to x7.4 the BYU estimates; inside the Hart-group range | no for BYU forests (yes for Hart-group forests) | Run 9's REQ-404 margin must be restated for BYU forests (table E2) |

### E2. Balance signals against REQ-404 (Run 7, Run 9, Run 10)

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| REQ-404 margin for telling the termination hypotheses apart (needed noise / 10 ug) | [sim] Run 9: about 40 for mm forests ('390 ug ... 13 % of 3 mg/cm2', mesoscale/README.md:111); about 1 for a 100 um, 0.01 g/cm3 forest (mesoscale/README.md:113) | [hand] Run 9's rule (13 % of rho0 H) on BYU forests: 300 um, Run 7 density: 1.6; 300 um, cited 9 kg/m3: 3.5; 1.3 mm (Kane), Run 7 density: 6.9; 1.3 mm, cited 9 kg/m3: 15; 1.3 mm, Kane 2018 tube density: 30 | x0.18 to x0.78 of 'about 40' at 1.3 mm; 1.6 to 3.5 at 300 um | no: Run 9's 40 assumes 0.03 g/cm3, x1.7 to x7.4 BYU's density | Run 9's HANDOFF row for REQ-404 and the overview question: state the margin for BYU forests (1.6 to 3.5 at 300 um, 6.9 to 30 at 1.3 mm), not 40. The termination question needs long growths: BYU's longest growths are 1 to 1.3 mm in 15 to 50 min (Kane2018, Olsen2024, Roberts2023): margin 5.3 to 30; the 300 um growths (5.5 min, Sypherd 2019) are stopped by time |
| Run 9 internal: the mass noise at which M2 or M3 against M1s reaches dAIC 10 (ug per 10 s) | [sim] README 'about 390' (mesoscale/README.md:111) | [hand] from the dAIC table (dAIC = A/sigma^2 + c through 300 and 1000 ug; mesoscale/out/termination/discrimination.json:470): M2 369, M3 361; M2's own final mass 1575 ug/cm2 at 903 um, not 3000 | -21.3 (-5 %); threshold = 23 % of M2's mass, 12 % of rho0 x 1 mm | yes within 10 % for the threshold; the '13 %' is of rho0 H (3 mg/cm2), not of the forest's mass | Run 9: say '13 % of rho0 H' (the scaling rule used above), or 23 % of the final mass |
| mass gained per 10 s sample during growth, 1 cm2 (ug) | [pub, hand] Run 10 H11: Bedewy 2011 peak 133 (validation-data/HANDOFF.md:232); recomputed from the digitized fit: 135 | [hand] BYU forest at Sypherd 2019's mean rate 0.91 to 1.3 um/s (validation-data/growth/byu_baseline_growth.csv:29): 4.06 kg/m3: 3.7 to 5.2; 9 kg/m3: 8.2 to 12; 18 kg/m3: 16 to 23 | BYU at Run 7 density x0.039 of Bedewy's peak | no: Run 10's 'signal-to-noise about 13 at the peak' is for a Hart-group forest (about 2 mg/cm2 in 400 s); BYU forests give 0.4 to 2.3 per sample | Run 10 H11 and REQ-404's source: add the BYU case; per-sample SNR below 1 means BYU growth curves are read from fits over many samples, a larger substrate, or optical absorbance (Run 9 HANDOFF) |
| infiltration starting rate on 1 cm2 and how fast REQ-404 resolves it | [sim] Run 7 443 to 529 ug/min at central inputs (infiltration/out/signals.json:7; README says 450 to 900, infiltration/README.md:158); resolved to 8 to 10 % in 30 s | [pub] Run 10 H11: gas-switch dips 0.1 to 0.8 mg recovering in 0.5 to 1.2 min; +0.56 mg heating 700 to 800 C (validation-data/HANDOFF.md:252, validation-data/HANDOFF.md:251) | first-minute infiltration gain 0.44 to 0.53 mg, the same size as the switch dip | no: Run 7's 30 s and 1 min resolutions assume white noise only | Run 7: quote the starting rate after the switch transient (blank-subtracted), or from 1.2 min on; the seal (7 to 26 min) and tortuosity results are unaffected |
| total infiltration mass against the balance (300 um forest, 1 cm2) | [sim] Run 7 about 50 mg (155 mg at 1 mm) (infiltration/README.md:157); seal at 14 min (7 to 26) at 900 C (infiltration/README.md:167) | [hand] as-grown forest 122 ug/cm2 at Run 7's density: infiltration multiplies the mass x410 | REQ-404's 10 ug is 2e-4 of the gain | yes (Run 7: noise is not the limit; range, buoyancy and drift are) | none; the head range (Run 7 H1) is the binding item |

### E3. C2H4 deposition kinetics (Run 7 against Run 10's pyrocarbon sets)

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| apparent activation energy of C2H4 deposition (kJ/mol) | [sim fit] Run 7 244 +/- 21 (infiltration/out/calibrate_byu.json:5) | [pub] Li 2008 155 (validation-data/infiltration/pyc_deposition_rate_ethylene_compiled.csv:16); Lacroix 2009 280.3 (pseudo-homogeneous); linear unsaturated 135 to 155, aromatics 218 to 230 (validation-data/infiltration/pyc_deposition_rate_ethylene_compiled.csv:28) | 89.1 (+58 %) against Li (4.2 sd); -36.2 (-13 %) against Lacroix (-1.7 sd) | yes for the published spread (Run 7's Monte Carlo samples 155 to 265); no against Li 2008 alone | none: 244 sits between the C2H4 and aromatic values, as a lump of what C2H4 becomes in 1.5 s would |
| surface rate constant at 900 C in BYU's recipe (m/s) | [sim fit] Run 7 1.2e-06 (infiltration/out/calibrate_byu.json:3) | [pub, hand] Li 2008 with H2 inhibition 0.545: 4.95e-06; Norinaga 2006 at 15 kPa carried to 44.8 kPa (order 0.60 to 0.71) with 0.545: 1.72e-06 to 3.08e-06 (validation-data/infiltration/pyc_deposition_rate_ethylene_compiled.csv:9) | Li x4.1 the fit (Run 7: 4.1); Norinaga x1.4 to x2.6 (Run 7: 1.3 to 2.9; infiltration/out/kinetics_check.md:10) | reproduced: Run 7's kinetics check is right; the fit is below every source (Run 7 says so) | none here; see E4 for the tube count |

### E4. Kane 2018 site density (H15) and Run 7's tube count

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| nucleation-site density in Kane 2018's diffusivity fit (per um2), H15 | [sim] Run 7 recomputed Kane's D with the counted 1e+04: D x16.7, tortuosity 0.26 (0.15 to 1.1) (infiltration/out/diffusivity_check.json:40) | [pub] Kane used 600, counted 1e4 (validation-data/infiltration/kane2018_knudsen_diffusion_in_forest.csv:23) | x16.7 in D; tortuosity 4.4 to 0.26 | yes: Run 7 used both and kept 0.54 (parallel-tube limit) to 4.4 in its Monte Carlo; it did not adopt 1e4 as central | none: Run 7 answered H15 (README item 4) |
| tube surface per volume, and what it does to k_s | [sim input] Run 7 S_v 1.29e+06 1/m (51 per um2 x 8 nm) | [pub, hand] Kane's forest 4.15e+06 1/m (120 per um2 x 11 nm; Run 7's own 4.15e+06, infiltration/out/diffusivity_check.json:14) | x3.2 | no for the central forest; Run 7 lists 'an over-estimated tube count' as one reason its k_s is low (README:151), but the counts are higher, not lower | Run 7: drop that explanation. With Kane's 120 per um2 the beams give k_s = 3.7e-07 m/s, x13 below Li 2008 (not x4.1). Fill and mass predictions are unchanged (they depend on k_s S_v only) |

## Pair (f): MD (Run 8) against the kinetics fits, carbon in iron, termination fits, pressures and compositions

### F1. Activation energies (Run 8 against the kinetics fits and published growth)

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| apparent activation energies of the steps MD resolves (eV) | [sim] Run 8: uptake -0.08 (-0.18 to 0.005), C-H scission 0.13 (0.054 to 0.2), full dehydrogenation 0.32 (0.21 to 0.5) (md/runner/out/arrhenius.json:2) | [pub] forest growth: Hart2006thesis 1.4 (C2H4/H2/Ar); Einarsson2008 1.5 (ethanol); Bronikowski2007 2 (not stated in abstract) (validation-data/growth/growth_kinetics_vs_T_compiled.csv); Run 8's survey 1.0 to 2.8 (md/README.md:309) | MD steps 0 to 0.5 against 1.4 to 2.0 (C2H4 and ethanol forests): at least 0.9 eV apart | yes, as Run 8 concludes: the resolved steps do not limit growth | none |
| growth-kinetics model: Ea of the initial growth rate (eV) | [sim fit] E_b = -1.21 +/- 0.21 at fixed pressure (growth-kinetics/out/kinetics.txt:37); at the height-optimal pressure [hand] 2.24 (numeric) = E_b + m E_c = 2.28 +/- 0.39 (no correlations) | [pub] Einarsson 2008, same curves, 'at the optimum ethanol pressure': 1.5 (validation-data/growth/growth_kinetics_vs_T_compiled.csv:40) | 0.778 (+52 %); fixed-pressure value has the opposite sign | marginal: 2.0 sd (correlations among E_b, m and E_c not included) | growth-kinetics: report the Ea at the optimum pressure beside E_b and add Einarsson's 1.5 eV as a check; the closed-loop prior's temperature slope is the part at stake |
| catalyst-lifetime activation energy (eV) | [sim fit] growth-kinetics E_d = 0.83 +/- 0.76 (growth-kinetics/out/kinetics.txt:39) | [pub] Bronikowski 2007 deactivation 3.4 (validation-data/growth/growth_kinetics_vs_T_compiled.csv:44); Run 8: no lifetime (100 ps) | x4 (different system) | not comparable (one MWCNT source, different chemistry) | none |

### F2. Carbon in iron (Run 8 against Run 10's diffusion data)

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| C migration barrier in bcc Fe (eV) | [sim] Run 8 at most 0.471 (straight-line drag; md/bench/out/islam2016_drag.json:139); tetrahedral site 0.39 (md/README.md:78) | [pub] Run 10: Wert 1950 0.872 (20,100 cal/mol), experiments 0.83 to 0.9 (validation-data/md-mesoscale/carbon_in_iron_diffusion_reference.csv:18); DFT 0.86 | -0.4 (-46 %); bulk C hops x67 (0.47) to x161 (0.39) too fast at 1073 K against DFT's 0.86 (Run 8's 70 to 160, reproduced); x76 to x183 against Wert's 0.87 | no (Run 8 says so) | Run 8 (force field): no fix on the runner; any MD dissolution or bulk-diffusion rate is 70 to 160x too fast. Run 10's D at 750 C: 1e-06 cm2/s (D0 0.02, Wert) |

### F3. Termination fits (Run 9 against the growth-kinetics model and Einarsson)

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| Weibull shape k of Einarsson's 25 curves | [sim fit] Run 9 median 0.6 (0.35 to 0.85) (mesoscale/out/termination/published_fits.json:3394) | [sim fit] growth-kinetics median 0.67 (0.44 to 0.97) (growth-kinetics/out/kinetics.txt:31) | -0.0701 (-10 %) | yes: ranges overlap; Run 9 frees the onset time and profiles the noise (its HANDOFF:76) | none |
| catalyst lifetime on Einarsson's curves (s) | [sim fit] growth-kinetics single-exponential tau median 109 (59 to 231) (growth-kinetics/out/kinetics.json:13); Run 9 Weibull scale median 45.5 | [pub] Einarsson 2008 'typical' tau 270 s (4.5 +/- 2.5 min; validation-data/growth/growth_kinetics_vs_T_compiled.csv:41) | growth-kinetics x0.40 the reported value | partly: the fitted range reaches into 120 to 420 s, the median does not | growth-kinetics: check whether the 600 s window (curves end at 586 to 600 s) truncates tau; Einarsson's 4.5 min may come from longer runs. Not settled here |
| termination physics in MD | [sim] Run 8: 100 ps reaches neither encapsulation nor carbide filling (md/README.md:329) | [sim fit] Run 9: lifetimes and stops from 54 s (Xiang 2007, mesoscale/README.md:59) to 13,200 s (Meshot 2020, mesoscale/README.md:57) | 10^12 to 10^14 times the MD time | not testable | none |

### F4. Pressures and gas composition (Run 8, Run 3, Run 7, the recipes)

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| C2H4 partial pressure in MD against the recipes | [sim input] Run 8 108 bar C2H4, 77 bar H2 at 1073 K (md/README.md:185); [hand] ideal gas, box minus particle: 108 bar | [hand] recipes: Run 3 'BYU growth A' 700/500 sccm C2H4/H2 at 101.3 kPa: 59.1 kPa; BYU 2018-2024 338/311 at Provo's 86 kPa (Run 7 basis): 44.8 kPa; REQ-312 infiltration 190 C2H4 / 200 Ar at 86 kPa: 41.9 kPa; Bedewy 2011 120/610 sccm at 101.3 kPa: 19.9 kPa | x183 to x542 | by design (Run 8 compares temperature slopes only); the uptake Ea at 100 bar is collision-limited, so it says nothing about sticking at kPa | none; carry 'x180 to x540 the recipe pressure' next to every MD rate |
| H2/C2H4 ratio and total flow of the 'BYU recipe' | [sim input] Run 8 20/28 = 0.71 (= Run 3's 500/700, gas-chemistry/README.md:40; Hutchison 2008, design/growth/analysis/out/sizing.md:25); REQ-302 'the BYU flow of 1200 sccm' (requirements/requirements.yaml:222) | [pub] BYU 2018-2024 (Kane, Sypherd, Fagergren, Olsen, Syme): 311/338 = 0.92 at 649 sccm (validation-data/growth/byu_baseline_growth.csv:29); Run 7 uses these. All 14 BYU sources in that file: 480 to 1402 sccm, H2/C2H4 0.40 to 1.83; the 10 from 2013 on: 480 to 728 sccm | -0.206 (-22 %); total flow 1200 against 649 sccm (x1.85) | BYU's recipe has changed: 1200 sccm in Hutchison 2008, 590 to 1402 sccm in 2010 to 2012, 480 to 728 sccm since 2013; runs mix them, and REQ-311 does not name one | integration: name the recipe REQ-311 reproduces (the 2018-2024 theses use 649 sccm, 338/311) and use it in REQ-302 and Run 3; at 649 sccm the MTI tube's 0.88 s at 750 C becomes 1.63 s (1.45 to 2.2 s for every BYU recipe since 2013), which meets REQ-302's 1 s (requirements/requirements.yaml:222) |
| Run 7 deposition Ea against Run 8 surface steps | [sim fit] Run 7 244 kJ/mol = 2.53 eV (pyrocarbon on carbon, no Fe) | [sim] Run 8 0.13 to 0.32 eV = 13 to 31 kJ/mol (C2H4 on Fe65) | x8 | not comparable: different surface and steps (Run 7 is checked against Run 10's sets, table E3) | none |

### F5. Shared inputs: the same published figures digitized by two runs

| quantity | run X value (file:line) | run Y or data value (file:line) | difference | within stated uncertainty? | which should move, and corrected value |
|---|---|---|---|---|---|
| Li 2016 Fig. 8b heights and 8d densities (4 moisture levels) | [pub, digitized] Run 9: 21 heights, 22 densities; +/-8 um, +/-0.36 ug/mm3 stated (mesoscale/data/growth_curves/li2016_fig8bd.csv:4) | [pub, digitized] Run 10: 24 rows; +/-4 um, +/-0.2 ug/mm3 stated (validation-data/growth/li2016_fig8.csv:9) | 21 matched heights: at most 3.8 um (4.9 %); 22 matched densities: at most 0.14 ug/mm3 (0.5 %) | yes (inside both stated reading uncertainties); Run 9 lacks the heights Run 10 read from occluded markers (40 ppm 10 min, 120 ppm 3 min, 120 ppm 5 min) | none; the 12 to 72 kg/m3 density range in E1 is the same from either file |
| Li 2016 Fig. 3a and inset (decoupled recipe, 10 s to 30 min) | [pub, digitized] Run 9: 12 points (mesoscale/data/growth_curves/li2016_fig3a.csv) | [pub, digitized] Run 10: 12 points (validation-data/growth/li2016_fig3a.csv) | main: height at most 0.38 um apart, time 0.031 min; inset: height at most 0.07 um apart, time 0.0018 min | yes (Run 9 states +/-6.3 um on the main panel) | none |
| Meshot 2020 Fig. 6b (Fe and Fe/Mo, to full termination) | [pub, digitized] Run 9: color trace on a 2 min grid, +/-11 um stated (mesoscale/data/growth_curves/meshot2020_fig6b.csv:4) | [pub, digitized] Run 10: 5 min grid, about +/-10 um stated (validation-data/growth/meshot2020_fig6b.csv:11) | Fe: 49 common times, at most 5.3 um (3.3 % above 100 um); plateau 1676 against 1674 um; Fe/Mo: 49 common times, at most 5.2 um (2.6 % above 100 um); plateau 768.4 against 768 um | yes | none |
| Einarsson 2008 Fig. 3 curves behind the Weibull and lifetime fits (F3) | [pub, digitized] Run 9 reads growth-kinetics' file (mesoscale/termination/fit_published.py:38) | [pub, digitized] growth-kinetics, 25 curves (growth-kinetics/kinetics.py:10) | same file | yes (identical input) | none: the k and tau differences in F3 come from the fit models, not the data |

<!-- tables:end -->

## Ranked inconsistencies, by consequence for the design

Sizes and the result that should move are given for each; the table row holds the file:line
citations.

1. **REQ-404's margin is quoted for forests 1.7 to 7.4 times denser than BYU's** (tables E1, E2).
   Run 9's termination discrimination [sim] assumes 0.03 g/cm3 (30 kg/m3). BYU forests are 4.06
   kg/m3 in Run 7 [sim input], 9 kg/m3 as cited by BYU [pub] and 18 kg/m3 from Kane 2018's areal
   tube density of 120 per um2 [hand]. With Run 9's own rule (noise up to 13 % of rho0 H tells the
   six hypotheses apart), the 10 ug noise has a margin of 1.6 to 3.5 on a 300 um BYU forest and 6.9
   to 30 on a 1.3 mm one [hand], not "about 40". The termination question needs long growths: BYU's
   longest (1 to 1.3 mm in 15 to 50 min; Kane 2018, Olsen 2024, Roberts 2023) give 5.3 to 30 [hand],
   while the 300 um growths of 5.5 min (Sypherd 2019) are stopped by time. During growth a BYU
   forest on 1 cm2 gains 3.7 to 23 ug per 10 s sample at Sypherd 2019's rates [hand], against the
   133 ug per 10 s on Bedewy 2011's forest that Run 10 H11 quotes [pub, hand]: a signal-to-noise
   ratio of 0.4 to 2.3 per sample, not 13. Run 9's threshold itself checks out (369 and 361 ug from
   its dAIC table [hand] against "about 390", -5 %), but its "13 % of the final areal mass" is 13 %
   of rho0 H; of the forest's own final mass it is 23 %. *Move:* Run 9's HANDOFF row for REQ-404 and
   Run 10 H11 (add the BYU case). At the tip, REQ-404's result note carries "a margin of about 40 on
   millimeter forests" and "signal-to-noise about 13" (`requirements/requirements.yaml` lines 607
   and 610 at `ae90604`) and should give the BYU numbers. *Affects:* REQ-404 and RISK-403 (the
   instrument's highest-risk requirement), the pass criterion of POC-IS-02 and whether the C20
   balance head (`design/in-situ/bom.csv:21`) is enough. A 10 ug balance still separates the
   hypotheses on BYU's millimeter forests, though with less margin than stated, and BYU growth
   curves have to be read from fits over many samples, a larger substrate or the optical height, not
   sample by sample.
2. **The in-situ punch rule for soft forests at 750 C fails for BYU's own forests** (D1, D6, D4).
   Run 6's softest class (S: 0.11 g/cm3, onset 0.177 MPa) [sim] is 6 to 28 times denser than BYU
   forests, and its onset is 8.4 times that of Yaglioglu 2012's fixed-catalyst forests (0.021 MPa at
   0.008 to 0.015 g/cm3) [pub]. For such a forest with c_f 1.15 to 1.41 [hand]: at room temperature
   0.19 to 0.23 mN on the 0.1 mm punch and 1.2 to 1.5 mN on the 0.25 mm punch; at 750 C (knock-down
   0.18 to 0.23, Bhowmick 2018) 0.87 to 1.3 mN on the 0.5 mm punch (marginal) and 3.5 to 4.4 mN on
   the 1 mm punch. *Move:* Run 6 (add a low-density fixed-catalyst class). At the tip, REQ-504's
   note says "In situ at 750 C, use 0.25 mm or larger on soft forests (run 6)"
   (`requirements.yaml:752` at `ae90604`); for BYU-like forests it should say 1 mm. *Affects:*
   REQ-504, REQ-501, DEC-524 (open). The mechanical BOM's one in-situ tip (M25, 1 mm alumina) is the
   right size (D4).
3. **The softest published modulus differs by a factor of 7.6 between Run 9 and Run 10** (D4). Run 9
   0.225 MPa (Tong 2005) [pub]; Run 10 1.7 MPa (Cebeci 2014) [pub]. At 1 % strain the 0.1 mm punch
   then reads 0.018 mN or 0.134 mN [hand]. For E = 0.225 MPa only the 1 and 2 mm punches reach 1 mN
   (1.77 and 7.07 mN [hand]), so Run 10 H10's "0.25 mm punch or larger" does not hold for the
   softest published forests. *Move:* Run 10 (add Tong 2005 and 2008 to H10, or say why they are
   left out). *Affects:* the REQ-504 punch rule (same conclusion as item 2: 1 mm in situ for soft
   forests).
4. **The "BYU recipe" is 1200 sccm in some runs and 649 sccm in others** (F4). Run 3, REQ-302 ("the
   BYU flow of 1200 sccm", `requirements/requirements.yaml:205`) and Run 8's H2/C2H4 ratio of 0.71
   use Hutchison 2008's 700/500 sccm; Run 7 and the 2018 to 2024 BYU theses (Kane, Sypherd,
   Fagergren, Olsen, Syme) [pub] use 338/311 sccm, 649 sccm in all, at Provo's 86 kPa (C2H4 partial
   pressure 44.8 kPa against 59.1 kPa [hand]). Across the 14 BYU sources in Run 10's file the total
   runs from 480 to 1402 sccm and H2/C2H4 from 0.40 to 1.83, but every one from 2013 on used 480 to
   728 sccm [pub]. At 649 sccm the MTI tube's 0.88 s mean residence at 750 C becomes 1.63 s (1.45 to
   2.2 s for every recipe since 2013) [hand, mean residence scaled with flow], which meets REQ-302's
   1 s. DEC-330 (`decisions/decisions.csv:136` at `ae90604`) lists a lower flow as an option, with a
   1 s mean within 25 K of the set point needing about 840 sccm or less at 750 C and 650 sccm at
   1000 C; 649 sccm meets both (at 1000 C only just), yet DEC-330 restates REQ-302 at 1200 sccm. MTI's "<200 SCCM"
   thermal-shock note applies at either flow. *Move:* integration (name the recipe REQ-311
   reproduces and use it in REQ-302 and Run 3). *Affects:* REQ-302, REQ-311, DEC-330 and Run 3's gas
   chemistry inputs.
5. **Different buckling-stress ranges and force bases in Runs 6, 9 and 10** (D2, D3). Ranges: Run 6
   0.177 to 2.02 MPa [sim], Run 9 0.85 to 2.5 MPa [pub], Run 10 0.225 to 1.3 MPa [pub]; each misses
   sources the others have, and the union is 0.021 to 2.5 MPa (plus Misra 2011's 10 to 30 MPa at 50
   % strain). Runs 9 and 10 use F = sigma A, but the constraint factor measured for a flat punch on
   a continuous forest is 1.15 (Lu 2012) [pub], so their forces are 15 % low (41 % at Run 6's upper
   1.41). Run 9's coverage holds at 1.15 (20 of 22 forests) but falls to 18 at 1.41 and 17 at 1.41
   times 1.3 [hand]. Run 6's own model gives 1.3 to 1.4 in its blind Lu 2012 check [sim], 20 % high.
   *Move:* Runs 9 and 10 (union range, forces times 1.15); Run 6 (central c_f 1.15). *Affects:* the
   REQ-504 rule and the "20 of 22" evidence in DEC-524.
6. **Dense floating-catalyst forests can need the 10 N cell on the 1 mm punch** (D1). Run 6's class
   D (E 37 MPa, onset 2.02 MPa at 0.23 g/cm3) [sim] is 0.27 and 0.20 times Yaglioglu 2012's
   floating-catalyst forest (E 138 MPa, yield 10 MPa at 0.2 g/cm3) [pub]. That forest needs 9 to 11
   N at onset on the 1 mm punch [hand], so the 10 N limit moves from the 2 mm to the 1 mm punch for
   such forests. The difference is inside the published scatter (a factor of 60 in modulus over 0.14
   to 0.26 g/cm3), so Run 6 is not wrong, but its plus or minus 30 % class spread is too narrow to
   size the at-line cell. *Move:* Run 6 (use Yaglioglu's forest as the upper bound). *Affects:*
   REQ-505 (10 N range) and DEC-524 (its 100 N cell option).
7. **REQ-504's small punches have no BOM line** (D4). The mechanical BOM has one in-situ tip (M25, 1
   mm alumina), carbide rods for the at-line 1 and 2 mm punches and a 1 mm ruby ball; it has no line
   for the 0.1, 0.25 or 0.5 mm flat punches, the square punches, the wedge or the needle [design].
   Run 9 recommends 0.1 to 0.5 mm punches for forests that buckle at 0.85 to 2.5 MPa, and Run 10 0.1
   to 1 mm in situ; on the 1 mm in-situ tip those forests need 0.67 to 2.3 N at 25 C (over the 1 N
   cell) but only 0.15 to 0.52 N at 750 C [hand]. *Move:* the mechanical BOM
   (`design/mechanical/bom.csv`). *Affects:* REQ-504 and the machining line XM1.
8. **The growth-kinetics temperature slope and lifetime against Einarsson's own values** (F1, F3).
   The model's fixed-pressure E_b is -1.21 +/- 0.21 eV [sim fit]; at the height-optimal pressure its
   apparent activation energy is 2.28 +/- 0.39 eV [hand] (2.24 numerically) against the 1.5 eV
   Einarsson 2008 report for the same curves [pub]: +52 %, 2.0 standard deviations without the
   parameter correlations. The single-exponential lifetime median is 109 s [sim fit] against
   Einarsson's typical 270 s [pub], a factor of 0.40; the fitted range (59 to 231 s) reaches into
   theirs (120 to 420 s). Whether the 600 s window truncates it is not settled here. *Move:*
   growth-kinetics. *Affects:* the closed-loop recipe prior and any temperature step it proposes; no
   hardware.
9. **Run 7's infiltration starting rate ignores the gas-switch transient** (E2). Run 7 resolves the
   starting rate to 8 to 10 % in 30 s [sim], assuming white noise. Run 10 H11 found thermobalance
   dips of 0.1 to 0.8 mg on a gas switch that recover in 0.5 to 1.2 min [pub], the same size as the
   first-minute infiltration gain of 0.44 to 0.53 mg [sim]. *Move:* Run 7 (quote the rate after the
   transient, blank-subtracted). *Affects:* the REQ-312 test procedure; the seal time and tortuosity
   results stand.
10. **Run 7's tube count is 0.43 times Kane 2018's** (E1, E4). Run 7 assumes 51 tubes per um2 [sim
    input]; Kane 2018 used 120 (the thesis does not say how it was measured) and Noyce 2019 counted
    70 to 152 by FIB [pub]. The surface per volume is then 3.2 times too small, and with Kane's 120
    per um2 the fitted surface rate constant would be 3.7e-7 m/s, 13 times below Li 2008 rather than
    4.1 times [hand]. Run 7's "over-estimated tube count" as a reason for its low k_s points the
    wrong way. Fill and mass predictions do not change (they depend on k_s S_v only). Run 7's
    as-grown density (4.06 kg/m3) is the low end of 4 to 18 kg/m3 [hand]. *Move:* Run 7 (wording;
    carry 4 to 18 kg/m3). *Affects:* no hardware; it sets the density in item 1.
11. **Run 6's 750 C knock-down of 0.30 has no source** (D6). Bhowmick 2018 gives 0.234 for modulus,
    0.230 for first buckling and 0.18 to 0.44 for flow stress [pub, hand]; the tip's REQ-501 note
    quotes "0.23 to 0.30" (`requirements.yaml:696` at `ae90604`). Run 6's per-class punch verdicts
    do not change at 0.18 [hand]. *Move:* Run 6 (0.23 for onset, 0.18 to 0.44 for flow). *Affects:*
    the wording of REQ-501's note.
12. **Run 8's carbon hop barrier in iron** (F2) is at most 0.47 eV [sim] against 0.86 to 0.87 eV
    [pub], so bulk carbon moves 67 to 183 times too fast at 1073 K [hand]. Run 8 says so itself.
    *Affects:* no design number; any MD dissolution or bulk-diffusion rate.
13. **Run 6 internal** (D6): `out/sizing/tables.md` shows NaN for the 1.5 mm dense pillar at 80 %
    strain, while the README's 37 to 70 N is right (30.3 MPa times the area times 1 plus or minus
    0.3 gives 37.5 to 69.6 N [hand]). DEC-524 quotes the right number.

## What agrees

- **Detection rule:** 1 mN, 20 times the 1 N cell's 0.05 mN, in Run 6, Run 9 and REQ-501 (D4).
- **Run 9's coverage** of 20 of 22 measured forests is reproduced, and it holds at the measured
  constraint factor of 1.15 (D3).
- **Run 6's force basis** (c_f sigma A, c_f 1.15 to 1.41, plus or minus 30 %) is reproduced to 1e-6
  for every class and punch in its sizing JSON (D2).
- **Runs 9 and 10 agree on the in-situ punch** once Run 9's coverage is read per punch: no forest
  needs the 2 mm punch alone (D4).
- **The design's sizing range** (onset 5 kPa to 5 MPa, `design/mechanical/calc/sizing.py:35`)
  brackets every run's range, 0.021 to 2.5 MPa, so the 1 N and 10 N cells and the punch set stand;
  only the rule for picking a punch moves (D4). The BOM's one in-situ tip (1 mm) is the size
  BYU-like forests need at 750 C.
- **Run 6's cyclic model** is within 0.01 to 0.04 strain of Pathak 2013 on three of five cycles
  (D5).
- **Run 6's class D modulus** is inside the published scatter (D1), and its M to D stress exponent
  (0.95) matches Run 9's n_A^1.0 in value (a coincidence of different physics, not a validation).
- **Run 7's activation energy** (244 kJ/mol) lies between Li 2008 (155) and Lacroix 2009 (280) and
  inside its own Monte Carlo range; its comparisons with Li 2008 (a factor of 4.1) and Norinaga 2006
  (1.4 to 2.6, carried to 44.8 kPa) are reproduced (E3). Run 7 answered H15 on Kane's site density
  correctly (E4).
- **Run 7's balance conclusion:** infiltration multiplies the forest's mass about 410 times, so
  REQ-404's 10 ug is 2e-4 of the gain and the head's range is the binding item (E2).
- **Run 9's discrimination threshold** (about 390 ug) is reproduced to -5 % from its dAIC table
  (E2).
- **Run 8's conclusion** that the steps it resolves (0 to 0.5 eV) do not limit forest growth (1.4 to
  2.0 eV for C2H4 and ethanol forests) holds, and its 108 bar is reproduced by the ideal-gas law;
  its gas composition is Run 3's (F1, F4).
- **Weibull shape:** Run 9's median k of 0.60 against growth-kinetics' 0.67 (-10 %, ranges overlap);
  both read the same Einarsson digitization (F3, F5).
- **Shared digitizations:** where Run 9 and Run 10 digitized the same published figure, they agree
  within the stated reading uncertainty: Li 2016 Fig. 8 heights within 3.8 um (4.9 %) and densities
  within 0.14 ug/mm3, Li 2016 Fig. 3a within 0.4 um, Meshot 2020 Fig. 6b within 5.3 um (3.3 %) (F5).

## Not checked, or not testable here

- Run 9's recovery (0.23 to 0.65) and dissipated fraction (0.84 to 0.94) are rate effects at 5 m/s
  and cannot be compared with published quasi-static values; its density exponent (n_A^1.0) waits
  for the quasi-static ORC phase 1 (D1, D5).
- The published values were taken as Run 10 and the runs compiled or digitized them; no paper was
  re-read, except that two runs' digitizations of the same figure were compared (F5).
- `simulation/mlip/` (Run 11) was not used for any number.
- REQ-401 (height), REQ-506 (oscillation) and REQ-507 (foil bending) were not checked against these
  runs, apart from the note in D5 that Run 9's loss coefficient should not feed REQ-506. The in-situ
  balance's own noise in flowing gas (C20, REQ-404) is Run 10 H11's check and was not redone.
- Gas-phase chemistry (Run 3) and the thermal and CFD runs enter only through the recipe pressures
  and the REQ-302 residence time (F4).
