import sys
sys.path.insert(0, "/tmp/val"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
import val_validate as V, val_pose as P
import val_fit_shape as FS
def edge_offsets(nm, th):
    mm = FS.model_mask(nm, th).astype(np.uint8); sm = FS.SAM[nm].astype(np.uint8)
    cnt, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)[:, 0, :].astype(float)
    # signed distance to the SAM boundary: + outside SAM
    inv = cv2.distanceTransform((1 - sm), cv2.DIST_L2, 5); ins = cv2.distanceTransform(sm, cv2.DIST_L2, 5)
    sd = np.array([inv[int(y), int(x)] - ins[int(y), int(x)] for x, y in c])
    im = V.by_name[nm]
    pts = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], float)
    uv, _ = V.project(im, P.to_world(pts, z_front=0.0)); uv *= FS.S
    o, ux, uy = uv[0], uv[1] - uv[0], uv[2] - uv[0]
    A = np.stack([ux, uy], 1); ab = np.linalg.solve(A, (c - o).T).T    # front-frame (x, y) of each contour pixel, in mm on the front plane
    side = np.where(np.abs(ab[:, 0]) / 38.0 > np.abs(ab[:, 1]) / 57.0, np.where(ab[:, 0] > 0, "right", "left"), np.where(ab[:, 1] > 0, "top", "bottom"))
    mm_per_px = 1.0 / np.mean([np.linalg.norm(ux), np.linalg.norm(uy)])
    res = {}
    for sname in ("left", "right", "top", "bottom"):
        k = side == sname
        if k.sum() > 20:
            res[sname] = (round(float(np.median(sd[k]) * mm_per_px), 2), int(k.sum()))
    return res
if __name__ == "__main__":
    for nm in FS.ALL:
        print(nm, edge_offsets(nm, FS.th0))
