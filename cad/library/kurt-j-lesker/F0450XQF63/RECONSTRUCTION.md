# F0450XQF63: reconstruction notes

Full nipple adapter, 304 stainless, DN63CF (4.50 in. OD) fixed flange to ISO63-K, 2.5 in. tube, 4.31 in. overall. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Every feature is drawn from Lesker's own CAD as served by its web 3D viewer (S3, a check-only reference like a photo): planar levels read exactly from the vertices, radii from vertex clusters, hole axes from circle fits at mid-depth, and profiles from half-sections. Where Lesker's model is simplified, the detail comes from its detailed models of the same flange size (shared in ../_cf.py) and ISO/TS 3669-2 (S6). Catalog numbers (S1) are rounded and are checked, not used. The 2.75 in. OD was cross-checked on video flanges (V1, V2) by a bolt-hole homography and on Lesker's product photo (P1). Validation: the 3D deviation of build() from Lesker's mesh, and an orthographic camera fitted to Lesker's render (S4) on Lesker's mesh alone, through which build() is drawn and scored (silhouette IoU and contour error). The joint numbers come from ../check_cf_joints.py (CF-JOINTS.md).

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| CF face to ISO face | 109.601 | 4.315 | +-0.005 (S3); S1 4.31 in. is this rounded | S3, S1 | high |
| flange OD | 113.538 | 4.47 | +0.76 / -0.01: Lesker's model 4.470 in.; catalog nominal 4.50 in. (no video of a 4.5 in. flange was measurable) | S3 (S1 says 4.50 nominal) | high that Lesker models 4.470; medium for a physical part |
| CF flange thickness | 17.272 | 0.68 | +-0.005 (S3) | S3 | high |
| tube OD x wall | 63.500 x 1.651 |  | +-0.01 (S3) | S3 | high |
| ISO63-K flange OD x thickness | 94.996 x 11.938 (3.740 x 0.470 in.) |  | +-0.01 (S3); ISO 1609 KF/ISO-K 63: 95 | S3 | high |
| ISO63-K centering-ring counterbore | 70.005 x 2.794 deep (2.7561 x 0.110 in.) |  | +-0.01 (S3) | S3 | high |
| ISO63-K bore and back socket | bore 61.976 (2.440 in.); socket 63.757 x 5.588 (2.5101 x 0.220 in.) |  | +-0.01 (S3) | S3 | high |
| claw-clamp groove | on the back face, r 40.0 to 45.0, 2.03 deep, 0.38 corner chamfers |  | +-0.02 (S3) | S3 | high |
| CF face knife-edge (tip) diameter | 77.216 | 3.04 | +-0.01 (S3 vertex cluster); ISO/TS 3669-2 77.20 +-0.1 | S3, S6 | high |
| CF face knife tip below the face | 0.66 | 0.026 | +-0.005 (S3 planar level); ISO 0.65 +-0.05 | S3, S6 | high |
| CF face inner floor below the face | 1.168 | 0.046 | +-0.005 (S3); ISO 1.2 +-0.1 | S3, S6 | high |
| CF face knife flanks | outer 20 deg from the face plane; inner 20 deg from the axis deg |  | +-0.5 deg (S3 vertex profile); ISO outer 20 deg, inner 2 to 40 deg | S3, S6 | high |
| CF face seal recess diameter | 82.55 | 3.25 | +-0.01 (S3); ISO 82.50 | S3, S6, S7 | high |
| CF face recess depth at the wall | 1.631 | 0.064 | derived from the tip depth, the 20 deg outer flank and the recess diameter | S3, S6 | high |
| CF face bolt circle | 92.151 | 3.628 | +-0.01 (S3 hole axes) | S3, S1 | high |
| CF face bolt holes | 8 x 8.433 through, 0.254 x 45 deg chamfer both ends |  | +-0.01 (S3, measured at mid-depth; the chamfer is this part's own, Lesker's other flanges have 0.508); catalog 0.332 in. | S3, S1 | high |
| CF face hole clocking | holes straddle +x (30 deg off +x for 6 holes, 22.5 deg for 8) |  | exact (S3; the DN40 blank's own model has one hole on +x, a turn no mating part depends on) | S3 | high |
| CF face leak-check grooves | 2, at 90 and 270 deg (between holes), round floor r 2.070, 0.787 deep, recess to OD |  | +-0.02 (S3) | S3, S6 | high |
| CF face OD edge chamfers and OD groove | 0.508 x 45 deg both edges; groove at mid-thickness: an arc r 1.016 cut 0.254 deep (1.344 wide) |  | +-0.01 (S3); the groove +-0.005 (circle fit to S3 vertices, rms 0.001 to 0.003) | S3 | high (Lesker's detailed models); absent on its simplified ones |
| CF flange tube socket: relief groove at the floor | an arc r 0.378 centered on the socket wall 0.378 below the floor, then a 32 deg flank tangent to it back to the wall, 1.09 below the floor (0.378 deep radially); the same on DN40 and DN63 |  | +-0.005 (circle fits to S3 vertices, rms 0.003); flank +-2 deg | S3 (FN-0275's sockets, F0450XQF63's CF socket) | high |

## Validation

- **Lesker's render** ([F0450XQF63.png](https://www.lesker.com/inline3D/F0450XQF63.png), 1000 x 1000, check-only): orthographic camera, 5.142 px/mm (0.1945 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.9983, ours 0.9981. Contour error of ours: mean 0.24 px, p95 1.0 px, max 1.4 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.041, p95 0.2116, max 0.8057 mm; 85.0 % within 0.1 mm. Envelope ours 109.601 x 113.538 x 113.538, Lesker's 109.601 x 113.538 x 113.538 mm. Every planar level matches Lesker's (0.00 to 109.60), and so do the holes' 0.254 x 45 deg chamfers, which are this part's own (Lesker's other DN63 flanges have 0.508). Only 150 of Lesker's 16,044 vertices (0.9 %) are more than 0.3 mm from ours: at the tube socket's floor (r 31 to 32.5, z -9.5 to -10.5: 54 vertices, up to 0.65), where the relief groove ours now draws (the same arc and flank as on the DN40 sockets) and the tube's end differ slightly from Lesker's; on the knife's inner flank and the recess wall's edge (r 38.5 to 41.5, z 0 to -1.5: 40, up to 0.80); at the claw groove's corners on the ISO flange's back (r 39.5 to 45.5, z -97.5 to -99.5: 24, 0.38 to 0.39), whose rounds ours draws as 0.38 chamfers; and at the socket's entry chamfer (r 32, z -17: 8, up to 0.41). The leak-check grooves line up once the registration takes the best hole-pitch turn.

## Joints (faces meet)

- cross -y (rotatable) to F0450XQF63 gate adapter: GA-0450, knives rotatable / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross -y (rotatable) to F0450XQF63 gate adapter: 8 x HBS31224200, grip 36.322 mm, 7.30 mm (6.9 threads) past the nut, engagement through, nut, OK: yes.

## What the evidence pins down

- face-to-face 109.601
- ISO-K flange
- claw-groove position

## Still guessed

- weld beads (not modeled)

## Hand-offs for integration

- design/growth/cad/model.py: gv_adapter_len 109.601
- on the cross's -y (rotatable) port: gasket kinds ('rotatable', 'fixed')
- the KF/ISO reconstruction owns the ring and claws: QF63-SAVR's lip (70.5) does not fit this flange's 70.004 counterbore (98 mm3 overlap), and QF-SSC-ALM is drawn for a rim groove while this flange's groove is on its back face (111 mm3)

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
