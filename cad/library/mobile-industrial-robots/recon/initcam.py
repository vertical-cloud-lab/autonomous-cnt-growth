"""Robust camera initialization: grid over azimuth/elevation, bbox-matched target and focal, best IoU."""
import numpy as np, cv2, sys
sys.path.insert(0, '/tmp/an16'); import fitlib as F

def bbox(m):
    ys, xs = np.where(m)
    return xs.min(), xs.max(), ys.min(), ys.max()

def match_bbox(meshes, az, el, dist, roll, W, H, tb, z_c=300.0, iters=4):
    """Adjust target (tx, ty via image-plane shift) and focal so the projected bbox matches tb."""
    V = np.vstack([m.vertices for m in meshes])
    target = V.mean(0); target[2] = z_c
    f = 1000.0
    for _ in range(iters):
        cam = F.Cam(f, W / 2, H / 2, *F.look_at(az, el, dist, target, roll))
        uv, z = cam.project(V)
        b = (uv[:, 0].min(), uv[:, 0].max(), uv[:, 1].min(), uv[:, 1].max())
        s = ((tb[1] - tb[0]) / (b[1] - b[0]) + (tb[3] - tb[2]) / (b[3] - b[2])) / 2
        f *= s
        cam = F.Cam(f, W / 2, H / 2, *F.look_at(az, el, dist, target, roll))
        uv, z = cam.project(V)
        b = (uv[:, 0].min(), uv[:, 0].max(), uv[:, 1].min(), uv[:, 1].max())
        du, dv = (tb[0] + tb[1]) / 2 - (b[0] + b[1]) / 2, (tb[2] + tb[3]) / 2 - (b[2] + b[3]) / 2
        # shift target in the camera's image plane by the pixel offset at the target depth
        R = cam.R; depth = np.linalg.norm(target - cam.C)
        target = target - (R[0] * du + R[1] * dv) * depth / f
    return np.array([az, el, dist, target[0], target[1], target[2], roll, f])

def grid_init(meshes, tgt, roi, W, H, az_rng, el_rng, dist=4000.0, scale=0.2, bbox_mask=None):
    tb = bbox(bbox_mask if bbox_mask is not None else tgt)
    small_t = cv2.resize(tgt.astype(np.uint8), (int(W * scale), int(H * scale)), interpolation=cv2.INTER_NEAREST).astype(bool)
    small_r = cv2.resize(roi.astype(np.uint8), (int(W * scale), int(H * scale)), interpolation=cv2.INTER_NEAREST).astype(bool)
    res = []
    for az in az_rng:
        for el in el_rng:
            p = match_bbox(meshes, az, el, dist, 0.0, W, H, tb)
            cam = F.Cam.from_params(p, W, H)
            pred = F.render(meshes, cam, W, H, scale)
            pred = pred[:small_t.shape[0], :small_t.shape[1]]
            res.append((F.iou(pred, small_t, small_r), p))
    res.sort(key=lambda r: -r[0])
    return res
