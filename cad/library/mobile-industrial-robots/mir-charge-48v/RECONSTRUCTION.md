# MiR Charge 48V reconstruction (Reconstruction 16 of 18, BOM R11)

The MiR250's wall charging station. MiR's drawing is behind the support-portal sign-in, which was not used.
The model is built from four sources:

- IDEC's dimensioned image;
- MiR's operating guide v1.3 (an older revision of the same family);
- MiR's product render;
- MiR's render of a docked MiR250.

Sources, confidence, the docking calibrations and the datums are in [`part.yaml`](part.yaml).

## Method

1. **Layout** (operating guide Figs 3.1 and 4.1):
   - the VL-marker's V recess on the left;
   - the charging plate on the right, with four contacts (+, CAN H, CAN L, -);
   - four M8 wall holes, in the corners;
   - end brackets.
2. **Product render, calibrated** ([`../recon/charger_render_calibration.json`](../recon/charger_render_calibration.json),
   scripts in [`../recon/charger_render/`](../recon/charger_render/)).
   - Line segments (LSD) along the unit's width, depth and height give three vanishing points, which fit within
     0.6 deg. From them: f = 3604 px, with the principal point at their orthocenter.
   - The camera center then comes from the body's corners and the plate's floor line (2 to 3 px RMS).
   - The contacts were segmented by color and back-projected onto the plate's top.
   - The render fixes the unit's proportions, not its size. Its top is 0.29 times its width deep, against 0.38 for
     IDEC's 237/622, so IDEC's four numbers cannot all describe it.
3. **Silhouette check** ([`../recon/charger_render/sil_fit.py`](../recon/charger_render/sil_fit.py)). The target is
   a SAM 2.1 mask of the unit, plus the copper strips that SAM leaves out. The camera's rotation and focal length stay
   fixed from step 2. Three models were fitted:

   | Model | IoU | Contour error |
   |---|---|---|
   | IDEC's envelope (237 x 622 x 287, 487 with the plate) | 0.846 | 35 px |
   | A box with free proportions, width held at 622 | 0.968 | 11.6 px |
   | This model | 0.962 | 12.0 px |

   - Freeing the camera's rotation helps IDEC's envelope only to 0.891, and only by turning 9 deg against the
     vanishing points.
   - In the free fit, the plate's tip lands at 485 (489 with a short chamfer instead of the ramp). That is IDEC's 487,
     so IDEC's width and length agree with each other at one scale.
   - At that scale the unit is 346 high and its front face is 178 from the wall.
4. **Operating guide's front view** (Fig. 4.1), measured at the same 622 width (1.517 mm per pixel on the face). It
   confirms the reading on its own:
   - overall height 347, body bottom 31 above the floor;
   - the V window at y -260 to 7 and z 131 to 257 (the render gives -257 to 8 and 133 to 261);
   - its drawn scan line at z 178, near the MiR250's scan plane (191.4).
5. **The model** follows MiR's render and figures at IDEC's width: 179 deep, 622 wide, 345 high, plate to 487.
   - The plate is 212 wide, centered 192 mm right of the unit's center, with an 85 mm front ramp.
   - The contacts are taken as ratios of the plate's top width and end at the top of the ramp.
   - IDEC's numbers stay in `build.py` as `IDEC_ENVELOPE`, for integration to test the other reading.
6. **Docked position.** The docked render's camera was calibrated on the MiR250's silhouette, and the wall-side
   bracket edge was back-projected onto the unit's end face.
   - This was done for both MiR250 models (our CAD and DFKI's mesh): first on the silhouette alone, then with the
     caster axles placed for casters trailing back and trailing ahead.
   - The wall sits 545 to 685 mm from the robot's center. A second robot in the render hides this robot's rear end,
     so the render does not fix the scale along the robot.
   - The model's docked center, 592 (179 + 13 + 400), lies inside that range.

## What the evidence pins down

- The width (622) and the length with the plate (487): IDEC, and the silhouette agrees.
- The proportions: MiR's render and the guide's front view agree within 1 %.
- The V recess on the left, at the robot's scan height. The VL-marker's V: 120 deg, 150 mm sides.
- The plate on the right, about 192 mm from the unit's center.
- Four contacts, in the order +, CAN H, CAN L, -: two long outer strips and two short inner ones. Their sizes and
  spacing relative to the plate come from the calibrated render.
- The wall brackets: on the back face inside the width, with the M8 holes reached through notches in the end faces.

## What is still guessed

- **Height and depth.** MiR's images say 345 high and 179 deep at the 622 width; IDEC lists 287 and 237, perhaps
  for the differently styled unit in IDEC's photo. One tape measurement settles it.
- The plate: its thickness (22), its ramp (85 ± 10) and its plan shape. The silhouette hints that the left edge
  tapers toward the front.
- The contacts' position along the plate.
- The vents, the foot and the bracket details.
- The docked robot's distance from the wall: ±50 mm.

Render: [`render.png`](render.png); turntable: [`turntable.gif`](turntable.gif).
Clip (unlisted, with the MiR250 and the ER-FLEX module): https://www.youtube.com/watch?v=A6H0J-ENZhU. The first cut,
https://www.youtube.com/watch?v=v2lVWOY2Ejg, shows the charger before the silhouette check (IDEC's envelope).
