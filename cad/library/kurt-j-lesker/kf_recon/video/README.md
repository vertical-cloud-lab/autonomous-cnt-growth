# KF clamp turntable clips: cameras, silhouettes, mesh scoring

The photographic check for the Lesker KF clamp rebuilds (reconstruction 12, run in `/tmp/kfwork/video/`). Frames,
masks, clips, feature points and Lesker-derived files stayed in /tmp and are not committed; this folder keeps the
scripts, the fitted cameras (`<pn>/cameras.json`: intrinsics, both pose sets, per-view scores) and the scores of
our reconstruction (`<pn>/score_ours.json`) and of Lesker's mesh (`<pn>/score_lesker.json`).

## Inputs
| pn | clip | used stream | size, fps, length |
|---|---|---|---|
| QF25-100-C | youtube yZifIk3e-po (John Morris Group) | 4K VP9 (itag 313, 4.9 Mbit/s), area-downscaled to 1920x1080 | 24 fps, 17.29 s, 416 frames |
| QF16-075-C | youtube 2Os3C5cARsw | same | 24 fps, 17.33 s, 416 frames |

Downloaded through the lab's blocked-site route (blocked-site-search skill); nothing is committed. The 1080p VP9
stream (itag 248, 0.8 Mbit/s) was also fetched; the 4K stream was used because it is the same footage with
about 6x the bitrate (same geometry after downscaling). The tunnel was stopped afterwards.

**The clips are not continuous video.** Each is a 32-photo product spin (11.25 deg per photo) with every photo
held 2 or 3 video frames (160 stills) and the loop played 5 times. So there are exactly 32 distinct views
per part, one full turn. Each view `views/vNN.png` is the mean of the 12-13 video frames that show that photo
(it lowers compression noise; per-pixel spread 0.11-0.14 gray levels). Laplacian variance 241-261 for every
view, so no sharpness filtering was needed. `views.json` lists, per view, the first-run timestamp (s),
all five occurrence timestamps and the video frame indices. Static overlays (logo, captions, badges) are found
as pixels that never change over the 32 views (`overlay_mask.png`) and are excluded everywhere.

## Silhouettes (SAM 2.1, transformers)
`scripts/segment_sam2.py`: rough color mask (not backdrop BGR 255,253,255, not overlay) gives a box and
4 interior points; SAM runs on a square crop around the part; rough-mask blobs SAM left out get extra positive
points (up to 2 rounds); then union with touching rough blobs and fill of small or non-backdrop-colored holes.
- QF25-100-C: `facebook/sam2.1-hiera-large` (`masks/` = `masks2_large/`). Small missed the wing nut (v10-v12)
  and part of the hinge lobe (v04); large fixes both. Weak spots: v08 lower right and v05-v07 bottom edge
  (bright, out-of-focus metal against white; edge jagged by a few px).
- QF16-075-C: `facebook/sam2.1-hiera-small` without negative points (`masks/` = `masks2_small_noneg/`).
  The large run with negative points cut into the brightly lit top face in about 15 views (a negative point
  landed on the white top face), so it was rejected. Weak spots: a few small islands inside the bore (v16, v26).
- Depth of field is shallow (near side of the part is blurred) and the part is lit to near-white, so silhouette
  edges carry a few px of uncertainty everywhere; checked by eye on contact sheets of all 64 masks.

## Cameras
### Independent: SuperPoint + LightGlue + COLMAP (`scripts/sfm_lightglue.py`, `score_independent.py`)
SuperPoint keypoints (up to 4096 per view at 1600 px, kept inside the masks dilated 10 px, so the overlay text and
logos never match), LightGlue matches between each view and its 4 neighbors on both sides of the loop (128 pairs, wrap
included), geometric verification and incremental mapping with bundle adjustment in pycolmap 4.2.1: one SIMPLE_RADIAL
camera, principal point fixed at (960, 540), k1 fixed at 0 (`--fix-k1`; free k1 fragmented QF25), initial pair at
least 4 deg apart, 15 inliers minimum. No CAD enters the cameras. Results (`<pn>/sfm_summary.json`):

- QF16-075-C: 32/32 registered, 2618 points, 1.38 px, f = 4492 px; loop 360.0 deg (24 steps of 8.89 deg, 8 of 18.32 deg). Ours: IoU 0.9444 (min 0.9268), contour 5.02 px (0.524 mm), points 0.66 / 2.126 mm; Lesker's mesh: IoU 0.948 (min 0.9321), contour 4.8 px (0.497 mm), points 0.64 / 2.105 mm.
- QF25-100-C: 32/32 registered, 3185 points, 1.39 px, f = 4767 px; loop 360.2 deg (24 steps of 8.9 deg, 8 of 18.31 deg). Ours: IoU 0.9232 (min 0.7773), contour 6.51 px (0.651 mm), points 0.537 / 1.903 mm; Lesker's mesh: IoU 0.8438 (min 0.6344), contour 12.78 px (1.257 mm), points 0.71 / 4.418 mm.

