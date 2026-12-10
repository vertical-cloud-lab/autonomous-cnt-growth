"""Calibrate every reference view against the model and score its silhouette.

    python recon/fit_views.py VIEW [VIEW ...] [--overlay-only] [--no-refine]
    python recon/fit_views.py --all

Views are configured in recon/views.yaml: the image (a local path under /tmp; Ocean's photos and the
YouTube frames are never committed, only their URL and timestamp), its mask (SAM 2.1, or the alpha of
Ocean's cut-out), the model configuration seen (barrel, fiber stub length), keypoints (named model
points from `named_points()` and their pixel positions), and exclusion polygons for what the model
does not contain (the far run of the armored cables, a hand, a holder).

Per view the script: (1) solves pose and focal length from the keypoints (principal point at the
image center, no distortion); (2) refines pose and f on the silhouette, maximizing IoU inside the
region of interest with a chamfer term on the boundaries and a weak keypoint term; (3) reports f with a
1-sigma interval (keypoint Gauss-Newton covariance, widened to the spread of f over the silhouette
refinement), the keypoint RMS, IoU and the mean and 90th-percentile boundary distance (px), and writes
an overlay to /tmp/fit-orp/<view>_overlay.png (kept out of the repo: it contains Ocean's pixels).
Results are merged into recon/fit_report.json.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image, ImageDraw
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import camfit as C  # noqa: E402
import contour as K  # noqa: E402
from mesh import load_build, meshes  # noqa: E402

OUT = Path("/tmp/fit-orp")
REPORT = HERE / "fit_report.json"


def named_points(b) -> dict:
    """Model points that can be found in a photo (part frame, mm)."""
    c = b.v("chamfer_leg")
    zs = [b.Z_THREAD_END + z for z in b.v("screw_z")]
    yt, yb, xs, xc, zf, zr = b.Y_TOP, b.Y_BOT, b.X_STRAIGHT, b.X_CHAMF, b.Z_FRONT, b.Z_REAR
    pts = {
        "screw_rear": (b.X_BODY_C, yt, zs[0]), "screw_front": (b.X_BODY_C, yt, zs[1]),
        "screw_rear_bot": (b.X_BODY_C, yb, zs[0]), "screw_front_bot": (b.X_BODY_C, yb, zs[1]),
        # body corners (the sharp-corner intersection; R2 fillets and R0.5 breaks round them off)
        "top_front_straight": (xs, yt, zf), "top_rear_straight": (xs, yt, zr), "top_rear_chamf": (xc, yt, zr),
        "top_chamf_front": (xc + c, yt, zf), "top_chamf_side": (xc, yt, zf - c),
        "bot_front_straight": (xs, yb, zf), "bot_rear_straight": (xs, yb, zr), "bot_rear_chamf": (xc, yb, zr),
        "bot_chamf_front": (xc + c, yb, zf), "bot_chamf_side": (xc, yb, zf - c),
        "boss_front": (0.0, 0.0, 0.0),
        "shaft_tip": (0.0, 0.0, b.Z_SHAFT_TIP),
        "lwd_front": (0.0, 0.0, b.Z_LWD_FRONT),
        "lwd_rear": (0.0, 0.0, b.Z_LWD_FRONT - b.v("lwd_barrel_len")),
        "lwd_collar_front": (0.0, 0.0, b.Z_LWD_FRONT - b.v("lwd_collar_from_front")),
        "lwd_collar_rear": (0.0, 0.0, b.Z_LWD_FRONT - b.v("lwd_collar_from_front") - b.v("lwd_collar_len")),
        "fc_exc_end": (b.FC_X["excitation"], 0.0, b.Z_THREAD_END),
        "fc_col_end": (b.FC_X["collection"], 0.0, b.Z_THREAD_END),
    }
    # top-face limbs of the shaft tip and LWD front edge (for views that look down on them)
    return {k: np.array(p, float) for k, p in pts.items()}


def look_at(eye, target, up):
    """rvec, t for a camera at eye looking at target (camera x right, y down, z forward)."""
    eye, target, up = (np.asarray(a, float) for a in (eye, target, up))
    z = target - eye
    z /= np.linalg.norm(z)
    x = np.cross(z, up)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    R = np.stack([x, y, z])          # rows: camera axes in part coordinates
    t = -R @ eye
    rv, _ = cv2.Rodrigues(R)
    return rv.ravel(), t


def camera_center(rvec, t):
    R = C.rodrigues(rvec)
    return -R.T @ np.asarray(t, float)


def load_view(cfg):
    img = np.array(Image.open(cfg["image"]).convert("RGB"))
    H, W = img.shape[:2]
    m = np.array(Image.open(cfg["mask"]))
    if m.ndim == 3:
        m = m[..., -1] if m.shape[2] == 4 else m[..., 0]
    mask = m > 127
    roi = np.ones((H, W), np.uint8)
    for poly in cfg.get("exclude", []):
        cv2.fillPoly(roi, [np.round(np.array(poly, float)).astype(np.int32)], 0)
    return img, mask, roi.astype(bool)


def chamfer(sil, dt_mask_edge, roi_e):
    """Mean distance (px) from the rendered boundary to the mask boundary, inside roi."""
    s = sil.astype(np.uint8)
    e = ((s - cv2.erode(s, np.ones((3, 3), np.uint8))) > 0) & roi_e
    return float(dt_mask_edge[e].mean()) if e.any() else 50.0


def refine(ms, mask, roi, X, uv, cx, cy, p0, fit_f=True, w_kp=0.02, w_ch=0.01, iters=1500, scale=1.0, rounds=4):
    """Maximize IoU - w_ch*chamfer - w_kp*kp_rms (px) over pose (and f); Powell, optionally on a downscaled image."""
    H, W = mask.shape
    if scale != 1.0:
        Ws, Hs = int(W * scale), int(H * scale)
        mask_s = cv2.resize(mask.astype(np.uint8), (Ws, Hs), interpolation=cv2.INTER_AREA) > 0
        roi_s = cv2.resize(roi.astype(np.uint8), (Ws, Hs), interpolation=cv2.INTER_NEAREST) > 0
    else:
        Ws, Hs, mask_s, roi_s = W, H, mask, roi
    m8 = mask_s.astype(np.uint8)
    edge = (m8 - cv2.erode(m8, np.ones((3, 3), np.uint8))) > 0
    dt = cv2.distanceTransform((~edge).astype(np.uint8), cv2.DIST_L2, 5) / scale
    roi_e = cv2.erode(roi_s.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    X, uv = np.asarray(X, float), np.asarray(uv, float)

    def unpack(q):
        return q[:3], q[3:6], (q[6] if fit_f else p0[6])

    def obj(q):
        rv, tv, f = unpack(q)
        sil = C.rasterize(ms, rv, tv, f * scale, cx * scale, cy * scale, (Hs, Ws)) > 0
        j = C.iou(sil, mask_s, roi_s)
        ch = chamfer(sil, dt, roi_e)
        kp = 0.0
        if len(X):
            pr, _ = C.project(X, rv, tv, f, cx, cy)
            kp = float(np.sqrt(((pr - uv) ** 2).sum(1).mean()))
        return -(j - w_ch * ch - w_kp * kp / 100.0)

    q = np.asarray(p0 if fit_f else p0[:6], float)
    sc = np.r_[0.01, 0.01, 0.01, 0.5, 0.5, 5.0, max(p0[6], 100) * 0.02][: len(q)]
    best = obj(q)
    for _ in range(rounds):          # Powell restarts: the IoU objective has pixel-sized steps
        r = minimize(lambda z: obj(q + z * sc), np.zeros_like(q), method="Powell",
                     options={"maxiter": iters, "xtol": 1e-3, "ftol": 1e-7})
        if r.fun < best - 1e-6:
            q, best = q + r.x * sc, float(r.fun)
        else:
            break
        sc = sc * 0.5
    rv, tv, f = unpack(q)
    return np.r_[rv, tv, f], -float(best)


def score(ms, mask, roi, p, cx, cy):
    H, W = mask.shape
    sil = C.rasterize(ms, p[:3], p[3:6], p[6], cx, cy, (H, W)) > 0
    md, p90 = C.boundary_distance(sil, mask, roi)
    return sil, float(C.iou(sil, mask, roi)), md, p90


def overlay(img, sil, mask, roi, pts2d=None, uv=None, names=None, path=None):
    o = img.copy().astype(np.float32)
    o[~roi] = o[~roi] * 0.35 + 255 * 0.65
    o[sil & ~mask] = o[sil & ~mask] * 0.3 + np.array([255, 0, 0]) * 0.7     # model only: red
    o[mask & ~sil] = o[mask & ~sil] * 0.3 + np.array([0, 90, 255]) * 0.7    # photo only: blue
    s8 = sil.astype(np.uint8)
    o[(s8 - cv2.erode(s8, np.ones((3, 3), np.uint8))) > 0] = (255, 200, 0)
    im = Image.fromarray(o.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if pts2d is not None:
        for i, (u, w) in enumerate(pts2d):
            d.ellipse([u - 3, w - 3, u + 3, w + 3], outline=(0, 160, 0), width=2)
            if uv is not None:
                d.line([(u, w), tuple(uv[i])], fill=(0, 160, 0), width=1)
                d.ellipse([uv[i][0] - 2, uv[i][1] - 2, uv[i][0] + 2, uv[i][1] + 2], fill=(255, 0, 255))
            if names is not None:
                d.text((u + 4, w - 10), names[i], fill=(0, 110, 0))
    if path:
        im.save(path)
    return im


def fit(name, cfg, b, overlay_only=False, no_refine=False, cache={}):
    OUT.mkdir(exist_ok=True)
    img, mask, roi = load_view(cfg)
    H, W = mask.shape
    cx, cy = cfg.get("pp", (W / 2, H / 2))
    key = (cfg.get("barrel", "standard"), cfg.get("stub", 25.0), bool(cfg.get("fibers", True)))
    if key not in cache:
        cache[key] = meshes(barrel=key[0], fibers=key[2], markings=False, stub=key[1], tol=0.05, ang=0.3, build=b)
    ms = cache[key]
    if cfg.get("hide"):
        ms = {k: m for k, m in ms.items() if not any(h in k for h in cfg["hide"])}
    P = named_points(b)
    kp = cfg.get("keypoints", {})
    names = list(kp)
    X = np.array([P[n] for n in names], float).reshape(-1, 3)
    uv = np.array([kp[n] for n in names], float).reshape(-1, 2)
    t0 = time.time()
    res = {"image": cfg.get("source"), "size": [W, H], "pp": [cx, cy], "config": {"barrel": key[0], "stub": key[1]}}
    if "init" in cfg and cfg["init"].get("eye") is not None:
        rv, tv = look_at(cfg["init"]["eye"], cfg["init"]["target"], cfg["init"]["up"])
        p = np.r_[rv, tv, cfg["init"]["f"]]
    else:
        r = C.solve_keypoints(X, uv, cx, cy, f_grid=cfg.get("f_grid", [400, 600, 900, 1300, 1800, 2500, 3500, 5000, 8000]))
        p = np.r_[r["rvec"], r["t"], r["f"]]
    if "f_init" in cfg:      # few, nearly coplanar keypoints: f is set by the silhouette profile instead
        r = C.solve_keypoints(X, uv, cx, cy, f_grid=[cfg["f_init"]], fit_f=False)
        p = np.r_[r["rvec"], r["t"], r["f"]]
    if len(X) >= 4:
        r = C.solve_keypoints(X, uv, cx, cy, f_grid=[p[6]], r0=p[:3], t0=p[3:6], fit_f="f_init" not in cfg)
        p = np.r_[r["rvec"], r["t"], r["f"]]
        res["keypoints"] = {"n": len(X), "f": r["f"], "f_sigma": float(np.sqrt(r["cov"][6, 6])), "rms_px": r["rms"],
                            "per_point_px": dict(zip(names, np.round(r["per_point_px"], 2).tolist()))}
    if not overlay_only and not no_refine:
        wk = cfg.get("w_kp", 0.5)
        con = K.Contour(ms)
        cen = np.mean(np.concatenate([m["V"] for m in ms.values()]), 0)

        def at_f(q, f_new):
            """Dolly-zoom transfer: keep the model centroid's image position and scale, change f."""
            R = C.rodrigues(q[:3])
            xc = R @ cen + q[3:6]
            return np.r_[q[:3], xc * (f_new / q[6]) - R @ cen, f_new]

        def fit_at(f_new, q):
            q = at_f(q, f_new)
            r = K.solve(con, ms, mask, roi, q, cx, cy, X, uv, w_kp=wk, fit_f=False)
            return r["p"], score(ms, mask, roi, r["p"], cx, cy)[1]

        if "f_fixed" in cfg:     # f from an independent estimate (VGGT on the whole frame sequence)
            p = at_f(p, float(cfg["f_fixed"]))
            p, _ = refine(ms, mask, roi, X, uv, cx, cy, p, fit_f=False, w_kp=0.02, iters=600, scale=0.5, rounds=2)
            r = K.solve(con, ms, mask, roi, p, cx, cy, X, uv, w_kp=wk, fit_f=False)
            p = r["p"]
            res["f_source"] = cfg.get("f_source", "fixed")
            res["contour"] = {"rms_px": r["rms_px"], "median_abs_px": r.get("median_abs_px"), "p90_abs_px": r.get("p90_abs_px"),
                              "n_samples": r["n_samples"],
                              "per_part_rms_px": {k: round(v, 2) for k, v in r.get("per_part_rms_px", {}).items()}}
            sil, j, md, p90 = score(ms, mask, roi, p, cx, cy)
            pr, _ = C.project(X, p[:3], p[3:6], p[6], cx, cy) if len(X) else (np.zeros((0, 2)), None)
            res.update({"rvec": p[:3].tolist(), "t": p[3:6].tolist(), "f": float(p[6]),
                        "camera_center_mm": camera_center(p[:3], p[3:6]).round(2).tolist(),
                        "iou": round(j, 4), "boundary_mean_px": round(md, 2), "boundary_p90_px": round(p90, 2),
                        "kp_rms_after_px": float(np.sqrt(((pr - uv) ** 2).sum(1).mean())) if len(X) else None,
                        "roi_fraction": round(float(roi.mean()), 3), "seconds": round(time.time() - t0, 1)})
            overlay(img, sil, mask, roi, pr if len(X) else None, uv if len(X) else None, names, OUT / f"{name}_overlay.png")
            return res
        # coarse global step: IoU/Powell at the starting f, so the contour solver starts in the basin
        if cfg.get("powell_first", True):
            p, _ = refine(ms, mask, roi, X, uv, cx, cy, p, fit_f=False, w_kp=0.02, iters=600, scale=0.5, rounds=2)
        # profile of IoU over f (pose re-solved by contour least squares at each f, walking out from f0)
        f0 = p[6]
        q, j = fit_at(f0, p)
        prof = {round(f0, 2): (j, q)}
        for direction in (+1, -1):
            qd, jd = q, j
            for k in range(1, 15):
                fn = f0 * (1 + direction * 0.05) ** k
                qn, jn = fit_at(fn, qd)
                prof[round(fn, 2)] = (jn, qn)
                if jn > jd - 0.01:
                    qd, jd = qn, max(jn, jd)
                if jn < max(v[0] for v in prof.values()) - 0.02:
                    break
        fb = max(prof, key=lambda f: prof[f][0])
        # final: free f from the best profile point
        r = K.solve(con, ms, mask, roi, prof[fb][1], cx, cy, X, uv, w_kp=wk, fit_f=True)
        p_free = r["p"]
        j_free = score(ms, mask, roi, p_free, cx, cy)[1]
        if j_free >= prof[fb][0] - 0.003:
            p = p_free
        else:
            p = prof[fb][1]
        jmax = max(j_free, prof[fb][0])
        ok = [f for f in prof if prof[f][0] >= jmax - 0.005]
        res["f_profile"] = [(float(f), round(float(prof[f][0]), 4)) for f in sorted(prof)]
        res["f_interval_iou_within_0.005"] = [float(min(ok)), float(max(ok))] if ok else None
        res["contour"] = {"rms_px": r["rms_px"], "median_abs_px": r.get("median_abs_px"), "p90_abs_px": r.get("p90_abs_px"),
                          "n_samples": r["n_samples"], "f_free": float(p_free[6]), "iou_free": round(float(j_free), 4),
                          "f_sigma_gn": float(np.sqrt(r["cov"][6, 6])) if r["cov"] is not None else None,
                          "per_part_rms_px": {k: round(v, 2) for k, v in r.get("per_part_rms_px", {}).items()}}
        res["pose_sigma"] = {"rot_deg": (np.degrees(np.sqrt(np.diag(r["cov"])[:3]))).round(3).tolist(),
                             "t_mm": np.sqrt(np.diag(r["cov"])[3:6]).round(3).tolist()} if r["cov"] is not None else None
    sil, j, md, p90 = score(ms, mask, roi, p, cx, cy)
    pr, _ = C.project(X, p[:3], p[3:6], p[6], cx, cy) if len(X) else (np.zeros((0, 2)), None)
    res.update({"rvec": p[:3].tolist(), "t": p[3:6].tolist(), "f": float(p[6]),
                "camera_center_mm": camera_center(p[:3], p[3:6]).round(2).tolist(),
                "iou": round(j, 4), "boundary_mean_px": round(md, 2), "boundary_p90_px": round(p90, 2),
                "kp_rms_after_px": float(np.sqrt(((pr - uv) ** 2).sum(1).mean())) if len(X) else None,
                "roi_fraction": round(float(roi.mean()), 3), "seconds": round(time.time() - t0, 1)})
    # every named point projected (for picking more keypoints)
    allp = np.array(list(P.values()))
    pa, _ = C.project(allp, p[:3], p[3:6], p[6], cx, cy)
    overlay(img, sil, mask, roi, pa, None, list(P), OUT / f"{name}_overlay_all.png")
    overlay(img, sil, mask, roi, pr if len(X) else None, uv if len(X) else None, names, OUT / f"{name}_overlay.png")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("views", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--overlay-only", action="store_true")
    ap.add_argument("--no-refine", action="store_true")
    ap.add_argument("--config", default=str(HERE / "views.yaml"))
    a = ap.parse_args()
    cfgs = yaml.safe_load(open(a.config))["views"]
    names = list(cfgs) if a.all else a.views
    b = load_build()
    for n in names:
        r = fit(n, cfgs[n], b, a.overlay_only, a.no_refine)
        print(n, json.dumps({k: r[k] for k in ("f", "iou", "boundary_mean_px", "boundary_p90_px", "kp_rms_after_px", "camera_center_mm") if k in r}),
              json.dumps(r.get("keypoints", {})), r.get("f_profile"), flush=True)
        if not a.overlay_only:
            import fcntl, tempfile
            # several views may run in parallel; the lock lives in the temp dir so it never lands in the tree
            with open(Path(tempfile.gettempdir()) / "orp532b_fit_report.lock", "w") as lk:
                fcntl.flock(lk, fcntl.LOCK_EX)
                rep = json.load(open(REPORT)) if REPORT.exists() else {}
                rep[n] = r
                json.dump(rep, open(REPORT, "w"), indent=1)
                fcntl.flock(lk, fcntl.LOCK_UN)


if __name__ == "__main__":
    main()
