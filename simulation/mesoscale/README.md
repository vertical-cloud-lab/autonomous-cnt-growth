# Run 9: mesoscale forest mechanics and population growth-termination models

**Status (2026-12-11):** simulation wave run 9 on PR 42, done on a 4-vCPU GitHub runner in about 4.9 h (05:21 to about 10:15 UTC).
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

## 4. Forest compression at runner scale ([`mesocnt/forest.py`](mesocnt/forest.py), [`out/forest/`](out/forest/))

**Question:** how do areal density and waviness set a forest's compressive response, and what must the
in-situ punch cover (SQ-04, SQ-52, Q-S2; REQ-501, REQ-502, REQ-504)? **Answer from this run:** the
loading a runner can afford is rate-dominated, so the forest numbers below are upper bounds. The rate
test converged within one 100 nm forest (a held-out case within 0.04 %) but not for 200 nm tubes, which
came in at 0.77 times a prediction scaled from 100 nm; second seeds moved a 16-tube forest's mean
stress by 5 to 45 %, so that test is inconclusive at this size (4.1). This sets the supercomputer plan. The punch range comes
from published forests (4.3). Everything here is simulation and not validated.

**Setup.** 6 × 6 (10,10) tubes, 200 nm tall, on a square grid with roots jittered by 15 % of the pitch;
each tube bends as two sines per axis, each of amplitude a/2 and wavelength 100 to 300 nm, with 20 Å
segments and declared end nodes. Relaxed 300 ps at 10 K (Langevin, 1 ps), then a frictionless flat plane
(`fix indent ... plane`) moves down at constant speed to 15 % strain and back up at the same speed;
stress is the plane force over the cell area. The sweep used 10 ps Langevin damping and 6 ns to 15 %
(5 m/s, 2.5 × 10⁷ /s), the plan's protocol. `mesocnt` has no natural curvature (V5), so the built
waviness is stored bending energy; with 1 ps relaxation damping a 200 nm tube needs about 1.5 µs to
straighten, so the sweep's tubes keep their shape, while at the near-critical damping of 4.1 they
straighten within about a nanosecond unless contacts hold them.

### 4.1 The loading is rate-dominated ([`mesocnt/damping_test.py`](mesocnt/damping_test.py), [`out/forest/rate_series.json`](out/forest/rate_series.json))

Hand calculation first. The slowest bending mode of a clamped-free 200 nm (10,10) tube is
ω0 = 1.875² (EI / (m L⁴))^½ = 8.2 × 10⁸ rad/s (period 7.7 ns). With 10 ps damping it is overdamped and
relaxes in 1/(ω0² τ_d), about 150 ns, against 6 ns of loading. Near-critical damping, τ_d = 1/(2 ω0)
≈ 0.6 ns, relaxes it in about 1/ω0 = 1.2 ns, and a 100 nm tube relaxes 4 times faster (L²; critical
damping 150 ps). Test on one 4 × 4 forest (pitch 200 Å, waviness 40 Å):

![rate series](out/forest/rate_series.png)

| Case | Height (nm) | Damping (ps) | Loading | Speed (m/s) | Peak (MPa) | Mean over 1 to 2 % (MPa) | Recovery |
|---|---|---|---|---|---|---|---|
| sweep protocol | 200 | 10 | 2 ns to 5 % | 5.0 | 1.67 | 0.93 | 0.39 |
| near-critical damping | 200 | 600 | 2 ns to 5 % | 5.0 | 0.80 | 0.21 | 0.25 |
| near-critical, quarter rate | 200 | 600 | 8 ns to 5 % (stopped at 3.2 %) | 1.25 | 0.24 | 0.13 | n/a |
| near-critical, 0.31 m/s | 200 | 600 | 12.8 ns to 2 % | 0.31 | 0.167 (on contact, at 0.2 %) | 0.043 | n/a (load only) |
| near-critical, 0.078 m/s | 200 | 600 | 51.2 ns to 2 % | 0.078 | 0.039 (kink event at 1.5 %) | 0.021 | n/a (load only) |
| 100 nm, 1 ns | 100 | 150 | 1 ns to 2 % | 2.0 | 0.68 | 0.22 | 0.20 |
| 100 nm, 4 ns | 100 | 150 | 4 ns to 2 % | 0.50 | 0.22 | 0.125 | 0.80 |
| 100 nm, 16 ns | 100 | 150 | 16 ns to 2 % | 0.125 | 0.118 (no overshoot) | 0.107 | 0.91 |
| 100 nm, 64 ns | 100 | 150 | 64 ns to 2 % | 0.031 | 0.115 (no overshoot) | 0.1037 | n/a (unloading stopped) |
| 100 nm, 16 ns, second seed | 100 | 150 | 16 ns to 2 % | 0.125 | 0.094 | 0.072 | 0.96 |
| near-critical, 0.31 m/s, second seed | 200 | 600 | 12.8 ns to 2 % | 0.31 | 0.154 | 0.041 | n/a (load only) |
| near-critical, 0.078 m/s, second seed | 200 | 600 | 51.2 ns to 2 %, stopped for time at 0.84 % | 0.078 | n/a | n/a (stopped before 2 %) | n/a (load only) |