The loop closes on both clips, but the steps are not equal: as if the spin had 40 positions 9 deg apart and the clip
shows 32. `score_independent.py` places each mesh by one similarity transform of the whole SfM scene (7 numbers):
started from the silhouette fallback's camera centers, scaled by the focal-length ratio (without that the QF16 start
is 28 % too large and ICP on the sparse points does not recover), then Nelder-Mead on the mean IoU of 16 views at
half resolution. Intrinsics and relative poses are left as SfM found them. Scores per view and per reference view:
`<pn>/independent_ours.json`, `<pn>/independent_lesker.json`. The fallback's cameras differ from these by a median
2.7 deg (QF16) and 2.9 deg (QF25) in orientation, max 5.2 and 5.6 deg.

### Clamp opening from the photos (`scan_lip.py`, `lip_scan.json`)
The clamp is rebuilt at a series of lip radii and drawn through the independent cameras; per view, the see-through
hole is compared with the photographed hole (`MASKDIR` swaps in another mask set). QF25 (lip 15.90; Lesker's QF25 file
has only a plain bore there) reads 16.08 to 16.45 depending on the mask set; the QF16 control (lip 11.20 from Lesker's detailed CAD)
reads 10.68 to 10.76 with either set. Both clips differ from Lesker's CAD by about 0.5 mm in radius, in opposite
directions, so the test bounds the QF25 lip within its stated 0.5 mm and no model was changed.

### SfM (pycolmap 4.2.1, SIFT) - failed to span the turn
`scripts/sfm.py`: SIFT restricted to the dilated masks (overlays removed), one SIMPLE_RADIAL camera,
principal point fixed at (960, 540), exhaustive matching, incremental mapping. The polished aluminum gives few
stable features (QF25: 442-1874 keypoints per view, median 1292) and the highlights stay with the lights while
the part turns, so both clips split into short fragments:
- QF25: models of 6, 5 and 3 views (points 439/787/478, reprojection 0.75/0.57/0.39 px), f = 6556/4599/4748 px,
  k1 = -1.24/+1.17/+1.14 (unphysical; f and k1 not usable).
- QF16: models of 5, 5 and 2 views (reprojection 0.74/0.71/0.42 px), f = 4534/3672/3056 px, k1 = -1.18/+1.37/-1.63.

### Silhouette fallback (what cameras.json holds)
`scripts/fit_silhouette.py`: a turntable model fitted to all 32 masks by IoU with Lesker's mesh
(X_cam = Rc(elev, roll) Rz(sigma k step) (Ro X + to) + tc; 13 parameters including the step angle;
coarse search over object roll about the ring axis, turntable phase from the largest-area view, both spin
directions and 3 elevations; then Powell at 1/4 and 1/2 resolution on a 5000-face decimation). Then each view
gets a 6-DoF Powell refinement on IoU; the refined pose is kept only if it moved < 3 deg and < 3 mm, otherwise
the turntable pose is kept (QF25: 8 of 32 refined; QF16: 17 of 32). Large per-view moves on QF25 (up to 59 deg)
came from Lesker's QF25 mesh not matching the photographed part (below), so they were rejected rather than
letting the poses absorb model error. Both pose sets are stored (`R_turntable/t_turntable`, `R_refined/t_refined`).

| | QF25-100-C | QF16-075-C |
|---|---|---|
| f (px, 1920x1080) | 5000 | 3500 |
| f range with mean IoU within 0.005 of best (profile 2500-25000) | 3500-7000 (IoU 0.768 still at 15000) | 2500-7000 (drops to 0.83 at 10000) |
| cx, cy | 960, 540 (fixed) | 960, 540 (fixed) |
| k1 | 0 (fixed: not observable, the part spans r < 0.1 normalized) | 0 (fixed) |
| turntable step / elevation / distance | 11.23 deg / 25.3 deg / 489 mm | 11.19 deg / 35.4 deg / 359 mm |
| scale at the part | 0.098 mm/px | 0.103 mm/px |

f is weakly determined (near weak perspective: f and distance trade off), so treat f as 5000 (+2000/-1500) px
for QF25 and 3500 (+3500/-1000) px for QF16; projections of a correct mesh barely change across that range
because the distance co-varies.

### Check with image features
`scripts/triangulate.py`: the verified SIFT matches from the masked SfM databases, triangulated two-view with
these cameras (both reprojection errors < 2 px, parallax > 3 deg), merged at 0.5 mm -> `points.npy`
(Lesker frame, mm).

| | QF25-100-C | QF16-075-C |
|---|---|---|
| view pairs / points | 66 pairs, 5213 points | 80 pairs, 7125 points |
| mean two-view reprojection | 1.06 px | 0.95 px |
| points to Lesker mesh, median / p90 | 1.70 / 7.71 mm | 0.89 / 3.36 mm |

## Lesker mesh scale
- QF16-075-C file is in mm (scale 1): bore 22.3, groove bottom 32.2, outer 42.4 mm diameter, 16.0 mm thick.
  The groove (32.2) clears a KF16 flange (30 mm OD).
- QF25-100-C file is in inches: **scale 25.4 applied**. Ring section: bore 1.254 in (31.9 mm), outer 2.046 in
  (52.0 mm), thickness 0.630 in (16.0 mm, same as the QF16 file). The flange of 39.88 mm OD sits between the
  bore and the outer diameter only at 25.4; mm (clamp 74 mm wide becomes 2.9 mm) or cm (bore 12.5 mm, smaller
  than the 25.4 mm tube) are impossible. Lesker's QF25 ring has no V-groove (plain bore, simplified), so the
  closure check is bore < flange OD < outer diameter. The video alone cannot fix the scale (f-distance
  ambiguity), so the fit used 25.4 fixed. Bodies: main clamp (12634 vertices) and a cylinder
  5.1 mm dia x 30 mm (swing bolt).
- **Lesker's QF25 mesh differs from the photographed part**: its wing nut is a single half-disc wing, the
  photo shows a standard two-wing nut; the hinge-side outline also differs (overlay kept in /tmp). That caps
  the QF25 IoU; QF16 matches well.

## Lesker's own meshes scored through the stored cameras (`score_lesker_mm.json`)
| | QF25-100-C | QF16-075-C |
|---|---|---|
| IoU mean / median / min | 0.825 / 0.843 / 0.594 | 0.927 / 0.936 / 0.792 |
| contour distance mean | 14.7 px / 1.44 mm | 6.4 px / 0.66 mm |
| contour distance p95 (mean over views) | 57.4 px / 5.63 mm | 22.3 px / 2.30 mm |
| front-on v29 IoU, contour | 0.815, 13.2 px (1.29 mm) | 0.935, 4.7 px (0.48 mm) |
| oblique v01 IoU, contour | 0.875, 11.3 px (1.11 mm) | 0.955, 3.7 px (0.39 mm) |
| edge-on v06 / v05 IoU, contour | 0.633, 25.5 px (2.50 mm) | 0.837, 10.4 px (1.09 mm) |

Per-view numbers are in each `cameras.json` (`iou_lesker`, `contour_*`). Edge-on views score lowest
(thin silhouettes, so a 2-3 px edge error is a large IoU fraction); compare meshes per view, not only on the mean.

## Files
- `<pn>/cameras.json`: image size, fps, Lesker scale, intrinsics with range and focal profile, turntable
  parameters, reference views, per view: timestamps, R (world-to-camera), t, both pose sets, mask path, IoU and
  contour error of Lesker's mesh, plus the SfM attempt and point summaries.
- `<pn>/points.npy` (N x 3, Lesker frame, mm), `<pn>/masks/vNN.png`, `<pn>/views/vNN.png` (in /tmp only).
- `score_mesh.py`: `python score_mesh.py --pn QF25-100-C --mesh ours.stl [--T T.npy] [--pose chosen|turntable|refined] [--out x.json]`.
  Mesh in Lesker's frame, mm. Reproduces the table above on `<pn>/lesker_mm.stl` (Lesker's mesh in mm, /tmp only).

