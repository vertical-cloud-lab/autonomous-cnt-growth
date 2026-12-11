"""Joint camera fit per photo: silhouette IoU + detected keypoints (window corners); LED and screw held out."""
import sys, json
sys.path.insert(0, "/tmp/photo")
import numpy as np, cv2
from scipy.optimize import minimize
import val_photo_fit as F
W_KP = 0.0004   # cost per px^2 of mean squared keypoint error (5 px rms ~ 0.01 of IoU)


def corners_from_mask(sm, uv):
    cnt, _ = cv2.findContours(sm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)[:, 0, :].astype(float)
    lines = []
    for k in range(4):
        p0, p1 = uv[k], uv[(k + 1) % 4]; d = p1 - p0; L = np.linalg.norm(d); t = d / L; nrm = np.array([-t[1], t[0]])
        rel = c - p0; al = rel @ t; off = rel @ nrm
        sel = (al > 0.15 * L) & (al < 0.85 * L) & (np.abs(off) < 14)
        Q = c[sel] + 0.5; mu = Q.mean(0); _, _, vt = np.linalg.svd(Q - mu); lines.append((mu, vt[0]))
    out = []
    for k in range(4):
        (m1, d1), (m2, d2) = lines[k - 1], lines[k]
        s_ = np.linalg.solve(np.array([d1, -d2]).T, m2 - m1); out.append(m1 + s_[0] * d1)
    return np.array(out)


def joint_fit(obs, group, th0, kp3, kp2, steps, iters=3):
    up_obs = cv2.resize(obs.astype(np.uint8), (obs.shape[1] * F.UP, obs.shape[0] * F.UP), interpolation=cv2.INTER_NEAREST) > 0

    def cost(x):
        c = 1.0 - F.iou(F.hull_mask(x, group, obs.shape), up_obs)
        if len(kp3):
            uv, _ = F.project(kp3, x, obs.shape); c += W_KP * float(((uv - kp2) ** 2).sum(1).mean())
        return c
    x = np.array(th0, float); st = np.array(steps, float); best = None
    for it in range(iters):
        sim = np.vstack([x] + [x + np.eye(len(x))[i] * st[i] for i in range(len(x))])
        r = minimize(cost, x, method="Nelder-Mead", options=dict(initial_simplex=sim, xatol=1e-5, fatol=1e-7, maxiter=4000, maxfev=4000))
        x = r.x; st = st * 0.3
        if best is None or r.fun < best[1]: best = (r.x.copy(), r.fun)
    return best[0]


if __name__ == "__main__":
    fits = json.load(open("/tmp/photo/fits.json")); kp = json.load(open("/tmp/photo/kp.json")); out = {}
    names = ["win_tl", "win_tr", "win_br", "win_bl"]
    for n, r in fits.items():
        if n not in kp: continue
        g = r["group"]; th0 = np.array(r["theta"]); obs = F.fill(np.load(f"/tmp/photo/{g}_{n}.npy")); H, W = obs.shape
        sm = np.load(f"/tmp/photo/window_{n}.npy")
        uv0, _ = F.project(np.array([F.KP[k] for k in names]), th0, (H, W))
        det = corners_from_mask(sm, uv0)
        kp3 = np.array([F.KP[k] for k in names])
        # held-out points: LED and screw positions detected earlier (vec relative to the silhouette-only projection)
        held = {}
        for k in ("led", "screw"):
            if k in kp[n]["vec_px"]:
                u, _ = F.project(F.KP[k][None], th0, (H, W)); held[k] = u[0] + np.array(kp[n]["vec_px"][k])
        steps = [1.0, 1.0, 0.5, 0.2, 0.01, 1.5, 1.5]
        th = joint_fit(obs, g, th0, kp3, det, steps)
        full = F.full_mask(th, g, (H, W)); iou = F.iou(full, obs); rms, p95 = F.contour_rms(full, obs)
        uv, _ = F.project(kp3, th, (H, W)); e_win = np.linalg.norm(uv - det, axis=1)
        e_held = {k: float(np.linalg.norm(F.project(F.KP[k][None], th, (H, W))[0][0] - v)) for k, v in held.items()}
        k_mm = float(np.exp(th[4])); f, R, C, d = F.camera(th)
        allp = np.concatenate([e_win, list(e_held.values())])
        out[n] = dict(group=g, theta=[round(float(v), 5) for v in th], f_px=round(f, 1), distance_mm=round(d, 1), az_el_roll_deg=[round(float(v), 2) for v in th[:3]],
                      px_per_mm_at_target=round(k_mm, 4), iou=round(iou, 4), iou_silhouette_only_fit=r["iou_full"], contour_rms_px=round(rms, 2), contour_p95_px=round(p95, 1),
                      kp_fit_px={k: round(float(e), 2) for k, e in zip(names, e_win)}, kp_heldout_px={k: round(v, 2) for k, v in e_held.items()},
                      kp_rms_px=round(float(np.sqrt((allp ** 2).mean())), 2), kp_rms_mm=round(float(np.sqrt((allp ** 2).mean())) / k_mm, 2),
                      heldout_rms_mm=round(float(np.sqrt(np.mean(np.square(list(e_held.values()))))) / k_mm, 2) if e_held else None)
        np.save(f"/tmp/photo/full2_{g}_{n}.npy", full)
        print(n, out[n], flush=True)
    json.dump(out, open("/tmp/photo/fits2.json", "w"), indent=1)
