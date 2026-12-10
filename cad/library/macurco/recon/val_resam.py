import sys
sys.path.insert(0, "/tmp/val"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
from PIL import Image
import val_validate as V
import val_pose as P
from sam2_seg import segment
names = ["t000.000.jpg", "t001.567.jpg", "t003.067.jpg", "t004.467.jpg", "t005.933.jpg", "t007.233.jpg", "t008.533.jpg", "t009.600.jpg", "t010.067.jpg"]
def proj(im, pts_part):
    uv, z = V.project(im, P.to_world(np.array(pts_part, float)))
    return uv
for nm in names:
    im = V.by_name[nm]; img = Image.open(f"{V.IMG}/{nm}").convert("RGB"); H, W = img.size[1], img.size[0]
    mm = V.raster(im, V.GROUPS["housing"], (H, W), {})
    ys, xs = np.where(mm); pad = 0.03 * max(np.ptp(xs), np.ptp(ys))
    box = [max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, W - 1), min(ys.max() + pad, H - 1)]
    pos = proj(im, [(0, 30, 55.4), (0, -30, 55.4), (-25, 0, 55.4), (25, -45, 55.4)])
    neg = proj(im, [(46, 0, 0.5), (-46, 0, 0.5), (46, 40, 0.5), (46, -40, 0.5), (0, -66, 0.0), (0, 66, 0.0)])
    inside = lambda p: 0 <= p[0] < W and 0 <= p[1] < H
    pos = [list(map(float, p)) for p in pos if inside(p)]; neg = [list(map(float, p)) for p in neg if inside(p) and not mm[int(p[1]), int(p[0])]]
    sm, sc = segment(img, box, pos, neg)
    # fill holes (slots, grille) so both masks are outer silhouettes
    cnt, _ = cv2.findContours(sm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    f = np.zeros_like(sm, np.uint8); cv2.drawContours(f, [max(cnt, key=cv2.contourArea)], -1, 1, -1)
    np.save(f"/tmp/val/sam2_housing_{nm}.npy", f.astype(bool))
    print(nm, "score", round(sc, 3), "px", int(f.sum()), flush=True)
