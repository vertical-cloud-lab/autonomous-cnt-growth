# FN-0275: reconstruction notes

Full nipple, 304 stainless, DN40CF (2.75 in. OD) fixed and rotatable flanges, 1.5 in. tube, 4.93 in. overall. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Every feature is drawn from Lesker's own CAD as served by its web 3D viewer (S3, a check-only reference like a photo): planar levels read exactly from the vertices, radii from vertex clusters, hole axes from circle fits at mid-depth, and profiles from half-sections. Where Lesker's model is simplified, the detail comes from its detailed models of the same flange size (shared in ../_cf.py) and ISO/TS 3669-2 (S6). Catalog numbers (S1) are rounded and are checked, not used. The 2.75 in. OD was cross-checked on video flanges (V1, V2) by a bolt-hole homography and on Lesker's product photo (P1). Validation: the 3D deviation of build() from Lesker's mesh, and an orthographic camera fitted to Lesker's render (S4) on Lesker's mesh alone, through which build() is drawn and scored (silhouette IoU and contour error). The joint numbers come from ../check_cf_joints.py (CF-JOINTS.md).

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| overall length, face to face | 125.197 | 4.929 | +-0.005 (S3 planar levels); S1 4.93 in. (125.222) is this rounded | S3, S1 | high |
| flange OD | 69.088 | 2.72 | +0.76 / -0.03: Lesker's model 2.720 in.; four video flanges 2.713 to 2.719 in. (+-0.010 to 0.014, V1, V2); Lesker's product photo 2.749 in. (P1); catalog nominal 2.75 in. | S3 (V1, V2 agree; P1, S1 say 2.75) | high that Lesker models 2.720; medium for a given physical part |
| fixed flange thickness | 12.7 | 0.5 | +-0.005 (S3) | S3 | high |
| tube OD x wall | 38.100 x 1.651 |  | +-0.01 (S3); S1 1-1/2 in. | S3, S1 | high |
| fixed flange bore | 36.576 | 1.44 | +-0.01 (S3) | S3 | high |
| fixed flange tube socket | 38.356 x 7.391 deep |  | +-0.01 (S3) | S3 | high |
| fixed flange tube socket: relief groove at the floor | an arc r 0.378 centered on the socket wall 0.378 below the floor, then a 32 deg flank tangent to it back to the wall, 1.09 below the floor (0.378 deep radially); the same on DN40 and DN63 |  | +-0.005 (circle fits to S3 vertices, rms 0.003); flank +-2 deg | S3 (FN-0275's sockets, F0450XQF63's CF socket) | high |
| fixed flange knife-edge (tip) diameter | 41.91 | 1.65 | +-0.01 (S3 vertex cluster); ISO/TS 3669-2 41.90 +-0.1 | S3, S6 | high |
| fixed flange knife tip below the face | 0.66 | 0.026 | +-0.005 (S3 planar level); ISO 0.65 +-0.05 | S3, S6 | high |
| fixed flange inner floor below the face | 1.168 | 0.046 | +-0.005 (S3); ISO 1.2 +-0.1 | S3, S6 | high |
| fixed flange knife flanks | outer 20 deg from the face plane; inner 20 deg from the axis deg |  | +-0.5 deg (S3 vertex profile); ISO outer 20 deg, inner 2 to 40 deg | S3, S6 | high |
| fixed flange seal recess diameter | 48.26 | 1.9 | +-0.01 (S3); ISO 48.30 +0.2/0, so Lesker's 48.26 is 0.04 under it (ISO 3669 allows original ConFlat sizes) | S3, S6, S7 | high |
| fixed flange recess depth at the wall | 1.816 | 0.071 | derived from the tip depth, the 20 deg outer flank and the recess diameter | S3, S6 | high |
| fixed flange bolt circle | 58.725 | 2.312 | +-0.01 (S3 hole axes) | S3, S1 | high |
| fixed flange bolt holes | 6 x 6.731 through, 0.508 x 45 deg chamfer both ends |  | +-0.01 (S3, measured at mid-depth); catalog 0.265 in. | S3, S1 | high |
| fixed flange hole clocking | holes straddle +x (30 deg off +x for 6 holes, 22.5 deg for 8) |  | exact (S3; the DN40 blank's own model has one hole on +x, a turn no mating part depends on) | S3 | high |
| fixed flange leak-check grooves | 2, at 0 and 180 deg (between holes), round floor r 2.362, 0.787 deep, recess to OD |  | +-0.02 (S3) | S3, S6 | high |
| fixed flange OD edge chamfers and OD groove | 0.508 x 45 deg both edges; groove at mid-thickness: an arc r 0.508 cut 0.254 deep (0.880 wide) |  | +-0.01 (S3); the groove +-0.005 (circle fit to S3 vertices, rms 0.001 to 0.003) | S3 | high (Lesker's detailed models); absent on its simplified ones |
| rotatable bolt ring thickness | 12.7 | 0.5 | +-0.005 (S3) | S3 | high |
| bolt ring counterbore (knife ring seat) | 48.308 x 7.620 deep |  | +-0.01 (S3) | S3 | high |
| knife ring OD | 48.209 | 1.898 | +-0.01 (S3) | S3 | high |
| knife ring tip below the face | 0.635 | 0.025 | +-0.005 (S3; 0.025 in. against 0.026 on fixed flanges) | S3 | high |
| bolt ring back bore | 45.212 | 1.78 | +-0.01 (S3) | S3 | high |
| knife ring tube socket | 38.608 x 2.311 deep |  | +-0.01 (S3) | S3 | high |
| knife ring socket: relief groove at the floor | an arc r 0.378 centered on the socket wall 0.378 below the floor, then a 32 deg flank tangent to it back to the wall, 1.09 below the floor (0.378 deep radially); the same on DN40 and DN63 |  | +-0.005 (circle fits to S3 vertices, rms 0.003); flank +-2 deg | S3 (FN-0275's sockets, F0450XQF63's CF socket) | high |
| bolt ring leak-check grooves | 2 across the bolt ring's face, as on the fixed flange (round floor r 2.362, 0.787 deep) |  | +-0.02 (S3: FN-0275's rotatable ring, 0.785 deep) | S3 | high on DN40 (FN-0275's model); DN63 by the same rule (Lesker's C6-0450 model simplifies its rings) |

## Validation

- **Lesker's render** ([FN-0275.png](https://www.lesker.com/inline3D/FN-0275.png), 1000 x 1000, check-only): orthographic camera, 6.2932 px/mm (0.1589 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.9991, ours 0.9986. Contour error of ours: mean 0.15 px, p95 1.0 px, max 1.0 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.0284, p95 0.1937, max 0.7242 mm; 90.2 % within 0.1 mm. Envelope ours 69.088 x 69.088 x 125.197, Lesker's 69.094 x 69.099 x 125.197 mm. Only 123 of Lesker's 27,451 vertices (0.45 %) are more than 0.3 mm from ours, in small groups: at the socket-floor relief grooves, which ours now draws from Lesker's detailed models (r 18.5 to 19.5, z -5.5 to -6 and -120: 36 vertices, up to 0.56, where the drawn arc and flank differ slightly), at the socket entry chamfer on the back (r 19.5, z -12.5: 9, up to 0.64), and around the knife edges and recesses of both flanges (r 21 to 24: about 50, up to 0.63). The leak-check grooves of both faces line up at 0 and 180 deg once the registration takes the hole-pitch turn that fits best: Lesker's rotatable bolt ring has the fixed flange's two grooves (0.785 deep), and so does ours.

## Joints (faces meet)

- RF450X275 DN40 face (tapped) to FN-0275 rotatable end: GA-0275, knives fixed / rotatable, penetration 0.356 / 0.381 mm, 1.295 mm of copper between the tips, crush 36.2 %, OK: yes.
- FN-0275 fixed end to F0275X000N blank: GA-0275, knives fixed / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- RF450X275 DN40 face (tapped) to FN-0275 rotatable end: 6 x HSS25028125P-7, grip 12.700 mm, 3.68 mm (4.1 threads) past the nut, engagement 9.00 of 9.53 thread (1.42 D), OK: yes.
- FN-0275 fixed end to F0275X000N blank: 6 x HBS25028138, grip 25.400 mm, 2.34 mm (2.6 threads) past the nut, engagement through, nut, OK: yes.

## What the evidence pins down

- overall length 125.197
- both flange profiles
- tube and sockets

## Still guessed

- weld beads not modeled
- OD 2.720 vs 2.75 for a physical part (see F0275X000N)

## Hand-offs for integration

- design/growth/cad/model.py: nipple length 125.197 (4.929 in.), with the rotatable flange at the reducer end (-L) and the fixed flange at the blank (z = 0)
- the rotatable end's joint needs gasket kinds ('fixed', 'rotatable') (knife 0.025 in. below the face: 0.381 mm penetration)

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
