"""pycolmap SfM on the 32 spin views, features restricted to (dilated) part masks.
One shared SIMPLE_RADIAL camera, principal point fixed at the image center.
Usage: python sfm.py <pn_dir> <run_name> <mask_dir|rough> [--peak 0.004] [--dsp] [--threads 1]
       [--init-angle 16] [--max-features 8192] [--dilate 10] [--focal-factor 1.2]"""
import sys, os, json, argparse, shutil, glob
import numpy as np, cv2, pycolmap

ap = argparse.ArgumentParser()
ap.add_argument('pn_dir'); ap.add_argument('run'); ap.add_argument('mask_src')
ap.add_argument('--peak', type=float, default=0.004); ap.add_argument('--dsp', action='store_true')
ap.add_argument('--affine', action='store_true')
ap.add_argument('--threads', type=int, default=1); ap.add_argument('--init-angle', type=float, default=16.0)
ap.add_argument('--max-features', type=int, default=8192); ap.add_argument('--dilate', type=int, default=10)
ap.add_argument('--focal-factor', type=float, default=1.2)
ap.add_argument('--ratio', type=float, default=0.8)
a = ap.parse_args()
d = a.pn_dir
run = os.path.join(d, 'sfm', a.run)
shutil.rmtree(run, ignore_errors=True)
imd, mkd, outd = [os.path.join(run, s) for s in ('images', 'masks', 'sparse')]
for p in (imd, mkd, outd): os.makedirs(p)
views = sorted(glob.glob(os.path.join(d, 'views', 'v*.png')))
BG = np.array([255, 253, 255], np.float32)
overlay = cv2.imread(os.path.join(d, 'overlay_mask.png'), 0) > 0
for f in views:
    n = os.path.basename(f)
    os.symlink(os.path.abspath(f), os.path.join(imd, n))
    if a.mask_src == 'rough':
        im = cv2.imread(f).astype(np.float32)
        m = ((np.abs(im - BG).max(2) > 20) & ~overlay).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    else:
        m = (cv2.imread(os.path.join(a.mask_src, n), 0) > 0).astype(np.uint8)
    if a.dilate: m = cv2.dilate(m, np.ones((2 * a.dilate + 1, 2 * a.dilate + 1), np.uint8))
    m[overlay] = 0
    cv2.imwrite(os.path.join(mkd, n + '.png'), m * 255)
db = os.path.join(run, 'database.db')
ro = pycolmap.ImageReaderOptions(); ro.camera_model = 'SIMPLE_RADIAL'; ro.mask_path = mkd
ro.default_focal_length_factor = a.focal_factor
eo = pycolmap.FeatureExtractionOptions(); eo.num_threads = a.threads; eo.use_gpu = False
eo.sift.peak_threshold = a.peak; eo.sift.max_num_features = a.max_features
eo.sift.domain_size_pooling = a.dsp; eo.sift.estimate_affine_shape = a.affine
pycolmap.extract_features(db, imd, camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro, extraction_options=eo,
                          device=pycolmap.Device.cpu)
mo = pycolmap.FeatureMatchingOptions(); mo.num_threads = a.threads; mo.use_gpu = False
mo.sift.max_ratio = a.ratio
mo.guided_matching = True
pycolmap.match_exhaustive(db, matching_options=mo, device=pycolmap.Device.cpu)
po = pycolmap.IncrementalPipelineOptions()
po.num_threads = a.threads
po.ba_refine_focal_length = True; po.ba_refine_principal_point = False; po.ba_refine_extra_params = True
po.multiple_models = True; po.min_model_size = 5
po.mapper.init_min_tri_angle = a.init_angle
recs = pycolmap.incremental_mapping(db, imd, outd, options=po)
summ = {'run': a.run, 'args': vars(a), 'models': []}
with pycolmap.Database.open(db) as dbh:
    nkp = [dbh.num_keypoints_for_image(i.image_id) for i in dbh.read_all_images()]
summ['keypoints_per_image'] = {'min': int(min(nkp)), 'median': float(np.median(nkp)), 'max': int(max(nkp))}
for k, r in sorted(recs.items(), key=lambda kv: -kv[1].num_reg_images()):
    cam = list(r.cameras.values())[0]
    summ['models'].append({'id': int(k), 'registered': r.num_reg_images(), 'points': r.num_points3D(),
                           'mean_reproj_px': r.compute_mean_reprojection_error(),
                           'mean_track_length': r.compute_mean_track_length(),
                           'camera': cam.model.name, 'params': [float(x) for x in cam.params],
                           'images': sorted(r.images[i].name for i in r.reg_image_ids())})
json.dump(summ, open(os.path.join(run, 'summary.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in summ.items() if k != 'models'}))
for m in summ['models']:
    print('model', m['id'], 'reg', m['registered'], 'pts', m['points'], 'reproj %.3f' % m['mean_reproj_px'],
          'track %.2f' % m['mean_track_length'], 'f,cx,cy,k1', [round(x, 4) for x in m['params']])
    print('  images', ' '.join(x[1:3] for x in m['images']))
