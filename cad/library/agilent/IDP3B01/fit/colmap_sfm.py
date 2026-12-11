"""pycolmap SIFT SfM on masked frames, one shared camera. python colmap_sfm.py workdir"""
import sys, time, pycolmap, numpy as np
from pathlib import Path
w = Path(sys.argv[1]); img = w / 'images'; db = w / 'database.db'; out = w / 'sparse'
if db.exists(): db.unlink()
out.mkdir(exist_ok=True)
t0 = time.time()
eo = pycolmap.FeatureExtractionOptions()
try:
    eo.sift.max_num_features = 8192; eo.sift.estimate_affine_shape = False; eo.sift.domain_size_pooling = True
except Exception as e:
    print('sift opts', e)
ro = pycolmap.ImageReaderOptions(); ro.camera_model = 'SIMPLE_RADIAL'
pycolmap.extract_features(db, img, camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro, extraction_options=eo)
print('extract %.1fs' % (time.time() - t0)); t0 = time.time()
mo = pycolmap.FeatureMatchingOptions()
try:
    mo.sift.max_ratio = 0.85; mo.guided_matching = True
except Exception as e:
    print('match opts', e)
pycolmap.match_exhaustive(db, matching_options=mo)
print('match %.1fs' % (time.time() - t0)); t0 = time.time()
opts = pycolmap.IncrementalPipelineOptions()
opts.min_model_size = 3
try:
    opts.mapper.init_min_num_inliers = 50; opts.mapper.abs_pose_min_num_inliers = 20; opts.mapper.init_min_tri_angle = 8
except Exception as e:
    print('mapper opts', e)
recs = pycolmap.incremental_mapping(db, img, out, options=opts)
print('map %.1fs' % (time.time() - t0))
for k, r in recs.items():
    print('model', k, 'images', r.num_reg_images(), 'points', r.num_points3D(), 'mean reproj px %.3f' % r.compute_mean_reprojection_error(),
          'cams', {cid: (c.model.name, [round(v, 2) for v in c.params]) for cid, c in r.cameras.items()})
    print('  registered:', sorted(im.name for im in r.images.values()))
