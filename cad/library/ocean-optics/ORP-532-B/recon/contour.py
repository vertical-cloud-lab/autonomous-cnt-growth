"""Contour least squares: fit the camera (and optionally model parameters) so that the model's occluding
contour lies on the photo's silhouette boundary.

Why: IoU is piecewise constant in the pose (pixels flip one at a time) and Powell stalls in its steps.
Here the model's contour generators (mesh edges between a front- and a back-facing triangle) are
sampled every ~1.5 px; samples that lie on the outer boundary of the rasterized silhouette are kept
(visibility), and each contributes its signed distance to the photo mask's boundary (bilinear on the
signed distance field, so the residual is continuous in the parameters). Keypoints add their pixel
error with a weight. scipy least_squares with a soft-L1 loss (2 px scale) solves it; the sample set is
re-extracted and the solve repeated until the pose stops moving (an ICP-like loop).

Uncertainty: the Gauss-Newton covariance of the parameters, scaled by the residual variance and
inflated by sqrt(correlation length / sample spacing) because neighboring contour samples share
segmentation error (taken as 15 px of contour); fit_views.py adds a jackknife over part groups.
"""
from __future__ import annotations

import cv2
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

import camfit as C


def weld(V, F, tol=1e-5):
    Vw, inv = np.unique(np.round(V / tol) * tol, axis=0, return_inverse=True)
    inv = inv.ravel()
    F = inv[F]
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    F = F[ok]
    N = np.cross(Vw[F[:, 1]] - Vw[F[:, 0]], Vw[F[:, 2]] - Vw[F[:, 0]])
    n = np.linalg.norm(N, axis=1)
    keep = n > 1e-12
    return Vw, F[keep], N[keep] / n[keep, None]


class Contour:
    """Edges with their two adjacent faces, per part, for contour-generator extraction."""

    def __init__(self, meshes, names=None):
        self.parts = {}
        for name, m in meshes.items():
            if names is not None and name not in names:
                continue
            V, F, N = weld(m["V"], m["F"])
            E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
            E = np.sort(E, axis=1)
            fid = np.tile(np.arange(len(F)), 3)
            o = np.lexsort((E[:, 1], E[:, 0]))
            E, fid = E[o], fid[o]
            eq = (E[1:] == E[:-1]).all(1)
            i = np.nonzero(eq)[0]
            pairs = (E[i], fid[i], fid[i + 1])
            single = np.ones(len(E), bool)
            single[i] = False
            single[i + 1] = False
            self.parts[name] = {"V": V, "F": F, "N": N, "E": pairs[0], "fa": pairs[1], "fb": pairs[2],
                                "Eb": E[single], "V0": V[F[:, 0]]}

    def generators(self, cam):
        """3D segments (A, B) of the contour generators seen from camera center cam (part frame)."""
        A, B, tag = [], [], []
        for name, p in self.parts.items():
            front = ((cam - p["V0"]) * p["N"]).sum(1) > 0
            s = front[p["fa"]] != front[p["fb"]]
            A.append(p["V"][p["E"][s, 0]]); B.append(p["V"][p["E"][s, 1]])
            A.append(p["V"][p["Eb"][:, 0]]); B.append(p["V"][p["Eb"][:, 1]])
            tag += [name] * (int(s.sum()) + len(p["Eb"]))
        return np.concatenate(A), np.concatenate(B), np.array(tag)


def sdf(mask):
    m = mask.astype(np.uint8)
    out = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
    ins = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    sign = np.where(m > 0, 0.5, -0.5).astype(np.float32)   # ~0 on the boundary between pixels
    return (out - ins + sign).astype(np.float32)


