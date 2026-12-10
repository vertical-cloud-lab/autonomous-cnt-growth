# TA Instruments Discovery DMA 850 (BOM M91): reconstruction

A CadQuery reconstruction of the commercial DMA named as the at-line option for foil bending and
cyclic tests. TA publishes no CAD for the DMA 850, so every feature is rebuilt from TA's own
documents, images and videos; [`part.yaml`](part.yaml) gives the source, confidence and URL of each
dimension and feature, and the named mating datums. Units are millimeters. Nothing here is TA's
geometry, and no TA file is committed.

```bash
python build.py                    # build and run the self-checks (exit 1 on a failure)
python build.py --out out --step   # also write STEP: closed and open with the 3-point clamp, open with the film clamp
xvfb-run -a python render.py --out out            # render.png, orthographic views, clamp close-ups
xvfb-run -a python render.py --out out --video    # motion replay, then the turntable/opening/loading MP4 and GIF
python fidelity.py                 # camera fit to TA's CAD images, landmark and key-length tables (exit 1 if out)
xvfb-run -a python fidelity.py --front /tmp/f_33.8.png --ghost /tmp/ghost.jpg --out /tmp/cmp   # overlays, kept in /tmp
```

From another model, through the library helper (the whole instrument as one compound, closed, with
the 3-point clamp; `used` is `"drawing"` because TA publishes no CAD):

```python
import sys; sys.path.insert(0, "cad/library")
import libcad
wp, DATUMS, used = libcad.part("ta-instruments/DMA850")
```

Named parts, other states and other spans:

```python
sys.path.insert(0, "cad/library/ta-instruments/DMA850")
import build as dma
p = dma.P(span=10.0)
parts = dma.build_parts(p, state="open", clamp="3pb")   # name -> Part(shape, color, group, moves, ...)
d = dma.datums(p, theta_open=dma.OPEN_DEG)              # clamp axis, sample plane, hinge, loading path
```

`moves` is `fixed`, `furnace` (rotates about the hinge datum) or `drive` (translates in z with the
drive shaft), which is what the renders and the motion replay use.

