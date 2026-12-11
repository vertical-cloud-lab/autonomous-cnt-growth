"""ALIKED + LightGlue features on masked keyframes, time-windowed pairs, pycolmap verification + incremental mapping.
usage: lg_sfm.py OUT t0 t1 window maxkp"""
import sys, os, json, time, shutil, numpy as np, cv2, torch, pycolmap
torch.set_num_threads(4)
from lightglue import ALIKED, LightGlue
from lightglue.utils import numpy_image_to_torch, rbd
out, t0, t1, win, maxkp = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
os.makedirs(out, exist_ok=True); dbp = f'{out}/database.db'
shutil.copy('/tmp/sfm/colmap/database.db', dbp)
db = pycolmap.Database.open(dbp)
for fn in ('clear_keypoints', 'clear_descriptors', 'clear_matches', 'clear_two_view_geometries'): getattr(db, fn)()
ims = {im.name: im.image_id for im in db.read_all_images()}
names = sorted(n for n in ims if t0 <= 97 + int(n[2:6]) / 6 <= t1)
cam = db.read_camera(1); print('camera before', cam.model, cam.params)
cam.params = np.array([890.0, 960.0, 540.0, -0.007]); cam.has_prior_focal_length = True; db.update_camera(cam)
ext = ALIKED(max_num_keypoints=maxkp, detection_threshold=0.01).eval()
lg = LightGlue(features='aliked').eval()
sc = 1.5; feats = {}; T = time.time()
for n in names:
    i = int(n[2:6]); im = cv2.imread(f'/tmp/sfm/frames6/f_{i:04d}.jpg')
    m = cv2.imread(f'/tmp/sfm/colmap/masks/{n}.png', 0) > 0
    im[~m] = 255
    sm = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA)
    me = cv2.erode(m.astype(np.uint8), np.ones((17, 17), np.uint8)) > 0
    with torch.inference_mode():
        f = ext.extract(numpy_image_to_torch(cv2.cvtColor(sm, cv2.COLOR_BGR2RGB)))
    kp = f['keypoints'][0].numpy(); full = (kp + 0.5) * sc
    hsv = cv2.cvtColor(cv2.imread(f"/tmp/sfm/frames6/f_{i:04d}.jpg"), cv2.COLOR_BGR2HSV)
    red = (((hsv[..., 0] <= 10) | (hsv[..., 0] >= 165)) & (hsv[..., 1] > 90) & (hsv[..., 2] > 50)).astype(np.uint8)
    red = cv2.dilate(red, np.ones((31, 31), np.uint8)) > 0
    me = me & ~red
    keep = me[np.clip(full[:, 1].astype(int), 0, 1079), np.clip(full[:, 0].astype(int), 0, 1919)]
    f = {k: (v[:, keep] if (v.ndim >= 2 and v.shape[1] == len(keep)) else v) for k, v in f.items()}
    feats[n] = f
    db.write_keypoints(ims[n], full[keep].astype(np.float32))
print('features', len(names), 'imgs', round(time.time() - T, 1), 's; median kp', int(np.median([feats[n]['keypoints'].shape[1] for n in names])), flush=True)
pairs = [(names[a], names[b]) for a in range(len(names)) for b in range(a + 1, min(len(names), a + 1 + win))]
T = time.time(); nm = []
for a, b in pairs:
    with torch.inference_mode():
        r = rbd(lg({'image0': feats[a], 'image1': feats[b]}))
    mt = r['matches'].numpy().astype(np.uint32)
    db.write_matches(ims[a], ims[b], mt); nm.append(len(mt))
print('matched', len(pairs), 'pairs', round(time.time() - T, 1), 's; median matches', int(np.median(nm)), flush=True)
db.close()
with open(f'{out}/pairs.txt', 'w') as fh:
    for a, b in pairs: fh.write(f'{a} {b}\n')
T = time.time()
pycolmap.verify_matches(dbp, f'{out}/pairs.txt', pycolmap.TwoViewGeometryOptions())
db = pycolmap.Database.open(dbp); print('verified pairs', db.num_verified_image_pairs(), round(time.time() - T, 1), 's', flush=True); db.close()
opt = pycolmap.IncrementalPipelineOptions(); opt.image_names = names; opt.num_threads = 4; opt.min_num_matches = 15
opt.ba_refine_focal_length = True; opt.ba_refine_extra_params = True; opt.ba_refine_principal_point = False; opt.multiple_models = True
os.makedirs(f'{out}/sparse', exist_ok=True); T = time.time()
recs = pycolmap.incremental_mapping(dbp, '/tmp/sfm/colmap/images', f'{out}/sparse', opt)
print('mapping', round(time.time() - T, 1), 's')
for k, r in recs.items():
    ts = sorted(round(97 + int(im.name[2:6]) / 6, 1) for im in r.images.values())
    print('model', k, 'imgs', r.num_reg_images(), 'pts', r.num_points3D(), 'cam', [c.params.round(4).tolist() for c in r.cameras.values()], 'reproj %.3f' % r.compute_mean_reprojection_error())
    print('   t:', ts)
