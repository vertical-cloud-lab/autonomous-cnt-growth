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

**Still guessed.** Port thread depth (9.5) and orifice depth (4.0); the internal cavity; how deep the
back notch goes into the coil (its outline is in the rear view only); what the molded post is. Port
numbers, the coil label and colors are not modeled. The leads are the drawing's short stubs, not 24 in.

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
