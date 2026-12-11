"""SfM with pycolmap: ALIKED features + LightGlue matching (fallback SIFT), one shared camera, incremental mapping.
python run_sfm.py <workdir> [ALIKED|SIFT] [camera_model]"""
import sys, time, shutil
from pathlib import Path
import pycolmap
wd = Path(sys.argv[1]); feat = sys.argv[2] if len(sys.argv) > 2 else "ALIKED"; cam_model = sys.argv[3] if len(sys.argv) > 3 else "SIMPLE_RADIAL"
img = wd / "images"; db = wd / f"db_{feat}.db"; out = wd / f"sparse_{feat}"
if db.exists(): db.unlink()
if out.exists(): shutil.rmtree(out)
out.mkdir(parents=True)
t = time.time()
eo = pycolmap.FeatureExtractionOptions(); mo = pycolmap.FeatureMatchingOptions()
if feat == "ALIKED":
    eo.type = pycolmap.FeatureExtractorType.ALIKED_N16ROT; mo.type = pycolmap.FeatureMatcherType.ALIKED_LIGHTGLUE
else:
    eo.sift.max_num_features = 16000
eo.max_image_size = 1600; eo.num_threads = 4; mo.num_threads = 4
ro = pycolmap.ImageReaderOptions(); ro.camera_model = cam_model
pycolmap.extract_features(db, img, camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro, extraction_options=eo, device=pycolmap.Device.cpu)
print(f"extract {time.time()-t:.0f}s", flush=True)
pycolmap.match_exhaustive(db, matching_options=mo, device=pycolmap.Device.cpu)
print(f"match {time.time()-t:.0f}s", flush=True)
opts = pycolmap.IncrementalPipelineOptions(); opts.num_threads = 4
recs = pycolmap.incremental_mapping(db, img, out, options=opts)
print(f"map {time.time()-t:.0f}s; models: {len(recs)}", flush=True)
for k, r in recs.items():
    print(k, r.summary())
    for cid, c in r.cameras.items(): print("camera", cid, c.model, c.width, c.height, [round(p, 5) for p in c.params])