def sample_contour(con, ms, p, cx, cy, shape, roi, step=1.5, vis_tol=1.2):
    """Fixed 3D sample points on the visible outer contour at pose p (rvec, t, f)."""
    cam = -C.rodrigues(p[:3]).T @ p[3:6]
    A, B, tag = con.generators(cam)
    uA, _ = C.project(A, p[:3], p[3:6], p[6], cx, cy)
    uB, _ = C.project(B, p[:3], p[3:6], p[6], cx, cy)
    L = np.linalg.norm(uB - uA, axis=1)
    k = np.maximum(1, np.ceil(L / step)).astype(int)
    idx = np.repeat(np.arange(len(A)), k)
    s = np.concatenate([(np.arange(n) + 0.5) / n for n in k])
    X = A[idx] + s[:, None] * (B[idx] - A[idx])
    u, _ = C.project(X, p[:3], p[3:6], p[6], cx, cy)
    H, W = shape
    sil = C.rasterize(ms, p[:3], p[3:6], p[6], cx, cy, shape) > 0
    s8 = sil.astype(np.uint8)
    edge = (s8 - cv2.erode(s8, np.ones((3, 3), np.uint8))) > 0
    dt = cv2.distanceTransform((~edge).astype(np.uint8), cv2.DIST_L2, 5)
    inb = (u[:, 0] >= 1) & (u[:, 0] < W - 2) & (u[:, 1] >= 1) & (u[:, 1] < H - 2)
    ui = np.clip(np.round(u).astype(int), 0, [W - 1, H - 1])
    vis = inb & (dt[ui[:, 1], ui[:, 0]] <= vis_tol)
    roi_e = cv2.erode(roi.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    vis &= roi_e[ui[:, 1], ui[:, 0]]
    return X[vis], tag[idx][vis], sil


def solve(con, ms, mask, roi, p0, cx, cy, X_kp=None, uv_kp=None, w_kp=1.0, fit_f=True, outer=8, step=1.5,
          loss_scale=2.0, affine=None, d0=None, d_scale=None, verbose=False, d_bounds=None, rev_region=None, w_rev=1.0):
    """Least squares over pose (+ f) (+ model parameters d).

    affine(d) -> {part name: (M 3x3, b 3)} maps each part's vertices for parameter vector d (a diameter
    as a radial scale about the probe axis, a length as a shift along it); parts not returned stay put.
    """
    H, W = mask.shape
    S = sdf(mask)
    p = np.asarray(p0, float).copy()
    nd = 0 if affine is None else len(d0)
    d = None if affine is None else np.asarray(d0, float).copy()
    X_kp = np.zeros((0, 3)) if X_kp is None else np.asarray(X_kp, float)
    uv_kp = np.zeros((0, 2)) if uv_kp is None else np.asarray(uv_kp, float)
    hist = []
    r = None
    rev_pts = None
    if rev_region is not None:
        m8 = mask.astype(np.uint8)
        e = ((m8 - cv2.erode(m8, np.ones((3, 3), np.uint8))) > 0) & rev_region & roi
        ys, xs_ = np.nonzero(e)
        rev_pts = np.stack([xs_, ys], 1).astype(float)
        if len(rev_pts) > 600:
            rev_pts = rev_pts[np.linspace(0, len(rev_pts) - 1, 600).astype(int)]

    def apply(dd, X, tags):
        if dd is None:
            return X
        out = X.copy()
        for name, (M, b) in affine(dd).items():
            sel = tags == name
            if sel.any():
                out[sel] = X[sel] @ np.asarray(M).T + b
        return out

    def deformed(dd):
        if dd is None:
            return ms
        out = dict(ms)
        for name, (M, b) in affine(dd).items():
            if name in ms:
                out[name] = dict(ms[name], V=ms[name]["V"] @ np.asarray(M).T + b)
        return out

    for it in range(outer):
        cur = deformed(d)
        c = con if affine is None else Contour(cur)
        Xd, tags, _ = sample_contour(c, cur, p, cx, cy, (H, W), roi, step)
        if len(Xd) < 20:
            break
        # back to the undeformed model frame, so apply(d) maps them for any d
        X0 = Xd.copy()
        if affine is not None:
            for name, (M, b) in affine(d).items():
                sel = tags == name
                if sel.any():
                    X0[sel] = (Xd[sel] - b) @ np.linalg.inv(np.asarray(M)).T
        nf = 7 if fit_f else 6

        def resid(z):
            q = p.copy(); q[:nf] = z[:nf]
            X = apply(z[nf:] if nd else None, X0, tags)
            u, _ = C.project(X, q[:3], q[3:6], q[6], cx, cy)
            rr = map_coordinates(S, [u[:, 1], u[:, 0]], order=1, mode="nearest")
            if len(X_kp):
                pk, _ = C.project(X_kp, q[:3], q[3:6], q[6], cx, cy)
                rr = np.r_[rr, w_kp * (pk - uv_kp).ravel()]
            return rr

        if rev_pts is not None:
            base = resid

            def resid(z, base=base):
                q = p.copy(); q[:nf] = z[:nf]
                X = apply(z[nf:] if nd else None, X0, tags)
                u, _ = C.project(X, q[:3], q[3:6], q[6], cx, cy)
                dist, _ = cKDTree(u).query(rev_pts)
                return np.r_[base(z), w_rev * dist]
        z0 = np.r_[p[:nf], d if nd else []]
        xs = np.r_[0.002, 0.002, 0.002, 0.05, 0.05, 0.5, [p[6] * 0.01] if fit_f else [], d_scale if nd else []]
        lb = np.full(len(z0), -np.inf); ub = np.full(len(z0), np.inf)
        if nd and d_bounds is not None:
            lb[nf:], ub[nf:] = np.asarray(d_bounds, float).T
            z0 = np.clip(z0, lb + 1e-9, ub - 1e-9)
        r = least_squares(resid, z0, x_scale=xs, loss="soft_l1", f_scale=loss_scale, max_nfev=300, bounds=(lb, ub))
        moved = float(np.abs((r.x - z0) / xs).max())
        p = p.copy(); p[:nf] = r.x[:nf]
        if nd:
            d = r.x[nf:]
        n = len(Xd)
        hist.append((n, float(np.sqrt(np.mean(r.fun[:n] ** 2))), moved))
        if verbose:
            print("  outer %d  samples %d  contour rms %.2f px  moved %.2f  f %.1f" % (it, n, hist[-1][1], moved, p[6]),
                  "" if not nd else np.round(d, 3))
        if moved < 0.05:
            break
    if r is None:
        return {"p": p, "d": d, "cov": None, "rms_px": float("nan"), "n_samples": 0, "hist": hist}
    J = r.jac / xs[None, :]
    rr = r.fun
    dof = max(len(rr) - len(r.x), 1)
    s2 = float((rr ** 2).sum() / dof)
    try:
        cov = np.linalg.inv(J.T @ J) * s2 * (15.0 / step)
    except np.linalg.LinAlgError:
        cov = np.full((len(r.x), len(r.x)), np.nan)
    n = hist[-1][0]
    res = r.fun[:n]
    return {"p": p, "d": d, "cov": cov, "rms_px": hist[-1][1], "n_samples": n, "hist": hist,
            "median_abs_px": float(np.median(np.abs(res))), "p90_abs_px": float(np.percentile(np.abs(res), 90)),
            "per_part_rms_px": {t: float(np.sqrt(np.mean(res[tags == t] ** 2))) for t in np.unique(tags)}}
