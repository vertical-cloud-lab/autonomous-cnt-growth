# MiR Charge 48V reconstruction (Reconstruction 16 of 18, BOM R11)

The MiR250's wall charging station. MiR's drawing is behind the support-portal sign-in, which was not used.
The model is built from four sources:

- IDEC's dimensioned image;
- MiR's operating guide v1.3 (an older revision of the same family);
- MiR's product render;
- MiR's render of a docked MiR250.

Sources, confidence, the docking calibrations and the datums are in [`part.yaml`](part.yaml).

## Method

1. **Size:** 237 deep, 622 wide, 287 high, and 487 with the charging plate (IDEC).
2. **Layout** (operating guide Figs 3.1 and 4.1):
   - the VL-marker's V recess on the left, its apex 200 mm from the left end;
   - the charging plate on the right, with four contacts (+, CAN H, CAN L, -);
   - four M8 wall holes, in the corners;
   - end brackets.
3. **Plate:** its width (198) and its offset (194 mm right of the unit's center, facing it) are measured
   against the 622 width in MiR's render.
4. **Docked position.** The docked render's camera was calibrated on the MiR250's silhouette, and the
   wall-side bracket edge was back-projected onto the unit's end face. This was done for both MiR250 models
   (our CAD and DFKI's mesh), first on the silhouette alone and then with the caster axles placed for casters
   trailing back and trailing ahead. The wall
   sits 545 to 685 mm from the robot's center. A second robot in the render hides this robot's rear end, so
   the render does not fix the scale along the robot.

5. **Product render, calibrated** ([`../recon/charger_render_calibration.json`](../recon/charger_render_calibration.json),
   scripts in [`../recon/charger_render/`](../recon/charger_render/)). Line segments (LSD) along the unit's width, depth
   and height give three vanishing points. From them: f = 3604 px, with the principal point at their orthocenter;
   the segments fit within 0.6 deg. The camera center then comes from the body's corners and the plate's floor line
   (2 to 3 px RMS). The contacts were segmented by color and back-projected onto the plate's top.
   - The render fixes the unit's proportions, not its size. Its top is 0.29 times its width deep, against 0.38
     for IDEC's 237/622.
   - So IDEC's numbers cannot all describe the rendered unit. Every scale anchor tried puts the front face 140 to
     190 mm from the wall, not 237.
   - The model keeps IDEC's envelope until a measurement decides, because the robotics cell is placed from it.
   - Two things don't depend on the scale anchor, and the model takes both from the render: the contact layout and
     the brackets. The brackets are channels on the back face with notches in the end faces, as in the guide's rear
     view (Fig. 3.1), not tabs out to the sides.

## What the evidence pins down

- Overall size and the 487 mm length with the plate.
- The V recess on the left and the plate on the right, offset 194 mm from the unit's center.
- The VL-marker's V: 120 deg, 150 mm sides.
- Four contacts, in the order +, CAN H, CAN L, -. Two long outer strips and two short inner ones; their sizes and
  spacing relative to the plate come from the calibrated render.
- The wall brackets: on the back face inside the width, with the M8 holes reached through notches in the end faces.

## What is still guessed

- **The absolute body depth.** The renders say the front face is 140 to 190 mm from the wall; IDEC's numbers say 237.
  One tape measurement settles it.
- Plate thickness (22). The front ramp: the render shows about 90 mm, the model has a 14 mm chamfer.
- The contacts' position along the plate.
- The vents, the base and the bracket details.
- The docked robot's distance from the wall: the model keeps 650 mm to its center (237 + 13 + 400), and the
  render allows ±50.

Render: [`render.png`](render.png); turntable: [`turntable.gif`](turntable.gif). Clip (unlisted, with the
MiR250 and the ER-FLEX module): https://www.youtube.com/watch?v=v2lVWOY2Ejg.
