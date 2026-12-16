# Sources of the figures

Every figure here is **Simulation** (agent-run, nothing measured), made by [`figures_tc.py`](../../figures_tc.py)
from this folder's model outputs (`out/coupled/`, `out/stress/`, `out/unload/`, `out/full_run/`, `out/tube1d/`,
`chem/out/`), never a photo. The cross-sections are cuts through the CalculiX solid fields of the two-way runs.
Each PNG's JSON lists its input files, every number it shows and the style checks; `MANIFEST.json` holds the
hashes and versions.

| File | Tag | What it shows (its title) | Made by |
|---|---|---|---|
| `tc_coupling.png` | Simulation (preCICE two-way against two one-way CalculiX runs) | Holding the gas at its steady state would overstate the coupon's early heating by up to 72 K | `figures_tc.py` |
| `tc_cycle.png` | Simulation (preCICE two-way heat-up and cool-down; seals from the 1D tube model) | From cold, the coupon settles 40 minutes after the ramp starts; the seals stay below 30 °C | `figures_tc.py` |
| `tc_full_run_center_w0.png` | Simulation (preCICE coupon, Cantera CRECK gas, fitted catalyst model with 100 draws) | In one whole run, the gas's delay costs 5 % of the forest; the coupon's level, 17 % | `figures_tc.py` |
| `tc_load.png` | Simulation (preCICE 3.5: OpenFOAM v2412 gas, CalculiX 2.20 solids, coarse mesh, explicit coupling) | A cold carrier loaded into the hot zone comes within 2 K of its steady temperature after 6.1 minutes | `figures_tc.py` |
| `tc_stress.png` | Simulation (preCICE temperatures; CalculiX 2.20 static stress) | A cold load stresses the sled most, 2.7 MPa after 32 s; the window stays under 3.1 MPa | `figures_tc.py` |
| `tc_switch.png` | Simulation (Cantera 3.2 CRECK along the 1D tube; preCICE two-way coupon) | After the switch, the catalyst sees steady gas within 55 s and the coupon cools 1.6 K | `figures_tc.py` |
| `tc_unload.png` | Simulation (CalculiX 2.20, radiation and natural convection in the load lock) | The carrier cools to the robot's 60 °C in 8 minutes in argon and 5 in helium | `figures_tc.py` |
