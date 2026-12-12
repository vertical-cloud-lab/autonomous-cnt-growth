# Truth models of the CNT twin (child 2 of 6, issue 72)

The CNT counterparts of byu-vcl's `vertical-lab/twin/truth_al.py`, `truth_cu.py`, `physics.py` and
`oracle.py` (branch `claude/twin-round6`):

| Module | What it holds | byu-vcl counterpart |
|---|---|---|
| [`physics.py`](physics.py) | closed forms with sources: stretched-exponential catalyst death, collective stop, areal mass, preheat conversion, coupon cooling, tube geometry, foam scaling, waviness, flat punch on a transversely isotropic forest | `physics.py` (atomizer, melt pools) |
| `truth_growth.py` | the growth truth: height against time, termination, density and alignment as functions of the recipe, plus what no model sees (a smooth random field fixed by the seed, reactor seasoning, the coupon's temperature map) | `truth_al.py`, `truth_cu.py` |
| `truth_mech.py` | the property truth: indentation modulus, recovery and cyclic response from density, alignment and tube size | the strength and corrosion parts of `truth_al.py`, `truth_cu.py` |
| `oracle.py` | the true optimum by dense search, written to `twin/out/oracle.json` for the campaigns | `oracle.py` |

**Status: work in progress.** This file is updated as the pieces land; the calibration report on the
literature datasets (Run 10, `simulation/validation-data/` on `claude/simulation-wave`) goes in
`twin/out/truth/`.

Every number here is a model of the literature, not a measurement on this instrument, which does not
exist yet.
