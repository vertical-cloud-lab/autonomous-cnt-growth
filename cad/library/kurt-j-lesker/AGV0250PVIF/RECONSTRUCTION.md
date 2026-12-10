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
rims; the 65.44 bore; 70.04 x 4.91 centering-ring counterbores; 4 x M8 at 45 deg (drawn at the 6.8 tap
drill); the 130.15 body width; the 38.05 neck with 5 mm edge rounds; the parting line between bottom and
top housing at y 66.07; the wing profile (r 9.6, slant, r 4.7) with four U-slots for M6 socket head
screws and washers; the 94.1 x 46.1 x 72.0 actuator housing with broken corners; the 72 mm cylinder and
end cap with the open-switch step; the port plug on the housing top; both switch-holder ends; the SMC
SY3140-5MZ stack (base blocks, valve body and its grooves, pilot, coil, M-plug, two leads); the exhaust
silencer with its 7 x 2 rows of windows; the 4 mm push-in elbow with its 10 mm hex; two port plugs.

**Still guessed** (not on the drawing): the blade (84 x 10, 76 x 3.5 FKM O-ring, tab, 10 mm rod), the
internal pocket and rod bore, the 80 mm stroke and 3 mm seal stroke (the manual gives the sequence, not
numbers, and the real mechanism may tilt the blade rather than shift it), the 12 mm thread depth, the z
widths of the switch holders and the closed-switch pocket, the end-cap ports, the z of the top port plug,
face_b's counterbore (taken equal to face_a's), the housing corner form, and the cable and 3M plug
positions. Actuator internals (piston, cams, switch levers) are not modeled.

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