- At the sweep's speed, damping alone halves the peak (1.67 to 0.80 MPa) and cuts the mean over 1 to 2 %
  4.4 times; each fourfold slower punch then cuts the mean again (0.210, 0.127, 0.043 MPa at 5, 1.25 and
  0.31 m/s). Those steps are equal, so the three cases are not yet in the power-law regime and give no
  extrapolation (the fit code now refuses one; an unguarded exact fit returns −39 MPa).
- For 100 nm tubes the overshoot disappears by 16 ns: the curve rises monotonically to 2 %. The
  three-point fit σ = σ_qs + α v^β through 1, 4 and 16 ns (an exact fit, no uncertainty of its own)
  gives σ_qs = 0.103 MPa for the mean over 1 to 2 % (β = 1.24), which puts the 16 ns case 4 % above it.
  **Held-out test:** the 64 ns case, run afterwards, came in at 0.1037 MPa against the extrapolation's
  0.1037 (−0.04 %). With all four cases, σ_qs = 0.103 MPa and the 64 ns case is 0.7 % above it, so
  16 ns to 2 % is within 4 % of quasi-static and 64 ns within 1 %. The peak is a poor measure at slow
  rates: it becomes the stress at 2 % strain, 24 % above the peak extrapolation.
- The quasi-static estimate for these 100 nm tubes, about 0.10 MPa over 1 to 2 % strain, is 0.6 times
  the Euler load of free straight tubes (0.17 MPa). A guess at why it is below 1: tubes still bent, and
  tubes not yet touching the punch. The second seed's 16 ns case gives 0.42 times (next bullets).
  Recovery rises to 0.91 at 16 ns: loaded slowly to 2 %, the forest is nearly elastic.
- L² test: if relaxation time grows as the height squared and stress as the free-tube Euler load
  (1/L²), a 200 nm case should match the 100 nm forest at the same loading time ÷ (height / 100 nm)²
  (third panel). The 200 nm cases sit 1.94 and 1.30 times above the 100 nm fit at scaled times of 0.8
  and 3.2 ns: they close on it. **Prediction written before the result**
  ([`out/forest/l2_prediction_v0.078.json`](out/forest/l2_prediction_v0.078.json), committed in 619b167
  while the case was still running): 0.027 MPa for the 0.078 m/s case (0.63 times the Euler load),
  pass band ±10 %, or about 0.030 MPa if the 1.94-to-1.30 trend continues. **Result: 0.0208 MPa
  (0.48 times the Euler load), 0.77 times the prediction and outside the band.** In scaled time the
  200 nm cases went from 1.94 and 1.30 times the 100 nm curve to 0.77 times, crossing below it. Second
  seeds run afterward show that the band was too narrow for 16-tube forests (next bullet), so the test
  is inconclusive rather than failed.
