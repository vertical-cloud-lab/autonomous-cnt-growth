# VPZL-450: reconstruction notes

Viewport, zero-length, Kodial glass, DN63CF (4.50 in. OD), 65 mm clear view. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Every feature is drawn from Lesker's own CAD as served by its web 3D viewer (S3, a check-only reference like a photo): planar levels read exactly from the vertices, radii from vertex clusters, hole axes from circle fits at mid-depth, and profiles from half-sections. Where Lesker's model is simplified, the detail comes from its detailed models of the same flange size (shared in ../_cf.py) and ISO/TS 3669-2 (S6). Catalog numbers (S1) are rounded and are checked, not used. The 2.75 in. OD was cross-checked on video flanges (V1, V2) by a bolt-hole homography and on Lesker's product photo (P1). Validation: the 3D deviation of build() from Lesker's mesh, and an orthographic camera fitted to Lesker's render (S4) on Lesker's mesh alone, through which build() is drawn and scored (silhouette IoU and contour error). The joint numbers come from ../check_cf_joints.py (CF-JOINTS.md).

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| flange OD | 114.3 | 4.5 | +-0.01 (S3: 4.500 in.; another maker's flange, not Lesker's 4.470) | S3 | high |
| thickness | 17.272 | 0.68 | +-0.005 (S3) | S3 | high |
| knife-edge (tip) diameter | 76.736 | 3.021 | +-0.01 (S3); 0.36 under ISO's 77.20 +-0.1, and 0.24 mm (radial) inside Lesker's own flanges' knife: the gasket still seats (CF-JOINTS.md) | S3, S6 | high |
| knife tip below the face, inner floor | 0.660; 1.168; inner flank 20 deg |  | +-0.005 (S3) | S3 | high |
| seal recess diameter | 82.547 | 3.25 | +-0.01 (S3) | S3 | high |
| bolt circle, holes | 92.151; 8 x 8.433 through, no chamfers |  | +-0.01 (S3) | S3, S1 | high |
| leak-check grooves | 2 at 90 and 270 deg, round floor r 1.865, 0.75 deep |  | +-0.02 (S3) | S3, S2 | high |
| OD groove | at mid-thickness: an arc r 1.041 cut 0.254 deep (1.359 wide) |  | +-0.005 (circle fit to S3 vertices, rms 0.007: r 1.041, 0.252 deep) | S3 | high |
| vacuum-side bore | 70.127 | 2.761 | +-0.01 (S3) | S3 | high |
| air-side bore and counterbore | 74.371 (2.928 in.), step at z = -5.918; counterbore 78.209 x 1.803 (3.0791 x 0.071 in.) |  | +-0.01 (S3) | S3 | high |
| glass disc | 63.477 x 3.632 (2.4991 x 0.143 in.) |  | +-0.01 (S3); S1 window 0.140 in. (3.5) | S3, S1 | high |
| glass vacuum face below the knife face | 4.801 | 0.189 | +-0.01 (S3: 0.189 in.) | S3 | high |
| clear view used (VIEW) | 63.48 | 2.499 | the glass's diameter; S1's 2.56 in. (65.0) is kept as VIEW_SPEC: it is larger than the modeled glass | S3, S1 | medium |
| Kovar sleeve | OD 74.346, ID 72.212 (2.927 x 2.843 in., 1.067 wall) |  | +-0.01 (S3) | S3, S1 | high |
| sleeve shoulder and neck | flat shoulder 0.508 thick, its air side level with the glass's air face (z -8.433); neck 70.122 x 69.111 (2.7604 x 2.7209 in.), drawn 0.013 under the model's OD so it clears the 70.132 bore |  | +-0.01 (S3) | S3 | high |
| neck-to-lip bend | outer arc r 1.393, inner arc r 1.376; lip 0.508 thick over the glass's vacuum face, ID 63.523 |  | +-0.005 (circle fits to S3 vertices, rms 0.002) | S3 | high |

## Validation

- **Lesker's render** ([VPZL-450.png](https://www.lesker.com/inline3D/VPZL-450.png), 1000 x 1000, check-only): orthographic camera, 6.1423 px/mm (0.1628 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.9984, ours 0.9985. Contour error of ours: mean 0.21 px, p95 1.0 px, max 1.4 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.0164, p95 0.0476, max 0.7655 mm; 97.0 % within 0.1 mm. Envelope ours 17.272 x 114.300 x 114.300, Lesker's 17.272 x 114.300 x 114.300 mm. Only 25 of Lesker's 12,555 vertices (0.2 %) are more than 0.3 mm from ours, scattered: 5 at the recess wall's edge (r 41.5, up to 0.81) and single vertices on the sleeve (up to 0.50). The sleeve follows Lesker's model: flat shoulders level with the glass's air face, and the neck turning into the lip through two arcs (r 1.393 and 1.376, fitted on the model, rms 0.002). The leak-check grooves line up (90 and 270 deg) once the registration takes the best hole-pitch turn, and the OD groove is drawn as measured (an arc r 1.041 cut 0.252 deep, 1.359 wide).

## Joints (faces meet)

- cross +y (fixed) to VPZL-450 viewport: GA-0450, knives fixed / VPZL-450, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross +y (fixed) to VPZL-450 viewport: 8 x HBS31224200, grip 34.544 mm, 9.07 mm (8.6 threads) past the nut, engagement through, nut, OK: yes.

## What the evidence pins down

- flange, knife edge, bores, glass size and position, sleeve

## Still guessed

- the seal fillet; whether the real clear view is the glass diameter (63.48) or the page's 65.0

## Hand-offs for integration

- design/growth/cad: the glass sits 4.801 mm behind the knife face and is 63.48 across (VIEW); VIEW_SPEC keeps the page's 65.0. Camera standoff and field-of-view checks should use these
- its joint on the cross's +y port needs gasket kinds ('fixed', 'VPZL-450')

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
