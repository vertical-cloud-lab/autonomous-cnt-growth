"""Multi-view silhouette fit of the SMPW plug model with the SfM cameras (validation of the method).

One model (plug frame in mm) placed in the SfM world by a similarity (rotation, translation, scale); each
view uses its registered pose and the shared SIMPLE_RADIAL camera (f, cx, cy, k1). Free: pose, scale and
the dimensions listed in FREE; the scale is set by the fixed width W (or by the prong pitch with --pitch).
"""
from __future__ import annotations

import json
import math
import sys
import time

import cv2
import numpy as np
import pycolmap
import torch

sys.path.insert(0, "/tmp/tools")
import plugfit as PF  # noqa: E402
import softfit as SF  # noqa: E402

DT = torch.float64
torch.set_num_threads(4)
cfg = json.load(open(sys.argv[1]))
out = sys.argv[2]
rec = pycolmap.Reconstruction(cfg["sparse"])
cam = list(rec.cameras.values())[0]
f, cx, cy, k1 = [float(v) for v in cam.params]
byname = {im.name: im for im in rec.images.values()}
q0 = dict(PF.DEFAULT); q0.update(cfg["params"])
FREE = cfg["free"]
views = []
for n in cfg["frames"]:
    name = f"f_{n:03d}.png"
    im = byname[name]
    M = im.cam_from_world().matrix()
    img = cv2.imread(f"/tmp/frames/smpw/{name}")
    mask = cv2.erode(cv2.imread(f"/tmp/sfm/smpw/plugmasks/{name}.png", 0), np.ones((9, 9), np.uint8)) > 127
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    blue = (hsv[..., 0] > 100) & (hsv[..., 0] < 135) & (hsv[..., 1] > 120) & (hsv[..., 2] > 60)
    blue[:150] = False
    ys, xs = np.nonzero(blue)
    e = cfg.get("roi_pad", 150)
    x0, x1 = max(0, xs.min() - e), min(img.shape[1], xs.max() + e)
    y0, y1 = max(0, ys.min() - e), min(img.shape[0], ys.max() + e)
    obs = mask[y0:y1, x0:x1].astype(np.float64)
    st = cfg.get("grid_step", 2)
    gy, gx = np.mgrid[y0:y1:st, x0:x1:st]
    grid = torch.tensor(np.stack([gx.ravel() + 0.5, gy.ravel() + 0.5], 1), dtype=DT)
    o = torch.tensor(cv2.GaussianBlur(obs, (3, 3), 0.6)[::st, ::st].ravel(), dtype=DT)
    views.append(dict(name=name, R=torch.tensor(M[:, :3], dtype=DT), t=torch.tensor(M[:, 3], dtype=DT), grid=grid, o=o,
                      roi=(x0, y0, x1, y1), obs=obs, img=img))

# initialization from a single-view fit (cam_from_plug in mm) of the first frame
sv = json.load(open(cfg["single_view"]))
Rcp = PF.rodrigues(sv["rvec"]); tcp = np.array(sv["tvec"])
v0 = views[0]; Rcw = v0["R"].numpy(); tcw = v0["t"].numpy()
# depth of SfM points on the plug in view 0 (world units) vs the single-view depth (mm)
im0 = byname[v0["name"]]
x0, y0, x1, y1 = v0["roi"]
zs = []
for p2 in im0.points2D:
    if p2.has_point3D():
        u, v = p2.xy
        if x0 <= u < x1 and y0 <= v < y1 and v0["obs"][int(v - y0), int(u - x0)] > 0.5:
            Xw = rec.points3D[p2.point3D_id].xyz
            zs.append((Rcw @ Xw + tcw)[2])
s0 = float(np.median(zs)) / float(sv["cam_dist_mm"])
print("plug points in view 0:", len(zs), "scale init (world units per mm):", s0)
Rwp = Rcw.T @ Rcp
twp = Rcw.T @ (s0 * tcp - tcw)
rv = torch.tensor(cv2.Rodrigues(Rwp)[0].ravel(), dtype=DT, requires_grad=True)
tw = torch.tensor(twp, dtype=DT, requires_grad=True)
ls = torch.tensor(math.log(s0), dtype=DT, requires_grad=True)
dims = {n: torch.tensor(float(q0[n]), dtype=DT, requires_grad=True) for n in FREE}