- Second seeds (new roots, phases and wavelengths; `seed_spread_second_over_first_minus_1` in
  [`out/forest/rate_series.json`](out/forest/rate_series.json)): the 100 nm forest at 16 ns came in 32 %
  lower (0.072 against 0.107 MPa) and the 200 nm forest at 0.31 m/s 5 % lower (0.041 against 0.043). The
  0.078 m/s second seed kinked from 0.14 % strain, slowed as kinks formed (24,000 steps a minute on two
  ranks, against about 60,000 before) and was stopped for time at 0.84 % strain, just after a burst of
  kinks (1.6 to 9.1 kinked sites per tube in one 0.1 % step, which took 21 minutes): over 0.5 to 0.84 %
  its mean stress was 45 % below the first seed's (0.0108 against 0.0194 MPa), a matched window rather
  than the 1 to 2 % mean. The 100 nm second seed kinked (0.12 kinked sites per tube, from 0.3 % strain)
  and the first did not; every near-critical 200 nm case kinked, both seeds included (first kinks at
  0.14 to 1.75 % strain; up to 1.9 sites per tube in the first seeds, 9.1 in the stopped one). Forests that kink carry less stress, and in a
  16-tube forest whether a few tubes kink moves the mean by a third or more. The L² miss (−23 %) is
  inside that spread, so this forest size cannot test L²; the ±10 % band should have come from a seed
  spread, which was measured only afterward. At a fixed 200 Å pitch a buckled 200 nm tube also swings
  its tip twice as far as a 100 nm one ((4/π) L √ε for a clamped-free first mode: 255 against 127 Å at 1
  % strain), so contacts and kinks are likelier at 200 nm.
- Post hoc, after the seeds (`post_hoc_seed_averaged` in the same file, not part of the committed
  prediction): averaging the two 100 nm seeds lowers the L² prediction for the 0.31 m/s case to
  0.0275 MPa, and the two 200 nm seeds there average 0.0419 MPa, 1.52 ± 0.30 times it (standard errors
  from two seeds, indicative only). That assumes the second 100 nm forest has the first one's rate
  dependence, which was not tested. The 0.078 m/s pair cannot be averaged, since its second seed
  stopped before 2 %.
- The 200 nm series (first seed) has not converged. An exact fit through its three slowest cases
  (1.25, 0.31 and 0.078 m/s; β = 0.96) puts the quasi-static mean near 0.013 MPa (0.30 times the Euler load) and a
  10 % excess near 0.012 m/s (340 ns to 2 %), with no case left to test it; the 0.078 m/s case sits
  61 % above it. The peak's extrapolation through the three fastest cases missed the 0.078 m/s case by
  −75 %.
- Consequence: runner-scale numbers for 200 nm forests are upper bounds, and a 16-tube forest's value
  carries a realization spread of a third or more. The supercomputer plan's phase 1 measures each
  height's series on 16 × 16 forests (256 tubes), extends the 200 nm series to 0.00625 m/s on 8 × 8
  forests and repeats two cases with a second seed to measure the spread at that size
  ([`../orc/mesocnt-forest/README.md`](../orc/mesocnt-forest/README.md)).
  Kinks also slowed `mesocnt` fourfold (0.8 instead of about 3 million node-steps/s on one core), which
  the phase 1 sizing allows for. A cleaner L² test (a 100 nm forest at 100 Å pitch with the waviness
  halved) is still not exact: the kink radius is fixed, so halving every length doubles the curvature
  relative to it.

### 4.2 Sweep at the plan's protocol (rate-dominated: upper bounds)

![forest curves](out/forest/forest_curves.png)

| Forest | Pitch (Å) | Waviness (Å) | Tubes per cm² | Density (g/cm³) | Peak (MPa) at strain | Mean 1 to 2 % (MPa) | At 10 % (MPa) | Peak / Euler | Recovery | Loss coefficient | Strain reached |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p100_a40_s1 | 100 | 40 | 1e+12 | 0.0324 | 7.03 at 0.0065 | 4.14 | 2.45 | 41 | n/a | n/a | 0.149; unloading cut off at 0.146 |
| p100_a10_s1 | 100 | 10 | 1e+12 | 0.0324 | 18.9 at 0.0035 | 4.03 | 2.92 | 110 | n/a | n/a | 0.149; unloading cut off at 0.139 |
| p200_a40_s1 | 200 | 40 | 2.5e+11 | 0.0081 | 1.99 at 0.0053 | 0.936 | 0.435 | 46 | 0.65 | 0.84 | 0.149 |
| p200_a10_s1 | 200 | 10 | 2.5e+11 | 0.0081 | 4.73 at 0.0035 | 1.02 | 0.455 | 110 | 0.24 | 0.92 | 0.149 |
| p300_a40_s1 | 300 | 40 | 1.1e+11 | 0.0036 | 0.836 at 0.0055 | 0.436 | 0.191 | 44 | 0.40 | 0.91 | 0.149 |
| p300_a40_s2 | 300 | 40 | 1.1e+11 | 0.0036 | 0.794 at 0.0045 | 0.401 | 0.185 | 41 | 0.38 | 0.92 | 0.149 |
| p300_a10_s1 | 300 | 10 | 1.1e+11 | 0.0036 | 2.08 at 0.0035 | 0.45 | 0.196 | 109 | 0.23 | 0.93 | 0.149 |
| p300_a10_s2 | 300 | 10 | 1.1e+11 | 0.0036 | 1.93 at 0.0035 | 0.444 | 0.19 | 101 | 0.26 | 0.93 | 0.149 |
| p200_a40_s1_rate2 | 200 | 40 | 2.5e+11 | 0.0081 | 2.79 at 0.0065 | 1.44 | 0.635 | 65 | 0.28 | 0.94 | 0.149 |

