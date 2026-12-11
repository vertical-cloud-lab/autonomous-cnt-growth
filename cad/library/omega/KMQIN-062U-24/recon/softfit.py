"""Differentiable silhouette fit (PyTorch, CPU) of the parametric plug model to one image.

Every model part is convex; its soft occupancy is sigmoid(-sdf/sigma) with the sdf taken as the largest
signed distance to the edges of the projected convex hull (hull vertex order from scipy, positions
differentiable). The parts are combined with a soft union. Loss: 1 - soft IoU against the observed mask in
the ROI, plus the distance of the projected sheath axis from the observed sheath centerline (if given).

    python softfit.py CONFIG.json OUT_PREFIX
CONFIG keys: image, mask (path) or mask_mode "white_bg", roi [x0, y0, x1, y1], params (fixed values),
free (dimension names to fit), init {rvec, tvec, f} or keypoints for PnP, sheath_line [vx, vy, x0, y0]
(optional), sheath_in_roi_mm (length of sheath drawn behind the boss), iters, lr_scale, label.
"""
from __future__ import annotations

import json
import math
import sys
import time

import cv2
import numpy as np
import torch
from scipy.spatial import ConvexHull

sys.path.insert(0, "/tmp/tools")
import plugfit as PF  # noqa: E402

torch.set_num_threads(4)
DT = torch.float64


def rodrigues_t(rv):
    th = torch.sqrt((rv * rv).sum() + 1e-18)
    k = rv / th
    Kx = torch.zeros(3, 3, dtype=DT)
    Kx[0, 1], Kx[0, 2], Kx[1, 0], Kx[1, 2], Kx[2, 0], Kx[2, 1] = -k[2], k[1], k[2], -k[0], -k[1], k[0]
    return torch.eye(3, dtype=DT) + torch.sin(th) * Kx + (1 - torch.cos(th)) * (Kx @ Kx)


def rrect_t(W, T, r, z0, z1, n=6):
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append(torch.stack([sx * (W / 2 - r) + r * math.cos(a), sy * (T / 2 - r) + r * math.sin(a)]))
    P = torch.stack(pts)
    m = P.shape[0]
    z0v = torch.ones(m, 1, dtype=DT) * z0
    z1v = torch.ones(m, 1, dtype=DT) * z1
    return torch.cat([torch.cat([P, z0v], 1), torch.cat([P, z1v], 1)], 0)


def cyl_t(r, z0, z1, n=40, x=0.0, y=0.0):
    a = torch.linspace(0, 2 * math.pi, n + 1, dtype=DT)[:-1]
    ring = torch.stack([x + r * torch.cos(a), y + r * torch.sin(a)], 1)
    return torch.cat([torch.cat([ring, torch.ones(n, 1, dtype=DT) * z0], 1),
                      torch.cat([ring, torch.ones(n, 1, dtype=DT) * z1], 1)], 0)


def box_t(x0, x1, y0, y1, z0, z1):
    return torch.stack([torch.stack([x, y, z]) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])


def T_(v):
    return v if torch.is_tensor(v) else torch.tensor(float(v), dtype=DT)


def model_parts(q, sheath_mm):
    W, T, L, rc = T_(q["W"]), T_(q["T"]), T_(q["L"]), T_(q["rc"])
    out = [("body", rrect_t(W, T, rc, -L, T_(0.0)))]
    if float(q.get("ribs", 0)) > 0:
        e = T_(q["ribs"])
        out.append(("ribs", rrect_t(W + 2 * e, T + 2 * e, rc + e, -T_(q["rib_z1"]), -T_(q["rib_z0"]))))
    Lb = T_(q["Lb"])
    if float(Lb) > 0:
        out.append(("boss", cyl_t(T_(q["Db"]) / 2, -L - Lb, -L)))
    if sheath_mm > 0:
        out.append(("sheath", cyl_t(T_(q["ds"]) / 2, -L - Lb - sheath_mm, -L - Lb, n=16)))
    X, t, P = T_(q["X"]), T_(q["tp"]), T_(q["P"])
    for name, x, w in (("pin_pos", -X / 2, T_(q["wp"])), ("pin_neg", X / 2, T_(q["wn"]))):
        out.append((name, pin_t(x, w, t, P)))
    return out


