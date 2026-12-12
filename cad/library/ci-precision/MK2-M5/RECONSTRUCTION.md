# CI Precision MK2-M5 recording microbalance head: reconstruction from the maker's photos

BOM C20 (option, in-situ mass). Method: [`../../RECONSTRUCTION.md`](../../RECONSTRUCTION.md). Run 10 of 10 of
the first batch on PR 40 (resumed 2026-12-10).

CI Precision publishes no drawing, no envelope and no CAD for the head; its brochure gives dimensions on request.
The model is built from the maker's own photos, three published sizes and two calibrated cameras; a third photo,
taken with the cover off from the same tripod as the first, lets the first camera measure the inside too. Every number in
[`build.py`](build.py) is traced in [`part.yaml`](part.yaml) to a fit, a published value or a guess. Photos, PDFs
and the video were read in `/tmp` only and are cited by URL (and timestamp) in
[`recon/sources.yaml`](recon/sources.yaml); `recon/fetch_sources.py` re-downloads them and checks their hashes.
Side-by-sides with the photos were made in `/tmp` and are not committed.

![render](render.png)

## What the evidence pins down

| Feature | Value (mm) | 1 sigma | From |
|---|---|---|---|
| Hang-down spacing | 80.0 | published | datasheet S11: arm radius 40 mm |
| NW10 (KF10) flange OD and bore | 30.0, 10.0 | published | S11 "Edwards NW10 flange"; ISO 2861 |
| NW10 rim, back taper, face counterbore | 3.0; 15 deg; 12.0 x 2.5 deep | standard | ISO-KF NW 10 as drawn in MKS's Series 31 data sheet, Figure 1 (S16); until issue 48 the model drew the photo's 3.28 rim, a guessed 33 deg taper and a 15 x 0.5 recess. The sealing face (vacuum_port datum) stays where the fit put it, so the flange top is now 52.03 below the mounting face |
| S35 socket sphere | 35.0 | published | S11 "S35 greaseless O-ring joint"; seat datum derived from the O-ring |
| Base plate | 169.67 x 125.84 x 18.93 | 1.0, 0.9, 0.16 | joint fit of P1 and P2 |
| Cover diameter, top above the mounting face | 118.91, 79.93 | 0.8, 0.5 | joint fit |
| Cover's lower edge above the plate top | 10.10 | 0.3 | joint fit and circle fit |
| Base ring flange (comes off with the cover) | 120.4 x 5.2 | 1.6, 0.3 | five fitted circles; P7 shows a bare plate |
| Hang-down axes | Y -18.29, 80 apart | 0.4 | S35 fittings fitted in P1 at the published spacing |
| S35 fitting body and O-ring OD | 31.98, 31.78 | 1.0, 0.7 | P1 limbs; O-ring band 48.65 to 53.12 below the mounting face |
| Mounting holes (M6 clearance) | 7.3 at X +-74.95, Y -51.22 and 30.56 | 0.4, 1.0 | back-projected in P1; +X pair mirrored, the back one confirmed in P8 to about 1 mm |
| Clamp blocks | 15.9 x 12.1 x 9.0, inner end r 62.6 | 0.8, 0.6, 0.3, 1.0 | back-projected in P1 |
| Connectors (two, on the -X face) | Y 42.20 and 7.19 (35.0 apart), Z 9.5 and 9.4, face 15.85 (insert 14.1), standoff 12.0 | 1.5 across the ray, 0.4, 1.0 | face ellipses fitted in P1 with the camera's shape (`recon/measure_connectors.py`) |
| Movement block (an upright plate) | 62.6 wide, 10.5 deep, 50.5 tall; face at Y -10.8 | 0.4, 1.0, 0.6, 0.6 | P8 through P1's camera; width from P7 |
| Beam, coil | beam 68.1 long, ends 30.9 above the plate; coil 39.2 across at 26.0 | 0.4, 0.7 | P7, heights on P8's scale |
| Yellow board behind the block | 41.7 wide (X -21.5 to 20.2); front face 15.9 behind the block's back face; top 2.4 below the block's top | 0.2, 1.2, 0.2 | P8 and P7 together |
| Two posts beside the movement | 5.0 x 50.8 at (-32.8, 34.2) and (46.2, 10.3) | 0.5, 0.8; 1, 2.4 | P8, bases on the plate top |

