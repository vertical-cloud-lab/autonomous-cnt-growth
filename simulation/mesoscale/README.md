# Run 9: mesoscale forest mechanics and population growth-termination models

**Status (2026-12-11):** simulation wave run 9 on PR 42, done on a 4-vCPU GitHub runner in 5.5 h.
Nothing here is validated on this instrument, which does not exist yet. Every figure is labeled
"simulation", and the fitted curves are published data digitized here. Changes needed outside this
folder are in [`HANDOFF.md`](HANDOFF.md).

| Folder | What |
|---|---|
| [`termination/`](termination/) | six termination hypotheses as height and mass models, fits to 40 published curves with bootstrap uncertainty, and which in-situ measurements separate them |
| [`mesocnt/`](mesocnt/) | LAMMPS `mesocnt` validation (V1 to V5), runner-scale forest compression, the damping and rate test, analysis and animation |
| [`lammps-patch/`](lammps-patch/) | a three-hunk patch to LAMMPS's `angle_mesocnt.cpp` (stable 30 Sep 2026), found in validation |
| [`data/`](data/) | digitized growth curves (14 datasets, SHA-256-checked scripts), 38 measured forest moduli, 44 in-situ methods |
| [`literature/`](literature/) | forest mechanics and termination-mechanism reviews with sources; Edison queries (key refused) |
| [`out/`](out/) | results as JSON and CSV, figures |

## 1. Questions and the decisions they feed

| Question | Decides | Traces to |
|---|---|---|
| Which in-situ measurements, at what noise and rate, tell the termination hypotheses apart? | the height and mass requirements, and whether in-situ mass is needed at all | SQ-01, SQ-02, Q-S1; REQ-401, REQ-404, REQ-405 |
| What do published growth curves say about the hypotheses, with uncertainty? | the priors and the first experiments | SQ-01, SQ-08 |
| How do areal density and waviness set a forest's compressive response, and what does the in-situ punch have to cover? | force range, resolution and punch sizes; the supercomputer production plan | SQ-04, SQ-52, Q-S2; REQ-501, REQ-502, REQ-504 |

## 2. Termination hypotheses ([`termination/models.py`](termination/models.py))

Each hypothesis gives the forest height H(t) and the areal mass m(t) (so the density of each new
slice, dm/dH). Root growth: the newest material is at the bottom.

| Model | Mechanism | Height | Density of new slices |
|---|---|---|---|
| M1 | every tube slows (catalyst deactivation, one lifetime τ) | v0 τ (1 − e^(−t/τ)) | constant ρ0 |
| M1s | every tube slows, then all stop at once at ts | M1, flat after ts | constant |
| M2 | tubes die one by one (Weibull lifetimes τ_d, shape k); live tubes grow at v0 and carry the dead ones; collective stop when the live fraction falls to f_c | v0 t until the stop | ρ0 × live fraction |
| M3 | M2 plus slowing of each tube (τ_v) | | |
| M4 | tubes die one by one and each stays anchored where it stopped; mean-field forest front | v0 ∫ f dt (stretched exponential) | ρ0 f |
| M5 | supply limited by diffusion through the forest: rate v0 / (1 + H/L_D) | L_D (√(1 + 2 v0 t / L_D) − 1) | constant |

Identities checked in the code (`python termination/models.py`, all to 1e-7 or better): M4 at k = 1
has M1's height curve; M3 with τ_v → ∞ is M2; **M2's areal mass has exactly M4's height form**
(ρ0 v0 ∫f dt), M4's own mass is the same form with τ_d/2^(1/k), and M3's mass has M1's height form
with 1/τ = 1/τ_v + 1/τ_d. The literature review ([`literature/termination-models.md`](literature/termination-models.md))
numbers the published mechanisms L1 to L8 and maps them onto these.

### 2.1 Published curves ([`out/termination/published_fits.json`](out/termination/published_fits.json))

Height-only fits with the noise level profiled out, ranked by AICc; 16 to 84 % ranges from a
60-sample residual bootstrap of the best model. Units: s and µm (Puretzky 2005 in µm too).

![published fits](out/termination/published_fits.png)