def pin_t(x, w, t, P, n=8):
    """Flat pin with a fully rounded end (stadium outline in the x-z plane), convex."""
    r = w / 2
    pts = [torch.stack([x - r, T_(0.0)]), torch.stack([x + r, T_(0.0)])]
    for k in range(n + 1):
        a = math.pi * k / n
        pts.append(torch.stack([x + r * math.cos(a), P - r + r * math.sin(a)]))
    xz = torch.stack(pts)
    m = xz.shape[0]
    return torch.cat([torch.stack([xz[:, 0], torch.ones(m, dtype=DT) * (-t / 2), xz[:, 1]], 1),
                      torch.stack([xz[:, 0], torch.ones(m, dtype=DT) * (t / 2), xz[:, 1]], 1)], 0)


def project_t(V, R, t, f, cx, cy):
    Xc = V @ R.T + t
    return torch.stack([f * Xc[:, 0] / Xc[:, 2] + cx, f * Xc[:, 1] / Xc[:, 2] + cy], 1)


def soft_union(parts2d, grid, sigma):
    """parts2d: list of (N, 2) projected vertices; grid: (M, 2) pixel centers. Soft occupancy (M,)."""
    keep = torch.ones(grid.shape[0], dtype=DT)
    for uv in parts2d:
        h = ConvexHull(uv.detach().numpy()).vertices          # counterclockwise in (x, y)
        a = uv[h]; b = torch.roll(a, -1, 0)
        e = b - a
        n = torch.stack([e[:, 1], -e[:, 0]], 1)
        n = n / torch.linalg.norm(n, dim=1, keepdim=True)
        # image y points down, so scipy's CCW in (x, y) is clockwise on screen: check orientation once
        c = a.mean(0)
        if ((c - a) * n).sum(1).mean() > 0:
            n = -n
        d = ((grid[:, None, :] - a[None]) * n[None]).sum(2).max(1).values
        occ = torch.sigmoid(-d / sigma)
        keep = keep * (1 - occ)
    return 1 - keep


def hard_render(q, R, t, f, cx, cy, shape, sheath_mm):
    pl = [(n, PF.np.asarray(v.detach().numpy())) for n, v in model_parts(q, sheath_mm)]
    return PF.render(pl, R, t, f, cx, cy, shape)


