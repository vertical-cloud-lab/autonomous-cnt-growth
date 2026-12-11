# Thermal FEA of the reaction cell (simulation wave, run 1)

**Status: in progress (2026-12-11).** Simulation results, not measurements. Nothing here is validated
against the instrument until POC-302 and the commissioning tests measure it.

## Questions and the decisions they inform

| Id | Question | Decides | Traces to |
|---|---|---|---|
| T1 | How much power does the stage heater need at 550 to 950 C in 1 atm H2/Ar (and Ar/C2H4 for infiltration), against HeatWave's vacuum figures? | heater choice (G11), POC-302's pass criteria | REQ-301, REQ-312, POC-302 |
| T2 | At the growth set points, do the viewport, the copper gaskets, the Viton O-rings, the gate valve and the feedthrough stay inside their makers' limits with the planned water coil? Which need cooling, shielding or another rating? | coil design (G50), heat shields, window material | REQ-308, REQ-313, IF-13 |
| T3 | What must the cooling coil remove, at what water flow and temperature rise? | chiller (IF-13: no BOM has one), utilities (run 5) | IF-13, REQ-310 |
| T4 | Heat-up and cool-down: can the stage ramp at 100 C/min; how long until the cell is at steady state and until the carrier can be unloaded? | run time (REQ-310), recipe limits | REQ-301, REQ-310 |
| T5 | Thermal stress in the viewport glass and its Kovar seal, and in the CF flanges, at steady state and during the transients, against the makers' limits | window rating, ramp limits | REQ-308 |

## Plan

1. Hand calculations first (`handcalc.py`): gas properties, conduction and radiation estimates.
2. Validate the FE pipeline (gmsh + CalculiX 2.21) on analytical cases (`validation/`).
3. 3-D model of the cell and stage, defeatured from the growth model's geometry (`design/growth/`,
   `cad/library/`), with cavity radiation, gas heat transfer and the coil; steady state at the set points,
   mesh convergence.
4. Transients (heat-up, hold, cool-down) with a time-step study.
5. Thermal stress in the viewport and flanges.

Edison was not available (see [`literature/edison/README.md`](literature/edison/README.md)).
