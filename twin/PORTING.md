# Porting byu-vcl's lab twin to the CNT instrument

The source is vertical-cloud-lab/byu-vcl, `vertical-lab/twin/` on branch `claude/twin-round6` (the alloy lab's twin
for DAL's science: byu-vcl PRs 394, 397, 400, 427 and 430 to 432), read 2026-12-12 at that branch's head. Each
sibling run on issue 72 adds its own section below for the modules it ported.


## Truth models (twin child 2: `twin/truth.py`, `truth_growth.py`, `truth_mech.py`, `physics.py`, `noise.py`, `oracle.py`)

| byu-vcl | CNT twin | What changed |
|---|---|---|
| `truth_al.py` `AlTruth`, `truth_cu.py` `CuTruth`: closed forms from powder to tensile bar, plus what the simulators cannot see (nucleants, the open database's errors, a seed-fixed random field over composition) | `twin/truth_growth.py` `GrowthTruth` and `twin/truth_mech.py` `MechTruth`, behind `twin/truth.py` `Truth` (INTERFACES v0.2) | One process instead of a chain: growth kinetics give height, termination, density, alignment and diameter, and the property truth turns those into modulus, buckling stress, recovery and cyclic retention. The constants are fitted to Run 10's literature datasets (27 fitted, `twin/out/truth/calibration.md`) instead of set by hand against reference alloys. The `RandomField` port is kept (vectorized) |
| the open database's errors (`thermo.py` "open" against "truth") | per-reactor offsets on rate and lifetime, and the cell's own random field, seasoning and coupon temperature map | There is no CVD growth database a policy could query. The policies' cheap model is child 4's kinetic model at an expert's starting constants (its `tiered` screen), which misses the hidden effects the same way |
| `physics.py`: atomizer (Lang), Rosenthal melt pools, material properties | `twin/physics.py` | Growth integrals (incomplete gamma), gas fractions and residence, preheat conversion, tube geometry, foam scaling, waviness, M3 indentation and the Pasternak flat punch |
| test noise inside each truth (tensile, hardness, corrosion) | `twin/noise.py` | Heteroscedastic noise per output and fidelity: in-situ camera, final optical, weighing, flat punch (with the inversion's error), recovery, cyclic block and SEM. Run-to-run scatter is sized to Oliver 2013's repeats |
| `oracle.py`: true utilities of reference alloys, the best designs a large search finds, how well the cheap screens rank designs | `twin/oracle.py` | Dense search per truth seed (16 seeds) for height and a stated performance target, thresholds for the time-to-within-1, 2 and 5 % metric, reference recipes (BYU's baseline, Oliver 2013's standard), and the screen's rank correlation |
| `test_twin.py`: the campaigns keep their own truths, runs reproduce | `twin/tests/test_truth.py` | Plus: INTERFACES fields per fidelity, plain-data observations, a policy deciding with the truth booby-trapped, a static scan of policy modules for truth imports and `recipe_actual`, no film re-draw, untouched global RNGs |

**Left out, and why:**

- Atomization, melt pools, lack of fusion, keyholing and hot cracking: no counterpart in CVD growth.
- byu-vcl's simulation actions a policy can buy (`sim_open`, `sim_tc`): not built. The cell's workflow has no cheap
  growth simulator to call per recipe, so the kinetic model enters as a policy's prior (child 4) instead. A
  purchasable simulation step could be added if one is wanted.
- `spaces.py` (composition rules, encode and decode): replaced by the 10-input recipe box, identical to the campaign
  run's `virtual_lab.DIMS`.
- Reference alloy tables: replaced by reference recipes in `twin/out/truth/oracle.json`.
- Not modeled in the truth: carbon infiltration after growth (a later stage of the instrument), catalyst annealing
  time and pretreatment, pressure (the cell runs at 1 atm), gases beyond C₂H₄, H₂, He, Ar and water, and the
  temperature gradient within a stripe (one offset per stripe from ping J's map; the within-stripe spread is read but
  unused).
- Film scatter and hardware faults: the facility's (INTERFACES section 2), so the truth adds neither.