Generated files (STEP for the closed and open states and the film clamp, views, clamp close-ups,
the turntable GIF) are in [`out/`](out/README.md) with a provenance manifest. The 1280 x 720 clip
is on YouTube, unlisted while preliminary: [Qtq85vf1gns](https://www.youtube.com/watch?v=Qtq85vf1gns).

![turntable](out/turntable.gif)

## What it models

- The body, 31 cm wide (TA's own CAD, see Fidelity) by 47 cm deep, the tapered bronze front panel,
  the touch screen under its deep bronze visor, the left gas fitting, the green power button and the feet.
- The furnace as TA's videos show it: one hood (collar and top box, a knurled knob on each side)
  hinged at the back and swung up by hand to about 86 degrees, where its top is at TA's open height
  of 685 mm (535 mm closed).
- The deck seat ring, the six-plate shield stack, four stationary posts, the drive shaft (25 mm
  travel) and the thermocouple.
- The 3-point bend clamp at any span from 10 to 50 mm (TA sells 5, 10, 15, 20 and 50): the
  stationary plate, two roller supports and the movable loop the specimen passes through.
- The film tension clamp (cyclic tests): the U frame, the fixed and moving grips, a film 5 to 30 mm long.
- A REQ-507 foil specimen (25 um, 4 mm wide, span + 30 mm so a gripper can hold an overhang).

## Checks (`python build.py`)

Envelope against TA's numbers (body width from TA's CAD, depth and closed and open heights from the
site guide, within 2 %), fidelity against TA's CAD images (below), interference
in the closed state with the 3-point clamp at 10, 20 and 50 mm and the film clamp at 5 and 30 mm
with the drive raised, a hinge sweep from closed to open in 1 degree steps, the robot loading path
(foil, gripper fingers and body along the datum waypoints, furnace open), the loop window against
TA's 7 mm thickness limit, the drive stroke needed to reach a 25 um foil, and part.yaml's datums
against the code.

The sweep check is what forced the 150 mm counterbore at the furnace mouth: with a plain 104 mm
bore, the hood's rear wall swings into the shield stack within 5 degrees of opening, and with 140 mm
the plate's rear mouth edge crosses the stack's top plate between 17 and 19 degrees. The second
was found by render.py's motion replay (1 degree steps) after the 5 degree sweep had passed, so the
sweep now runs in 1 degree steps too. The
interference check also caught a 22 mm deep screen bezel whose floor sat behind the tapered body
shell; the bezel pocket is now cut through the shell as well, so the screen sits 22 mm deep as TA's
photos show.

## Fidelity (`python fidelity.py`)

Two of TA's own CAD images are the references: the front wireframe of the whole instrument in TA's
video ([S4 at 0:33.8](https://www.youtube.com/watch?v=egR8QpDcZOg&t=33s)) and the ghosted 3/4 render
on the [DMA 850 page](https://www.tainstruments.com/dma-850/). An orthographic camera is fitted to
landmarks on the centerline and the hood only (rms 3.0 mm front, 2.0 mm 3/4). Every other landmark is
then measured in that view. Key lengths, model against TA:

| Length | Model (mm) | TA (mm) | Difference |
|---|---|---|---|
| Body width at the base | 310.0 | 314.9 | -1.5 % |
| Body width at the shoulders | 291.0 | 296.0 | -1.7 % |
| Panel top width | 215.0 | 217.0 | -0.9 % |
| Collar width, base / top | 212.0 / 184.0 | 216.2 / 183.9 | -1.9 % / +0.1 % |
| Knob face to knob face | 219.1 | 222.5 | -1.6 % |
| Bezel opening, top width / height | 164.0 / 134.2 | 167.5 / 136.3 | -2.1 % / -1.6 % |
| Screen width / height | 115.2 / 86.4 | 119.6 / 87.8 | -3.7 % / -1.6 % |
| Deck to panel bottom | 361.4 | 362.8 | -0.4 % |
| Gas fitting end to knob face (3/4 view) | 317.7 | 318.0 | -0.1 % |
| Panel top left to power button (3/4 view) | 354.2 | 353.3 | +0.3 % |

Each length passes if it is within 2 % or within the 2-sigma band of its two pixel picks (+/-2 px
each), whichever is larger. The screen width is the only one past 2 %. It is inside its 4.7 mm pick
band, and the front widths all read about 1.5 % short together, which is a scale effect rather than
a shape error. The full table is in `part.yaml` under `fidelity`.

What the comparison changed (first pass in parentheses): body width 310 (380), panel top 215 (300)
with a tapered rather than waisted outline, collar 212 to 184 (220 to 196), the bezel opening a
trapezoid 164 to 149 wide (a 160 x 146 rectangle), knobs on both sides at z 425 (right only, 420),
the gas fitting 56 mm out at y 95 (34 mm, y 60), the power button at z 136 (128).

**TA's 38 cm width.** The site guide says 38 cm, but all three TA images (the CAD wireframe, the
ghost render and the site guide's own photo) give a body 300 to 316 mm wide at TA's 535 mm height.
A 38 cm body would make every one of them 658 mm tall, and the 150 mm open-height rise would no
longer fit the hood. The model follows TA's CAD for the body; the `site_envelope` datum keeps
TA's 38 x 47 cm for bench layout. With the gas fitting the model is 360 mm wide.

## Largest uncertainties

- Clamp axis depth (160 mm behind the front face, +/-30 mm) and the hinge axis (+/-25 mm): no TA
  source dimensions them. One tape-measure check on any DMA 850, or TA's installation drawing,
  would settle both (open questions in part.yaml).
- The depth (47 cm, site guide) has no TA side view to check it; if it is padded like the width,
  the body is shorter.
- The screen recess depth (22 mm) and the gas fitting's depth (y 95) rest on the 3/4 views only.
- Rear panel connectors, the air bearings, motor and encoder are not modeled (no source shows them).
