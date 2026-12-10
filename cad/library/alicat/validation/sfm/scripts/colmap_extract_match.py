import sys, os, time, pycolmap, sqlite3, numpy as np
root = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else 'exhaustive'
db = os.path.join(root, 'database.db')
if os.path.exists(db): os.remove(db)
t0 = time.time()
ro = pycolmap.ImageReaderOptions(); ro.mask_path = os.path.join(root, 'masks'); ro.camera_model = 'SIMPLE_RADIAL'
eo = pycolmap.FeatureExtractionOptions(); eo.num_threads = 3; eo.use_gpu = False
eo.sift.max_num_features = 4096; eo.sift.peak_threshold = 0.004
pycolmap.extract_features(db, os.path.join(root, 'images'), camera_mode=pycolmap.CameraMode.SINGLE,
                          reader_options=ro, extraction_options=eo, device=pycolmap.Device.cpu)
con = sqlite3.connect(db)
nk = [r[0] for r in con.execute('select rows from keypoints')]
print('extract done', round(time.time() - t0, 1), 's; images', len(nk), 'kp/img pctl 5/50/95', np.percentile(nk, [5, 50, 95]).astype(int), flush=True)
con.close()
mo = pycolmap.FeatureMatchingOptions(); mo.num_threads = 3; mo.use_gpu = False
vo = pycolmap.TwoViewGeometryOptions()
if mode == 'exhaustive':
    po = pycolmap.ExhaustivePairingOptions()
    pycolmap.match_exhaustive(db, matching_options=mo, pairing_options=po, verification_options=vo, device=pycolmap.Device.cpu)
else:
    po = pycolmap.SequentialPairingOptions(); po.overlap = 12; po.quadratic_overlap = True
    pycolmap.match_sequential(db, matching_options=mo, pairing_options=po, verification_options=vo, device=pycolmap.Device.cpu)
con = sqlite3.connect(db)
tv = [r[0] for r in con.execute('select rows from two_view_geometries where rows > 0')]
print('match done', round(time.time() - t0, 1), 's; verified pairs', len(tv), 'inliers pctl 50/90', np.percentile(tv, [50, 90]).astype(int) if tv else None)
