# AGV0250PVIF (2.5 in. pneumatic aluminum gate valve): how the model was rebuilt (run 13, 2026-12-10)

**Method.** Lesker's public drawing AGV0250PVIF.svg is to scale: a front view, a third-angle right side
view and a break-out of the gate. It was parsed into its own coordinates (kept in /tmp, not committed).
The scale, 1.04542 mm per drawing unit, comes from the ISO63-F flange circle (130.05 mm OD); it then
reads 425.28 for the stated 425.0 height, 60.0 for the 60.0 face to face and 109.98 for the ISO 110 bolt
circle. Every outline in `build.py` is written in drawing coordinates and converted by `FX`, `FY` and
`SZ`, so each number traces back to one line of the drawing. The KJLC AGV Series manual adds what the
drawing cannot show: materials, part names, the open and close sequence, the switch, plug and pilot-valve
models, the blade sealing side and the mounting side. Lesker's STEP needs a login and was not used.

**Which face seals.** The side view is seen from +x: it shows the solenoid leads on that side, the
manual's p. 8 photo of the "Blade Sealing side" has the exhaust silencer on the same face as the model,
and the line check below falls from 0.895 to 0.62 of drawing lines within 0.5 mm when the model is
mirrored in z. The break-out then puts the seat at z = +12.0, on face_a.

**Pinned by the drawing** (0.2 to 0.3 mm): the flange disc and the flat under the body between 4.5 mm
rims; the 65.44 bore; 70.04 centering-ring counterbores; 4 x M8 at 45 deg (drawn at the 6.8 tap
drill); the 130.15 body width; the 38.05 neck with 5 mm edge rounds; the parting line between bottom and
top housing at y 66.07; the wing profile (r 9.6, slant, r 4.7) with four U-slots for M6 socket head
screws and washers; the 94.1 x 46.1 x 72.0 actuator housing with broken corners; the 72 mm cylinder and
end cap with the open-switch step; the port plug on the housing top; both switch-holder ends; the SMC
SY3140-5MZ stack (base blocks, valve body and its grooves, pilot, coil, M-plug, two leads); the exhaust
silencer with its 7 x 2 rows of windows; the 4 mm push-in elbow with its 10 mm hex; two port plugs.

**Still guessed** (neither the drawing nor the CAD shows it): the blade (84 x 10, 76 x 3.5 FKM O-ring,
tab, 10 mm rod), the internal pocket and rod bore, the 80 mm stroke and 3 mm seal stroke (the manual gives
the sequence, not numbers, and the real mechanism may tilt the blade rather than shift it), the size of the
end-cap ports, and the cable length and routing as installed. Actuator internals (piston, cams, switch
levers) are not modeled.

**Two deliberate departures.** The bolt circle is ISO 1609's 110.0, not the 109.98 the drawing reads, so
the shared claw screws sit on the hole axes. The shared ISO63 centering-ring model has a 70.5 lip
(agent-proposed), wider than the drawn 70.04 counterbore; the default build opens the counterbore to
70.7 so the growth cell has no interference, and goes back to 70.04 by itself once that lip is 69.84 or
less. `build(cb_d=CB_D_DRAWN)` is drawing-true.

**Gate motion.** `gate_pose()` gives the L-motion: the blade travels 80 mm along y, then presses 3 mm
toward +z onto the seat (`sealed=False` is the retracted closed pose, `lift=` any point of the stroke). In
six poses (sealed, retracted, lift 20, 40, 60, open) the gate overlaps the body by 0.000 mm3 and stays
inside the pocket; the open blade is 5.28 mm above the bore, the sealed O-ring touches the seat plane and
the retracted gap is 3.0 mm.

**Validation.** Silhouettes from `_viewfit.py` at 0.2 mm per pixel. Line check: OCC hidden-line edges of
the model against every black drawing line (hatching and the break-out left out); "matched" is the share
of each set's line pixels within 0.5 mm of the other set.