The absolute scale is the one judgment call. The DISBAL controller (S3: 260 x 285 x 100 mm) calibrates P2,
and P1 shares the head with it; at that scale the two S35 fittings, fitted at the published 80 mm spacing,
would sit 84 mm from the cover's axis, outside the cover. Requiring the beam to sit on the cover's axis in X (P7
shows it centered on the movement) gives k = 0.967 +- 0.0045 of the DISBAL scale. So either the DISBAL in the
kit photo is 3.3 % smaller than its 2012 specification or the head stands that much nearer the camera.

P8, CI's cover-off photo (also on CI Electronics' 2007 site), maps onto P1 by a single similarity (74 SIFT matches on
the plate, connectors and fittings, 0.9 P1 px): the camera never moved, so P1's camera measures the interior at the
final scale. The sample hang-down's hole in the plate top lands at (40.5, -18.4) +- (0.6, 0.9) against the model's
(39.65, -18.29), and both wires within about 1 P8 px of the model's; at k = 1.0 they would sit 2.6 px further in, so
P8 supports k to about 1 %. The movement block turned out to be an upright plate 10.5 mm thick (the first model guessed
34.4), and two 5 mm posts stand beside it. P7's heights were first read with one scale and a 3.8 deg tilt taken from
that guessed depth; with P8's depth and height, the block's top edges (4 px narrower at the back) put P7's camera
0.78 m away and a plate screw seen in both photos puts it 0.2 m above the plate, which raises the beam by 2.8 mm. (A first
version of that height conversion divided by the near-part magnification twice and read the beam 0.3 mm low.) Both
cover-off photos show a yellow sliver above the block's back-top edge: 3.9 px in P8, looking down 25 deg, and 3.4 px in
P7, looking down 11 deg. A board on the block's back face would show 10 px in P7. It stands 15.9 mm behind the block,
and that depth is the only one at which its ends land on the same X in both photos (P1's camera looks from the left, so
in P8 the ends slide with depth; `recon/measure_board.py`).
P7's own unit has no posts.

The connectors were first placed from eye picks of their face centers, which sat 3 to 5 px toward the barrels, and
a face diameter read from two points on one image column. The faces are seen 74 deg off their normal, so each is a
21 x 66 px tilted ellipse. Fitting that ellipse, with its shape from P1's camera, to the dark insert's clean left
edge (0.6 px rms) moves the front connector 2.4 mm toward -Y. It gives a 15.85 mm face (it was 17.1) and, with both
bodies centered in the plate's thickness, a 12.0 mm standoff. The flanges, where each axis meets the plate's face,
read 12.1 and 12.9. P1's connector IoU rose from 0.90 to 0.97.

## What is still guessed

The cover's wall (4.15 mm) and the role of the band under it; the ring's bore (102 mm, at least 100.4 so the posts
pass through it); the block toes over the ring's flange (stepped in P7, depth not seen); the connectors' type (nickel circular panel sockets with a threaded coupling and a flange; a 15.9 mm face suits an
M16 series, not confirmed); the +X front mounting
hole and the back-right block (mirrored; P8 shows the +X back hole where the mirror puts it, to about 1 mm); the S35 fitting's end below the O-ring and the hook wires; everything
inside the movement block, how far the coil disc stands proud of it (4 mm), and the yellow board's thickness and
everything of it below the sliver (a 1.6 mm card standing on the plate). The NW10 port's depth along its camera ray is loose: the
back-projection from its 30 mm OD and an arc fit land 33 mm apart on one ray; the silhouette fit, constrained
to clear the +X fitting that hides the flange's right side, places it at (21.7, 8.7, -51.8), +-17 mm along the
ray. That is the weakest mating feature. P11 (AGH, from below) and V1 at 2:45.4 (Zaragoza) both show a gas line
dropping between the hang-downs on the sample side, as the fit has it, but both hide the port behind that fitting, so
neither narrows the band; a dimensioned drawing from CI would settle it.

