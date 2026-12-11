# HBS25028138: reconstruction notes

1/4-28 x 1-3/8 in. hex bolt and nut set for clearance-hole 2.75 in. CF flanges, pack of 25. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Every size is read from Lesker's model of the set (S3): head, nut and washers, the plain and threaded lengths and the hex chamfers (a vertex profile r(z) of the head and nut gives the 30 deg cone and its bearing circle). Validation as for the flanges: 3D deviation and the orthographic camera of Lesker's render.

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| length under the head | 34.925 | 1.375 | +-0.01 (S3); S1 1.375 in. | S3, S1 | high |
| plain shank | 9.525 | 0.375 | +-0.02 (S3) | S3 | high |
| thread length | 25.4 | 1 | +-0.02 (S3) | S3 | high |
| hex head across flats x height | 9.525 x 3.962 |  | +-0.01 (S3) | S3 | high |
| nut across flats x height | 11.113 x 5.556 |  | +-0.01 (S3) | S3 | high |
| washers OD x ID x t (two per set) | 12.700 x 6.731 x 0.813 |  | +-0.01 (S3) | S3 | high |
| hex chamfers | 30 deg cone leaving a bearing circle of AF x cos 30 (8.25 head, 9.62 nut) on the head's outer face and both nut faces |  | +-0.02 on the circle, +-0.5 deg (S3 vertex profile) | S3 | high |
| thread drawn at | 6.35 | 0.25 | Lesker's model draws the threaded length at the major diameter; no helix modeled | S3 | high |

## Validation

- **Lesker's render** ([HBS25028138.png](https://www.lesker.com/inline3D/HBS25028138.png), 1000 x 1000, check-only): orthographic camera, 23.2995 px/mm (0.0429 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.9983, ours 0.9941. Contour error of ours: mean 0.44 px, p95 1.4 px, max 2.8 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.0103, p95 0.0229, max 0.1129 mm; 96.8 % within 0.1 mm. Envelope ours 12.696 x 12.832 x 38.887, Lesker's 12.686 x 12.789 x 38.894 mm. No Lesker vertex is more than 0.17 mm and no point on its surface more than 0.22 mm from ours after the chamfer fix (the hex chamfers' bearing circle is AF x cos 30, measured; the earlier model started the cone at the across-flats circle and left the 5/16-24 set unchamfered).

## Joints (faces meet)

- FN-0275 fixed end to F0275X000N blank: 6 x HBS25028138, grip 25.400 mm, 2.34 mm (2.6 threads) past the nut, engagement through, nut, OK: yes.
- in-situ: top VPZL-275Q through-bolted to the lid port flange (12.7): 6 x HBS25028138, grip 25.400 mm, 2.34 mm (2.6 threads) past the nut, engagement through, nut, OK: yes.

## What the evidence pins down

- every size and chamfer (Lesker's model, to 0.02 mm)

## Still guessed

- thread form (not modeled)
- the bolt-end chamfer (0.4 x 45 deg assumed)

## Hand-offs for integration

- design/in-situ: the top viewport's bolts (6 per flange) show 2.34 mm (2.6 threads) past the nut on a 25.4 grip

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
