# VZCUA38: reconstruction notes

Fully annealed copper gasket, 2-3/4 in. (DN35-DN40CF), pack of 5. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

The free gasket's OD, ID and thickness are Lesker's (model and page). The installed shape is computed, not guessed: the two knives of ../_cf.py (fixed, rotatable or viewport profiles) are pressed into the copper until the flange faces meet; the displaced copper first fills the clearance to the recess wall and the rest shrinks the bore, so the volume equals the free gasket's (copper is incompressible).

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| OD | 48.133 | 1.895 | S1, S2 1.895 in. | S1, S2 | high |
| ID | 39.192 | 1.543 | S1 and S2 both 1.543 in.; Lesker's 3D viewer model (S3) is a generic 48.0 x 37.0 x 2.0 gasket and contradicts them | S1, S2 | high |
| thickness | 2.032 | 0.08 | S1 and S2: 0.08 in. (2.0 metric); ISO 2 +-0.1 | S1, S2, S6 | high |
| installed: knife penetration each side | 0.356 |  | computed: half the thickness minus the knife tip's 0.660 below the face (0.381 against a rotatable DN40 knife ring) | S3, S5 | high |
| installed: copper left between the knife tips | 1.321 |  | computed (made-up joint, faces meet) | S3, S5 | high |
| installed: bore shrinkage (diameter) | 0.24 |  | computed from the copper balance: 49.5 mm3 displaced by the knives, 19.5 mm3 to the recess wall, the rest into the bore | _cf.py | medium |

## Validation

- **Lesker's render** ([VZCUA38.png](https://www.lesker.com/inline3D/VZCUA38.png), 1000 x 1000, check-only): orthographic camera, 14.7127 px/mm (0.068 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.9954, ours 0.8826. Contour error of ours: mean 4.05 px, p95 12.06 px, max 16.59 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.4412, p95 1.0948, max 1.0986 mm; 61.2 % within 0.1 mm. Envelope ours 2.032 x 48.118 x 48.133, Lesker's 2.000 x 48.000 x 48.000 mm. Lesker's mesh is a generic 48.0 x 37.0 x 2.0 metric gasket; the 1.1 mm at the bore is its 37.0 ID against the drawing's 39.19.

## Joints (faces meet)

- in-situ: VPZL-275Q to port flange or purge spacer (Lesker fixed DN40 assumed): VZCUA38, knives VPZL-275Q / fixed, penetration 0.356 / 0.356 mm, 1.321 mm of copper between the tips, crush 35.0 %, OK: yes.

## What the evidence pins down

- free OD, ID, thickness
- installed shape (computed from the knives and the copper volume)

## Still guessed

- how the real copper flows (the model moves it to the wall first, then into the bore)

## Hand-offs for integration

- design/in-situ/cad/model.py: JOINT_GAP 0.711 is the hand-tight gap; a made-up joint has 0 (faces meet) with the installed VZCUA38 (reconstruction(installed=True, kinds=('VPZL-275Q', 'fixed')))
- the purge spacer (design/in-situ/cad/parts/purge_spacer/build.py) still draws the old generic knife (RECESS_H 1.0, KNIFE_H 0.25, JOINT_GAP 0.55); it should use ../_cf.py's DN40CF knife

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
