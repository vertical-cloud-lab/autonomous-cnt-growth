# Truth models of the CNT twin (child 2 of 6, issue 72)

The twin's hidden world: what a coupon grown at a recipe really does, what the instruments report about it, and
the true optima the campaigns are scored against. The CNT counterparts of byu-vcl's `vertical-lab/twin/truth_al.py`,
`truth_cu.py`, `physics.py` and `oracle.py` (branch `claude/twin-round6`). Every number here is a model of the
literature, not a measurement on this instrument, which does not exist yet.

| Module | What it holds | byu-vcl counterpart |
|---|---|---|
| [`truth.py`](truth.py) | `Truth`, the INTERFACES v0.2 truth call: `sample(recipe_actual, rng, fidelity)`, `expected`, `expected_batch`, `fault_prob`; the drop-in for child 1's `StubTruth` | the truth objects the campaigns hold |
| [`truth_growth.py`](truth_growth.py) | the growth truth: height against time, termination, density, alignment and tube diameter over the 10 recipe inputs, plus what no model sees (a seed-fixed random field, reactor seasoning, the coupon's temperature map) | `truth_al.py`, `truth_cu.py` |
| [`truth_mech.py`](truth_mech.py) | the property truth: axial modulus, buckling stress, recovery, loss and cyclic retention from density, alignment and diameter, with its own random field | the strength and corrosion parts of `truth_al.py`, `truth_cu.py` |
| [`physics.py`](physics.py) | closed forms with sources: stretched-exponential catalyst death, collective stop, areal mass, preheat conversion, tube geometry, foam scaling, waviness, flat punch on a transversely isotropic forest | `physics.py` |
| [`noise.py`](noise.py) | input scatter, run and stripe scatter, and the measurement layer per output and fidelity, with a table of sources | the test noise inside byu-vcl's truths |
| [`oracle.py`](oracle.py) | the true optima by dense search for each truth seed, written to [`out/truth/oracle.json`](out/truth/oracle.json) | `oracle.py` |
| [`calibrate_truth.py`](calibrate_truth.py) | the fits: growth (stage A per curve, stage B jointly), properties, and the run-to-run scatter | none (byu-vcl's truths were set by hand) |
| [`calibration_report.py`](calibration_report.py), [`truth_figures.py`](truth_figures.py) | [`out/truth/calibration.md`](out/truth/calibration.md) (all 92 Run 10 datasets: used, read or not applicable, and the fit quality) and the figures in `out/truth/` | none |

## Use

```python
import numpy as np
from twin.truth import Truth
truth = Truth(seed=0)                                  # the seed fixes the hidden landscape
obs = truth.sample(recipe_actual, np.random.default_rng(1), fidelity="indent")   # what the instruments report
truth.expected(recipe)["H"]                            # noise-free targets, for scoring only
```

`recipe_actual` is a dict keyed by the 10 names in `truth_growth.DIMS` (the campaign run's box) or an array in that
order. The facility has already put the deposited film in it, so the truth adds no film scatter. It drops no runs
(hardware faults are the facility's); recipe-caused failures are `fault_prob` (tar, up to 25 % at full preheat
conversion). All noise comes from the `rng` passed in. `python -m twin.oracle` rebuilds the oracle (8 min);
`python -m twin.calibrate_truth` refits everything (a few minutes); `python -m pytest twin/tests/test_truth.py` runs
the tests.

## What the truth is

- **Growth.** Catalyst death follows a stretched exponential, exp(-(t/τ)^k), and the forest stops all at once when
  the live fraction drops to f_c (Bedewy 2009's collective stop). Each tube's rate decays on its own, slower time
  scale (τ_v = 17 τ), so the forest gets lighter while it still grows. The rate is Arrhenius × Langmuir in the
  effective carbon pressure × a Fe-thickness optimum × water and H₂ terms. Preheating converts C₂H₄ at Norinaga's
  rate, which boosts growth up to a tar onset that shortens the catalyst's life. Tube diameter follows the Fe
  thickness, and the number density follows from volume conservation and an active fraction. Alignment follows the
  number density, with a crust on top and fading at the base.
- **Properties.** The axial modulus scales as density^1.37, softened by waviness (from the Hermans parameter) and
  stiffened by amorphous carbon from the preheater. The buckling stress is set by the base density. Recovery is
  logistic in diameter, alignment, density and strain. The cyclic forms are assumed.
- **Hidden effects** (what no policy's model has): smooth random fields over the recipe space, fixed by the seed,
  on rate, lifetime and tube density (6, 8 and 10 % log SD) and on modulus, buckling and recovery; reactor
  seasoning after a clean (`Truth.runs_since_clean`; the oracle assumes a seasoned reactor); the coupon's
  temperature map from ping J's coupled heat-flow model (stripes at −5.6, −1.0 and −1.2 K from the center).
- **What is measured.** At every fidelity: four camera readings of each stripe and the stop time. From `indent` up:
  density by weighing, the axial modulus recovered from the punch stiffness with run 6's layer model and the
  measured height (`E_MPa`; NaN on stripes under 20 µm), and recovery. `indent_cyclic` adds the retention after 100
  cycles; `sem` adds alignment and diameter. `final` (the conventional lab) is one optical height. Each field comes
  with its own 1 sigma, per observation.

## Placeholders and estimates

- The cell has no data yet: its absolute rate, cooling and preheat residence carry over from BYU's hot-wall furnace
  and the literature reactors (per-reactor offsets, with BYU as the absolute anchor).
- The `perf` objective is a stated placeholder until Rob picks a target: the geometric mean of height
  20 to 1000 µm (log), modulus 1 to 100 MPa (log) and recovery 0.3 to 0.9.
- The true height maximum (10.8 ± 0.6 mm over 16 seeds) sits at the box's hot, carbon-rich, fast-flow corner: 3x
  the tallest forest in Meshot 2009, so it is an extrapolation.
- Assumed sizes: the camera's 5 % edge effect, the 0.5 log SD of the shear ratio in the modulus inversion, the
  cyclic forms, the tar fault probability, the hidden-field amplitudes and the seasoning curve.
- Known misfits are listed in [`out/truth/calibration.md`](out/truth/calibration.md).

## Figures

`python -m twin.truth_figures` writes `out/truth/fig_truth_*.png`: the Meshot 2009 preheat response, in-situ curves
from two reactors, density and alignment, moduli and recovery, noise by output and fidelity, and slices through the
true optimum.

## How to regenerate

From a clean runner with Python 3.12 or later and `twin/requirements-truth.txt` installed, at the repo root:

```bash
python -m twin.calibrate_truth        # fits -> twin/data/truth_*_params.json, twin/out/truth/*.csv (a few minutes)
python -m twin.oracle --seeds 16      # -> twin/out/truth/oracle.json (about 8 min on 2 vCPUs)
python -m twin.calibration_report     # -> twin/out/truth/calibration.md
python -m twin.truth_figures          # -> twin/out/truth/fig_truth_*.png
```

## Checks that must pass

```bash
python -m pytest twin/tests/test_truth.py -q
python .claude/skills/provenance/scripts/manifest.py check twin/out/truth
```
