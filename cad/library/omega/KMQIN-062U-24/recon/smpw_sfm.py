import os, glob, shutil, time, sys
import pycolmap
root = '/tmp/sfm/smpw'; db = f'{root}/db.db'; outp = f'{root}/sparse'
for p in (db,):
    if os.path.exists(p): os.remove(p)
shutil.rmtree(outp, ignore_errors=True); os.makedirs(outp)
names = sorted(os.path.basename(f) for f in glob.glob('/tmp/frames/smpw/f_*.png') if 41 <= int(os.path.basename(f)[2:5]) <= 95)
ro = pycolmap.ImageReaderOptions(); ro.camera_model = sys.argv[1] if len(sys.argv) > 1 else 'SIMPLE_RADIAL'; ro.mask_path = f'{root}/plugmasks'
eo = pycolmap.FeatureExtractionOptions(); eo.sift.max_num_features = 8192; eo.sift.peak_threshold = 0.0035; eo.num_threads = 4
eo.use_gpu = False
t = time.time()
pycolmap.extract_features(db, '/tmp/frames/smpw', image_names=names, camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro, extraction_options=eo, device=pycolmap.Device.cpu)
print('extract %.1fs' % (time.time() - t))
mo = pycolmap.FeatureMatchingOptions(); mo.use_gpu = False; mo.num_threads = 4
pycolmap.match_exhaustive(db, matching_options=mo, device=pycolmap.Device.cpu)
print('match %.1fs' % (time.time() - t))
opts = pycolmap.IncrementalPipelineOptions(); opts.ba_refine_focal_length = True; opts.ba_refine_extra_params = True; opts.ba_refine_principal_point = False
opts.min_num_matches = 12; opts.num_threads = 4
recs = pycolmap.incremental_mapping(db, '/tmp/frames/smpw', outp, options=opts)
print('map %.1fs' % (time.time() - t), {k: (r.num_reg_images(), r.num_points3D()) for k, r in recs.items()})
for k, r in recs.items():
    print(r.summary())
    for cid, cam in r.cameras.items(): print('camera', cid, cam.model, cam.width, cam.height, cam.params)
