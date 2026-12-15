# Supports for the cross and the quartz parts: check report

Written by `design/growth/analysis/supports.py` from the growth model at commit `f089229`. Units: mm, N, MPa.

## Degrees of freedom

| Body and supports | Constraints | Rank | Free | Redundant |
|---|---|---|---|---|
| cross on the old round cradles | 4 | 4 | 2 | 0 |
| cross in the two V-grooves | 4 | 4 | 2 | 0 |
| cross in the V-grooves with the bottom locator set | 6 | 6 | 0 | 0 |
| quartz tube: furnace liner (two stations) and the coupling's O-ring | 7 | 5 | 1 | 2 |
| quartz carrier on the button's rim | 3 | 3 | 3 | 0 |

## Every build step

Friction coefficient 0.3 (stainless on bare 6061, a cautious low value). Roll moment: the body's weight times its center of gravity's offset from the axis; positive rolls the top toward the viewport (+Y).

| Step | What | Mass on the stands (kg) | CG x, y, z (mm) | Roll moment (N m) | Old cradles' friction (N m) | Old cradles | V-groove faces A-, A+, B-, B+ (N) | Locator X, Y (N) |
|---|---|---|---|---|---|---|---|---|
| 1 | Cross into the two V-grooves | 6.48 | -1, -1, -1 | -0.04 | 1.09 | holds | 23, 23, 22, 22 | 0, 0 |
| 2 | Set the four locator pads on the bottom flange | 6.48 | -1, -1, -1 | -0.04 | 1.09 | holds | 23, 22, 22, 22 | 0, -0 |
| 3 | Heater stage into the bottom port | 8.15 | -0, -0, -22 | -0.04 | 1.37 | holds | 28, 28, 28, 28 | 0, -0 |
| 4 | Viewport on the back port | 8.95 | -0, 10, -20 | 0.86 | 1.51 | holds | 28, 34, 28, 34 | -0, 9 |
| 5 | Reducer, nipple and blank on the top port | 11.76 | -0, 10, 18 | 1.16 | 1.98 | holds | 37, 45, 36, 45 | -0, 12 |
| 6 | Inlet and exhaust adapters | 14.83 | -0, 8, 14 | 1.16 | 2.49 | holds | 47, 56, 47, 56 | -0, 12 |
| 7 | Cooling coil, one tube, filled with water | 15.51 | -0, 8, 14 | 1.16 | 2.61 | holds | 50, 58, 49, 58 | -0, 12 |
| 8 | Gate nipple and centering ring | 17.30 | -0, -8, 12 | -1.28 | 2.91 | holds | 65, 55, 65, 55 | 0, -13 |
| 9 | Gate valve on its rest, then the claws (valve rest in) | 22.39 | 0, -62, 43 | -13.64 | 3.77 | rolls | 66, 55, 66, 55 | 0, -15 |
| 10 | Valve rest out: the locator holds the valve | 22.39 | 0, -62, 43 | -13.64 | 3.77 | rolls | 128, 27, 128, 27 | 0, -143 |
| 11 | Tube coupling on the inlet adapter | 22.75 | -3, -61, 42 | -13.64 | 3.83 | rolls | 131, 30, 128, 26 | 0, -143 |
| 12 | Quartz tube in (the furnace carries most of it) | 22.87 | -4, -61, 42 | -13.64 | 3.85 | rolls | 133, 31, 127, 26 | 0, -143 |
| 13 | Exhaust cross, gauge, blank, hygrometer | 25.29 | 17, -58, 38 | -14.32 | 4.25 | rolls | 268, 162, 155, 49 | 0, -150 |
| 14 | Vent branch | 27.78 | 36, -38, 28 | -10.38 | 4.67 | rolls | 243, 166, 168, 91 | 0, -109 |
| 15 | Pump valve and bellows to the pump | 30.54 | 62, -34, 17 | -10.14 | 5.14 | rolls | 222, 147, 207, 131 | 0, -106 |
| 16 | Leak check: the pumped bellows pulls the exhaust down | 30.54 | 62, -34, 17 | -10.14 | 5.14 | rolls | 156, 81, 326, 251 | 0, -106 |
| 17 | First carrier on the heater | 30.55 | 62, -34, 17 | -10.14 | 5.14 | rolls | 156, 81, 326, 251 | 0, -106 |

Bellows (MH-QF-B24): effective area 757 mm2, so 77 N pulls its top end down once the line is pumped. The V faces lift off only at 172 N.

## Quartz tube

