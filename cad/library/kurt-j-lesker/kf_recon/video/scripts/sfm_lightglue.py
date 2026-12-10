"""SfM of a 32-view spin with SuperPoint + LightGlue matches (pycolmap 4.2 mapping), restricted to the part masks.

The SIFT run (sfm.py) fragmented on the polished clamps (models of at most 6 views). This run swaps in learned
features and matches each view with its +-1 to +-K neighbors around the turn (and across the loop closure), then
verifies the matches and maps with pycolmap. If one model spans the turn, its cameras are independent of Lesker's CAD.
Frames and masks stay in /tmp (third-party video); this script holds none.

    python sfm_lightglue.py <pn_dir> <run_name> [--k 4] [--max-kp 4096] [--resize 1600] [--dilate 10]
"""
import argparse
import glob
import json
import os
import shutil

import cv2
import numpy as np
import pycolmap
import torch
from lightglue import LightGlue, SuperPoint
from lightglue.utils import load_image

ap = argparse.ArgumentParser()
ap.add_argument("pn_dir")
ap.add_argument("run")
ap.add_argument("--k", type=int, default=4)
ap.add_argument("--max-kp", type=int, default=4096)
ap.add_argument("--resize", type=int, default=1600)
ap.add_argument("--dilate", type=int, default=10)
ap.add_argument("--focal", type=float, default=3500.0)
ap.add_argument("--init-angle", type=float, default=8.0)
ap.add_argument("--fix-k1", action="store_true", help="hold k1 at 0 (not observable: the part spans |r| < 0.1)")
ap.add_argument("--min-inliers", type=int, default=30, help="mapper abs_pose_min_num_inliers")
a = ap.parse_args()
torch.set_num_threads(os.cpu_count() or 2)
d = a.pn_dir
run = os.path.join(d, "sfm", a.run)
shutil.rmtree(run, ignore_errors=True)
imd, outd = os.path.join(run, "images"), os.path.join(run, "sparse")
os.makedirs(imd)
os.makedirs(outd)
views = sorted(glob.glob(os.path.join(d, "views", "v*.png")))
overlay = cv2.imread(os.path.join(d, "overlay_mask.png"), 0) > 0
for f in views:
    os.symlink(os.path.abspath(f), os.path.join(imd, os.path.basename(f)))

# database with the images and one shared camera (pycolmap's reader handles rigs and frames)
db_path = os.path.join(run, "database.db")
ro = pycolmap.ImageReaderOptions()
ro.camera_model = "SIMPLE_RADIAL"
ro.camera_params = f"{a.focal},960,540,0"
eo = pycolmap.FeatureExtractionOptions()
eo.num_threads = 2
eo.use_gpu = False
eo.sift.max_num_features = 16
pycolmap.extract_features(db_path, imd, camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro,
                          extraction_options=eo, device=pycolmap.Device.cpu)

ext = SuperPoint(max_num_keypoints=a.max_kp).eval()
mat = LightGlue(features="superpoint", depth_confidence=-1, width_confidence=-1).eval()
feats, kps = {}, {}
for f in views:
    n = os.path.basename(f)
    m = (cv2.imread(os.path.join(d, "masks", n), 0) > 0).astype(np.uint8)
    m = cv2.dilate(m, np.ones((2 * a.dilate + 1, 2 * a.dilate + 1), np.uint8)) > 0
    m &= ~overlay
    with torch.inference_mode():
        ft = ext.extract(load_image(f), resize=a.resize)
    k = ft["keypoints"][0].numpy()
    xi = np.clip(np.round(k[:, 0]).astype(int), 0, m.shape[1] - 1)
    yi = np.clip(np.round(k[:, 1]).astype(int), 0, m.shape[0] - 1)
    keep = torch.from_numpy(m[yi, xi])
    feats[n] = {kk: (v[:, keep] if v.ndim >= 2 and v.shape[1] == len(keep) else v) for kk, v in ft.items()}
    kps[n] = k[keep.numpy()]
    print(n, "keypoints on the part", len(kps[n]), flush=True)

names = [os.path.basename(f) for f in views]
N = len(names)
pairs = sorted({tuple(sorted((i, (i + s) % N))) for i in range(N) for s in range(1, a.k + 1)})
with pycolmap.Database.open(db_path) as db:
    ids = {im.name: im.image_id for im in db.read_all_images()}
    db.clear_keypoints()
    db.clear_descriptors()
    db.clear_matches()
    db.clear_two_view_geometries()
    for n in names:
        db.write_keypoints(ids[n], kps[n].astype(np.float32))
    nm = []
    for i, j in pairs:
        with torch.inference_mode():
            r = mat({"image0": feats[names[i]], "image1": feats[names[j]]})
        mm = r["matches"][0].numpy().astype(np.uint32)
        db.write_matches(ids[names[i]], ids[names[j]], mm)
        nm.append(len(mm))
        print(f"pair {names[i][1:3]}-{names[j][1:3]} matches {len(mm)}", flush=True)
pairs_txt = os.path.join(run, "pairs.txt")
with open(pairs_txt, "w") as fh:
    for i, j in pairs:
        fh.write(f"{names[i]} {names[j]}\n")
pycolmap.verify_matches(db_path, pairs_txt)
po = pycolmap.IncrementalPipelineOptions()
po.num_threads = 2
po.ba_refine_focal_length = True
po.ba_refine_principal_point = False
po.ba_refine_extra_params = not a.fix_k1
po.mapper.abs_pose_min_num_inliers = a.min_inliers
po.mapper.abs_pose_min_inlier_ratio = 0.1
po.multiple_models = True
po.min_model_size = 4
po.mapper.init_min_tri_angle = a.init_angle
recs = pycolmap.incremental_mapping(db_path, imd, outd, options=po)
summ = {"run": a.run, "args": vars(a), "pairs": len(pairs), "matches_per_pair": {"min": int(min(nm)),
        "median": float(np.median(nm)), "max": int(max(nm))},
        "keypoints_per_image": {"min": int(min(len(v) for v in kps.values())),
                                "median": float(np.median([len(v) for v in kps.values()]))}, "models": []}
for k, r in sorted(recs.items(), key=lambda kv: -kv[1].num_reg_images()):
    cam = list(r.cameras.values())[0]
    summ["models"].append({"id": int(k), "registered": r.num_reg_images(), "points": r.num_points3D(),
                           "mean_reproj_px": r.compute_mean_reprojection_error(),
                           "mean_track_length": r.compute_mean_track_length(), "camera": cam.model.name,
                           "params": [float(x) for x in cam.params],
                           "images": sorted(r.images[i].name for i in r.reg_image_ids())})
json.dump(summ, open(os.path.join(run, "summary.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in summ.items() if k != "models"}))
for m in summ["models"]:
    print("model", m["id"], "reg", m["registered"], "pts", m["points"], "reproj %.3f" % m["mean_reproj_px"],
          "track %.2f" % m["mean_track_length"], "f,cx,cy,k1", [round(x, 4) for x in m["params"]])
    print("  images", " ".join(x[1:3] for x in m["images"]))