| View | Model | IoU | Outline mean, mm | 95th pct, mm | Drawing lines matched | Model lines matched |
|---|---|---|---|---|---|---|
| Front | old (run 12) | 0.970 | 2.09 | 19.0 | 0.308 | 0.628 |
| Front | new | 0.9973 | 0.14 | 0.56 | 0.886 | 0.981 |
| Side | old (run 12) | 0.9925 | 0.19 | 0.80 | 0.315 | 0.676 |
| Side | new | 0.9993 | 0.02 | 0.20 | 0.895 | 0.906 |

Stated numbers: face to face 60.0 (0 %), flange OD 130.05 (0 %), bolt circle 110.0 (drawing -0.02 %),
height 425.28 (+0.07 %). The front residual is the 1 mm gap between the two leads (the filled drawing
outline closes it) and the drawing's 0.27 mm left-right asymmetry of the body. Unmatched drawing lines:
the 95 mm sealing-finish circle on the face and fine detail of the coil, M-plug and elbow.

## Second pass: the maker's CAD as a check (run 13 resume)

Lesker's product page has a 3D viewer whose mesh (`inline3d/agv0250pvif.iv3d`) is the maker's CAD
tessellated. It was decoded in /tmp and used to measure and check only; it is not committed, rendered or
published. It aligns with the model by a quarter turn about z (mesh y to model -x). Its gate and bore are
one solid web, so it says nothing about the blade, the pocket or the stroke; everything else on the
outside is there.

**What it settled** (each was guessed before):

| Item | First pass | CAD | Now |
|---|---|---|---|
| Switch holders, both | 24 (holder) and 12 (end) wide in z, guessed | block x -57.2..-15.7, z +-17.5, R0.4 edges; raised strip z +-6 to x -60.2; two 5.5 screw heads at z +-13 | as the CAD |
| Closed-switch pocket | y 176..198, z +-14, 12 deep | y 171.5..193.25, z +-25, floor at x -15.7 (31.3 deep) | as the CAD |
| Switch cables and 3M plugs | a 10 x 7.6 x 14 block 60 mm out | 1 x 1 wire straight out along -x, plug 15.6 x 6.0 x 12.9 ending at x -150.7 | as the CAD, `part="full"` only |
| Counterbore depth | 4.91 (break-out step) | 5.00 on both faces, 70.09 dia | 5.0, both faces |
| Tapped-hole depth | 12 (1.5 d) | flat-bottomed 6.6 holes, 12.0 deep, all eight | 12.0 |
| Top port plug z | 14 (chosen to clear the cylinder) | center z 13.96, 10.0 dia | unchanged (14.0) |
| Housing corner form | chamfer or elliptic round | 5.42 x 7.43 facet, 0.25 mm convex at mid-length | chamfer (unchanged) |

**Scores.** 14 orthographic views (six axis views, eight corner views) ray cast at 0.25 mm per pixel,
plus the distance from every externally visible point of each surface to the other (points within 32 mm
of the bore axis left out, because the CAD fills the bore with the gate web):

| Model | IoU mean | IoU min | CAD to model p95, mm | Model to CAD p95, mm | Within 0.5 mm |
|---|---|---|---|---|---|
| First pass, `part="assembly"` | 0.9919 | 0.9829 | 0.651 | | |
| Second pass, `part="assembly"` | 0.9957 | 0.9918 | 0.454 | 0.502 | 0.960 |
| Second pass, `part="full"` (cables and plugs) | 0.9937 | 0.9887 | 0.464 | | |

Axis views (second pass, assembly): +x 0.9987, -x 0.9998, +y 0.9966, -y 0.9959, +z 0.9957, -z 0.9975.
What is left, each under 1 % of any view: four tapped mounting holes and a shallow recess on the housing
bottom, larger hex plugs in the end cap than the modeled 11 mm ports, slanted upper faces inside the
closed-switch pocket, and the sensor-rod bore in the cap.

**Hand-offs for integration.** The `switch_open` and `switch_closed` datums are unchanged (x -60.32; the
CAD's holder end is x -60.2). The closed-switch holder now stands 17.5 mm either side of the bore plane
instead of 10, and its cable runs straight out along -x in `part="full"`; anything placed within 155 mm
of the -x face near y 182..194 or y 348..360 should be checked against `build(part="full")`. The default
`build()` still returns the body alone; the growth cell is unaffected otherwise.