| Curve | Points | Best (height only) | Next best | Best model's parameters (16 to 84 %) | rms (µm) |
|---|---|---|---|---|---|
| Einarsson 2008, 25 curves | 25 × 39 to 40 | M4 on 25 of 25 | M1 behind by ΔAICc 19 to several hundred (median 131) | Weibull k median 0.60 (0.35 to 0.85) | |
| Futaba 2005, Fig. 1 | 11 | M1 | M1s, ΔAICc 5.9 | τ = 248 (235 to 264) s | 17.9 |
| Vinten 2010, Fig. 3a, 900 °C | 41 | M1s | M4, ΔAICc 27.0 | stop = 231 (228 to 233) s; τ = 285 (266 to 296) s | 1.7 |
| Meshot 2020, Fe | 124 | M1s | M4, ΔAICc 35.4 | stop = 13,200 (13,100 to 13,300) s | 36 |
| Meshot 2020, Fe/Mo | 123 | M1s | M5, ΔAICc 8.8 | stop = 12,900 (12,700 to 13,200) s; τ unbounded (linear, then stop) | 33 |
| Xiang 2007, Fig. S1a | 147 | M4 | M1s, ΔAICc 40.6 | τ_d = 54.4 (53.7 to 55.0) s; k = 1.08 (1.07 to 1.09) | 0.08 |
| Puretzky 2005, 600 °C | 28 | M4 | M1s, ΔAICc 67.3 | τ_d = 321 (319 to 322) s; k = 2.17 (2.12 to 2.22) | 0.019 |
| Puretzky 2005, 775 and 800 °C | 23, 8 | M5 or M1 (tie) | | L_D unbounded: no curvature to fit | |
| Puretzky 2005, 850 °C | 6 | M1 | M5, ΔAICc 16.4 | τ = 70.9 (69.1 to 72.4) s | 0.005 |
| Puretzky 2008, Fig. 3a, 730 °C | 58 | M1 | M4, ΔAICc 0.9 | τ = 773 (728 to 814) s | 37 |
| Li 2016, Fig. 3a and 8b (5 curves) | 5 to 7 each | M1 (4), M1s (1) | | too few points for firm ranking | 10 to 72 |

Reading: smooth, stretched decays (M4, a spread of lifetimes) dominate the in-situ absorbance data;
video and laser-ranging data with dense sampling often show an abrupt stop (M1s). Height alone
cannot say whether an abrupt stop is synchronous (M1s) or collective (M2, M3): section 2.3.

**Caveat on the absorbance curves (Einarsson, Xiang).** They are optical absorbance through the forest,
converted to thickness with one factor (L = A × 6.78 µm for Einarsson). Absorbance counts the tubes in
the beam, so it tracks the areal mass, not the height. Read as mass, M2 and M4 both predict a stretched
curve (identities above), and M1 and M3 an exponential. So the 25 of 25 "M4" wins
say the number of growing tubes fell with a spread of lifetimes (Weibull k about 0.6); they cannot say
whether the forest front kept moving (M2) or slowed with the live fraction (M4), and refitting them as
mass would only relabel the same curves. The fits here treat every
curve as height; the direct height data (video, laser ranging) are the ones that show abrupt stops.

### 2.2 Height and density of the same growths (Li et al. 2016, Fig. 8b and 8d)

The only published height and density pairs from the same forests (separate ex-situ growths, four
moisture levels, 4 to 7 points each). The joint fits hold the initial density to 0.003 to 0.3 g/cm³
and test a dense top crust (up to 0.5 g/cm³ over the first 5 µm) as an alternative to fewer tubes.

- The average density falls 3 to 5 times (62 to 71 mg/cm³ at 3 min, 12 to 25 mg/cm³ at 15 to 40 min)
  while the height levels off. Constant-density models (M1, M1s, M5) miss it by 0.016 to 0.020 g/cm³
  rms; population models (M2, M3, M4) fit it to 0.0006 to 0.004 g/cm³. The capped crust reaches only
  0.005 to 0.010 g/cm³ and sits at its cap.
- AICc ranks a population model first at three of four moisture levels, but decisively only at
  < 15 ppm, where the best constant-density model trails by ΔAICc 26 (best: M2, Weibull k = 1.44, 16 to
  84 % range 1.31 to 1.46, collective stop below 0.1 % live). At 40 and 450 ppm, M1s trails by only 1.8
  and 0.6: with 6 density points, the AICc penalty for the extra parameters nearly cancels the density
  misfit. At 120 ppm (5 heights, 4 densities) the 6-parameter models are not supported and M1 ranks
  first despite missing the density.
