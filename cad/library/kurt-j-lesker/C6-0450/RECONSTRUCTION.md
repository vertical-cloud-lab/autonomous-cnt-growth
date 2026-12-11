# C6-0450: reconstruction notes

6-way cross, 304L stainless, DN63CF (4.50 in. OD) flanges, 2.5 in. OD tube, 4.12 in. center to face. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Every feature is drawn from Lesker's own CAD as served by its web 3D viewer (S3, a check-only reference like a photo): planar levels read exactly from the vertices, radii from vertex clusters, hole axes from circle fits at mid-depth, and profiles from half-sections. Where Lesker's model is simplified, the detail comes from its detailed models of the same flange size (shared in ../_cf.py) and ISO/TS 3669-2 (S6). Catalog numbers (S1) are rounded and are checked, not used. The 2.75 in. OD was cross-checked on video flanges (V1, V2) by a bolt-hole homography and on Lesker's product photo (P1). Validation: the 3D deviation of build() from Lesker's mesh, and an orthographic camera fitted to Lesker's render (S4) on Lesker's mesh alone, through which build() is drawn and scored (silhouette IoU and contour error). The joint numbers come from ../check_cf_joints.py (CF-JOINTS.md).

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| center to face | 104.775 | 4.125 | +-0.005 (S3 planar levels); S1 Dim A 4.12 in. (104.648) is this rounded | S3, S1 | high |
| flange OD | 113.538 | 4.47 | +0.76 / -0.01: Lesker's model 4.470 in.; catalog nominal 4.50 in. (no video of a 4.5 in. flange was measurable) | S3 (S1 says 4.50 nominal) | high that Lesker models 4.470; medium for a physical part |
| fixed flange thickness | 17.272 | 0.68 | +-0.005 (S3) | S3 | high |
| tube OD x wall | 63.500 x 1.651 |  | +-0.01 (S3); S1 2-1/2 in. | S3, S1 | high |
| fixed flange bore and tube socket | bore 61.976; socket 63.754 x 7.747 deep |  | +-0.01 (S3) | S3 | high |
| fixed flanges knife-edge (tip) diameter | 77.216 | 3.04 | +-0.01 (S3 vertex cluster); ISO/TS 3669-2 77.20 +-0.1 | S3, S6 | high |
| fixed flanges knife tip below the face | 0.66 | 0.026 | +-0.005 (S3 planar level); ISO 0.65 +-0.05 | S3, S6 | high |
| fixed flanges inner floor below the face | 1.168 | 0.046 | +-0.005 (S3); ISO 1.2 +-0.1 | S3, S6 | high |
| fixed flanges knife flanks | outer 20 deg from the face plane; inner 20 deg from the axis deg |  | +-0.5 deg (S3 vertex profile); ISO outer 20 deg, inner 2 to 40 deg | S3, S6 | high |
| fixed flanges seal recess diameter | 82.55 | 3.25 | +-0.01 (S3); ISO 82.50 | S3, S6, S7 | high |
| fixed flanges recess depth at the wall | 1.631 | 0.064 | derived from the tip depth, the 20 deg outer flank and the recess diameter | S3, S6 | high |
| fixed flanges bolt circle | 92.151 | 3.628 | +-0.01 (S3 hole axes) | S3, S1 | high |
| fixed flanges bolt holes | 8 x 8.433 through, 0.508 x 45 deg chamfer both ends |  | +-0.01 (S3, measured at mid-depth); catalog 0.332 in. | S3, S1 | high |
| fixed flanges hole clocking | holes straddle +x (30 deg off +x for 6 holes, 22.5 deg for 8) |  | exact (S3; the DN40 blank's own model has one hole on +x, a turn no mating part depends on) | S3 | high |
| fixed flanges leak-check grooves | 2, at 90 and 270 deg (between holes), round floor r 2.070, 0.787 deep, recess to OD |  | +-0.02 (S3) | S3, S6 | high |
| fixed flanges OD edge chamfers and OD groove | 0.508 x 45 deg both edges; groove at mid-thickness: an arc r 1.016 cut 0.254 deep (1.344 wide) |  | +-0.01 (S3); the groove +-0.005 (circle fit to S3 vertices, rms 0.001 to 0.003) | S3 | high (Lesker's detailed models); absent on its simplified ones |
| rotatable bolt ring thickness | 19.05 | 0.75 | +-0.005 (S3) | S3 | high |
| bolt ring counterbore (knife ring seat) | 82.547 x 12.700 deep |  | +-0.01 (S3) | S3 | high |
| knife ring OD | 82.448 | 3.246 | +-0.01 (S3) | S3 | high |
| knife ring tip below the face | 0.66 | 0.026 | +-0.005 (S3; 0.025 in. against 0.026 on fixed flanges) | S3 | high |
| bolt ring back bore | 72.392 | 2.85 | +-0.01 (S3) | S3 | high |
| knife ring tube socket | 64.008 x 3.175 deep |  | +-0.01 (S3) | S3 | high |
| knife ring socket: relief groove at the floor | an arc r 0.378 centered on the socket wall 0.378 below the floor, then a 32 deg flank tangent to it back to the wall, 1.09 below the floor (0.378 deep radially); the same on DN40 and DN63 |  | +-0.005 (circle fits to S3 vertices, rms 0.003); flank +-2 deg | S3 (FN-0275's sockets, F0450XQF63's CF socket) | high |
| bolt ring leak-check grooves | 2 across the bolt ring's face, as on the fixed flange (round floor r 2.070, 0.787 deep) |  | +-0.02 (S3: FN-0275's rotatable ring, 0.785 deep) | S3 | high on DN40 (FN-0275's model); DN63 by the same rule (Lesker's C6-0450 model simplifies its rings) |
| CF tube sockets (every port): relief groove at the floor | an arc r 0.378 centered on the socket wall 0.378 below the floor, then a 32 deg flank tangent to it back to the wall, 1.09 below the floor (0.378 deep radially); the same on DN40 and DN63 |  | +-0.005 (circle fits to S3 vertices, rms 0.003); flank +-2 deg | S3 (FN-0275's sockets, F0450XQF63's CF socket) | high |

## Validation

- **Lesker's render** ([C6-0450.png](https://www.lesker.com/inline3D/C6-0450.png), 1000 x 1000, check-only): orthographic camera, 2.7539 px/mm (0.3631 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.9976, ours 0.9933 (0.9972 with the features Lesker's model leaves out turned off). Contour error of ours: mean 0.82 px, p95 1.4 px, max 6.39 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.1277, p95 0.3722, max 1.75 mm; 54.3 % within 0.1 mm. Envelope ours 209.550 x 209.550 x 209.550, Lesker's 209.550 x 209.550 x 209.550 mm. Lesker's cube model simplifies its fixed flanges (flat recess floor at the inner-floor depth, no knife edge, square OD edges, no OD groove) and its rotatable bolt rings (square edges, no grooves); drawn that way, 69 % of Lesker's vertices are within 0.1 mm of ours and 87 % within 0.25 mm. What is left is at every port's knife edge and recess (r 38.5 to 42 from the port's axis, within 1.5 mm of its face: 0.5 to 1.2 mm, where Lesker's cube draws simplified faces and rings) and where the tubes enter the flanges (r 31 to 32 from the port's axis: up to 1.8 mm), which the cube also draws differently from Lesker's detailed flange models; ours follows the detailed models there (sockets with the relief groove).
- Drawn the way Lesker's model simplifies it: mean 0.0914, p95 0.2586, max 1.6628 mm; 68.8 % within 0.1 mm.

## Joints (faces meet)

- cross -x (rotatable) to F0450XQF40 inlet adapter: GA-0450, knives rotatable / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross -y (rotatable) to F0450XQF63 gate adapter: GA-0450, knives rotatable / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross +y (fixed) to VPZL-450 viewport: GA-0450, knives fixed / VPZL-450, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross +z (fixed) to RF450X275 reducer: GA-0450, knives fixed / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross -z (rotatable) to stage flange (drawn by the heater task; Lesker fixed DN63 assumed): GA-0450, knives rotatable / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross +x (fixed) to exhaust group (drawn by the growth model; Lesker fixed DN63 assumed): GA-0450, knives fixed / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross -x (rotatable) to F0450XQF40 inlet adapter: 8 x HBS31224200, grip 36.322 mm, 7.30 mm (6.9 threads) past the nut, engagement through, nut, OK: yes.
- cross -y (rotatable) to F0450XQF63 gate adapter: 8 x HBS31224200, grip 36.322 mm, 7.30 mm (6.9 threads) past the nut, engagement through, nut, OK: yes.
- cross +y (fixed) to VPZL-450 viewport: 8 x HBS31224200, grip 34.544 mm, 9.07 mm (8.6 threads) past the nut, engagement through, nut, OK: yes.
- cross +z (fixed) to RF450X275 reducer: 8 x HBS31224200, grip 34.544 mm, 9.07 mm (8.6 threads) past the nut, engagement through, nut, OK: yes.
- cross -z (rotatable) to stage flange (drawn by the heater task; Lesker fixed DN63 assumed): 8 x HBS31224200, grip 36.322 mm, 7.30 mm (6.9 threads) past the nut, engagement through, nut, OK: yes.
- cross +x (fixed) to exhaust group (drawn by the growth model; Lesker fixed DN63 assumed): 8 x HBS31224200, grip 34.544 mm, 9.07 mm (8.6 threads) past the nut, engagement through, nut, OK: yes.

## What the evidence pins down

- center to face 104.775
- which ports rotate
- flange profiles (Lesker's detailed DN63 models and ISO)
- tubes, sockets, bolt rings

## Still guessed

- weld beads and the tube-saddle weld fillets (not modeled)

## Hand-offs for integration

- design/growth/cad/model.py: cross_c2f 104.648 -> 104.775 (the stage flange overlaps by 499 mm3 until then)
- the rotatable ports are -x, -y, -z (the earlier model had -z and +x)
- bolt grip per port: 19.05 through a rotatable bolt ring, 17.272 through a fixed flange (BOLT_T); the hardware groups in cell.py overlap the 19.05 rings by 1298 mm3 until they use it
- gaskets per joint: kinds ('rotatable', 'fixed') on -x, -y, -z; ('fixed', 'VPZL-450') on +y
- vacuum_flanges.py should build DN63CF from ../_cf.py

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
