# GA-0450: reconstruction notes

Copper gasket, OFHC, DN63CF (4.50 in. OD), 3.241 in. OD, 2.506 in. ID, 0.08 in. thick, pack of 10. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

The free gasket's OD, ID and thickness are Lesker's (model and page). The installed shape is computed, not guessed: the two knives of ../_cf.py (fixed, rotatable or viewport profiles) are pressed into the copper until the flange faces meet; the displaced copper first fills the clearance to the recess wall and the rest shrinks the bore, so the volume equals the free gasket's (copper is incompressible).

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| OD | 82.319 | 3.241 | +-0.01 (S3) | S3, S1 | high |
| ID | 63.652 | 2.506 | +-0.01 (S3) | S3, S1 | high |
| thickness | 2.032 | 0.08 | +-0.005 (S3: 0.080 in.); S1 0.08 in. (2.0 metric); ISO 2 +-0.1 | S3, S1, S6 | high |
| installed: knife penetration each side | 0.356 |  | computed: half the thickness minus the knife tip's 0.660 below the face (0.381 against a rotatable DN40 knife ring) | S3, S5 | high |
| installed: copper left between the knife tips | 1.321 |  | computed (made-up joint, faces meet) | S3, S5 | high |
| installed: bore shrinkage (diameter) | 0.174 |  | computed from the copper balance: 96.1 mm3 displaced by the knives, 60.8 mm3 to the recess wall, the rest into the bore | _cf.py | medium |

## Validation

- **Lesker's render** ([GA-0450.png](https://www.lesker.com/inline3D/GA-0450.png), 1000 x 1000, check-only): orthographic camera, 8.5862 px/mm (0.1165 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.9945, ours 0.9926. Contour error of ours: mean 0.24 px, p95 1.0 px, max 2.0 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.0188, p95 0.0571, max 0.0629 mm; 100.0 % within 0.1 mm. Envelope ours 2.032 x 82.293 x 82.319, Lesker's 2.032 x 82.321 x 82.321 mm. No Lesker vertex is more than 0.07 mm from ours (GA-0275 0.047, GA-0450 0.063).

## Joints (faces meet)

- cross -x (rotatable) to F0450XQF40 inlet adapter: GA-0450, knives rotatable / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross -y (rotatable) to F0450XQF63 gate adapter: GA-0450, knives rotatable / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross +y (fixed) to VPZL-450 viewport: GA-0450, knives fixed / VPZL-450, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross +z (fixed) to RF450X275 reducer: GA-0450, knives fixed / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross -z (rotatable) to stage flange (drawn by the heater task; Lesker fixed DN63 assumed): GA-0450, knives rotatable / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.
- cross +x (fixed) to exhaust group (drawn by the growth model; Lesker fixed DN63 assumed): GA-0450, knives fixed / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.

## What the evidence pins down

- free OD, ID, thickness
- installed shape (computed from the knives and the copper volume)

## Still guessed

- how the real copper flows (the model moves it to the wall first, then into the bore)

## Hand-offs for integration

- each joint should name its knives: gasket kinds ('fixed', 'fixed'), ('rotatable', 'fixed') or ('fixed', 'VPZL-450'); the growth model builds all gaskets for fixed/fixed knives (18.7 mm3 overlap at the viewport until then)

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
