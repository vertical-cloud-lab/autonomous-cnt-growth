#!/usr/bin/env python3
"""Structure from motion on the frames of one video shot (pycolmap 4.2: SIFT, sequential matching, one shared
SIMPLE_RADIAL camera, relaxed initial triangulation angle for slider shots). Writes poses.json: the camera
(f, cx, cy, k1) and every frame's world-to-camera pose [rvec, tvec], which annotations.yaml uses for the V1 clip.

    python sfm_clip.py FRAMES_DIR OUT_DIR [step] [init_min_tri_angle_deg]

FRAMES_DIR holds PNG frames decoded from the video (third-party: keep them out of the repo), e.g. for V1
    ffmpeg -ss 187.52 -i video.mp4 -frames:v 75 FRAMES_DIR/f%05d.png   (then rename to the frame numbers)
"""
import json
import shutil
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import pycolmap

src, out = Path(sys.argv[1]), Path(sys.argv[2])
step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
tri = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
shutil.rmtree(out, ignore_errors=True); (out / "images").mkdir(parents=True)
for i, f in enumerate(sorted(src.glob("*.png"))):
    if i % step == 0:
        shutil.copy(f, out / "images" / f.name)
db = out / "db.db"; t0 = time.time()
eo = pycolmap.FeatureExtractionOptions(); eo.sift.max_num_features = 8192; eo.use_gpu = False
ro = pycolmap.ImageReaderOptions(); ro.camera_model = "SIMPLE_RADIAL"
pycolmap.extract_features(db, out / "images", camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro,
                          extraction_options=eo, device=pycolmap.Device.cpu)
mo = pycolmap.SequentialPairingOptions(); mo.overlap = 30; mo.quadratic_overlap = True
pycolmap.match_sequential(db, pairing_options=mo, device=pycolmap.Device.cpu)
opts = pycolmap.IncrementalPipelineOptions()
opts.mapper.init_min_tri_angle = tri; opts.mapper.init_max_forward_motion = 0.999; opts.mapper.init_min_num_inliers = 50
opts.mapper.filter_min_tri_angle = 0.5; opts.mapper.ba_local_min_tri_angle = 2.0; opts.triangulation.min_angle = 0.5
opts.min_num_matches = 15; opts.min_model_size = 5; opts.ba_refine_principal_point = False
recs = pycolmap.incremental_mapping(db, out / "images", out / "sparse", options=opts)
r = max(recs.values(), key=lambda m: m.num_reg_images())
cam = list(r.cameras.values())[0]
res = {"f": float(cam.params[0]), "cx": float(cam.params[1]), "cy": float(cam.params[2]), "k1": float(cam.params[3]),
       "images": r.num_reg_images(), "points": r.num_points3D(), "mean_reproj_px": float(r.compute_mean_reprojection_error()),
       "poses": {}}
for im in r.images.values():
    cfw = im.cam_from_world() if callable(im.cam_from_world) else im.cam_from_world
    rv, _ = cv2.Rodrigues(cfw.rotation.matrix())
    res["poses"][Path(im.name).stem] = [float(v) for v in rv.ravel()] + [float(v) for v in np.asarray(cfw.translation)]
json.dump(res, open(out / "poses.json", "w"))
print({k: v for k, v in res.items() if k != "poses"}, "time", round(time.time() - t0, 1), "s")
