# HBS31224200: reconstruction notes

Hex bolt, nut and washer set, stainless, 5/16-24 x 2.00 in., 25 bolts, 25 nuts, 50 washers. Reconstruction 11 of the ultra-fidelity series (2026-12-10). Model [`build.py`](build.py), record [`part.yaml`](part.yaml) (sources by id, every number with its uncertainty), shared CF geometry [`../_cf.py`](../_cf.py), family notes and method [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md), joint checks [`../CF-JOINTS.md`](../CF-JOINTS.md).

## Method

Every size is read from Lesker's model of the set (S3): head, nut and washers, the plain and threaded lengths and the hex chamfers (a vertex profile r(z) of the head and nut gives the 30 deg cone and its bearing circle). Validation as for the flanges: 3D deviation and the orthographic camera of Lesker's render.

## Key dimensions

| Dimension | Value (mm) | in. | Uncertainty | Source | Confidence |
|---|---|---|---|---|---|
| length under the head | 50.8 | 2 | +-0.01 (S3); S1 2.000 in. | S3, S1 | high |
| plain shank | 28.575 | 1.125 | +-0.02 (S3) | S3 | high |
| thread length | 22.225 | 0.875 | +-0.02 (S3) | S3 | high |
| hex head across flats x height | 12.700 x 5.156 |  | +-0.01 (S3) | S3 | high |
| nut across flats x height | 12.700 x 5.556 |  | +-0.01 (S3) | S3 | high |
| washers OD x ID x t (two per set) | 14.287 x 8.331 x 0.813 |  | +-0.01 (S3) | S3 | high |
| hex chamfers | 30 deg cone leaving a bearing circle of AF x cos 30 (11.00 head, 11.00 nut) on the head's outer face and both nut faces |  | +-0.02 on the circle, +-0.5 deg (S3 vertex profile) | S3 | high |
| thread drawn at | 7.938 | 0.312 | Lesker's model draws the threaded length at the major diameter; no helix modeled | S3 | high |
| nut clocking | 37.2 deg from the head (cosmetic, as on Lesker's model) |  | +-1 deg | S3 | high |

## Validation

- **Lesker's render** ([HBS31224200.png](https://www.lesker.com/inline3D/HBS31224200.png), 1000 x 1000, check-only): orthographic camera, 16.7136 px/mm (0.0598 mm/px), principal point at the center, no skew or distortion, fitted on Lesker's own mesh. Silhouette IoU: Lesker's mesh 0.998, ours 0.9969. Contour error of ours: mean 0.2 px, p95 1.0 px, max 2.0 px.
- **3D deviation from Lesker's mesh** (vertices to our surface after ICP): mean 0.0076, p95 0.0153, max 0.164 mm; 97.0 % within 0.1 mm. Envelope ours 14.549 x 14.665 x 55.956, Lesker's 14.550 x 14.665 x 55.959 mm. No Lesker vertex is more than 0.17 mm and no point on its surface more than 0.22 mm from ours after the chamfer fix (the hex chamfers' bearing circle is AF x cos 30, measured; the earlier model started the cone at the across-flats circle and left the 5/16-24 set unchamfered).

## Joints (faces meet)

- cross -x (rotatable) to F0450XQF40 inlet adapter: 8 x HBS31224200, grip 36.322 mm, 7.30 mm (6.9 threads) past the nut, engagement through, nut, OK: yes.
- cross -y (rotatable) to F0450XQF63 gate adapter: 8 x HBS31224200, grip 36.322 mm, 7.30 mm (6.9 threads) past the nut, engagement through, nut, OK: yes.
- cross +y (fixed) to VPZL-450 viewport: 8 x HBS31224200, grip 34.544 mm, 9.07 mm (8.6 threads) past the nut, engagement through, nut, OK: yes.
- cross +z (fixed) to RF450X275 reducer: 8 x HBS31224200, grip 34.544 mm, 9.07 mm (8.6 threads) past the nut, engagement through, nut, OK: yes.
- cross -z (rotatable) to stage flange (drawn by the heater task; Lesker fixed DN63 assumed): 8 x HBS31224200, grip 36.322 mm, 7.30 mm (6.9 threads) past the nut, engagement through, nut, OK: yes.
- cross +x (fixed) to exhaust group (drawn by the growth model; Lesker fixed DN63 assumed): 8 x HBS31224200, grip 34.544 mm, 9.07 mm (8.6 threads) past the nut, engagement through, nut, OK: yes.

## What the evidence pins down

- every size and chamfer (Lesker's model, to 0.02 mm)

## Still guessed

- thread form (not modeled)
- the bolt-end chamfer (0.4 x 45 deg assumed)

## Hand-offs for integration

- design/growth/cad/groups/cell.py: use Lesker's 0.032 in. (0.813) washers instead of F.washer_t (0.065 in. USS); with them the bolts show 9.07 mm (fixed/fixed) and 7.30 mm (through a 19.05 rotatable ring) past the nut
- grip per port from C6-0450's DATUMS notes (17.272 fixed, 19.05 rotatable)

## Render and clip

![render of our model](render.png)

Render of our CadQuery model only (whole part and quarter section), made by [`../render_cf.py`](../render_cf.py). Turntable clip (unlisted, preliminary): <https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth instrument: design progression"). Lesker's mesh and render are check-only references: never committed, rendered or published.
