# Makers' markings on library parts

Sterling's note on the narrated status video (2026-12-12): "don't skimp on getting threads and labels highly
accurate". This covers the labels half (lettering, logos, printed labels); threads are in `threads.py`.

## The helper: `markings.py`

- `text_faces(txt, cap_height, font, kind, tracking, positions, ...)`: flat glyphs laid out from the font file's own
  metrics (fontTools) and drawn by OpenCascade's font builder. Fonts are free metric matches of the usual CAD fonts
  (Liberation Sans for Arial and Helvetica, DejaVu Sans); `font_file()` fails loudly if one is missing.
- `boxed_text(txt, boxes, font, kind, slant, flat)`: each letter stretched onto a measured box (from a maker's STEP or
  a scaled photo), so size, spacing and weight follow the source even where the font is only a near match. `slant`
  shears each letter to an oblique's measured lean before boxing it; `flat` rebuilds the letters on true planes (the
  stretch leaves B-spline surfaces, and the fidelity check's mating census looks for planes). Both are off by default.
- `outline_face(contours)`, `rounded_rect()`: logo outlines from lines, arcs and splines.
- `engrave_tool()` and `raised()` on a planar face; `rim_tool()` and `rim_text_tool()` on a cylindrical rim (each
  glyph turned to its own angle, the floors cut back to one true cylinder coaxial with the rim).