## Reproduce (venv `/tmp/visvenv`, OMP_NUM_THREADS=2)
```
# independent cameras (LightGlue from github.com/cvg/LightGlue, pip-installed); --focal is the start value (4400 for QF25)
python scripts/sfm_lightglue.py <pn> lg4k --k 4 --max-kp 4096 --resize 1600 --dilate 10 --focal 4300 --init-angle 4 --fix-k1 --min-inliers 15
python score_independent.py --pn <pn> --sfm <pn>/sfm/lg4k/sparse/0 --mesh <mesh in Lesker's frame, mm> --base <pn> \
    --out x.json --icp-iters 0 --sil-refine 250       # about 3 min per mesh
# silhouette fallback
python scripts/extract_frames.py <pn>; python scripts/frame_diffs.py <pn>; python scripts/find_stills.py <pn>
python scripts/build_views.py <pn> 32
python scripts/segment_sam2.py QF25-100-C large;  NONEG=1 python scripts/segment_sam2.py QF16-075-C small
cp <pn>/masks2_large|masks2_small_noneg/v??.png <pn>/masks/
python scripts/sfm.py <pn> base <pn>/masks          # QF25 used masks2_small for this run
python scripts/fit_silhouette.py <pn>              # about 11 min per clip, one core
python scripts/build_cameras.py <pn>; python scripts/triangulate.py <pn> <pn>/sfm/base/database.db
python score_mesh.py --pn <pn> --mesh <pn>/lesker_mm.stl; python scripts/merge_scores.py <pn>
```

## What went wrong / caveats
- SIFT SfM fragmented on both clips (shiny part, 32 views, lighting fixed to the camera), so the first cameras came
  from the silhouette fallback with Lesker's mesh and were not independent of Lesker's geometry; its turntable also
  assumed equal steps, which the clips do not have. SuperPoint + LightGlue registers all 32 views on both clips and
  supersedes it for scoring (above); `cameras.json`, `score_ours.json` and `score_lesker.json` keep the fallback.
- QF25 cameras are less certain than QF16 because Lesker's QF25 mesh does not match the photographed wing nut
  and hinge; its turntable fit carries that error (mean IoU 0.83).
- f is loosely constrained (ranges above); k1 is fixed at 0.
