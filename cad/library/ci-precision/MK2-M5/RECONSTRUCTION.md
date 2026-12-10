# CI Precision MK2-M5 recording microbalance head: reconstruction from the maker's photos

BOM C20 (option, in-situ mass). Method: [`../../RECONSTRUCTION.md`](../../RECONSTRUCTION.md). Run 10 of 10 of
the first batch on PR 40 (resumed 2026-12-10).

CI Precision publishes no drawing, no envelope and no CAD for the head; its brochure gives dimensions on request.
The model is built from the maker's own photos, three published sizes and two calibrated cameras. Every number in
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
| S35 socket sphere | 35.0 | published | S11 "S35 greaseless O-ring joint"; seat datum derived from the O-ring |
| Base plate | 169.67 x 125.84 x 18.93 | 1.0, 0.9, 0.16 | joint fit of P1 and P2 |
| Cover diameter, top above the mounting face | 118.91, 79.93 | 0.8, 0.5 | joint fit |
| Cover's lower edge above the plate top | 10.10 | 0.3 | joint fit and circle fit |
| Base ring flange (comes off with the cover) | 120.4 x 5.2 | 1.6, 0.3 | five fitted circles; P7 shows a bare plate |
| Hang-down axes | Y -18.29, 80 apart | 0.4 | S35 fittings fitted in P1 at the published spacing |
| S35 fitting body and O-ring OD | 31.98, 31.78 | 1.0, 0.7 | P1 limbs; O-ring band 48.65 to 53.12 below the mounting face |
| Mounting holes (M6 clearance) | 7.3 at X +-74.95, Y -51.22 and 30.56 | 0.4, 1.0 | back-projected in P1 (the +X pair is mirrored) |
| Clamp blocks | 15.9 x 12.1 x 9.0, inner end r 62.6 | 0.8, 0.6, 0.3, 1.0 | back-projected in P1 |
| Connectors (two, on the -X face) | Y 43.07 and 9.61 (33.5 apart), Z 9.7 and 9.2, face 17.1 | 1.5 across the ray, 0.8 | back-projected in P1 at a 10.4 mm standoff |
| Movement block, beam, coil | 62.0 x 48.5; beam 68.1; coil 39.1 | 0.4 to 0.5 | P7 scaled by the 80 mm wires |

The absolute scale is the one judgment call. The DISBAL controller (S3: 260 x 285 x 100 mm) calibrates P2,
and P1 shares the head with it; at that scale the two S35 fittings, fitted at the published 80 mm spacing,
would sit 84 mm from the cover's axis, outside the cover. Requiring the beam to sit on the cover's axis in X (P7
shows it centered on the movement) gives k = 0.967 +- 0.0045 of the DISBAL scale. So either the DISBAL in the
kit photo is 3.3 % smaller than its 2012 specification or the head stands that much nearer the camera.

## What is still guessed

The cover's wall (4.15 mm) and the role of the band under it; the ring's bore; the block toes over the
ring's flange (stepped in P7, depth not seen); the connector standoff (10.4 +- 2.1 mm: the 13 mm bodies must clear the 18.93 mm plate, and the silhouette IoU stays within 0.01 from 6 to 20 mm), which slides both connectors along the P1 ray (Y -3.2 and Z +1.27 per mm), and their type; the +X mounting
holes and the back-right block (mirrored); the S35 fitting's end below the O-ring and the hook wires; the
movement block's depth and everything inside it. The NW10 port's depth along its camera ray is loose: the
back-projection from its 30 mm OD and an arc fit land 33 mm apart on one ray; the silhouette fit, constrained
to clear the +X fitting that hides the flange's right side, places it at (21.7, 8.7, -51.8), +-17 mm along the
ray. That is the weakest mating feature; a dimensioned drawing from CI would settle it.

## Validation

| View | Camera | Reprojection rms | Silhouette IoU (SAM 2.1 masks) | Contour mean |
|---|---|---|---|---|
| P1 kit photo | f 5351 +- 73 px, pp (1742, 624), joint fit | 0.72 px (117 residuals) | 0.972 (cover 0.994, plate 0.975, connectors 0.90, fittings 0.89 and 0.87, NW10 0.82) | 4.4 px, 1.1 mm |
| P2 head and DISBAL | f 1369 +- 11 px, pp at the center | 1.09 px (68 residuals) | 0.971 (no fittings in this photo) | 0.6 px, 0.55 mm |
| P7 cover off | scaled orthographic, 4.81 px/mm, 3.8 deg down | measured directly | movement 0.933, beam 0.942 | |
| P3 underside close-up | EXIF 70 mm; 2D scaling by the 32 mm disc | | | |
| V1 Zaragoza video, 2:42.6 to 2:50.2 | head about 150 px across, hand-held | watched, not fitted | | |

`recon/check_model.py` finds no interference above 0.5 mm3 in the covered or open state, and the 80 mm
spacing, the NW10 30/10 mm and the S35 35 mm seat are exact in the model.

## Rerun

```
python recon/fetch_sources.py                                          # photos to /tmp/src
python recon/calib_p2.py; python recon/joint_fit.py --scale disbal      # cameras and head (vision env)
python recon/scale_from_hangdowns.py; python recon/measure_p1.py; python recon/fit_ring_circles.py
python recon/measure_p7.py
python recon/export_mesh.py /tmp/work/mesh                             # CadQuery env
python recon/sam_masks.py /tmp/src recon/annotations/sam_prompts.json /tmp/work/sam
python recon/fit_nw10_silhouette.py /tmp/work/mesh /tmp/work/sam; python recon/fit_dog_azimuth.py /tmp/work/sam
python recon/fit_connector_standoff.py /tmp/work/mesh /tmp/work/sam               # CadQuery env
python recon/validate_views.py /tmp/work/mesh /tmp/work/sam; python recon/measure_p7.py --iou /tmp/work/mesh /tmp/work/sam
python recon/check_model.py; python recon/make_part_yaml.py
xvfb-run -a python recon/render.py stills .; xvfb-run -a python recon/render.py gif turntable.gif
```

Renders: [`render.png`](render.png), [`render_open.png`](render_open.png),
[`render_underside.png`](render_underside.png), [`turntable.gif`](turntable.gif); clip (unlisted):
https://www.youtube.com/watch?v=iDwOWcwFxcA (rendered at d1a736c; it supersedes nTkYbxwiYeU, made before
the cover-off measurements). Context: Mangel (2003), J. Therm. Anal. Calorim. 71, 107-111,
[doi:10.1023/A:1022214200511](https://doi.org/10.1023/A:1022214200511) (no drawing of the head).
