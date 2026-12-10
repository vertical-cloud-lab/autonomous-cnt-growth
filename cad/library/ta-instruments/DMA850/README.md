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
python fidelity.py                 # cameras on TA's CAD images, landmark and key-length tables (exit 1 if out)
xvfb-run -a python fidelity.py --front /tmp/f_33.8.png --ghost /tmp/ghost.jpg --out /tmp/cmp   # overlays, kept in /tmp
python validate_views.py --front /tmp/f_33.8.png --ghost /tmp/ghost.jpg --out /tmp/val [--depths 360,400,470,580]
                                   # silhouette IoU, chamfer and landmark errors per view; refits the 3/4 camera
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
d = dma.datums(p, theta_open=dma.OPEN_DEG)              # clamp axis, sample plane, furnace guide and pivot, loading path
```

`moves` is `fixed`, `furnace` (lifts `furnace_lift` = 65 mm up the guide, then tilts back about the
`furnace_pivot` datum: `pose_furnace(shape, p, lift, theta)`), `carriage` (lifts with the hood, does
not tilt) or `drive` (translates in z with the drive shaft), which is what the renders and the motion
replay use. Rev A's single `furnace_hinge_axis` datum is gone.

Generated files (STEP for the closed and open states and the film clamp, views, clamp close-ups,
the turntable GIF) are in [`out/`](out/README.md) with a provenance manifest. The 1280 x 720 clip
is on YouTube, unlisted while preliminary: rev B [1hvL4e25VOs](https://www.youtube.com/watch?v=1hvL4e25VOs)
(rev A, with the rear hinge: [Qtq85vf1gns](https://www.youtube.com/watch?v=Qtq85vf1gns)). How this
revision was measured is in [`RECONSTRUCTION.md`](RECONSTRUCTION.md).

![turntable](out/turntable.gif)

## What it models

- The body, 31 cm wide (TA's own CAD, see Fidelity) by 47 cm deep (TA's figure; TA's 3/4 render
  prefers 430 to 520), with side covers leaning in 1.7 degrees, large front and nearly sharp rear
  corners, the base-band seam at 120 mm, the tapered bronze front panel, the touch screen
  (119 x 88 mm window) under its deep bronze visor, the left-shoulder cooling-gas fitting, the green
  power button and the feet.
- The furnace as TA's videos and Getting Started Guide show it: one hood (collar and top box, a
  knurled knob on each side at y 175) on a carriage in a vertical guide behind the stack. It is
  unlatched, lifted 65 mm, then tilted back 82.9 degrees about the carriage pivot, where its top is
  at TA's open height of 685 mm (535 mm closed; 709 mm at the peak of the tilt).
- The rear: brushed aluminum panel with 885 staggered perforations, finned heat sink, label plate,
  moisture guard, furnace cable clamp with its ground screw, the three gas bulkheads (cooling gas in
  and out, air bearing in) and the connector strip (EXT INPUT, EVENT, ETHERNET, COM1, MAIN POWER,
  CAN BUS, USB), placed from the guide's rear-panel figures.
- The deck seat ring, the six-plate shield stack, four stationary posts, the drive shaft (25 mm
  travel) and the thermocouple.
- The 3-point bend clamp at any span from 10 to 50 mm (TA sells 5, 10, 15, 20 and 50): the round
  stationary plate (62 mm, flats under the end supports, as in TA's clamp photo), two roller supports
  and the movable loop the specimen passes through.
- The film tension clamp (cyclic tests): the U frame, the fixed and moving grips, a film 5 to 30 mm long.
- A REQ-507 foil specimen (25 um, 4 mm wide, span + 30 mm so a gripper can hold an overhang).

## Checks (`python build.py`)

Envelope against TA's numbers (body width from TA's CAD, depth and closed and open heights from the
site guide, within 2 %), fidelity against TA's CAD images (below), interference
in the closed state with the 3-point clamp at 10, 20 and 50 mm and the film clamp at 5 and 30 mm
with the drive raised, a two-stage furnace sweep (lift in 5 mm steps, then tilt in 1 degree steps;
hood against every fixed part and the lifted carriage), the raised height and the open tilt angle,
the rear details against TA's 31 cm wall gap, the robot loading path
(foil, gripper fingers and body along the datum waypoints, furnace open), the loop window against
TA's 7 mm thickness limit, the drive stroke needed to reach a 25 um foil, and part.yaml's datums
against the code.

In rev A (rear hinge), the sweep check is what forced the 150 mm counterbore at the furnace mouth: with a plain 104 mm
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
on the [DMA 850 page](https://www.tainstruments.com/dma-850/). The front camera is orthographic,
fitted to landmarks on the centerline and the hood only (rms 3.0 mm). The 3/4 render is a cropped
perspective render, so its camera is a pinhole with a free principal point fitted by
`validate_views.py` to the render's silhouette and six landmarks, then fixed in `fidelity.py`. Every
other landmark is measured in those views. Key lengths, model against TA:

| Length | Model (mm) | TA (mm) | Difference |
|---|---|---|---|
| Body width at the base | 310.0 | 314.9 | -1.5 % |
| Body width at the shoulders | 295.0 | 296.0 | -0.3 % |
| Panel top width | 215.0 | 217.0 | -0.9 % |
| Collar width, base / top | 212.0 / 184.0 | 216.2 / 183.9 | -1.9 % / +0.1 % |
| Knob face to knob face | 219.1 | 222.5 | -1.6 % |
| Bezel opening, top width / height | 164.0 / 134.2 | 167.5 / 136.3 | -2.1 % / -1.6 % |
| Screen width / height | 119.0 / 88.0 | 119.6 / 87.8 | -0.5 % / +0.3 % |
| Deck to panel bottom | 361.4 | 362.8 | -0.4 % |
| Gas fitting end to right base edge | 487.4 | 493.4 | -1.2 % |
| Gas fitting end to knob face (3/4 view) | 329.5 | 332.3 | -0.9 % |
| Panel top left to power button (3/4 view) | 353.2 | 347.4 | +1.7 % |

Each length passes if it is within 2 % or within the 2-sigma band of its two pixel picks (+/-2 px
each), whichever is larger. The bezel's top width (-2.1 %) is the only one past 2 %; it is inside its
4.7 mm pick band, and the front widths all read about 1.5 % short together, which is a scale effect
rather than a shape error. Worst length: 0.87 of its tolerance. The full table is in `part.yaml`
under `fidelity`.

What the comparison changed (first pass in parentheses): body width 310 (380), panel top 215 (300)
with a tapered rather than waisted outline, collar 212 to 184 (220 to 196), the bezel opening a
trapezoid 164 to 149 wide (a 160 x 146 rectangle), knobs on both sides at z 425 (right only, 420),
the gas fitting 56 mm out at y 95 (34 mm, y 60), the power button at z 136 (128). This revision:
knob y 175 (95), power button y 30 (40), screen window 119 x 88 (115.2 x 86.4), side taper 1.7
degrees (2.3), seam 120 (135), posts on a 43 x 24 mm rectangle (17.8 mm square), a round 3-point
plate with flats (a 57 x 34 mm rectangle).

## Validation (`python validate_views.py`)

Silhouettes and landmarks against TA's two CAD images, each in its own camera (part.yaml has the
intrinsics and every residual):

| View | Camera | Silhouette IoU | Chamfer | Fit landmarks (rms) | Test landmarks (rms) |
|---|---|---|---|---|---|
| Front wireframe, S4 0:33.8 (1280 x 720) | orthographic, 1.19 px/mm | 0.945 | 5.3 px (4.5 mm) | 8: 4.3 px (3.6 mm) | 22: 7.0 px (5.9 mm) |
| 3/4 render, S3 (1414 x 1800) | pinhole f 3817 px, principal point (751, 905) | 0.959 | 12.2 px (4.8 mm) | 6: 15.0 px (5.2 mm) | 6: 16.1 px (5.9 mm) |

Refitting the 3/4 camera at other body depths (rear of the body stretched behind y 345) gives the
best silhouette for 430 to 520 mm (IoU 0.957 to 0.959) and worse at 400 (0.951), 360 (0.946) and
580 (0.954, test landmarks 8.7 mm): the first image check of TA's 47 cm.

**TA's 38 cm width.** The site guide says 38 cm, but all three TA images (the CAD wireframe, the
ghost render and the site guide's own photo) give a body 300 to 316 mm wide at TA's 535 mm height.
A 38 cm body would make every one of them 658 mm tall, and the 150 mm open-height rise would no
longer fit the hood. The model follows TA's CAD for the body; the `site_envelope` datum keeps
TA's 38 x 47 cm for bench layout. With the gas fitting the model is 360 mm wide.

## Largest uncertainties

- Clamp axis depth: 160 mm behind the front face, +/-15 mm. It is read from the drive column that
  TA's 3/4 render shows through its ghosted front, and agrees with S4 3:56 (174 +/- 25).
- Furnace pivot: y +/-15 mm (checked on the guide's Fig 34), z +/-25 mm.
- Furnace lift: 65 +/- 20 mm.
- No TA source dimensions any of these. One tape-measure session on any DMA 850, or TA's
  installation drawing, would settle them (open questions in part.yaml).
- The depth (47 cm, site guide) is checked by one view only, to about +/-45 mm.
- The screen recess depth (22 mm), the gas fitting's depth (y 95), the knob's depth (y 175) and the
  power button's (y 30) rest on the 3/4 views only.
- The front view still shows the bezel 8 mm low and the base's widest line 10 mm high against TA's
  wireframe (test landmarks in part.yaml); both are inside the key-length tolerances.
- The air bearings, motor, encoder, the furnace's spring and the carriage's slide inside the guide
  are not modeled.
