# CV0150SVQF (KF40 exhaust check valve): how the model was rebuilt (run 13, 2026-12-10)

**Method.** Lesker's drawing CV0150SVQF.svg is one to-scale side view with two stated numbers (80 mm
face to face, 66 mm OD). The SVG was parsed into its own coordinates (kept in /tmp, not committed). The
scale, 0.28551 mm per drawing unit, comes from the 80 mm between the extension lines, and the 66 mm OD
then reads 66.01. The outer profile in `build.py` is read from those coordinates: both KF40 flanges (rim,
edge rounds, 15-degree taper), the necks, the thin ring, the 66 mm nut section with its chamfers and
parting line, the 62.7 mm body and the outlet end.

**The outlet-end features are six wrench pads.** They are not two wrench flats, a hex or spanner slots.
The drawing's lines there are the visible edges of six flat-topped pads, 10.0 mm wide and 64.70 mm across
flats, standing about 1 mm proud of the 62.7 mm body, with 60-degree ends. The pad model predicts the
drawn lines to within 0.1 drawing unit (0.03 mm), including the edges it hides. A hidden-line view of
the model reproduces the drawing's pattern. Confidence: high. A 65 mm (or 2-9/16 in.) open-end wrench
fits them.

**Which end is the inlet.** The drawing does not mark the inlet, and the model keeps it at the 66 mm nut
and thin ring end (z = 0). The long 62.7 mm body is the natural spring housing. An exhaust check valve's
spring sits downstream of the poppet and presses it onto a seat, so the seat is at the nut end, upstream.
Confidence: medium, about 65 %. Check the arrow on the delivered valve.

**Still guessed.** All internals: the 35.0 bore, a 52 mm poppet chamber, a 50.7 mm spring chamber, and the
poppet and spring (`part='poppet'`, `part='spring'`). The walls (6 to 7 mm) were sized so that body,
poppet and spring in 316L (8.0 g/cm3) weigh 0.764 kg against Lesker's 0.75 kg; each 1 mm of wall is about
0.07 kg. Not modeled: three pairs of lines inside the thin ring that fit no regular polygon, and a
1.5 mm line on the 45-degree chamfer (a staking mark?).

**Neck.** The drawing's neck is 42.60. `NECK_OD` and the default build use 41.0, so the shared
QF40-150-C clamp model (lip 41.2) clears it. `build(neck_od=42.6)` is drawing-true.

**Validation** (side-view silhouette at 0.1 mm per pixel, `_viewfit.py`):

| Model | IoU | Mean outline distance, mm | 95th percentile, mm |
|---|---|---|---|
| Previous model (no pads, sections up to 2 mm off) | 0.9852 | 0.212 | 0.84 |
| New, default (neck 41.0) | 0.9953 | 0.067 | 0.80 |
| New, `neck_od=42.6` (as drawn) | 0.9987 | 0.018 | 0.10 |

Stated numbers: face to face 80.00 (0 %), body OD 66.01 (+0.02 %), KF40 OD drawn 54.99 against Lesker's
54.86 (+0.24 %), weight 0.764 kg against 0.75 (+1.9 %).