- What happens before the first density point (3 min) is not identified: at 40 ppm the initial density
  goes to its 0.3 g/cm³ cap (bootstrap 0.13 to 0.3). In-situ mass from the first minute would pin it.

### 2.3 Which measurements discriminate ([`termination/discriminate.py`](termination/discriminate.py), [`out/termination/discrimination.json`](out/termination/discrimination.json))

Synthetic 40 min runs from each hypothesis (about 1 mm of forest at 0.03 g/cm³, base parameters in the
script), every rival fitted to the noise-free data: expected ΔAIC = misfit/σ² + 2Δk, decisive above 10.
Monte Carlo check: 8 noisy runs per hypothesis, all six refitted, AICc.

![discrimination](out/termination/discrimination.png)

- **Height alone cannot separate a collective stop from a synchronous one, at any noise or rate.**
  M2 (fewer tubes, collective stop) and M3 are fitted by M1s (every tube slows, then all stop) with
  ΔAIC of −1.75, so the simpler wrong model wins. Monte Carlo at REQ-401 (2 µm, 1 Hz): runs from M2
  were called M1s in 8 of 8, runs from M3 in 4 of 8.
- **Adding areal mass identifies all six:** 48 of 48 correct at REQ-404 (10 µg per 10 s on 1 cm²).
  The expected ΔAIC for the hardest pairs (M2 or M3 against M1s) stays above 10 up to about 390 µg of
  noise per 10 s sample, which is about 13 % of the final areal mass (3 mg/cm²). It scales with the
  forest: a 100 µm forest at 0.01 g/cm³ (0.1 mg/cm²) needs about 13 µg, close to REQ-404's 10 µg.
- **Height requirement for the pairs height can separate:** the hardest is M5 against M4, decisive
  with height noise up to 17 µm at 1 Hz, or at 2 µm with samples every 15 s or faster (ΔAIC 34 at 15 s,
  8.5 at 60 s). REQ-401 (2 µm, 1 Hz) has a margin of about 8 in noise and 15 in rate for this question.
- Nested pairs (a rival that contains the truth: M1 → M1s, M3 or M4; M1s → M3; M2 → M3) can only be
  separated by parsimony (ΔAIC = 2Δk); the extra parameters go to their limits, which is the answer.

**Which methods reach these numbers** ([`data/insitu_methods.csv`](data/insitu_methods.csv), 44 rows;
resolution and rate as published):