- `label_plate()`, `printed()` (an ink layer 0.02 mm thick) and `cavity()` (an engraving's fill) for colored renders.

A part takes `markings=False` in `build()` (the light model that assemblies, renders and long checks use) and adds its
markings with `markings=True`. `check_fidelity.py` builds the marked variant through `part.yaml`
`vendor_cad.files[].build_kwargs: {markings: true}`. Where a part has `parts()`, the markings come back as their own
named, colored sub-solids. Each marking's source and confidence is in the part's `part.yaml`. Every default build is
unchanged (same volume and bounding box as before this work).

## Part A: parts excused only for lettering

Fidelity gates of issue 48 (`check_fidelity.py`, the maker's STEP from the private cache). Surface is the maximum
distance from the maker's faces to ours, on mating faces and elsewhere (mm); volume is ours against the maker's (%).

| Part | Before: status, surface max, volume | After: status, surface max, volume | Mating matched (excepted) | Marking added | What is left |
|---|---|---|---|---|---|
| McMaster-Carr 7592T663 (DANGER sign) | explained, 0.063 / 0.063, -0.40 | **pass**, 0.013 / 0.013, -0.00 | 41 of 41 (was 33, 8 excepted) | black band, the four-arc DANGER oval with its white ring and red fill, DANGER and HYDROGEN, as ink layers of the STEP's two print thicknesses | none |
| Accu-Glass 100791 (thermocouple feedthrough) | explained, 0.029 / 0.138, 0.00 | **pass**, 0.086 / 0.138, -0.01 | 36 of 36 (was 35, 1 excepted) | "Accu-Glass Products, Inc." engraved round the flange's rim to the STEP's depth, the floors on one cylinder coaxial with the flange | none |
| Accu-Glass 100201 (9-pin feedthrough) | explained, 0.033 / 0.126, 0.05 | explained, 0.085 / 0.126, 0.04 | 36 of 37 (1 excepted) | the same rim lettering | only the slit between the insert and the flange bore (a file detail, kept as asked); the lettering exception is gone |
| Thorlabs MB3030/M (breadboard) | explained, 0.002 / 0.003, 0.00 | explained, 0.100 / 0.100, -0.00 | 158 of 182 (24 excepted) | the THORLABS logo and "MB3030/M" engraved on the -y edge face to the STEP's depth | narrowed: the mating gate on the logo's 24 small arcs (was mating and surface over the whole marking) |
| Thorlabs MB3060/M (breadboard) | explained, 0.002 / 0.003, 0.00 | explained, 0.002 / 0.100, 0.00 | 304 of 328 (24 excepted) | the THORLABS logo and "MB3060/M", as MB3030/M | as MB3030/M, plus the surface gate on the logo's arcs only: this file is 1e-7 mm wider than its nominal size, so its engraving reads 5e-8 mm over the limit there |

Two parts now pass outright (7592T663, 100791). 100201 is explained only by its unrelated slit, and both breadboards
by a narrower exception than before.

Notes:

- Every marking's place, size, depth and spacing is measured on the maker's STEP (the letter boxes, the oval's arcs, the
  floor radius); the letterforms come from a font fitted to those boxes. The files are only read: nothing from them is
  committed, rendered or published, and the tables carry differences.
- The surface numbers for the breadboards rose from 0.002 to 0.100 because the engraving is now inside the gate (before,
  its points were excepted). The maximum is reached where our letterforms and Thorlabs' differ, and it is within the
  0.1 mm limit for mating faces and the 0.25 mm limit elsewhere.
- Why the breadboards keep an exception: Thorlabs draws its wordmark with arcs of 1 to 7 mm radius, which the mating
  gate treats as cylinders to match within 0.025 mm. Matching them means copying the wordmark's outline from the file,
  which is Thorlabs' artwork; the model draws the logo from its measured boxes in Liberation Sans Bold instead. The
  part numbers are gated in full.
- The Accu-Glass 't' is squeezed about 6 % in height: the maker's font sets its crossbar about 0.1 mm lower than
  Liberation Sans does, and the squeeze puts both the bar and the stem's top within 0.08 mm of the STEP's.
- MB3060/M's file is 1e-7 mm wider than its nominal 300 mm, so centered in the part frame its engraving reads 5e-8 mm
  deeper than ours, and the logo's arcs (mating faces, held to 0.1 mm) miss by that 5e-8 mm where our letterforms
  differ from the wordmark. That one surface exception covers only the logo's cylindrical faces; the logo's other faces and the part
  number stay gated, and MB3030/M, the same engraving from the same code, passes the surface gate over its whole
  marking.

Re-run (needs the private cache):

```bash
/tmp/cadvenv/bin/python cad/library/check_fidelity.py mcmaster-carr/7592T663 accu-glass/100791 accu-glass/100201 thorlabs/MB3030_M thorlabs/MB3060_M
```

## Part B: visible markings on the big bought parts (for the unboxing video)

Only where a maker's source shows the marking. Photos and renders were read from `/tmp` and never committed; each is
cited by URL in the part's `part.yaml`. All are drawn only with `markings=True` (or `parts(markings=True)`).

| Part | Marking | Source | Confidence |
|---|---|---|---|
| MiR Charge 48V (`mobile-industrial-robots/mir-charge-48v`) | gray MiR wordmark on the front face, right of the marker window, 178 x 80 mm | MiR's product render `charger-48v.png`, rectified onto the face by a homography from the face's corners and the window | high for presence, color and place (2 mm); medium for the letter outlines (1 mm) |
| MiR250 (`mobile-industrial-robots/mir250`) | MiR wordmark molded into the left skirt between the wheels, 107 x 48 mm, recessed 1 mm | MiR's docked-robot render `charging.png`, scaled from the skirt's width | medium for place and size (5 mm); low for the depth; the right side is not shown by MiR, so nothing is drawn there |
| Alicat MC-100SCCM, MC-1SLPM and MC-2SLPM (`alicat/MC-*-D-DB9M`) | red ALICAT wordmark with its swept block, white underline and SCIENTIFIC on the face plate | a nearly frontal product photo (the parts' source S7; S5, Alicat's current image, shows the same mark), rectified by a homography from the six keys' corners (rms 0.13 mm) | high for presence, colors and place (0.3 mm); medium for the outline (0.15 mm) |
| MTI OTF-1200X-S (`mti/OTF-1200X-S`) | the DANGER and WARNING/CAUTION label art on the front, the MTI badge on the lid plate and the OTF-1200X chrome letters | MTI's front product photo (Shopify CDN, 5712 x 3808) at its fitted scale, 5.64 px/mm | medium for layout and size; low for the pictograms, the small wording and the typefaces |
| KLA Nano Indenter G200X (`kla/G200X`) | KLA INSTRUMENTS logo on the lid's slant; "Nano Indenter G200X" under the window | KLA's closed render `g200x-closed.jpg`, rectified through the fitted camera | medium for place and size (2 to 3 mm); low for stroke shapes and typeface |
| NETZSCH TMA 512 Hyperion (`netzsch/TMA512-Hyperion-Supreme`) | "TMA 512 Hyperion" and the NETZSCH wordmark under the screen | NETZSCH's product render, scaled from the bezel's edges | medium (1.5 mm); low for the typefaces |
| Thorlabs DRV225 (`thorlabs/DRV225`) | the motor maker's name "LinEng" raised 0.2 mm on the damper's back face, an oblique | Thorlabs' STEP (private cache): each letter's box, the baseline, the lean and the height measured; Liberation Sans regular sheared and fitted to the boxes (`boxed_text(slant=..., flat=True)`) | high for size, place, lean and height; medium for the letterforms (worst 0.099 mm, at the tip of the g's tail) |

DRV225 is the one Part B part with the maker's STEP to check against, so its `part.yaml` now compares the marked variant
(`build_kwargs: {markings: true}`) and its lettering exception is gone: mating 25 of 25 (was 20 of 25, 5 excepted),
envelope worst 0.002 mm (was 0.100: the lettering was missing), surface max on mating faces 0.099 mm (the lettering's
tops are now inside the 0.1 mm gate), volume unchanged. Its status stays FAIL, for the reason it had before: the model
is solid where the actuator has its motor, lead screw and label pockets (volume +13.58 %, internal faces).
`check_mating.py thorlabs/DRV225` passes 25 of 25 with none excepted.

Not done, with why:

- Robotiq Hand-E: its STEP engraves lettering on the body (seen in the cached file), but there was no time left to
  model it in this run.
- Thorlabs KAD11F: its STEP's lettering is 0.003 mm deep, below what any gate can see; left out.
- Swagelok SS-400-3: the cached STEP has no stamps on its hex (119 faces, all form). Universal Robots: the cache
  holds collision meshes only. Robotiq's coupling: no lettering found in its STEP.
- Lesker flange and valve markings, HeatWave Labs and the other Thorlabs engraving: not reached in this run, so no
  source was checked; nothing is drawn.
