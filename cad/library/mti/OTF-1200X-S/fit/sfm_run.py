import sys, time, pycolmap, pathlib
root, sub, overlap = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
img = root / 'images' / sub
db = root / f'{sub}.db'; out = root / f'sparse_{sub}'
out.mkdir(exist_ok=True)
if db.exists(): db.unlink()
ro = pycolmap.ImageReaderOptions(); ro.camera_model = 'SIMPLE_RADIAL'
eo = pycolmap.FeatureExtractionOptions(); eo.max_image_size = 1920; eo.num_threads = 4; eo.sift.max_num_features = 8192
t = time.time()
pycolmap.extract_features(db, img, camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro, extraction_options=eo)
print('extract', round(time.time() - t), 's', flush=True)
po = pycolmap.SequentialPairingOptions(); po.overlap = overlap; po.quadratic_overlap = True
t = time.time()
pycolmap.match_sequential(db, pairing_options=po)
print('match', round(time.time() - t), 's', flush=True)
mo = pycolmap.IncrementalPipelineOptions(); mo.num_threads = 4
t = time.time()
recs = pycolmap.incremental_mapping(db, img, out, options=mo)
print('map', round(time.time() - t), 's', flush=True)
for k, r in recs.items():
    print(k, r.summary())
    for cid, c in r.cameras.items():
        print('camera', cid, c.model, c.width, c.height, [round(v, 4) for v in c.params])
