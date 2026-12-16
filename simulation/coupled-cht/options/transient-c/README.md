# Option C over time: two-way transients, time-dependent chemistry, catalyst kinetics and deposition (issue 84)

**Status (2026-12-16, in progress):** agent work on the runner (issue 84, stacked on PR 89). Every result here will be
simulated; nothing is measured. This file is the plan until the results land.

PR 89's steady sweep ([`../sweep-c/README.md`](../sweep-c/README.md)) found that in option C the heat transfer is not
the limit (coupon 11 to 16 K below the furnace and uniform within 3 K, window under 3.5 MPa, seals under 50 °C), that
ethylene breakdown sets the operating window (preheat off or at most 650 °C, growth furnace 725 to 775 °C, 1,000 to
1,700 sccm at recipe A's ratio), and that the window's low-flow and preheat edges hinge on the unmeasured furnace wall
profile and on which chemistry-to-growth link holds. This folder asks what changes over time: during a heat-up, when
a cold carrier is loaded, when the growth gas is switched on, during the cool-down, and over hundreds of runs.

## Which cases, and why

| Point | Setting | Why it was picked |
|---|---|---|
| center | 1,500 sccm at recipe A's ratio (875 C₂H₄, 625 H₂), 750 °C, preheat off, dry | PR 89's starting recipe; its height moves 5 % or less with the furnace profile, so the transients are not swamped by that unknown |
| low | 1,000 sccm, preheat 650 °C, 750 °C | The window edge that rests on the wall profile, and where the two growth links disagree most; the gas stays hot longest |
| high725, high775 | 1,700 sccm at 725 and 775 °C | Fast gas cools the coupon most; 775 °C gives the hottest window and seals and the most breakdown inside the growth zone; 1,700 sccm is the 1 slm controllers' cap at recipe A's ratio |
| water | 0, 50, 100, 200 ppm at the center | Water moves height most in PR 89; only how fast it reaches the catalyst is new here |

The points are defined once in [`cases.py`](cases.py).

## Pieces

| Part | Script | Where it runs |
|---|---|---|
| Steady references at the points (PR 89's `run3d.py`, unchanged physics) | [`steady3d.py`](steady3d.py) | runner |
| CalculiX solids for preCICE: tube, sled, carrier, coupon, furnace bands as time-varying film and radiation, cavity radiation | [`csolid.py`](csolid.py) | runner |
| Two-way transients through preCICE (OpenFOAM gas, CalculiX solids): steady, heat-up, load, gas switch, cool-down | [`coupled.py`](coupled.py) | runner (center, one corner), ORC (all) |
| Time-dependent gas chemistry | `chem/` | runner |
| Catalyst kinetics over a run | `kinetics/` | runner |
| Deposition over many runs, bake schedule | `deposition/` | runner |
| Furnace wall profile: traverse plan and sensitivity bounds | `profile/` | runner |
| ORC brief for the full transient set | `orc/` | ORC, ready to post |