- Section: I = 10505 mm4 (25 x 20.5 mm). Lever from the furnace liner's cell-side end to the coupling's O-ring: 146 mm.
- O-ring radial stiffness 100 N/mm (estimate) in series with the tube's cantilever stiffness 732 N/mm: 15.3 MPa of bending per mm of offset at the O-ring.
- Offset allowed for the 6.8 MPa design stress: 0.45 mm (0.32 mm if the O-ring is 1.5 times stiffer, 0.84 mm if half as stiff). Metal bore clearance: 0.19 mm.
- Inlet cap (0.85 kg at 204 mm past the liner's upstream end, tube overhang 179 mm): 2.09 MPa.

Alignment budget at the coupling:

| Item | mm |
|---|---|
| shim setting, 0.001 in. (0.025 mm) shim stock: half a step | 0.013 |
| centering the tube in the coupling's bore: feeler-gauge reading, 0.02 mm leaves | 0.025 |
| thermal: furnace axis rise less stand growth | 0.079 |
| cross reseated in its V-grooves | 0.010 |
| locator play at the coupling (roll 0.15 mm at 95 mm, 0 mm on the axis) | 0.000 |
| total | 0.127 |

## Thermal growth

| Item | mm |
|---|---|
| cross x between V | 0.109 |
| stand height | 0.057 |
| furnace axis rise | 0.136 |
| tube heated growth | 0.080 |
| bottom flange growth per side | 0.059 |
| carrier slip on rim | 0.089 |

Assumptions: cross +30 K when running (water-cooled), stands +10 K, the furnace's steel base +40 K under a 750 C zone (282.5 mm tube axis above the feet, steel 12e-6/K), heated tube 200 mm at +730 K, bottom flange +60 K (the -Z arm has no coil), button rim at 950 C.

## Contact

- flange on V: load_N 326.3, length_mm 17.272, half_width_mm 0.156, p0_MPa 77.148, tau_max_MPa 23.145, limit_MPa 240.0
- flange on locator pad: load_N 150.3, length_mm 14.0, half_width_mm 0.118, p0_MPa 58.167, tau_max_MPa 17.45
- carrier on rim: load_N 0.054, rim_area_mm2 149.0, mean_pressure_kPa 0.362

## Carrier

5.5 g; its center of gravity is 0.36 mm off the axis against the rim's 10.67 mm inner radius. A push of 8 g at the end of its 44 mm length would tip it.

## Checks

| Check | Result | Detail |
|---|---|---|
| cross, new supports: every degree of freedom held once (rank 6, none redundant) | pass | 6 constraints, rank 6, 0 free, 0 redundant; old round cradles: rank 4, 2 free (roll about the cross's axis and slide along it) |
| old round cradles would let the gate valve roll the cross (Sterling's 2:21 note) | pass | step 10: roll moment -13.6 N m against 3.8 N m of friction (mu 0.3), 3.6 times over |
| new supports: every V-groove face stays pressed at every build step (no lift-off) | pass | lowest face load 22.2 N, at the leak check with the bellows pulling 77 N down |
| new supports: the exhaust could pull at least twice the bellows' vacuum thrust before a V face unloads | pass | with the 200 N hold-down: lift-off at 172 N down at the bellows' top, against 77 N (2.2 times); without it, 6 N; a factor 2 needs 178 N of hold-down |
| CF flange on the 6061 V-groove: contact pressure under 6061's yield | pass | peak 77 MPa at 326 N on one 17.3 mm flange; limit 240 MPa / 2 |
| bottom flange on a locator pad: contact pressure under 6061's yield / 2 | pass | peak 58 MPa at 150 N on a 14 mm pad |
| quartz tube: bending where it leaves the furnace, under the inlet cap's weight | pass | 2.09 MPa against 6.8 MPa (23 times under the 48 MPa design strength); cap 0.85 kg at 204 mm |
| quartz tube at the coupling: offset allowed for 6.8 MPa is wider than the alignment budget | pass | 0.45 mm for 6.8 MPa (O-ring 100 N/mm over a 146 mm lever); alignment budget 0.13 mm |
| quartz tube at the coupling: the alignment budget keeps the tube off the metal bore | pass | bore clearance 0.19 mm radial for a 25.4 mm tube (the largest accepted) in the 25.78 mm bore, against the 0.13 mm budget |
| alignment budget at the coupling within 0.20 mm | pass | 0.13 mm (sum of 5 items) |
| bottom flange's thermal growth stays inside the locator play (0.15 mm a side) | pass | 0.059 mm a side at +60 K |
| carrier: its center of gravity lies well inside the rim (stable on three points) | pass | 0.36 mm from the axis against the rim's 10.67 mm inner radius |
