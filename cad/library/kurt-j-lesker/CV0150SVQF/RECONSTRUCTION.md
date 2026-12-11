# CV0150SVQF (KF40 exhaust check valve): how the model was rebuilt (run 13, 2026-12-10)

**Method, first pass (drawing).** Lesker's drawing CV0150SVQF.svg is one to-scale side view. It states
two numbers: 80 mm face to face and 66 mm OD.

- The SVG was parsed into its own coordinates (kept in /tmp, not committed).
- The scale, 0.28551 mm per drawing unit, comes from the 80 mm between the extension lines. The 66 mm
  OD then reads 66.01.
- The outer profile in `build.py` is read from those coordinates: both KF40 flanges (rim, edge rounds,
  15-degree taper), the necks, the thin ring, the 66 mm nut section with its chamfers and parting line,
  the 62.7 mm body, and the end cone with six wrench pads.

**The six wrench pads.** They are flat-topped pads, 10.0 mm wide and 64.70 mm across flats, standing
about 1 mm proud of the 62.7 mm body, with 60-degree ends. They are not wrench flats, a hex or spanner
slots. The pad model predicts the drawn lines to within 0.03 mm, including the edges it hides.

**Second pass (the maker's CAD).** Lesker's product page has a 3D viewer whose mesh
(`inline3d/cv0150svqf.iv3d`) is tessellated from the maker's CAD. It was decoded in /tmp and used to
measure and check only; it is not committed, rendered or published. Aligned to the model, its outside
matches the drawing-derived profile to 0.2 mm (p95). It settled three things:

1. **Flow direction: the six-pad end is the inlet.** The CAD carries a raised flow arrow and the text
   "KF40" on the 62.7 mm body. The arrow points from the six-pad end to the 66 mm nut end. Inside, the
   six-pad end has a 32 mm seat hole with a disc just inside it, where a check valve's seat belongs.
   - The first pass had guessed the opposite (inlet at the nut end, 65 % confidence).
   - The model is now turned end for end. `inlet_face` (z = 0, facing +z) is the six-pad end and
     `outlet_face` (z = -80) is the nut end. The datum names, positions and normals are unchanged, so the
     growth model's placement by `inlet_face` now puts the valve the right way round.
   - **Install it with the arrow pointing away from the vent valve.** Check the arrow on the delivered
     valve.
2. **Four wrench flats on the thin ring.** They are 64.50 across flats and 15.5 wide, over the ring's
   full 5 mm height. These are the drawing's three "unexplained" line pairs inside the ring (19.6, 4.8 and
   -26.5 mm from the axis): the flats' edges predict them within 1 degree. The nut piece threads into the
   body, so these flats and the six pads are the two wrench seats.
3. **Ports from the CAD.**
   - Inlet: face counterbore 41.1 × 2.6, bore 38.8 to 6 mm deep, a cone to the 32.0 seat hole at 9 mm,
     seat at 12.5 mm.
   - Outlet: counterbore 42.0 × 2.3, bore 38.4 through the nut piece.
   - The arrow (0.30 proud) and the "KF40" text are modeled. The text's top lies on the arrow's plane, as
     in the CAD, so it stands 0.5 to 1.25 mm proud as the body curves away. The font is the runner's
     fallback sans, so the letter shapes differ.

**Still guessed.** The CAD's body is an open shell inside, so the chambers, the poppet and the spring stay
agent-proposed.

- Poppet chamber 52 mm from the seat to 31 mm; spring chamber 50.7 mm to 66 mm.
- Poppet and spring are `part='poppet'` and `part='spring'`. The 44 mm spring bears on the step into the outlet bore; the poppet's O-ring now sits just outside the
  32 mm seat hole.
- Motion: `poppet_at` (0 closed to 1 open) moves the poppet 8.0 mm toward the outlet and shortens the spring
  from 50.5 to 42.5 mm; `part='assembly'` returns body, poppet and spring as separate solids. The 8.0 lift
  is proposed: at d/4 the curtain area equals the 32 mm seat hole's. At five poses the three parts do not
  overlap. The default `build()` is still the body alone, so the growth cell is unaffected.
- The walls were sized so that body, poppet and spring in 316L (8.0 g/cm3) weigh 0.746 kg, against
  Lesker's 0.75 kg (-0.5 %).
- A 1.5 mm line on the 45-degree chamfer (a staking mark?) is not modeled.

**Neck.** The drawing's and the CAD's neck is 42.60. `NECK_OD` and the default build use 41.0, so the
shared QF40-150-C clamp model (lip 41.2) clears it. `build(neck_od=42.6)` is true to the drawing and the
CAD.

**Validation.**

| Check | Variant | IoU | Outline mean / p95, mm | Outside surface p95, mm |
|---|---|---|---|---|
| Drawing side view, 0.1 mm px (first pass) | default (neck 41.0) | 0.9953 | 0.067 / 0.80 | |
| Drawing side view, 0.1 mm px (first pass) | `neck_od=42.6` | 0.9987 | 0.018 / 0.10 | |
| Maker's CAD, 14 views at 0.25 mm px, mean | `neck_od=42.6` | 0.9976 (worst 0.9968) | 0.01 to 0.16 / 0.25 | 0.202 |
| Maker's CAD, 14 views at 0.25 mm px, mean | default (neck 41.0) | 0.9967 (worst 0.9947) | up to 0.75 | 0.202 |
| Raised marks, radius map | default | 0.767 (arrow 0.92) | heights within 0.04 | |

- The CAD views with the drawn neck: +x 0.9993, -x 0.9980, +y 0.9998, -y 0.9993; along the bore 0.9975
  (the seat hole and ports match); corner views 0.9968 to 0.9970.
- The 0.05 to 0.07 mm median surface distance is the mesh's own facet sag on the cylinders.
- Before run 13, the model scored IoU 0.985 against the drawing.

Stated numbers: face to face 80.00 (0 %), body OD 66.01 (+0.02 %), KF40 OD drawn 54.99 against Lesker's
54.86 (+0.24 %), weight 0.746 kg against 0.75 (-0.5 %).

**Hand-offs for integration.**

- `design/growth/cad/groups/exhaust.py` places this valve by `inlet_face` facing up into the vent valve's
  reducer. That call is unchanged, but the valve now hangs the right way round: six-pad end up, nut end
  down to the exhaust.
- The growth BOM line G112 should note "flow arrow away from the vent valve".
- `design/integrated/fidelity/geometry_sources.py` lists the part as `D r1 drawing`. It is now a run 13
  reconstruction: drawing plus a CAD check.
