# F0450XQF40: reconstruction notes

Adapter, 304 stainless, DN63CF (4.50 in. OD) fixed flange to KF40, 1.5 in. tube, 1.95 in. face to face. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Every feature is drawn from Lesker's own CAD as served by its web 3D viewer (S3, a check-only reference like a photo): planar levels read exactly from the vertices, radii from vertex clusters, hole axes from circle fits at mid-depth, and profiles from half-sections. Where Lesker's model is simplified, the detail comes from its detailed models of the same flange size (shared in ../_cf.py) and ISO/TS 3669-2 (S6). Catalog numbers (S1) are rounded and are checked, not used. The 2.75 in. OD was cross-checked on video flanges (V1, V2) by a bolt-hole homography and on Lesker's product photo (P1). Validation: the 3D deviation of build() from Lesker's mesh, and an orthographic camera fitted to Lesker's render (S4) on Lesker's mesh alone, through which build() is drawn and scored (silhouette IoU and contour error). The joint numbers come from ../check_cf_joints.py (CF-JOINTS.md).

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| CF face to KF face | 49.657 | 1.955 | +-0.005 (S3); S1 Dim A 1.95 in. is this rounded | S3, S1 | high |
| flange OD | 113.538 | 4.47 | +0.76 / -0.01: Lesker's model 4.470 in.; catalog nominal 4.50 in. (no video of a 4.5 in. flange was measurable) | S3 (S1 says 4.50 nominal) | high that Lesker models 4.470; medium for a physical part |
| CF flange thickness | 17.272 | 0.68 | +-0.005 (S3) | S3 | high |
| CF flange bore and socket | bore 36.576 (1.440 in.); socket 38.357 x 7.747 deep (1.5101 x 0.305 in.) |  | +-0.01 (S3) | S3 | high |
| tube OD x wall | 38.100 x 2.096 (1.500 x 0.0825 in.); bore 33.909 (1.335 in., the KF flange's bore) |  | +-0.01 (S3) | S3 | high |
| KF40 flange OD | 54.991 | 2.165 | +-0.01 (S3); ISO 2861 KF40 55 nominal | S3 | high |
| KF40 rim thickness and taper | rim 3.048 (0.120 in.); 15 deg clamp taper |  | +-0.01 (S3) | S3 | high |
| KF40 centering-ring counterbore | 41.402 x 2.667 deep (1.630 x 0.105 in.) |  | +-0.01 (S3); S8 says 1.63 in. | S3, S8 | high |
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

- **Lesker's render** ([F0450XQF40.png](https://www.lesker.com/inline3D/F0450XQF40.png), 1000 x 1000, check-only): orthographic camera, 5.9461 px/mm (0.1682 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.999, ours 0.9913 (0.9989 with the features Lesker's model leaves out turned off). Contour error of ours: mean 1.12 px, p95 2.2 px, max 2.8 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.0481, p95 0.3632, max 0.7983 mm; 84.2 % within 0.1 mm. Envelope ours 49.657 x 113.538 x 113.538, Lesker's 49.657 x 113.538 x 113.538 mm. Lesker's model of this part leaves out the knife edge and recess profile and the OD chamfers and groove (708 vertices at the OD edges, r 57, 0.37 from our chamfers); its holes have 0.254 x 45 deg chamfers, which ours now has. Drawn as Lesker draws it, 91.7 % of Lesker's vertices are within 0.1 mm of ours (p95 0.130) and only 24 are more than 0.3 mm away: 16 at the tube-to-flange joint on the back (r 19, z -17.5, 0.36) and 8 at the recess and OD edges (up to 0.80).
- Drawn the way Lesker's model simplifies it: mean 0.0213, p95 0.1317, max 0.7895 mm; 91.7 % within 0.1 mm.

## Joints (faces meet)

- cross -x (rotatable) to F0450XQF40 inlet adapter: GA-0450, knives rotatable / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross -x (rotatable) to F0450XQF40 inlet adapter: 8 x HBS31224200, grip 36.322 mm, 7.30 mm (6.9 threads) past the nut, engagement through, nut, OK: yes.

## What the evidence pins down

- face-to-face 49.657, tube, KF40 end

## Still guessed

- the CF knife-edge profile on this particular part (Lesker's model omits it; the shared DN63 profile is used)

## Hand-offs for integration

- design/growth/cad/model.py: exh_adapter_len (or the inlet adapter length) 49.657
- on the cross's -x (rotatable) port: gasket kinds ('rotatable', 'fixed')

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
