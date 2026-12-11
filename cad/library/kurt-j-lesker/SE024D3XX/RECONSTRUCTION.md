# SE024D3XX (Humphrey 310, 24 VDC): how the model was rebuilt (run 13, 2026-12-10)

**Method.** Lesker publishes a vector drawing of this valve, Dwg-VA-31024VDC.svg, with four views and 18
dimensions in in. [mm]. The SVG was parsed into its own line and arc coordinates (kept in /tmp, not
committed). One scale, 0.32070 mm per drawing unit, reproduces all 18 dimensions within 0.01 mm (spread
0.05 %), so every outline in `build.py` was read from those coordinates rather than by eye. The
0.75 [18.92] dimension is the coil width (its extension lines sit on the coil); the body is 19.05 wide,
as the bottom view's 0.75 [19.05] says. Humphrey's 310/410 catalog (p8, p11, p13) names the features: two
0.16 in. through holes for the 8-288A bracket's #6-32 x 1 in. screws, two 0.11 in. counterbored holes for
the 410M manifold, port 1 (IN) nearest the coil, 24 in. leads and a non-locking manual override.
Humphrey's renders show the red override on top and the lead stub on the port 2 side.

**What the evidence pins down.** Body 19.05 x 31.75 x 30.86; coil 18.92 wide, top 61.58 above the body
bottom, with a 1.92 mm lip on the port 2 side that carries the two 2.36 mm leads 13.80 below the coil
top (the leads leave this lip, not the corner notch); the override boss, bezel and dome (top at 64.31);
all three port positions, the 10.29 countersink and 8.71 (11/32) tap drill of the 1/8-27 NPSF ports; the
4.04 bracket holes (16.71 apart along the valve, 2.51 across); the manifold holes with their 4.32 deep
U-slot counterbores, which cross the bracket holes as drawn; two diagonally opposite corner notches on
the coil top, each with a molded post.

**Base face.** The bracket screws run through the 0.75 in. width, so the base is a side face. The model
uses the right side face (the one Lesker's side view shows), so the screw positions are the drawing's
numbers; both side faces would do, since the holes go through. The coil sits 0.06 mm inside that face,
so only the body touches the deck. Datums: `base`, `port_1`, `port_2`, `port_3`, `leads`, `screw_1`,
`screw_2`.

**Still guessed.** The internal cavity and the passages the orifices lead to; what the molded post in
each notch is. Port numbers, the coil label and colors are not modeled. The leads are the drawing's short
stubs, not 24 in. (The port depths, the back notch and the coil top edges were guessed in the first pass
and are now read from the maker's CAD; see below.)

**Validation** (silhouettes at 0.1 mm per pixel against the drawing's own views, `_viewfit.py`):

| View | IoU new (old) | Mean outline distance, mm, new (old) | 95th percentile, mm, new (old) |
|---|---|---|---|
| Front, port 2 face | 0.9994 (0.631) | 0.005 (3.86) | 0.0 (10.5) |
| Right side, bracket holes and leads | 0.9994 (0.830) | 0.007 (2.03) | 0.0 (3.4) |
| Rear, ports 1 and 3 | 0.9995 (0.630) | 0.005 (3.86) | 0.0 (10.5) |
| Bottom, leads and coil lip | 0.9976 (0.541) | 0.012 (4.42) | 0.1 (10.5) |

The 18 drawing dimensions are within 0.22 %, the largest being the override dome (+0.14 mm). The two
catalog numbers differ from the drawing (0.11 in. holes drawn 2.87, +2.7 %; coil top 60.4 in the catalog,
61.58 on the drawing), and the model follows the drawing. The old model was a 25 mm block with a
30 mm round coil.

## Second pass: the maker's CAD as a check (run 13 resume)

Lesker's product page has a 3D viewer whose mesh (`inline3d/se024d3xx.iv3d`) is the maker's CAD
tessellated. It was decoded in /tmp and used to measure and check only; it is not committed, rendered or
published. It sits in the model's frame after a fixed axis swap and a 9.525 mm shift (the side face on
z = 0).

**Ports.** Sections every 0.05 to 1 mm along each port axis give the same profile for all three: the
10.29 countersink rim, a modeled thread 5.1 deep, the 8.71 tap drill to a flat shoulder at 9.12 (the
first pass had a drill point at 9.5) and the 3.58 orifice, which ends at 16.3 (port 1), 11.85 (port 2)
and 21.5 (port 3) from the face, where it meets passages that are not modeled. The model now cuts that
profile, with the thread zone drawn as its 9.49 pitch diameter. One fix came with it: the cutter's
countersink is a single 45-degree cone, because a profile vertex on the face between two collinear cones
made OCC drop the countersink from the face's boundary (the face then ended at a circle 0.4 mm down and
tessellated wrongly; `isValid()` did not catch it).

**Scores** (14 orthographic views ray cast at 0.25 mm per pixel, and the distance from every externally
visible point of each surface to the other):

| Model | IoU mean | IoU min | CAD to model p95, mm | Model to CAD p95, mm | Within 0.5 mm (CAD, model) |
|---|---|---|---|---|---|
| First pass | 0.9995 | 0.9988 | 0.027 | 0.025 | 0.986, 0.990 |
| Second pass | 0.9995 | 0.9988 | 0.022 | 0.021 | 0.996, 0.997 |

Axis views: +x 0.9988, -x 0.9988, +y 0.9997, -y 0.9998, +z 0.9998, -z 0.9999; corner views 0.9992 to
0.9997. The coil shell matches to p95 0.003 mm, so the back notch is the front one turned 180 degrees and
the coil top edges are sharp, as the first pass assumed. What is left: the override dome's shape (p95
1.05 mm on that part) and the coil's inner molding seen through the notches (p95 1.25 mm on that part).

**Hand-offs for integration.** None: the outside, the datums and the port positions are unchanged; the
port depths matter only to how long a fitting's thread may be (the drill shoulder is at 9.12 from the
face, not 9.5).