Table from [`out/forest/summary.md`](out/forest/summary.md); every number is at 5 m/s with 10 ps damping (rate-dominated).

- Over three pitches (a ninefold span of areal density, 1.1 × 10¹¹ to 1.0 × 10¹² per cm²), the
  peak and the mean over 1 to 2 % scale as n_A^1.0 (exponents 0.98 to 1.04, about ±0.03 from the seed
  scatter below), so at 10 to 30 nm spacing each tube carries the same load, as independent columns
  would or as per-tube drag would at this rate. The stress at 10 % rises faster, as n_A^1.17 (waviness
  40 Å) and n_A^1.23 (10 Å) (about ±0.02), because tubes crowd and kink at the closest spacing. Open-cell foam models give 1.5 to 2 for the collapse stress (Gibson and Ashby,
  *Cellular Solids*, 2nd ed., 1997); the exponents here hold at the sweep's rate and say nothing yet about
  quasi-static scaling.
- Waviness sets the peak: 10 Å tubes peak 2.4 to 2.7 times higher than 40 Å tubes at every pitch.
  Peak over the Euler load is 101 to 110 for 10 Å and 41 to 46 for 40 Å at every density, a dynamic
  buckling load far above the static one. The mean over 1 to 2 % agrees within 9 %, and the stress at
  10 % within 5 % at 200 and 300 Å; at 100 Å the straighter forest is 19 % stiffer at 10 %.
- A second seed at 300 Å (new roots, phases and wavelengths) moved the stresses by 1 to 8 %
  (peak −5 and −7 %, mean over 1 to 2 % −8 and −1 %, stress at 10 % −3 % for both waviness values),
  recovery by 7 to 12 % and the loss coefficient by under 1 %
  ([`out/forest/summary.json`](out/forest/summary.json), `seed_spread_second_over_first_minus_1`). The
  waviness effect on the peak (2.4 to 2.5 times in both seed pairs) is far outside that spread. Its
  effect on the mean over 1 to 2 % and on the stress at 10 % at 200 and 300 Å is not, while the 19 %
  at 100 Å is about six times the seed spread of the stress at 10 %.
- Double rate (10 m/s, `p200_a40_s1_rate2`): peak 40 % higher, mean over 1 to 2 % 54 % higher, stress at
  10 % 46 % higher. Recovery (0.23 to 0.65) and the loss coefficient (0.84 to 0.94) are rate effects
  too: the punch retracts faster than the tubes follow.
