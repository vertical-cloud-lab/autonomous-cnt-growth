"""Object-centric VGGT on masked, cropped frames. python vggt_object.py outdir frame1.jpg ... (masks in ../masks/<name>_mask.png)
Each frame: background whitened with its SAM 2 mask, cropped square around the mask (margin 8 %), resized to 518.
Saves outdir/vggt.npz (points per view, conf, masks, extrinsics, intrinsics, crop boxes)."""
import sys, os, time, json, numpy as np, cv2, torch
from vggt.models.vggt import VGGT
from vggt.utils.pose_enc import pose_encoding_to_extri_intri
torch.set_grad_enabled(False); torch.set_num_threads(4)
out = sys.argv[1]; frames = sys.argv[2:]; os.makedirs(out, exist_ok=True)
S = 518
imgs, masks, boxes = [], [], []
for f in frames:
    n = os.path.basename(f)[:-4]
    im = cv2.imread(f); m = cv2.imread(os.path.join(os.path.dirname(os.path.dirname(f)), 'masks', n + '_mask.png'), 0) > 127
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    c = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); half = max(x1 - x0, y1 - y0) / 2 * 1.08
    bx = [c[0] - half, c[1] - half, c[0] + half, c[1] + half]
    wim = im.copy(); wim[~m] = 255
    M = np.array([[S / (2 * half), 0, -bx[0] * S / (2 * half)], [0, S / (2 * half), -bx[1] * S / (2 * half)]])
    crop = cv2.warpAffine(wim, M, (S, S), flags=cv2.INTER_AREA, borderValue=(255, 255, 255))
    mc = cv2.warpAffine(m.astype(np.uint8), M, (S, S), flags=cv2.INTER_NEAREST) > 0
    cv2.imwrite(f'{out}/{n}_crop.png', crop)
    imgs.append(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0); masks.append(mc); boxes.append(bx)
x = torch.from_numpy(np.stack(imgs)).permute(0, 3, 1, 2)[None]
t0 = time.time()
model = VGGT(); model.load_state_dict(torch.load("/tmp/tools/vggt/model.pt", map_location="cpu", mmap=True, weights_only=True)); model.eval()
print('loaded %.1fs' % (time.time() - t0)); t0 = time.time()
pred = model(x)
print('forward %.1fs for %d views' % (time.time() - t0, len(frames)))
extr, intr = pose_encoding_to_extri_intri(pred["pose_enc"], x.shape[-2:])
np.savez_compressed(f'{out}/vggt.npz', world_points=pred['world_points'][0].numpy(), world_points_conf=pred['world_points_conf'][0].numpy(),
                    depth=pred['depth'][0, ..., 0].numpy(), depth_conf=pred['depth_conf'][0].numpy(), extrinsic=extr[0].numpy(), intrinsic=intr[0].numpy(),
                    masks=np.stack(masks), boxes=np.array(boxes), frames=np.array([os.path.basename(f) for f in frames]))
print('saved', f'{out}/vggt.npz')
