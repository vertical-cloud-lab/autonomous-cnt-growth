"""Run VGGT-1B on CPU (fp32) on a list of frames; save cameras, depth, point maps.
usage: run_vggt.py NAME MODE idx1,idx2,...   MODE in {full, masked}
masked: background (outside the whole-unit mask) set to white (README: mask unwanted pixels with 0 or 1)."""
import sys, os, time, json, resource
import numpy as np, cv2, torch
torch.set_num_threads(4)
from vggt.models.vggt import VGGT
from vggt.utils.load_fn import load_and_preprocess_images
from vggt.utils.pose_enc import pose_encoding_to_extri_intri
from vggt.utils.geometry import unproject_depth_map_to_point_map

name, mode, idxs = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]
point_head = '--nopoint' not in sys.argv
out = f'/tmp/vggt/runs/{name}'; os.makedirs(out + '/in', exist_ok=True)
paths = []
for i in idxs:
    im = cv2.imread(f'/tmp/sfm/frames6/f_{i:04d}.jpg')
    if mode == 'masked':
        m = cv2.imread(f'/tmp/sfm/colmap/masks/k_{i:04d}.jpg.png', 0)
        assert m is not None, i
        im[m == 0] = 255
    elif mode == 'flip':
        m = cv2.imread(f'/tmp/vggt/flip/masks/f_{i:04d}_lab.png', 0) > 0
        m = cv2.dilate(m.astype(np.uint8), np.ones((11, 11), np.uint8))
        im[m == 0] = 255
    p = f'{out}/in/k_{i:04d}.png'; cv2.imwrite(p, im); paths.append(p)
t0 = time.time()
model = VGGT.from_pretrained('/tmp/vggt/hf/VGGT-1B').eval()
t_load = time.time() - t0
images = load_and_preprocess_images(paths)  # S,3,H,W
print('images', tuple(images.shape), 'load %.1f s' % t_load, flush=True)
t1 = time.time()
with torch.inference_mode():
    imgs = images[None]
    tok, ps_idx = model.aggregator(imgs)
    t_agg = time.time() - t1
    pose_enc = model.camera_head(tok)[-1]
    extr, intr = pose_encoding_to_extri_intri(pose_enc, imgs.shape[-2:])
    depth, depth_conf = model.depth_head(tok, imgs, ps_idx)
    t_depth = time.time() - t1
    if point_head:
        wp, wp_conf = model.point_head(tok, imgs, ps_idx)
t_inf = time.time() - t1
extr = extr[0].numpy(); intr = intr[0].numpy(); depth = depth[0].numpy(); depth_conf = depth_conf[0].numpy()
pts = unproject_depth_map_to_point_map(depth, extr, intr)
res = dict(idx=np.array(idxs), t=97 + np.array(idxs) / 6.0, images=(images.numpy() * 255).astype(np.uint8),
           extrinsic=extr, intrinsic=intr, depth=depth[..., 0], depth_conf=depth_conf, points=pts.astype(np.float32),
           pose_enc=pose_enc[0].numpy())
if point_head:
    res['world_points'] = wp[0].numpy().astype(np.float32); res['world_points_conf'] = wp_conf[0].numpy()
np.savez_compressed(f'{out}/pred.npz', **res)
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024
H, W = images.shape[-2:]
fx = intr[:, 0, 0] * 1920 / W; fy = intr[:, 1, 1] * 1080 / H
info = dict(name=name, mode=mode, n=len(idxs), idx=idxs, t=[round(97 + i / 6, 3) for i in idxs], in_hw=[int(H), int(W)],
            t_load_s=round(t_load, 1), t_aggregator_s=round(t_agg, 1), t_cam_depth_s=round(t_depth, 1), t_total_inference_s=round(t_inf, 1),
            peak_rss_GB=round(peak, 2), fx_1920=fx.round(1).tolist(), fy_1080=fy.round(1).tolist(), threads=torch.get_num_threads())
json.dump(info, open(f'{out}/info.json', 'w'), indent=1)
print(json.dumps(info))