- Kinks (angle sites past `mesocnt`'s kink criterion) appear early only at the closest spacing: at
  100 Å pitch from 0.75 % strain (waviness 40 Å) and 2.9 % (10 Å), 0.8 to 1.0 per tube at 10 % and 1.25
  to 1.31 at 15 %. At 200 Å kinks appear only after 10 % (0.17 per tube at 15 % with 40 Å waviness, a
  few transient ones with 10 Å); at 300 Å there are none.
- Checks: energy drift −7 × 10⁻⁵ of the kinetic energy per ns over a 50 ps NVE run at the 10 fs step;
  1.0 to 2.9 million node-steps/s per process with up to five LAMMPS jobs sharing the 4 vCPUs.
- The 100 Å pair was stopped at 07:48 UTC once loading had reached 15 % (its unloading is marked cut
  off, so it gives no recovery or loss coefficient). The planned 300 K, 10 × 10, half-rate and 100 and
  200 Å second-seed runs were skipped once the rate test showed the protocol is rate-dominated
  (placeholder JSONs give the reason); they move to the phase 2 grid. Second seeds at 300 Å (about 30
  minutes each) were run at the end to put a number on the seed-to-seed spread.

### 4.3 What the in-situ punch must cover (published forests, [`out/forest/punch_forces.csv`](out/forest/punch_forces.csv), [`out/forest/punch_coverage.csv`](out/forest/punch_coverage.csv))

![forest scaling and punch forces](out/forest/forest_scaling.png)

As-grown CVD forests 20 µm or taller from [`data/forest_modulus_literature.csv`](data/forest_modulus_literature.csv)
(Cebeci 2014's mechanically densified forests excluded):

- Buckling or plateau stresses of 0.85 to 2.5 MPa (6 forests, median 1.8) need 0.17 to 0.49 N on the
  0.5 mm punch, 0.67 to 1.96 N on 1 mm and 2.7 to 7.9 N on 2 mm. Misra 2011's stresses at 50 % strain
  (10 to 30 MPa, floating-catalyst forests) need 2.0 to 5.8 N on 0.5 mm.
- Moduli of 0.23 to 355 MPa (21 forests, median 4.6) give 0.018 mN at 1 % strain on the 0.1 mm punch for
  the softest forest, under REQ-501's 0.1 mN floor, and 11 N on 2 mm for the stiffest.
- No single punch covers the range within 1 N, but the REQ-504 set does for 20 of 22 forests: each has
  at least one punch whose smallest signal (force at 1 % strain, or at buckling if earlier) is 1 mN or
  more (20 resolution steps) and whose largest force is 1 N or less. The two exceptions are Misra 2011's
  densest forest taken to 50 % strain (1.45 N on the 0.25 mm punch). Forests with only a modulus are
  checked to 1 % strain, which understates their largest force. Proposed REQ-504 rule and the
  alternative (a second, 10 N load cell) are in [`HANDOFF.md`](HANDOFF.md).

### 4.4 Against measured forests (not a validation)

The simulated curves have the measured shape (a stiff rise, a peak, a softening plateau, little
recovery at speed), but their numbers cannot be compared: (10,10) single-wall tubes against 5 to 30 nm
multiwall tubes (10² to 10⁴ times the bending stiffness), 200 nm against 20 µm to 2 mm of height, and
nanoseconds against seconds of loading. [`out/forest/literature_mapping.csv`](out/forest/literature_mapping.csv)
reduces each measured forest to its bending span over tube spacing, ℓ/s = (n_A EI/E)^½ n_A^½, which
ranges from 0.12 to 28 (median about 2); the runner forests' rate-dominated moduli put them far below
that range, so the comparison waits for the phase 1 quasi-static values.

### 4.5 Animation

[Forest compression, p300_a40_s1 (unlisted, oWmeqKw5QAw)](https://www.youtube.com/watch?v=oWmeqKw5QAw):
36 tubes buckling under the punch to 15 % strain, with the stress curve; made by
[`mesocnt/animate_forest.py`](mesocnt/animate_forest.py). The caption states that the test is dynamic.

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
python damping_test.py --lmp $LMP                               # 12 cases (three second seeds); the 64 ns (100 nm) and 0.078 m/s (200 nm) ones 50 to 90 min each; the 0.078 m/s second seed about 3.5 h on two ranks (run 9 stopped it for time at 0.84 %, then forest.py --analyze-only)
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
  100 nm tubes reached a quasi-static estimate, for one forest. The 200 nm tubes kink at slow rates and
  came in below the prediction scaled from 100 nm, so their quasi-static numbers need the
  supercomputer's phase 1.
- Runner forests are small (16 or 36 tubes, 100 or 200 nm tall, 10 K): second seeds of the 36-tube
  forests at 300 Å pitch put the spread at 1 to 8 % in the stresses and 7 to 12 % in recovery; of the
  16-tube rate cases, at 5 % (200 nm, 0.31 m/s), 32 % (100 nm, where only one seed kinked) and 45 %
  (200 nm, 0.078 m/s, over 0.5 to 0.84 % strain, the second seed stopped for time). No size or
  temperature check was run (they move to phase 2).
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
