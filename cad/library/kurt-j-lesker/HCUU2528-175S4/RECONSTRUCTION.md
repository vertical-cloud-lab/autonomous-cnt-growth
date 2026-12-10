# HCUU2528-175S4: reconstruction notes

Socket set screw (stud), stainless, 1/4-28 UNF x 1-3/4 in., sold singly. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Lesker has no 3D model of this part. Length and thread are in the part number and page; the set screw's socket and cup point follow ASME B18.3 (key depth assumed); the nut and washer are Lesker's 1/4-28 ones, measured on the HBS25028138 model.

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| length | 44.45 | 1.75 | exact (part number and S1) | S1 | high |
| thread | 1/4-28 UNF, drawn at the 6.350 major diameter |  | S1 | S1 | high |
| hex socket | 3.175 across flats x 3.175 deep |  | ASME B18.3 socket size; depth assumed | S9 | medium |
| cup point | 118 deg cup, 0.4 x 45 deg end chamfers |  | assumed | S9 | low |

## Validation

- none: Lesker has no 3D model or render of this part. The length and thread come from the part number and page; the socket and point follow ASME B18.3.

## Joints (faces meet)

- in-situ: HCUU2528-175S4 studs in the purge spacer, 22.0 engaged, nut behind a 12.7 port flange: 6 x HCUU2528-175S4, grip 12.700 mm, 4.19 mm (4.6 threads) past the nut, engagement 22.00 of 22.50 thread (3.46 D), OK: yes.

## What the evidence pins down

- length and thread

## Still guessed

- socket depth and cup-point shape (no Lesker model; ASME B18.3 form)

## Hand-offs for integration

- design/in-situ: 22.0 of the purge spacer's 22.5 mm thread engaged; 4.19 mm (4.6 threads) past the nut behind a 12.7 port flange

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