def proj(V, view):
    Rw = SF.rodrigues_t(rv)
    Xw = torch.exp(ls) * (V @ Rw.T) + tw
    Xc = Xw @ view["R"].T + view["t"]
    x = Xc[:, 0] / Xc[:, 2]; y = Xc[:, 1] / Xc[:, 2]
    d = 1 + k1 * (x * x + y * y)
    return torch.stack([f * x * d + cx, f * y * d + cy], 1)


def loss_fn(sigma, per_view=False):
    q = dict(q0); q.update(dims)
    parts = SF.model_parts(q, 0.0)
    ls_ = []
    for view in views:
        p2 = [proj(V, view) for _, V in parts]
        m = SF.soft_union(p2, view["grid"], sigma)
        inter = (m * view["o"]).sum(); uni = (m + view["o"] - m * view["o"]).sum()
        ls_.append(1 - inter / uni)
    L = torch.stack(ls_)
    return (L if per_view else L.mean())


opt = torch.optim.Adam([{"params": [rv], "lr": 2e-3}, {"params": [tw], "lr": 2e-3 * abs(s0) * 10},
                        {"params": [ls], "lr": 2e-3}, {"params": list(dims.values()), "lr": 0.04}])
iters = cfg.get("iters", 300)
sig = np.geomspace(cfg.get("sigma0", 2.5), cfg.get("sigma1", 0.8), iters)
t0 = time.time()
for it in range(iters):
    opt.zero_grad()
    l = loss_fn(float(sig[it]))
    l.backward()
    opt.step()
    with torch.no_grad():
        for n in dims:
            dims[n].clamp_(min=0.05)
    if it % 50 == 0 or it == iters - 1:
        print(f"it {it} loss {l.item():.5f} " + " ".join(f"{n}={v.item():.3f}" for n, v in dims.items())
              + f" scale={math.exp(ls.item()):.5f} ({time.time() - t0:.0f}s)", flush=True)

# hard IoU and boundary error per view at full resolution
q = {k: (v.item() if torch.is_tensor(v) else v) for k, v in dict(q0, **dims).items()}
parts = [(n, V) for n, V in SF.model_parts(q, 0.0)]
res = dict(fitted={n: v.item() for n, v in dims.items()}, fixed={k: v for k, v in q0.items() if k not in FREE},
           scale_world_per_mm=math.exp(ls.item()), camera=dict(model="SIMPLE_RADIAL", f=f, cx=cx, cy=cy, k1=k1), views=[])
for view in views:
    x0, y0, x1, y1 = view["roi"]
    mh = np.zeros((y1 - y0, x1 - x0), np.uint8)
    for n, V in parts:
        uv = proj(V, view).detach().numpy() - np.array([x0, y0])
        hull = cv2.convexHull((uv * 16).round().astype(np.int32))
        cv2.fillConvexPoly(mh, hull, 1, shift=4)
    ob = view["obs"] > 0.5
    io = PF.iou(mh, ob)
    b1 = PF.edge_dist(mh, PF.boundary_dt(ob)); b2 = PF.edge_dist(ob.astype(np.uint8), PF.boundary_dt(mh))
    res["views"].append(dict(frame=view["name"], iou=io, boundary_px=(b1 + b2) / 2))
    ov = view["img"][y0:y1, x0:x1].copy()
    c1, _ = cv2.findContours(mh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c2, _ = cv2.findContours(ob.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov, c2, -1, (0, 170, 0), 1); cv2.drawContours(ov, c1, -1, (255, 0, 255), 1)
    cv2.imwrite(f"{out}_{view['name'][:-4]}.png", ov)
json.dump(res, open(out + ".json", "w"), indent=1)
print(json.dumps(res["fitted"]), "scale", res["scale_world_per_mm"])
for v in res["views"]:
    print(v["frame"], "IoU %.3f" % v["iou"], "boundary %.2f px" % v["boundary_px"])
