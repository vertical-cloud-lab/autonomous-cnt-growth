# Fitting scripts and data for the GSO-100 reconstruction

The code that calibrated the reference photos and fitted the dimensions recorded in `../part.yaml` and
`../RECONSTRUCTION.md`. The photos are third-party listing images and are not committed:
`data/sources_index.json` lists every one with its URL, the page it came from and its SHA-256, and the
view ids (i01 to i52) used throughout.

To rerun, fetch the photos into `/tmp/recon/src/img/<id>.<ext>`, copy `data/*.json` into
`/tmp/recon/views/`, make `/tmp/recon/work/`, and use Python 3.12 with CadQuery 2.8, OpenCV 5.1, NumPy,
SciPy (and PyTorch with SAM 2.1 for `iou.py`, LightGlue for `lgcheck.py`):

| Step | Script | Output |
|---|---|---|
| hand-picked corners, sub-pixel edge corners | `gridfull.py`, `gridcrop.py`, `runview.py`, `fitview.py`, `meas.py`, `rectface.py` | `data/rough_obs.json`, `data/<view>_obs.json`, `data/<view>.json` |
| camera per view: keypoint init, then model-edge chamfer fit | `camfit.py`, `chamfer.py`, `fitall.py` (masks: `tapemask.py`) | `data/cams.json` (`FIT_K1=1 CAMS_OUT=... ` for `data/cams_k1.json`) |
| dimensions per view, combined across views | `dimfit.py`, `results.py` | `data/perview_dims.json`, `data/combined_dims.json` |
| focal-length uncertainty | `fsd.py` | `data/intrinsics_sd.json` |
| silhouette IoU (SAM 2.1) | `export_tris.py`, `iou.py` | `data/iou.json` |
| independent corner reprojection error | `autocorners.py` | `data/reproj_auto.json` |
| feature-match check of the cameras | `lgcheck.py` | `data/lightglue.json` |
| side-by-side renders at each camera (kept in /tmp) | `export_tris_col.py`, `sidebyside.py` | not committed (they contain the photos) |
| our renders and turntable | `render_sheet.py` | `../out/views.png`, `../out/turntable.gif` |
| labeled mesh for the depth checks (top face, load seat, counterbore floor, set screws) | `export_tris_lab.py` | `/tmp/recon/da2/mesh_lab.npz` |
| hidden depths by edge alignment at each camera | `depthscan.py` | `data/depthscan.json` |
| hidden depths from Depth Anything V2 (Small, Large; 518 and 1036 px) | `da2_depth.py` | `data/da2_small.json`, `data/da2_large.json` |
| summary of both depth checks | `depth_summary.py` | `data/depth_checks.json` |
| counterbore floor by its shadow line (darkest wall-floor arc below the seam) | `darkscan.py` | `data/darkscan.json` |
| SAM 2.1 masks for VGGT, then VGGT-1B per unit vs the fitted cameras | `sammask.py`, `vggt_check.py` | `data/vggt.json` |
| Box proportions (W/L, H/L) from VGGT's point maps alone | `vggt_box.py` | `data/vggt_box.json` |
| GSO-1K listing photo (i53): point-feature camera, edge refinement, IoU, dimension fits (not used) | `fit_i53.py`, `iou_i53.py`, `dimfit_i53.py`, `dimfit_i53b.py` | `data/i53_gso1k.json` |
| zoom and intensity profiles through the counterbore with predicted edges (kept in /tmp) | `cbzoom.py`, `cbprofile.py` | not committed (they contain the photos) |
| summary figure of the fits and the depth checks (our numbers only) | `fit_figure.py` | `../out/fit_summary.png` |

Units: inches in the dimension files, millimeters and pixels in the camera files. The model frame is the
one in `../part.yaml`. These are working scripts from one run, kept for provenance; paths point at
`/tmp/recon`.