| Need | Methods that reach it | Notes |
|---|---|---|
| Height, 17 µm at 1 Hz, or 2 µm every 15 s (M5 against M4) | telecentric imaging, 1 µm over more than 1 cm (Yasuda 2008, [10.1063/1.2987480](https://doi.org/10.1063/1.2987480), abstract); long-distance video, about 5 µm at 30 frames/s (Puretzky et al. 2008, [10.1088/0957-4484/19/05/055605](https://doi.org/10.1088/0957-4484/19/05/055605)); side-view camera, 30 µm per pixel every 5 s (Hasegawa and Noda 2010, [10.1143/JJAP.49.085104](https://doi.org/10.1143/JJAP.49.085104)) | REQ-401 (2 µm, 1 Hz) is met by the telecentric class with margin |
| Height in the first 5 µm (REQ-405) | time-resolved reflectivity, 0.3 µm per fringe every 140 ms (Puretzky 2005, [10.1007/s00339-005-3256-7](https://doi.org/10.1007/s00339-005-3256-7)) | fringes fade after the first few µm |
| Areal mass, 13 % of the final areal mass per 10 s | microbalances: TEOM below 1 µg (Švrček et al. 2006, [10.1063/1.2192515](https://doi.org/10.1063/1.2192515), abstract; powders and patterned Si, no forests); optical absorbance through a forest on quartz, absorbance up to about 4 at about 30 µm of SWCNT film (Einarsson 2008, [10.1016/j.carbon.2008.02.021](https://doi.org/10.1016/j.carbon.2008.02.021)); synchrotron X-ray attenuation, absolute density at 10 µm spots (Bedewy et al. 2009, [10.1021/jp904152v](https://doi.org/10.1021/jp904152v); review [10.1557/jmr.2016.498](https://doi.org/10.1557/jmr.2016.498); beamline only) | absorbance tracks areal mass if the mass extinction stays constant (alignment and diameter change it) |

The two mass methods cover opposite ends: absorbance works for thin forests (up to roughly 0.1 mg/cm²,
where it saturates), which is where a 10 µg microbalance is marginal (section 2.3: 13 µg needed for a
100 µm forest at 0.01 g/cm³); a microbalance has a margin of about 40 on millimeter forests, which are
opaque. Absorbance plus telecentric height on a quartz substrate would give the height and mass pair
for thin forests without a microbalance (HANDOFF.md).

Animation: [same areal mass, different height (unlisted, MVv_7O3JWuM)](https://www.youtube.com/watch?v=MVv_7O3JWuM),
M2 and M4 with identical mass curves, made by [`termination/animate_termination.py`](termination/animate_termination.py).

## 3. LAMMPS `mesocnt` validation ([`mesocnt/validate_mesocnt.py`](mesocnt/validate_mesocnt.py), [`out/validation/validation.json`](out/validation/validation.json))

Five checks with answers computed independently of LAMMPS, run on the build in section 5 with and
without run 9's patch ([`lammps-patch/`](lammps-patch/README.md)); EI = 17,427 eV·Å and EA = 768.9 eV/Å
from the (10,10) preset, R = 6.785 Å.

![validation](out/validation/validation.png)

| Check | Known answer | Patched | Stock |
|---|---|---|---|
| V1 adhesion of two parallel tubes, energy per length against spacing (20 Å segments) | my surface integral of the same switched Lennard-Jones over two cylinders; an atomistic sum over two explicit (10,10) tubes (ASE), averaged over registry | well at 16.734 Å, −0.098067 eV/Å: equals the integral to 3 × 10⁻⁷ and the atomistic well to 0.08 % (depth) | same (pair style only) |
| V2 cantilever, 200 nm, tip moved 15 Å | 3EIδ/L³ | 40, 20 and 10 Å segments: −3.0, −1.5 and −0.5 %, or 0.016, 0.013 and 0.24 % with the clamp taken half a segment low | 44 times too stiff (20 Å) |
| V3 clamped-free column pushed past buckling, 0.01 Å imperfection | elastica, P = P_cr (1 + Δ/2L) | 1.0002 to 1.0019 times the elastica at the last five shortenings (12 to 20 Å) | 5.4 to 7.0 times |
| V4 axial stiffness, tip pulled 1 Å | EA/L | exact (−1 × 10⁻¹⁰) | |
| V5 wavy tubes of the forest builder (amplitude 10, 20, 40 Å) | (EI/2)∫κ² ds of the same centerline at 1 Å; a released tube must straighten (no natural curvature) | stored energy 1.8 to 1.9 % below the 1 Å integral at all three amplitudes (20 Å chords; 0.98, 3.89 and 15.0 eV); released, each keeps 0.3 to 0.5 % of it, nearly straight and tilted by its clamped base angle | |

- In V3 the straight column overshoots the Euler load until the minimizer finds the buckled branch
  (displacement steps with a 0.01 Å imperfection); past buckling the patched force sits on the elastica.
- The stock angle style clamps 1/sin θ at 1000, so forces on nearly straight tubes are not the gradient
  of the energy: minimization stops early and the structure is too stiff (V2, V3). The patch also fixes
  θ0 after `read_restart` (180 *radians*) and a missing `fabs` in `single()`. Upstream issue drafted,
  not sent ([`lammps-patch/README.md`](lammps-patch/README.md)).
- `pair_style mesocnt` forces are not the exact gradient of its energy: a forest's minimization stalls
  at residual forces of 0.3 to 4 eV/Å, so forests are loaded by damped dynamics, and a FIRE
  quasi-static trial ([`mesocnt/forest_qs.py`](mesocnt/forest_qs.py)) did not converge in budget
  (bending modes are about 10⁴ times slower than bond stretching).
- V5 replaced a first version that compared a wavy tube's compliance with Castigliano's integral for a
  stress-free curved beam: `angle_style mesocnt` has no natural curvature (its energy is zero only for a
  straight tube), so that reference does not apply. Built waviness is stored energy (section 4).
- The old ORC input flagged every interior node as a tube end; with correct ends `mesocnt` runs 15 to
  20 times faster (2.4 to 3.6 million node-steps/s per core on a free runner core).

## 4. Forest compression at runner scale

FOREST_RESULTS_PLACEHOLDER

## 5. Rerun

```bash
# Python 3.12.16 venv: numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, pandas 3.1.2, ase 3.30.0
# (V1 atomistic sum), pymupdf 2.2 (digitizers), edison-client 0.19.0 (queries only)
# LAMMPS stable 30 Sep 2026 update 1, MPI, packages MESONT MOLECULE EXTRA-FIX EXTRA-COMPUTE MISC OPENMP,
# with lammps-patch/angle_mesocnt_run9.patch (patch -p1); potential C_10_10.mesocnt, sha256 923f600a...dc346.
# simulation/orc/mesocnt-forest/build_lammps.sh does the build. OpenMPI on the runner: mpirun --use-hwthread-cpus.
export LMP=/path/to/lmp MESOCNT_POT=/path/to/C_10_10.mesocnt
cd simulation/mesoscale/termination
python models.py                                                # model identities, 1 s
python fit_published.py --boot 60 --out ../out/termination      # 40 s
python discriminate.py --mc 8 --out ../out/termination          # 20 min on one core
python plot_termination.py --out ../out/termination
python animate_termination.py --out /tmp/termination_m2_m4.mp4  # 2 min; the video goes to YouTube
cd ../mesocnt
python validate_mesocnt.py --out ../out/validation              # V1 5 min; V2 to V5 about 1 h shared; --sections 5 reruns one
python damping_test.py --lmp $LMP                               # 9 cases; the 64 ns (100 nm) and 0.078 m/s (200 nm) ones about 50 min each alone
python sweep.py --workers 4 --lmp $LMP                          # 9 forests run, 5 skipped (reasons in their JSONs); about 4 h, mostly the 100 Å pair
python forest.py <the job's arguments> --work <its dir> --out <its json> --analyze-only   # finish a run that was cut
python analyze_forest.py --out ../out/forest                    # summary, rate series, punch tables, figures
python animate_forest.py --work /tmp/run9/forest/p300_a40_s1 --json ../out/forest/p300_a40_s1.json \
    --out /tmp/p300_a40_s1.mp4                                  # 40 s; the video goes to YouTube, not the tree
LMP=$LMP bash ../../orc/mesocnt-forest/run_smoke.sh             # ORC smoke case, 2 min
```

The digitizers in [`data/growth_curves/`](data/growth_curves/README.md) need the source PDFs (not
committed); each refuses a file whose SHA-256 differs from the one it was written for.

## 6. Not modeled, and limits

- The runner's forest loading is rate-dominated (section 4.1): its stresses are upper bounds, and only
  100 nm tubes reached a quasi-static estimate. Quasi-static numbers for 200 nm tubes need the
  supercomputer's phase 1.
- Runner forests are small (16 or 36 tubes, 200 nm tall, 10 K): second seeds at one pitch (300 Å) put
  the seed spread at 1 to 8 % in the stresses and 7 to 12 % in recovery; no size or temperature check
  was run (they move to phase 2).
- (10,10) single-wall tubes only (the one tabulated `mesocnt` potential); measured forests are 5 to
  30 nm multiwall tubes, with 10² to 10⁴ times the bending stiffness per tube.
- `mesocnt` has no natural curvature: built waviness is stored bending energy that neighbors must hold
  (V5). Waviness amplitude over wavelength is at most 0.01 (10 Å) and 0.04 (40 Å) here, against about 0.1
  to 0.2 measured in grown forests (Stein, Lewis and Wardle 2015, in
  [`literature/forest-mechanics.md`](literature/forest-mechanics.md)).
- The published-curve fits treat every curve as height; the absorbance curves are areal mass (section
  2.1), which leaves M2 and M4 indistinguishable there.
- The termination models are deterministic mean-field curves; they ignore radial variation across a
  substrate, run-to-run catalyst variation (Einarsson's sd(ln τ) = 0.50 between curves) and gas transients.
- The discrimination assumes the in-situ mass measures only the forest (no deposits on the holder or
  walls, buoyancy and flow drag removed) and that height is the forest top. Both are REQ-404 and REQ-401
  verification items.
- Edison returned 403 for this run's key; the four queries are in [`literature/edison/`](literature/edison/)
  for a later run.
