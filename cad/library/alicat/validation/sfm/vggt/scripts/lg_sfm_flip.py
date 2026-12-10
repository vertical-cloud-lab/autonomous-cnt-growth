"""ALIKED + LightGlue SfM on the dense 6 fps flip frames (SAM 2 masks), red logo keypoints removed, window pairs."""
import sys, os, time, numpy as np, cv2, torch, pycolmap
torch.set_num_threads(4)
from lightglue import ALIKED, LightGlue
from lightglue.utils import numpy_image_to_torch, rbd
out, win = sys.argv[1], int(sys.argv[2]); os.makedirs(out, exist_ok=True); dbp = f'{out}/database.db'
if os.path.exists(dbp): os.remove(dbp)
imgdir = '/tmp/vggt/lgflip/images'
ro = pycolmap.ImageReaderOptions(); ro.camera_model = 'SIMPLE_RADIAL'
_d = pycolmap.Database.open(dbp); _d.close()
pycolmap.import_images(dbp, imgdir, pycolmap.CameraMode.SINGLE, options=ro)
db = pycolmap.Database.open(dbp)
ims = {im.name: im.image_id for im in db.read_all_images()}; names = sorted(ims)
cams = db.read_all_cameras(); cam = cams[0]; cam.params = np.array([890.0, 960.0, 540.0, -0.007]); cam.has_prior_focal_length = True; db.update_camera(cam)
ext = ALIKED(max_num_keypoints=2048, detection_threshold=0.01).eval(); lg = LightGlue(features='aliked').eval()
feats = {}; T = time.time()
for n in names:
    i = int(n[2:6]); im0 = cv2.imread(f'{imgdir}/{n}'); im = im0.copy()
    lab = cv2.imread(f'/tmp/vggt/flip/masks/f_{i:04d}_lab.png', 0) > 0
    m = cv2.dilate(lab.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
    im[~m] = 255
    hsv = cv2.cvtColor(im0, cv2.COLOR_BGR2HSV)
    red = (((hsv[..., 0] <= 10) | (hsv[..., 0] >= 165)) & (hsv[..., 1] > 90) & (hsv[..., 2] > 50)).astype(np.uint8)
    red = cv2.dilate(red, np.ones((31, 31), np.uint8)) > 0
    me = (cv2.erode(lab.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0) & ~red
    with torch.inference_mode():
        f = ext.extract(numpy_image_to_torch(cv2.cvtColor(cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)))
    full = (f['keypoints'][0].numpy() + 0.5) * 1.5
    keep = me[np.clip(full[:, 1].astype(int), 0, 1079), np.clip(full[:, 0].astype(int), 0, 1919)]
    f = {k: (v[:, keep] if (v.ndim >= 2 and v.shape[1] == len(keep)) else v) for k, v in f.items()}
    feats[n] = f; db.write_keypoints(ims[n], full[keep].astype(np.float32))
print('features', len(names), round(time.time() - T, 1), 's; median kp', int(np.median([feats[n]['keypoints'].shape[1] for n in names])), flush=True)
pairs = [(names[a], names[b]) for a in range(len(names)) for b in range(a + 1, min(len(names), a + 1 + win))]
T = time.time(); nm = []
for a, b in pairs:
    with torch.inference_mode(): r = rbd(lg({'image0': feats[a], 'image1': feats[b]}))
    mt = r['matches'].numpy().astype(np.uint32); db.write_matches(ims[a], ims[b], mt); nm.append(len(mt))
print('matched', len(pairs), 'pairs', round(time.time() - T, 1), 's; matches per pair', nm, flush=True)
db.close()
with open(f'{out}/pairs.txt', 'w') as fh:
    for a, b in pairs: fh.write(f'{a} {b}\n')
pycolmap.verify_matches(dbp, f'{out}/pairs.txt', pycolmap.TwoViewGeometryOptions())
opt = pycolmap.IncrementalPipelineOptions(); opt.num_threads = 4; opt.min_num_matches = 15
opt.ba_refine_focal_length = True; opt.ba_refine_extra_params = True; opt.ba_refine_principal_point = False; opt.multiple_models = True
os.makedirs(f'{out}/sparse', exist_ok=True)
recs = pycolmap.incremental_mapping(dbp, imgdir, f'{out}/sparse', opt)
for k, r in recs.items():
    ts = sorted(round(97 + int(im.name[2:6]) / 6, 2) for im in r.images.values())
    print('model', k, 'imgs', r.num_reg_images(), 'pts', r.num_points3D(), 'cam', [c.params.round(4).tolist() for c in r.cameras.values()], 'reproj %.3f' % r.compute_mean_reprojection_error())
    print('   t:', ts)
