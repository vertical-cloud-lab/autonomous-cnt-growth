"""VGGT-1B (CPU) on N frames of an SfM sequence: focal length and relative rotations vs. the COLMAP model.
python vggt_check.py <sfm workdir> <n frames>"""
import sys, time
from pathlib import Path
import numpy as np, torch, pycolmap
from huggingface_hub import hf_hub_download
from vggt.models.vggt import VGGT
from vggt.utils.load_fn import load_and_preprocess_images
from vggt.utils.pose_enc import pose_encoding_to_extri_intri
torch.set_num_threads(4)
wd = Path(sys.argv[1]); n = int(sys.argv[2])
rec = pycolmap.Reconstruction(str(wd / "sparse_SIFT" / "0"))
names = sorted(im.name for im in rec.images.values())
pick = [names[i] for i in np.linspace(0, len(names) - 1, n).round().astype(int)]
t = time.time()
model = VGGT(); model.load_state_dict(torch.load(hf_hub_download("facebook/VGGT-1B", "model.pt"), map_location="cpu")); model.eval()
imgs = load_and_preprocess_images([str(wd / "images" / p) for p in pick], mode="pad")
print("input", tuple(imgs.shape), f"load {time.time()-t:.0f}s", flush=True)
with torch.no_grad():
    pred = model(imgs)
print(f"inference {time.time()-t:.0f}s", flush=True)
ext, intr = pose_encoding_to_extri_intri(pred["pose_enc"], imgs.shape[-2:])
ext, intr = ext[0].numpy(), intr[0].numpy()
H0, W0 = 1920, 1080; sy = 518 / H0; sx = round(W0 * sy / 14) * 14 / W0
fx = intr[:, 0, 0] / sx; fy = intr[:, 1, 1] / sy
print("VGGT focal (orig px): fx mean %.1f sd %.1f, fy mean %.1f sd %.1f" % (fx.mean(), fx.std(), fy.mean(), fy.std()))
cam = list(rec.cameras.values())[0]; print("COLMAP SIFT focal", round(cam.params[0], 1))
# relative rotation agreement: compare R_i R_0^T between the two
byname = {im.name: im for im in rec.images.values()}
def R_colmap(nm):
    return byname[nm].cam_from_world().rotation.matrix()
errs = []
for i in range(1, len(pick)):
    Ra = R_colmap(pick[i]) @ R_colmap(pick[0]).T
    Rb = ext[i, :3, :3] @ ext[0, :3, :3].T
    d = Ra @ Rb.T; ang = np.degrees(np.arccos(np.clip((np.trace(d) - 1) / 2, -1, 1))); errs.append(ang)
print("relative rotation diff VGGT vs COLMAP (deg): median %.2f max %.2f" % (np.median(errs), np.max(errs)))
np.savez(wd / "vggt_out.npz", names=np.array(pick), ext=ext, intr=intr, depth=pred["depth"][0].numpy()[..., 0], conf=pred["depth_conf"][0].numpy())
print(f"done {time.time()-t:.0f}s")
