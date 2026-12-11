# F0275X000N: reconstruction notes

Blank flange, 304L, DN40CF (2.75 in. OD), fixed, 0.50 in. thick. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Every feature is drawn from Lesker's own CAD as served by its web 3D viewer (S3, a check-only reference like a photo): planar levels read exactly from the vertices, radii from vertex clusters, hole axes from circle fits at mid-depth, and profiles from half-sections. Where Lesker's model is simplified, the detail comes from its detailed models of the same flange size (shared in ../_cf.py) and ISO/TS 3669-2 (S6). Catalog numbers (S1) are rounded and are checked, not used. The 2.75 in. OD was cross-checked on video flanges (V1, V2) by a bolt-hole homography and on Lesker's product photo (P1). Validation: the 3D deviation of build() from Lesker's mesh, and an orthographic camera fitted to Lesker's render (S4) on Lesker's mesh alone, through which build() is drawn and scored (silhouette IoU and contour error). The joint numbers come from ../check_cf_joints.py (CF-JOINTS.md).

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| flange OD | 69.088 | 2.72 | +0.76 / -0.03: Lesker's model 2.720 in.; four video flanges 2.713 to 2.719 in. (+-0.010 to 0.014, V1, V2); Lesker's product photo 2.749 in. (P1); catalog nominal 2.75 in. | S3 (V1, V2 agree; P1, S1 say 2.75) | high that Lesker models 2.720; medium for a given physical part |
| thickness | 12.7 | 0.5 | +-0.005 (S3 planar level); S1 0.50 in. | S3, S1 | high |
| knife-edge (tip) diameter | 41.91 | 1.65 | +-0.01 (S3 vertex cluster); ISO/TS 3669-2 41.90 +-0.1 | S3, S6 | high |
| knife tip below the face | 0.66 | 0.026 | +-0.005 (S3 planar level); ISO 0.65 +-0.05 | S3, S6 | high |
| inner floor below the face | 1.168 | 0.046 | +-0.005 (S3); ISO 1.2 +-0.1 | S3, S6 | high |
| knife flanks | outer 20 deg from the face plane; inner 20 deg from the axis deg |  | +-0.5 deg (S3 vertex profile); ISO outer 20 deg, inner 2 to 40 deg | S3, S6 | high |
| seal recess diameter | 48.26 | 1.9 | +-0.01 (S3); ISO 48.30 +0.2/0, so Lesker's 48.26 is 0.04 under it (ISO 3669 allows original ConFlat sizes) | S3, S6, S7 | high |
| recess depth at the wall | 1.816 | 0.071 | derived from the tip depth, the 20 deg outer flank and the recess diameter | S3, S6 | high |
| bolt circle | 58.725 | 2.312 | +-0.01 (S3 hole axes) | S3, S1 | high |
| bolt holes | 6 x 6.731 through, 0.508 x 45 deg chamfer both ends |  | +-0.01 (S3, measured at mid-depth); catalog 0.265 in. | S3, S1 | high |
| hole clocking | holes straddle +x (30 deg off +x for 6 holes, 22.5 deg for 8) |  | exact (S3; the DN40 blank's own model has one hole on +x, a turn no mating part depends on) | S3 | high |
| leak-check grooves | 2, at 0 and 180 deg (between holes), round floor r 2.362, 0.787 deep, recess to OD |  | +-0.02 (S3) | S3, S6 | high |
| OD edge chamfers and OD groove | 0.508 x 45 deg both edges; groove at mid-thickness: an arc r 0.508 cut 0.254 deep (0.880 wide) |  | +-0.01 (S3); the groove +-0.005 (circle fit to S3 vertices, rms 0.001 to 0.003) | S3 | high (Lesker's detailed models); absent on its simplified ones |

## Validation

- **Lesker's render** ([F0275X000N.png](https://www.lesker.com/inline3D/F0275X000N.png), 1000 x 1000, check-only): orthographic camera, 10.1472 px/mm (0.0985 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.999, ours 0.9987. Contour error of ours: mean 0.18 px, p95 1.0 px, max 1.0 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.0052, p95 0.0133, max 0.2799 mm; 99.2 % within 0.1 mm. Envelope ours 12.700 x 69.088 x 69.088, Lesker's 12.700 x 69.094 x 69.099 mm. The clocking of the hole pattern (ours straddles +x, Lesker's has a hole on +x) is undone by the registration's turn. No Lesker vertex is more than 0.28 mm from ours, and 99.2 % are within 0.1 mm, with the OD groove drawn as measured (an arc r 0.508 cut 0.254 deep, 0.883 wide; circle fit rms 0.001 mm).

## Joints (faces meet)

- FN-0275 fixed end to F0275X000N blank: GA-0275, knives fixed / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- FN-0275 fixed end to F0275X000N blank: 6 x HBS25028138, grip 25.400 mm, 2.34 mm (2.6 threads) past the nut, engagement through, nut, OK: yes.

## What the evidence pins down

- every planar level and radius (Lesker's model, to 0.01 mm)
- knife-edge profile (Lesker's model = ISO/TS 3669-2)
- hole size, bolt circle, slots, chamfers, OD groove

## Still guessed

- whether a delivered blank is 2.720 or 2.75 in. OD: Lesker's model and four video flanges say 2.720, its catalog and one photo 2.75 (no physical part measured)

## Hand-offs for integration

- vacuum_flanges.py (cad/library/standards) should build DN40CF from ../_cf.py so every caller gets the same knife edge, recess and OD (2.720 in. here vs 2.75 there)

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