## Validation

| View | Camera | Reprojection rms | Silhouette IoU (SAM 2.1 masks) | Contour mean |
|---|---|---|---|---|
| P1 kit photo | f 5351 +- 73 px, pp (1742, 624), joint fit | 0.72 px (117 residuals) | 0.974 (cover 0.994, plate 0.976, connectors 0.97, fittings 0.89 and 0.87, NW10 0.82) | 4.3 px, 1.0 mm |
| P2 head and DISBAL | f 1369 +- 11 px, pp at the center | 1.09 px (68 residuals) | 0.971 (no fittings in this photo) | 0.6 px, 0.55 mm |
| P8 cover off (from P1's tripod) | P1's camera and a similarity (x 2.548, 0.05 deg) | 0.9 P1 px (registration) | 0.949 (movement 0.975, connectors 0.97, board 0.91, posts 0.98 and 0.86, plate 0.95, fittings 0.91 and 0.89, NW10 0.86) | 2.1 px, 1.3 mm |
| P7 cover off | 4.81 px/mm across at the wires; camera 0.78 m from the block, 0.2 m above the plate | measured directly | movement 0.952, beam 0.945 | |
| P3 underside close-up | EXIF 70 mm; 2D scaling by the 32 mm disc | | | |
| V1 Zaragoza video, 2:42.6 to 2:50.2 | hand-held, uncalibrated; the plate about 400 px across at 2:45.4 | watched, not fitted | | |

`recon/check_model.py` finds no interference above 0.5 mm3 in the covered or open state, the interior (block,
coil, beam, posts) fits inside the cover, ring and gasket with the cover on, and the 80 mm
spacing, the NW10 30/10 mm and the S35 35 mm seat are exact in the model. In P8, the block's four fitted numbers come
from that photo's mask (block IoU 0.978, against 0.803 for the first model), so its movement score is partly a fit;
the plate, posts, connectors and underside are not.

## Rerun

```
python recon/fetch_sources.py                                          # photos to /tmp/src
python recon/calib_p2.py; python recon/joint_fit.py --scale disbal      # cameras and head (vision env)
python recon/scale_from_hangdowns.py; python recon/measure_p1.py; python recon/fit_ring_circles.py
python recon/export_mesh.py /tmp/work/mesh                             # CadQuery env
python recon/sam_masks.py /tmp/src recon/annotations/sam_prompts.json /tmp/work/sam   # add P8 to rerun one view
python recon/check_p7_aspect.py /tmp/src
for i in 1 2; do python recon/measure_p8.py /tmp/src /tmp/work/sam; python recon/measure_p7.py; done   # the pair agrees
python recon/measure_board.py /tmp/src; python recon/measure_connectors.py /tmp/src
python recon/fit_nw10_silhouette.py /tmp/work/mesh /tmp/work/sam; python recon/fit_dog_azimuth.py /tmp/work/sam
python recon/fit_connector_standoff.py /tmp/work/mesh /tmp/work/sam               # CadQuery env
python recon/validate_views.py /tmp/work/mesh /tmp/work/sam; python recon/measure_p7.py --iou /tmp/work/mesh /tmp/work/sam
python recon/check_model.py; python recon/make_part_yaml.py
xvfb-run -a python recon/render.py stills .; xvfb-run -a python recon/render.py gif turntable.gif
```

Renders: [`render.png`](render.png), [`render_open.png`](render_open.png),
[`render_underside.png`](render_underside.png), [`turntable.gif`](turntable.gif); clip (unlisted):
https://www.youtube.com/watch?v=ZTEqvWVmfxQ (rendered at 83e1975 from the model as at bd865ba, before the connector
refit, which moves them by 1 to 2.4 mm; it supersedes iDwOWcwFxcA and nTkYbxwiYeU, both made before the cover-off
measurements). Context: Mangel (2003), J. Therm. Anal. Calorim. 71, 107-111,
[doi:10.1023/A:1022214200511](https://doi.org/10.1023/A:1022214200511) (no drawing of the head).
