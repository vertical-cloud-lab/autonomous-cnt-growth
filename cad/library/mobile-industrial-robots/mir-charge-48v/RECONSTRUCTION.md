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

## What the evidence pins down

- Overall size and the 487 mm length with the plate.
- The V recess on the left and the plate on the right, offset 194 mm from the unit's center.
- The VL-marker's V: 120 deg, 150 mm sides.
- Four contacts, in the order +, CAN H, CAN L, -.

## What is still guessed

- Plate thickness (22) and chamfer.
- Contact sizes, and their position along the plate.
- The vents, the base and the bracket details.
- The docked robot's distance from the wall: the model keeps 650 mm to its center (237 + 13 + 400), and the
  render allows ±50.

Render: [`render.png`](render.png); turntable: [`turntable.gif`](turntable.gif). Clip (unlisted, with the
MiR250 and the ER-FLEX module): https://www.youtube.com/watch?v=v2lVWOY2Ejg.
