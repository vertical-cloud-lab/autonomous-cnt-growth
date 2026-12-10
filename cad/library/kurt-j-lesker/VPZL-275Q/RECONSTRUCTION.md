# VPZL-275Q: reconstruction notes

Viewport, zero length, UV fused silica (quartz), 2-3/4 in. UHV (DN35-40CF), 1.40 in. view area. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Every feature is drawn from Lesker's own CAD as served by its web 3D viewer (S3, a check-only reference like a photo): planar levels read exactly from the vertices, radii from vertex clusters, hole axes from circle fits at mid-depth, and profiles from half-sections. Where Lesker's model is simplified, the detail comes from its detailed models of the same flange size (shared in ../_cf.py) and ISO/TS 3669-2 (S6). Catalog numbers (S1) are rounded and are checked, not used. The 2.75 in. OD was cross-checked on video flanges (V1, V2) by a bolt-hole homography and on Lesker's product photo (P1). Validation: the 3D deviation of build() from Lesker's mesh, and an orthographic camera fitted to Lesker's render (S4) on Lesker's mesh alone, through which build() is drawn and scored (silhouette IoU and contour error). The joint numbers come from ../check_cf_joints.py (CF-JOINTS.md).

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| flange OD | 69.847 | 2.75 | +-0.01 (S3: 2.7499 in.; another maker's flange, not Lesker's 2.720) | S3 | high |
| thickness | 12.7 | 0.5 | +-0.005 (S3) | S3 | high |
| OD chamfers | 0.813 | 0.032 | +-0.01 (S3: 0.032 in.) | S3 | high |
| OD groove | none: a plain OD from chamfer to chamfer |  | exact (S3: vertex rings at r 34.925 from z 0.81 to 11.89) | S3 | high |
| bolt circle, holes | 58.725; 6 x 6.731 through, no chamfers, one on +x |  | +-0.01 (S3) | S3 | high |
| knife-edge (tip) diameter | 41.913 | 1.65 | +-0.01 (S3); ISO 41.90 +-0.1 | S3, S6 | high |
| knife tip below the face | 0.66 | 0.026 | +-0.005 (S3) | S3 | high |
| inner flank | vertical (0 deg from the axis; ISO allows 2 to 40) |  | S3 | S3 | high |
| inner floor below the face | 1.295 | 0.051 | +-0.005 (S3: 0.051 in.) | S3 | high |
| relief groove in the inner floor | r 18.80 to 20.07, 1.02 deep |  | +-0.02 (S3) | S3 | high |
| seal recess | 48.311 x 1.825 deep at the wall |  | +-0.01 (S3) | S3 | high |
| view bore (VIEW) | 36.068 | 1.42 | +-0.01 (S3: 1.420 in.); S1 view area 1.40 in. (35.56) is kept as VIEW_SPEC | S3, S1 | high |
| window disc | 44.323 x 3.175 (1.745 x 0.125 in.) |  | +-0.01 (S3); S1 0.125 in. | S3, S1 | high |
| window position | z 8.915 to 12.090 (air face 0.61 below the air-side face) |  | +-0.01 (S3) | S3 | high |
| sleeve and weld lip | lip r 18.2 at z 5.08 to 6.08; step 42.037 at z 7.239; pocket 46.480 |  | +-0.02 (S3) | S3 | high |
| leak-check grooves | 2, round floor r 0.660, 0.660 deep |  | +-0.02 (S3) | S3 | high |

## Validation

- **Lesker's render** ([VPZL-275Q.png](https://www.lesker.com/inline3D/VPZL-275Q.png), 1000 x 1000, check-only): orthographic camera, 10.0182 px/mm (0.0998 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.9973, ours 0.997. Contour error of ours: mean 0.38 px, p95 1.0 px, max 2.8 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.0223, p95 0.1478, max 0.6598 mm; 92.8 % within 0.1 mm. Envelope ours 12.700 x 69.826 x 69.848, Lesker's 12.700 x 69.850 x 69.850 mm. Only 7 of Lesker's 10,782 vertices are more than 0.3 mm from ours: at the recess wall's edge (r 24, z 0, 0.66) and at the sleeve's step (r 19.5 to 20.5, z 6.5 to 7.5, up to 0.34). Lesker's model of this viewport has a plain OD from chamfer to chamfer (no OD groove), and so has ours. Lesker's leak-check grooves are at 90 and 270 deg.

## Joints (faces meet)

- in-situ: VPZL-275Q to port flange or purge spacer (Lesker fixed DN40 assumed): VZCUA38, knives VPZL-275Q / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- in-situ: top VPZL-275Q through-bolted to the lid port flange (12.7): 6 x HBS25028138, grip 25.400 mm, 2.34 mm (2.6 threads) past the nut, engagement through, nut, OK: yes.

## What the evidence pins down

- flange, knife profile, bore, window size and position

## Still guessed

- the braze or weld fillet at the sleeve (not modeled)

## Hand-offs for integration

- design/in-situ/cad/model.py: JOINT_GAP 0.711 is the hand-tight gap; a made-up joint has 0 (faces meet) with VZCUA38 installed; MADE_UP_GAP = 0 is exported for that
- the viewport bolts' engagement changed slightly (21.5)

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
