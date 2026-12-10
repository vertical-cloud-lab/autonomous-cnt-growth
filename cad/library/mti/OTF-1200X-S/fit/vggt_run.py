import sys, time, glob, numpy as np, torch
torch.set_num_threads(4)
from vggt.models.vggt import VGGT
from vggt.utils.load_fn import load_and_preprocess_images
from vggt.utils.pose_enc import pose_encoding_to_extri_intri
indir, out = sys.argv[1], sys.argv[2]
names = sorted(glob.glob(indir + '/*.jpg'))
t0 = time.time()
model = VGGT()
sd = torch.load('/tmp/models/vggt/model.pt', map_location='cpu')
model.load_state_dict(sd); model.eval()
print('load', round(time.time() - t0, 1), 's', flush=True)
imgs = load_and_preprocess_images(names)   # (S,3,H,W), W = 518
print('imgs', tuple(imgs.shape), flush=True)
t0 = time.time()
with torch.no_grad(), torch.autocast('cpu', dtype=torch.bfloat16):
    pred = model(imgs)
print('infer', round(time.time() - t0, 1), 's', flush=True)
ext, intr = pose_encoding_to_extri_intri(pred['pose_enc'], imgs.shape[-2:])
np.savez_compressed(out, names=np.array(names), extrinsic=ext[0].float().numpy(), intrinsic=intr[0].float().numpy(),
                    depth=pred['depth'][0].float().numpy(), depth_conf=pred['depth_conf'][0].float().numpy(),
                    world_points=pred['world_points'][0].float().numpy(), world_points_conf=pred['world_points_conf'][0].float().numpy(),
                    images=imgs.numpy())
H, W = imgs.shape[-2:]
for n, K in zip(names, intr[0].float().numpy()):
    print(n.split('/')[-1], 'fx %.1f fy %.1f cx %.1f cy %.1f (of %dx%d)' % (K[0, 0], K[1, 1], K[0, 2], K[1, 2], W, H))
