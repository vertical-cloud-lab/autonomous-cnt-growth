# HSS25028125P-7: reconstruction notes

Stud, nut and washer set for blind tapped DN40CF: 7 silver-plated 1/4-28 x 1.25 in. socket set screws, nuts, washers. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Lesker has no 3D model of this part. Length and thread are in the part number and page; the set screw's socket and cup point follow ASME B18.3 (key depth assumed); the nut and washer are Lesker's 1/4-28 ones, measured on the HBS25028138 model.

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| length | 31.75 | 1.25 | exact (part number and S1) | S1 | high |
| thread | 1/4-28 UNF, drawn at the 6.350 major diameter |  | S1 | S1 | high |
| hex socket | 3.175 across flats x 3.175 deep |  | ASME B18.3 socket size; depth assumed | S9 | medium |
| cup point | 118 deg cup, 0.4 x 45 deg end chamfers |  | assumed | S9 | low |
| nut and washer | nut 11.113 AF x 5.556; washer 12.700 x 6.731 x 0.813 |  | +-0.01 (HBS25028138's S3) | HBS25028138 S3 | high |
| engagement in RF450X275 | 9 | 0.354 | 9.0 of the 9.525 full thread (1.42 D), 0.53 mm short of the thread's end | RF450X275 S3, cell.py | high |

## Validation

- none: Lesker has no 3D model or render of this part. The length and thread come from the part number and page; the socket and point follow ASME B18.3.

## Joints (faces meet)

- RF450X275 DN40 face (tapped) to FN-0275 rotatable end: 6 x HSS25028125P-7, grip 12.700 mm, 3.68 mm (4.1 threads) past the nut, engagement 9.00 of 9.53 thread (1.42 D), OK: yes.

## What the evidence pins down

- length and thread

## Still guessed

- socket depth and cup-point shape (no Lesker model; ASME B18.3 form)

## Hand-offs for integration

- design/growth/cad/groups/cell.py: STUD_ENGAGE 9.0 is fine (1.42 D, 0.53 mm short of the thread's end); draw the engaged part at the 5.367 tap drill, not 5.41

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
