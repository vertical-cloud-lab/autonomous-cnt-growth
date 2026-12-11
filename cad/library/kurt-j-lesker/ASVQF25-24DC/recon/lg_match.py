"""DISK + LightGlue matches between two video frames, kept only inside each frame's valve mask minus caps, elbow and gloves."""
import sys, numpy as np, cv2, torch, kornia as K, kornia.feature as KF
f1, m1, f2, m2, out = sys.argv[1:6]
def mask(d, ex):
    v = cv2.imread(f"{d}/valve.png", 0) > 0
    for n in ex:
        try:
            v &= ~(cv2.dilate((cv2.imread(f"{d}/{n}.png", 0) > 0).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0)
        except Exception:
            pass
    return cv2.erode(v.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
EX = ["caps", "cap_axial", "elbow", "glove", "glove2"]
M1, M2 = mask(m1, EX), mask(m2, EX)
def load(p):
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    return K.image_to_tensor(im, False).float() / 255.0
I1, I2 = load(f1), load(f2)
torch.set_grad_enabled(False)
disk = KF.DISK.from_pretrained("depth")
def feats(I):
    f = disk(I, n=4096, pad_if_not_divisible=True)[0]
    return f.keypoints, f.descriptors
k1, d1 = feats(I1); k2, d2 = feats(I2)
lg = KF.LightGlueMatcher("disk").eval()
hw1, hw2 = torch.tensor(I1.shape[2:]), torch.tensor(I2.shape[2:])
lafs1 = KF.laf_from_center_scale_ori(k1[None], torch.ones(1, len(k1), 1, 1))
lafs2 = KF.laf_from_center_scale_ori(k2[None], torch.ones(1, len(k2), 1, 1))
dists, idx = lg(d1, d2, lafs1, lafs2, hw1=hw1, hw2=hw2)
p1 = k1[idx[:, 0]].numpy(); p2 = k2[idx[:, 1]].numpy()
keep = M1[p1[:, 1].astype(int).clip(0, 1079), p1[:, 0].astype(int).clip(0, 1919)] & M2[p2[:, 1].astype(int).clip(0, 1079), p2[:, 0].astype(int).clip(0, 1919)]
print("keypoints", len(k1), len(k2), "matches", len(p1), "on the valve", int(keep.sum()))
np.savez(out, p1=p1[keep], p2=p2[keep], conf=dists.numpy().ravel()[keep])
