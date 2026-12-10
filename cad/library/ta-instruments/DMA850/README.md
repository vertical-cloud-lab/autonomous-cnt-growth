# TA Instruments Discovery DMA 850 (BOM M91): reconstruction

A CadQuery reconstruction of the commercial DMA named as the at-line option for foil bending and
cyclic tests. TA publishes no CAD for the DMA 850, so every feature is rebuilt from TA's own
documents, images and videos; [`part.yaml`](part.yaml) gives the source, confidence and URL of each
dimension and feature, and the named mating datums. Units are millimeters. Nothing here is TA's
geometry, and no TA file is committed.

```bash
python build.py                    # build and run the self-checks (exit 1 on a failure)
python build.py --out out --step   # also write STEP: closed and open with the 3-point clamp, open with the film clamp
python render.py --out out         # render.png, views and the fidelity comparison (needs pyvista, xvfb)
```

Import it from a subsystem model:

```python
import sys; sys.path.insert(0, "cad/library/ta-instruments/DMA850")
from build import P, build, datums
parts = build(P(span=20.0), state="open", clamp="3pb")   # name -> Part(shape, color, group, moves)
d = datums()                                             # clamp axis, sample plane, hinge, loading path
```

## What it models

- The body (38 x 47 cm, TA), the bronze front panel and touch screen, the side gas fitting, the
  green power button and the feet.
- The furnace as TA's videos show it: one hood (collar and top box) hinged at the back and swung
  up by hand to about 85 degrees, where its top is at TA's open height of 685 mm (535 mm closed).
- The deck seat ring, the six-plate shield stack, four stationary posts, the drive shaft (25 mm
  travel) and the thermocouple.
- The 3-point bend clamp at any span from 10 to 50 mm (TA sells 5, 10, 15, 20 and 50): the
  stationary plate, two roller supports and the movable loop the specimen passes through.
- The film tension clamp (cyclic tests): the U frame, the fixed and moving grips, a film 5 to 30 mm long.
- A REQ-507 foil specimen (25 um, 4 mm wide, span + 30 mm so a gripper can hold an overhang).

## Checks (`python build.py`)

Envelope against TA's site guide (width, depth, closed and open heights within 2 %), interference
in the closed state with the 3-point clamp at 10, 20 and 50 mm and the film clamp at 5 and 30 mm
with the drive raised, a hinge sweep from closed to open in 5 degree steps, the robot loading path
(foil, gripper fingers and body along the datum waypoints, furnace open), the loop window against
TA's 7 mm thickness limit, the drive stroke needed to reach a 25 um foil, and part.yaml's datums
against the code.

The sweep check is what forced the 140 mm counterbore at the furnace mouth: with a plain 104 mm
bore, the hood's rear wall swings into the shield stack within 5 degrees of opening.

## Largest uncertainties

- Clamp axis depth (160 mm behind the front face, +/-30 mm) and the hinge axis (+/-25 mm): no TA
  source dimensions them. One tape-measure check on any DMA 850, or TA's installation drawing,
  would settle both (open questions in part.yaml).
- Rear panel connectors, the air bearings, motor and encoder are not modeled (no source shows them).