def run(cfg, out):
    img = cv2.imread(cfg["image"])
    H, W = img.shape[:2]
    if cfg.get("mask_mode") == "white_bg":
        obs = (img.min(2) < cfg.get("white_thr", 245)).astype(np.uint8)
        obs = cv2.morphologyEx(obs, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    else:
        obs = (cv2.imread(cfg["mask"], 0) > 127).astype(np.uint8)
    x0, y0, x1, y1 = cfg["roi"]
    obs_roi = obs[y0:y1, x0:x1].astype(np.float64)
    step = cfg.get("grid_step", 1)
    ys, xs = np.mgrid[y0:y1:step, x0:x1:step]
    grid = torch.tensor(np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1), dtype=DT)
    o = torch.tensor(cv2.GaussianBlur(obs_roi, (3, 3), 0.6)[::step, ::step].ravel(), dtype=DT)
    cx, cy = cfg.get("cx", W / 2), cfg.get("cy", H / 2)
    q0 = dict(PF.DEFAULT); q0.update(cfg.get("params", {}))
    free = cfg["free"]
    sheath_mm = cfg.get("sheath_in_roi_mm", 15.0)
    init = cfg.get("init")
    if init is None:
        K3 = {"sheath_boss": (0, 0, -q0["L"] - q0["Lb"]), "pin_pos_tip": (-q0["X"] / 2, 0, q0["P"]),
              "pin_neg_tip": (q0["X"] / 2, 0, q0["P"]), "face_center": (0, 0, 0),
              "pin_pos_base": (-q0["X"] / 2, 0, 0), "pin_neg_base": (q0["X"] / 2, 0, 0),
              "body_back_center": (0, 0, -q0["L"]), "sheath_far": (0, 0, -q0["L"] - q0["Lb"] - cfg.get("far_mm", 100.0)),
              "corner_front_left_top": (-q0["W"] / 2, -q0["T"] / 2, 0), "corner_front_right_top": (q0["W"] / 2, -q0["T"] / 2, 0),
              "corner_back_left_top": (-q0["W"] / 2, -q0["T"] / 2, -q0["L"]), "corner_back_right_top": (q0["W"] / 2, -q0["T"] / 2, -q0["L"])}
        names = [k[0] for k in cfg["keypoints"]]
        objp = np.array([K3[n] for n in names], float); imgp = np.array([k[1:] for k in cfg["keypoints"]], float)
        f0 = cfg.get("f0", 3000.0)
        ok, rv, tv = cv2.solvePnP(objp, imgp, np.array([[f0, 0, cx], [0, f0, cy], [0, 0, 1]]), None, flags=cv2.SOLVEPNP_SQPNP)
        init = dict(rvec=rv.ravel().tolist(), tvec=tv.ravel().tolist(), f=f0)
    rv = torch.tensor(init["rvec"], dtype=DT, requires_grad=True)
    tv = torch.tensor(init["tvec"], dtype=DT, requires_grad=True)
    lf = torch.tensor(math.log(init["f"]), dtype=DT, requires_grad=not cfg.get("fix_f", False))
    dims = {n: torch.tensor(float(q0[n]), dtype=DT, requires_grad=True) for n in free}
    line = cfg.get("sheath_line")
    sig = cfg.get("sigma", 0.7)

    def build():
        q = dict(q0); q.update(dims)
        R = rodrigues_t(rv)
        f = torch.exp(lf)
        parts = model_parts(q, sheath_mm)
        p2 = [project_t(V, R, tv, f, cx, cy) for _, V in parts]
        return q, R, f, p2

    def loss_fn(sigma):
        q, R, f, p2 = build()
        m = soft_union(p2, grid, sigma)
        inter = (m * o).sum(); uni = (m + o - m * o).sum()
        l = 1 - inter / uni
        lt = torch.tensor(0.0, dtype=DT)
        if line is not None:
            vx, vy, lx, ly = line
            L, Lb = T_(q["L"]), T_(q["Lb"])
            zs = torch.stack([-L - Lb - s for s in (20.0, 40.0, 70.0, 100.0)])
            V = torch.stack([torch.zeros_like(zs), torch.zeros_like(zs), zs], 1)
            uv = project_t(V, R, tv, f, cx, cy)
            dist = (uv[:, 0] - lx) * (-vy) + (uv[:, 1] - ly) * vx
            lt = (dist ** 2).mean()
            l = l + cfg.get("line_w", 2e-4) * lt
        tip = cfg.get("sheath_tip_px")
        if tip is not None:      # the far end of the sheath (S behind the boss) lands on the observed tip pixel
            L, Lb = T_(q["L"]), T_(q["Lb"])
            Vt = torch.stack([T_(0.0), T_(0.0), -L - Lb - T_(q["S"])]).reshape(1, 3)
            uvt = project_t(Vt, R, tv, f, cx, cy)[0]
            dt2 = ((uvt[0] - tip[0]) ** 2 + (uvt[1] - tip[1]) ** 2)
            l = l + cfg.get("tip_w", 2e-4) * dt2
            lt = lt + dt2 * 0      # reported separately below
        reg = torch.tensor(0.0, dtype=DT)
        for n, pr in cfg.get("priors", {}).items():     # soft priors: name -> [mean, sd]
            if n in dims:
                reg = reg + ((dims[n] - pr[0]) / pr[1]) ** 2
        l = l + cfg.get("prior_w", 1e-4) * reg
        return l, lt

    groups = [{"params": [rv], "lr": 3e-3}, {"params": [tv], "lr": 0.3}, {"params": [d for d in dims.values()], "lr": 0.05}]
    if lf.requires_grad:
        groups.append({"params": [lf], "lr": 3e-3})
    opt = torch.optim.Adam(groups)
    iters = cfg.get("iters", 400)
    t0 = time.time()
    sigmas = np.geomspace(cfg.get("sigma0", 3.0), sig, iters)
    for it in range(iters):
        opt.zero_grad()
        l, lt = loss_fn(float(sigmas[it]))
        l.backward()
        opt.step()
        with torch.no_grad():
            for n in dims:
                dims[n].clamp_(min=0.05)
            if "rc" in dims:
                dims["rc"].clamp_(max=3.5)
        if it % 100 == 0 or it == iters - 1:
            print(f"it {it} loss {l.item():.5f} line {lt.item():.2f} sigma {sigmas[it]:.2f} "
                  + " ".join(f"{n}={v.item():.3f}" for n, v in dims.items()) + f" f={math.exp(lf.item()):.0f} ({time.time() - t0:.0f}s)", flush=True)
    q, R, f, p2 = build()
    Rn = R.detach().numpy(); tn = tv.detach().numpy(); fn = float(f)
    hard = hard_render({k: (v.item() if torch.is_tensor(v) else v) for k, v in q.items()}, Rn, tn, fn, cx - x0, cy - y0,
                       (y1 - y0, x1 - x0), sheath_mm)
    io = PF.iou(hard, obs_roi > 0.5)
    bd = PF.edge_dist(hard, PF.boundary_dt(obs_roi > 0.5))
    bd2 = PF.edge_dist((obs_roi > 0.5).astype(np.uint8), PF.boundary_dt(hard))
    zc = float((torch.tensor([0, 0, 0.0], dtype=DT) @ R.T + tv)[2])
    res = dict(label=cfg.get("label", out), image=cfg["image"], f_px=fn, cx=cx, cy=cy, rvec=rv.detach().tolist(),
               tvec=tn.tolist(), fitted={n: v.item() for n, v in dims.items()},
               fixed={k: (v if not torch.is_tensor(v) else v.item()) for k, v in q0.items() if k not in free},
               iou=io, boundary_px_model_to_obs=bd, boundary_px_obs_to_model=bd2, px_per_mm_at_face=fn / zc,
               cam_dist_mm=zc, sheath_line_rms_px=float(math.sqrt(max(0.0, loss_fn(sig)[1].item()))) if line else None)
    if cfg.get("sheath_tip_px") is not None:
        g = lambda v: float(v.detach()) if torch.is_tensor(v) else float(v)
        Vt = np.array([[0.0, 0.0, -g(q["L"]) - g(q["Lb"]) - g(q["S"])]])
        uvt = PF.project(Vt, Rn, tn, fn, cx, cy)[0]
        res["sheath_tip_err_px"] = float(np.linalg.norm(uvt - np.array(cfg["sheath_tip_px"])))
    json.dump(res, open(out + ".json", "w"), indent=1)
    ov = img[y0:y1, x0:x1].copy()
    c1, _ = cv2.findContours(hard.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c2, _ = cv2.findContours((obs_roi > 0.5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov, c2, -1, (0, 170, 0), 1)
    cv2.drawContours(ov, c1, -1, (255, 0, 255), 1)
    cv2.imwrite(out + "_overlay.png", ov)
    print(json.dumps({k: res.get(k) for k in ("fitted", "f_px", "iou", "boundary_px_model_to_obs", "boundary_px_obs_to_model", "px_per_mm_at_face", "sheath_line_rms_px", "sheath_tip_err_px")}))
    return res


if __name__ == "__main__":
    run(json.load(open(sys.argv[1])), sys.argv[2])
