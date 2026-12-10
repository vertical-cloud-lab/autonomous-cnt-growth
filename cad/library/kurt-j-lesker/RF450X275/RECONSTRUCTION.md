# RF450X275: reconstruction notes

Reducing flange, 304L, DN63CF (4.50 in. OD) to DN40CF (2.75 in.) with blind tapped 1/4-28 holes. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Every feature is drawn from Lesker's own CAD as served by its web 3D viewer (S3, a check-only reference like a photo): planar levels read exactly from the vertices, radii from vertex clusters, hole axes from circle fits at mid-depth, and profiles from half-sections. Where Lesker's model is simplified, the detail comes from its detailed models of the same flange size (shared in ../_cf.py) and ISO/TS 3669-2 (S6). Catalog numbers (S1) are rounded and are checked, not used. The 2.75 in. OD was cross-checked on video flanges (V1, V2) by a bolt-hole homography and on Lesker's product photo (P1). Validation: the 3D deviation of build() from Lesker's mesh, and an orthographic camera fitted to Lesker's render (S4) on Lesker's mesh alone, through which build() is drawn and scored (silhouette IoU and contour error). The joint numbers come from ../check_cf_joints.py (CF-JOINTS.md).

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| flange OD | 113.538 | 4.47 | +0.76 / -0.01: Lesker's model 4.470 in.; catalog nominal 4.50 in. (no video of a 4.5 in. flange was measurable) | S3 (S1 says 4.50 nominal) | high that Lesker models 4.470; medium for a physical part |
| thickness | 17.272 | 0.68 | +-0.005 (S3); S1 0.68 in. | S3, S1 | high |
| bore | 39.88 | 1.57 | +-0.01 (S3); S1 1.57 in. | S3, S1 | high |
| DN63 face knife-edge (tip) diameter | 77.216 | 3.04 | +-0.01 (S3 vertex cluster); ISO/TS 3669-2 77.20 +-0.1 | S3, S6 | high |
| DN63 face knife tip below the face | 0.66 | 0.026 | +-0.005 (S3 planar level); ISO 0.65 +-0.05 | S3, S6 | high |
| DN63 face inner floor below the face | 1.168 | 0.046 | +-0.005 (S3); ISO 1.2 +-0.1 | S3, S6 | high |
| DN63 face knife flanks | outer 20 deg from the face plane; inner 20 deg from the axis deg |  | +-0.5 deg (S3 vertex profile); ISO outer 20 deg, inner 2 to 40 deg | S3, S6 | high |
| DN63 face seal recess diameter | 82.55 | 3.25 | +-0.01 (S3); ISO 82.50 | S3, S6, S7 | high |
| DN63 face recess depth at the wall | 1.631 | 0.064 | derived from the tip depth, the 20 deg outer flank and the recess diameter | S3, S6 | high |
| DN63 face bolt circle | 92.151 | 3.628 | +-0.01 (S3 hole axes) | S3, S1 | high |
| DN63 face bolt holes | 8 x 8.433 through, 0.508 x 45 deg chamfer both ends |  | +-0.01 (S3, measured at mid-depth); catalog 0.332 in. | S3, S1 | high |
| DN63 face hole clocking | holes straddle +x (30 deg off +x for 6 holes, 22.5 deg for 8) |  | exact (S3; the DN40 blank's own model has one hole on +x, a turn no mating part depends on) | S3 | high |
| DN63 face leak-check grooves | 2, at 90 and 270 deg (between holes), round floor r 2.070, 0.787 deep, recess to OD |  | +-0.02 (S3) | S3, S6 | high |
| DN63 face OD edge chamfers and OD groove | 0.508 x 45 deg both edges; groove r 0.445 at mid-thickness |  | +-0.01 (S3) | S3 | high (Lesker's detailed models); absent on its simplified ones |
| DN40 face knife-edge (tip) diameter | 41.91 | 1.65 | +-0.01 (S3 vertex cluster); ISO/TS 3669-2 41.90 +-0.1 | S3, S6 | high |
| DN40 face knife tip below the face | 0.66 | 0.026 | +-0.005 (S3 planar level); ISO 0.65 +-0.05 | S3, S6 | high |
| DN40 face inner floor below the face | 1.168 | 0.046 | +-0.005 (S3); ISO 1.2 +-0.1 | S3, S6 | high |
| DN40 face knife flanks | outer 20 deg from the face plane; inner 20 deg from the axis deg |  | +-0.5 deg (S3 vertex profile); ISO outer 20 deg, inner 2 to 40 deg | S3, S6 | high |
| DN40 face seal recess diameter | 48.26 | 1.9 | +-0.01 (S3); ISO 48.30 +0.2/0, so Lesker's 48.26 is 0.04 under it (ISO 3669 allows original ConFlat sizes) | S3, S6, S7 | high |
| DN40 face recess depth at the wall | 1.816 | 0.071 | derived from the tip depth, the 20 deg outer flank and the recess diameter | S3, S6 | high |
| DN40 face bolt circle | 58.725 | 2.312 | +-0.01 (S3 hole axes) | S3, S1 | high |
| DN40 face hole clocking | holes straddle +x (30 deg off +x for 6 holes, 22.5 deg for 8) |  | exact (S3; the DN40 blank's own model has one hole on +x, a turn no mating part depends on) | S3 | high |
| DN40 face OD edge chamfers and OD groove | 0.508 x 45 deg both edges; groove r 0.445 at mid-thickness |  | +-0.01 (S3) | S3 | high (Lesker's detailed models); absent on its simplified ones |
| DN40 face tapped holes | 6 x 1/4-28 blind: full thread 9.525 deep, tap drill 5.367 to 11.976 deep plus a 118 deg point, 6.350 x 90 deg entry countersink |  | +-0.01 (S3: the model shows the drill, its point and the thread length) | S3, S2 | high |
| DN40 face leak-check grooves | none (Lesker's model has none on the tapped side) |  | exact (S3) | S3 | high |

## Validation

- **Lesker's render** ([RF450X275.png](https://www.lesker.com/inline3D/RF450X275.png), 1000 x 1000, check-only): orthographic camera, 6.1871 px/mm (0.1616 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.9982, ours 0.9979. Contour error of ours: mean 0.23 px, p95 1.0 px, max 1.4 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.0147, p95 0.0928, max 0.8067 mm; 95.8 % within 0.1 mm. Envelope ours 17.272 x 113.538 x 113.538, Lesker's 17.272 x 113.538 x 113.538 mm. Only 22 of Lesker's 15,105 vertices are more than 0.3 mm from ours: at the DN63 recess wall's edge (r 41.5, z 0 to -1.5, up to 0.80), on the DN63 knife's inner flank (r 38.5, z -1.0, up to 0.53) and at the DN40 knife and recess (r 21 to 24, z -16 to -16.5, up to 0.43). The leak-check grooves (90 and 270 deg) and the tapped holes match.

## Joints (faces meet)

- cross +z (fixed) to RF450X275 reducer: GA-0450, knives fixed / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- RF450X275 DN40 face (tapped) to FN-0275 rotatable end: GA-0275, knives fixed / rotatable, penetration 0.356 / 0.381 mm, 1.295 mm of copper between the tips, crush 36.2 %, OK: yes.
- cross +z (fixed) to RF450X275 reducer: 8 x HBS31224200, grip 34.544 mm, 9.07 mm (8.6 threads) past the nut, engagement through, nut, OK: yes.
- RF450X275 DN40 face (tapped) to FN-0275 rotatable end: 6 x HSS25028125P-7, grip 12.700 mm, 3.68 mm (4.1 threads) past the nut, engagement 9.00 of 9.53 thread (1.42 D), OK: yes.

## What the evidence pins down

- thickness, bore, both knife edges, both hole patterns and clockings, the tapped holes' drill, point and thread length

## Still guessed

- the thread itself (not modeled)

## Hand-offs for integration

- design/growth/cad/groups/cell.py: the stud's engaged part is drawn at a 5.41 tap drill; Lesker's is 5.367 (0.2113 in.). STUD_ENGAGE = 9.0 is fine: 9.0 of the 9.525 full thread (1.42 D)
- the DN40 face takes the FN-0275's rotatable end: gasket kinds ('fixed', 'rotatable')

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
