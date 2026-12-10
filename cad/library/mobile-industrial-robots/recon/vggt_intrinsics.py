"""VGGT-1B (CPU) on 8 frames of the real ER-FLEX clip: per-frame focal length, scaled to the 1920 x 1080 frames."""
import sys, glob, json, time, torch, numpy as np
from vggt.models.vggt import VGGT
from vggt.utils.load_fn import load_and_preprocess_images
from vggt.utils.pose_enc import pose_encoding_to_extri_intri
t0 = time.time()
files = sorted(glob.glob('/tmp/an16/vg/v_*.png'))
imgs = load_and_preprocess_images(files, mode="crop")
print('input', tuple(imgs.shape))
model = VGGT(); model.load_state_dict(torch.load("/tmp/tools/vggt/model.pt", map_location="cpu", mmap=True, weights_only=True)); model.eval()
torch.set_num_threads(4)
with torch.no_grad():
    agg, ps_idx = model.aggregator(imgs[None])
    pose = model.camera_head(agg)[-1]
extr, intr = pose_encoding_to_extri_intri(pose, imgs.shape[-2:])
K = intr[0].numpy(); s = 1920.0 / imgs.shape[-1]
f = [(float(k[0, 0] * s), float(k[1, 1] * s)) for k in K]
for fn, ff in zip(files, f): print(fn.split('/')[-1], 'fx %.0f fy %.0f' % ff)
fx = np.array([a for a, b in f]); print('median fx %.0f (range %.0f to %.0f), time %.0f s' % (np.median(fx), fx.min(), fx.max(), time.time() - t0))
json.dump({'frames_s': [float(x.split('_')[-1][:-4]) for x in files], 'f_px_1920': f, 'median_fx': float(np.median(fx)), 'input_hw': list(imgs.shape[-2:])}, open('/tmp/an16/val/vggt_intrinsics.json', 'w'), indent=1)
