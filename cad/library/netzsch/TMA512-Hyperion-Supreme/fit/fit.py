"""Fit cameras and the reconstruction's dimensions to landmarks measured in NETZSCH's renders and video.

    python fit/fit.py                      # fit, print the table, write fit/fit_result.json
    python fit/fit.py --views V1 V6        # a subset of views

fit/landmarks.yaml holds the measurements: for each reference view, the image size, a rough initial
camera and the observed pixel positions of named features of geom.py (points, lines, cylinder edges).
The pixel values are our measurements of third-party images; the images themselves are not in the repo
(they are cited by URL and timestamp in part.yaml).

Model: pinhole camera per view (focal length in pixels, rotation, translation; principal point at the
image center unless the view frees it; renders have no lens distortion, video frames may fit k1). One
set of instrument dimensions shared by all views. Published dimensions enter as priors (W and D = 600
mm, sigma 5 mm, from NETZSCH Japan's brochure); every other fitted dimension has a weak prior (its
starting value, sigma 30 to 80 mm) so a dimension no view constrains stays where it started and shows a
large uncertainty instead of drifting. Uncertainties are 1-sigma from the Jacobian at the solution,
scaled by the residual standard deviation.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import geom  # noqa: E402

# Fitted dimensions: name -> (prior sigma in mm). Published values get tight priors.
FREE = {
    "W": 5.0, "D": 5.0,
    "h_foot": 30.0, "z_plinth_top": 30.0, "Hb": 40.0, "deck_drop_back": 30.0, "plinth_inset": 10.0,
    "bar_h": 10.0, "foot_dx": 40.0, "foot_dy": 40.0,
    "bz_w_top": 60.0, "bz_w_bot": 60.0, "bz_z_top": 40.0, "bz_z_bot": 40.0, "bz_prot": 30.0,
    "scr_w": 40.0, "scr_h": 40.0, "scr_z_top": 40.0, "scr_tilt": 20.0, "scr_recess": 15.0,
    "xs": 80.0, "ys": 80.0, "mh_d": 50.0,
    "f_d_ring": 50.0, "f_d_band": 50.0, "f_z_bot": 60.0, "f_h_ring_bot": 40.0, "f_h_band": 60.0,
    "f_h_ring_top": 40.0, "sic_cap_d": 40.0, "sic_cap_h": 40.0, "sic_cap_dx": 20.0,
    "f2_dx": 60.0, "f2_dy": 80.0, "f2_d_ring": 50.0, "f2_d_band": 50.0, "f2_z_bot": 60.0,
    "f2_h_ring_bot": 40.0, "f2_h_band": 60.0, "f2_h_ring_top": 40.0,
    "col_dx": 80.0, "col_dy": 100.0, "col_d": 40.0, "tw_dx": 80.0, "tw_dy": 100.0, "tw_w": 60.0, "tw_d": 60.0, "tw_h_above_deck": 120.0,
    "tw_cap_t": 15.0, "tb_h": 20.0, "tb_ext": 60.0, "arm_dy0": 40.0, "sel_dh": 30.0, "mh_dx": 20.0,
    "gd_d": 60.0, "gd_z": 60.0, "kf_y": 60.0, "kf_z": 60.0, "kf_d": 30.0,
    "seam_z0": 40.0, "seam_z1": 40.0,
}
PUBLISHED = {"W": 600.0, "D": 600.0}
# Prior centers: the first reading of the sources (scaled by eye from the renders), fixed here so that a
# re-run starting from the fitted geom.P defaults does not count the fit twice.
PRIOR_CENTER = {
    "tw_cap_t": 33.0, "tb_h": 40.0, "tb_ext": 60.0, "arm_dy0": -55.0, "sel_dh": 0.0, "mh_dx": 0.0,
    "h_foot": 21.0, "z_plinth_top": 67.5, "Hb": 272.0, "deck_drop_back": 0.0, "plinth_inset": 4.0,
    "bar_h": 7.0, "foot_dx": 52.0, "foot_dy": 48.0, "bz_w_top": 290.0, "bz_w_bot": 279.0, "bz_z_top": 282.0,
    "bz_z_bot": 124.0, "bz_prot": 24.0, "scr_w": 160.0, "scr_h": 88.0, "scr_z_top": 260.0, "scr_tilt": 15.0,
    "scr_recess": 4.0, "xs": -95.0, "ys": 250.0, "mh_d": 128.0, "f_d_ring": 158.0, "f_d_band": 151.0,
    "f_z_bot": 340.0, "f_h_ring_bot": 70.0, "f_h_band": 118.0, "f_h_ring_top": 70.0, "sic_cap_d": 108.0,
    "sic_cap_h": 72.0, "sic_cap_dx": 8.0, "f2_dx": 172.0, "f2_dy": 30.0, "f2_d_ring": 160.0,
    "f2_d_band": 154.0, "f2_z_bot": 352.0, "f2_h_ring_bot": 56.0, "f2_h_band": 100.0, "f2_h_ring_top": 60.0,
    "col_dx": -10.0, "col_dy": 150.0, "col_d": 70.0, "tw_dx": -95.0, "tw_dy": 150.0, "tw_w": 110.0,
    "tw_d": 120.0, "tw_h_above_deck": 420.0, "gd_d": 196.0, "gd_z": 382.0, "kf_y": 75.0, "kf_z": 238.0,
    "kf_d": 55.0, "seam_z0": 210.0, "seam_z1": 159.0,
}


def get_param(p, name):
    if name == "seam_z0":
        return p.seam_z[0]
    if name == "seam_z1":
        return p.seam_z[1]
    return getattr(p, name)


def set_params(p, names, vals):
    kw = {}
    seam = list(p.seam_z)
    for n, v in zip(names, vals):
        if n == "seam_z0":
            seam[0] = float(v)
        elif n == "seam_z1":
            seam[1] = float(v)
        else:
            kw[n] = float(v)
    kw["seam_z"] = tuple(seam)
    return replace(p, **kw)


# ---------------------------------------------------------------------------------- camera
def look_rotation(C, target, roll_deg=0.0):
    z = np.asarray(target, float) - np.asarray(C, float)
    z /= np.linalg.norm(z)
    x = np.cross(z, [0, 0, 1.0])
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    R = np.vstack([x, y, z])
    if roll_deg:
        c, s = math.cos(math.radians(roll_deg)), math.sin(math.radians(roll_deg))
        R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) @ R
    return R


def rodrigues(r):
    th = np.linalg.norm(r)
    if th < 1e-12:
        return np.eye(3)
    k = r / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K


def rot_to_vec(R):
    th = math.acos(max(-1.0, min(1.0, (np.trace(R) - 1) / 2)))
    if th < 1e-9:
        return np.zeros(3)
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * math.sin(th))
    return v * th


class Cam:
    """x_cam = R (X - C); u = f x/z + cx (+ radial k1)."""

    def __init__(self, f, R, C, cx, cy, k1=0.0):
        self.f, self.R, self.C, self.cx, self.cy, self.k1 = f, R, np.asarray(C, float), cx, cy, k1

    def project(self, X):
        Xc = (self.R @ (np.asarray(X, float) - self.C).T).T if np.ndim(X) == 2 else self.R @ (np.asarray(X, float) - self.C)
        if np.ndim(Xc) == 1:
            x, y = Xc[0] / Xc[2], Xc[1] / Xc[2]
            r2 = x * x + y * y
            d = 1 + self.k1 * r2
            return np.array([self.f * x * d + self.cx, self.f * y * d + self.cy])
        x, y = Xc[:, 0] / Xc[:, 2], Xc[:, 1] / Xc[:, 2]
        d = 1 + self.k1 * (x * x + y * y)
        return np.stack([self.f * x * d + self.cx, self.f * y * d + self.cy], 1)

    def angles(self):
        fwd = self.R[2]
        az = math.degrees(math.atan2(-fwd[0], fwd[1]))   # camera azimuth: + = camera to the instrument's right
        el = math.degrees(math.asin(-fwd[2]))            # + = looking down
        return az, el


def cam_from_vec(v, view):
    """Camera parameter vector: [log f, rx, ry, rz, Cx, Cy, Cz, (dcx, dcy), (k1)]."""
    f = math.exp(v[0])
    R = rodrigues(v[1:4])
    C = v[4:7]
    i = 7
    cx, cy = view["size"][0] / 2, view["size"][1] / 2
    if view.get("free_pp"):
        cx, cy = cx + v[i], cy + v[i + 1]
        i += 2
    k1 = v[i] if view.get("fit_k1") else 0.0
    return Cam(f, R, C, cx, cy, k1)


def cam_init_vec(view):
    ini = view["init"]
    t = np.array(ini.get("target", [0, 300, 300]), float)
    az, el, dist = math.radians(ini["az"]), math.radians(ini["el"]), ini["dist"]
    C = t + dist * np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)])
    R = look_rotation(C, t, ini.get("roll", 0.0))
    v = [math.log(ini["f"]), *rot_to_vec(R), *C]
    if view.get("free_pp"):
        v += [0.0, 0.0]
    if view.get("fit_k1"):
        v += [0.0]
    return np.array(v, float)


# ---------------------------------------------------------------------------------- residuals
def obs_residual(ob, cam, L, LN, LM, sigma_px):
    w = 1.0 / (ob.get("sigma", sigma_px))
    if "id" in ob and ("u_min" in ob or "u_max" in ob):   # one-sided: the point is hidden behind something
        u = cam.project(L[ob["id"]])[0]
        if "u_min" in ob:
            return [min(0.0, u - ob["u_min"]) * w]
        return [max(0.0, u - ob["u_max"]) * w]
    if "id" in ob:
        uv = cam.project(L[ob["id"]])
        r = uv - np.array(ob["uv"], float)
        use = ob.get("use", "uv")
        if use == "u":
            return [r[0] * w]
        if use == "v":
            return [r[1] * w]
        return list(r * w)
    if "line" in ob:
        a, b = LN[ob["line"]]
        pa, pb = cam.project(a), cam.project(b)
        d = pb - pa
        n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-12)
        return [float(n @ (np.array(ob["uv"], float) - pa)) * w]
    if "limb" in ob:
        pts, side = geom.limb_point(LM[ob["limb"]], ob["side"], ob.get("frac", 0.5), cam.C)
        uvs = [cam.project(q) for q in pts]
        uv = min(uvs, key=lambda q: q[0]) if side == "L" else max(uvs, key=lambda q: q[0])
        r = [(uv[0] - ob["uv"][0]) * w]
        if ob.get("use", "u") == "uv":
            r.append((uv[1] - ob["uv"][1]) * w)
        return r
    raise ValueError(ob)


def build_problem(cfg, view_names, free_names, p0):
    views = [cfg["views"][n] | {"name": n} for n in view_names]
    cam_sizes = [len(cam_init_vec(v)) for v in views]
    x0 = [get_param(p0, n) for n in free_names]
    for v in views:
        x0 += list(cam_init_vec(v))
    x0 = np.array(x0, float)
    prior0 = np.array([PUBLISHED.get(n, PRIOR_CENTER.get(n, get_param(p0, n))) for n in free_names])
    sig = np.array([FREE[n] for n in free_names])
    sigma_px = cfg.get("sigma_px", 1.5)

    def unpack(x):
        p = set_params(p0, free_names, x[: len(free_names)])
        cams, i = [], len(free_names)
        for v, k in zip(views, cam_sizes):
            cams.append(cam_from_vec(x[i:i + k], v))
            i += k
        return p, cams

    def fun(x):
        p, cams = unpack(x)
        res = list((x[: len(free_names)] - prior0) / sig)
        for v, cam in zip(views, cams):
            ip = v.get("intrinsics_prior")      # e.g. SfM self-calibration of the same shot
            if ip:
                res.append((math.log(cam.f) - math.log(ip["f"])) / (ip["f_sd"] / ip["f"]))
                if v.get("fit_k1") and "k1" in ip:
                    res.append((cam.k1 - ip["k1"]) / ip["k1_sd"])
            pv = geom.for_config(p, view_config(v))
            L, LN, LM = geom.landmarks(pv), geom.lines(pv), geom.limbs(pv)
            for ob in v["obs"]:
                res += obs_residual(ob, cam, L, LN, LM, sigma_px)
        return np.array(res, float)

    return x0, fun, unpack, views


def view_config(v) -> str:
    return v.get("config") or v.get("silhouette", {}).get("config", "supreme")


def per_view_errors(views, cams, p, sigma_px):
    out = {}
    for v, cam in zip(views, cams):
        pv = geom.for_config(p, view_config(v))
        L, LN, LM = geom.landmarks(pv), geom.lines(pv), geom.limbs(pv)
        errs = []
        for ob in v["obs"]:
            r = np.array(obs_residual(ob | {"sigma": 1.0}, cam, L, LN, LM, 1.0))
            errs.append(float(np.sqrt(np.mean(r ** 2))))
        e = np.array(errs)
        az, el = cam.angles()
        out[v["name"]] = {
            "n_obs": len(errs), "rms_px": round(float(np.sqrt(np.mean(e ** 2))), 2),
            "max_px": round(float(e.max()), 2), "f_px": round(cam.f, 1),
            "fov_h_deg": round(2 * math.degrees(math.atan(v["size"][0] / 2 / cam.f)), 2),
            "cx": round(cam.cx, 1), "cy": round(cam.cy, 1), "k1": round(cam.k1, 4),
            "azimuth_deg": round(az, 2), "elevation_deg": round(el, 2),
            "camera_center_mm": [round(float(c), 1) for c in cam.C],
            "rvec": [round(float(c), 6) for c in rot_to_vec(cam.R)],
            "C_exact": [round(float(c), 3) for c in cam.C], "f_exact": round(cam.f, 3),
            "k1_exact": float(cam.k1), "cx_exact": float(cam.cx), "cy_exact": float(cam.cy),
            "worst": sorted(
                [(round(e_, 2), ob.get("id") or ob.get("line") or ob.get("limb")) for e_, ob in zip(errs, v["obs"])],
                reverse=True)[:4],
        }
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--landmarks", type=Path, default=HERE / "landmarks.yaml")
    ap.add_argument("--views", nargs="*", default=None)
    ap.add_argument("--out", type=Path, default=HERE / "fit_result.json")
    ap.add_argument("--free", nargs="*", default=None, help="dimensions to fit (default: all in FREE that the views touch)")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(a.landmarks.read_text())
    names = a.views or list(cfg["views"].keys())
    p0 = geom.P()
    free = a.free or cfg.get("free") or list(FREE.keys())
    x0, fun, unpack, views = build_problem(cfg, names, free, p0)
    sol = least_squares(fun, x0, method="trf", x_scale="jac", max_nfev=4000)
    p, cams = unpack(sol.x)
    J = sol.jac
    m, n = J.shape
    dof = max(m - n, 1)
    s2 = float(np.sum(sol.fun ** 2) / dof)
    try:
        cov = np.linalg.pinv(J.T @ J) * max(s2, 1.0)
        sd = np.sqrt(np.clip(np.diag(cov), 0, None))
    except Exception:  # pragma: no cover
        sd = np.full(n, np.nan)
    table = {}
    for i, nme in enumerate(free):
        prior_sd = FREE[nme]
        table[nme] = {"value": round(float(sol.x[i]), 2), "sd": round(float(sd[i]), 2),
                      "prior_center": PUBLISHED.get(nme, PRIOR_CENTER.get(nme)), "prior_sd": prior_sd,
                      "constrained": bool(sd[i] < 0.5 * prior_sd)}
    errs = per_view_errors(views, cams, p, cfg.get("sigma_px", 1.5))
    result = {"views": names, "cost": float(sol.cost), "dof": dof, "residual_sd_norm": round(math.sqrt(s2), 3),
              "params": table, "cameras": errs}
    a.out.write_text(json.dumps(result, indent=1))
    print(f"views {names}  dof {dof}  normalized residual sd {math.sqrt(s2):.3f}")
    for k, e in errs.items():
        print(f"  {k}: rms {e['rms_px']} px  max {e['max_px']}  f {e['f_px']} px  az {e['azimuth_deg']}  el {e['elevation_deg']}  worst {e['worst']}")
    for k, t in table.items():
        flag = "" if t["constrained"] else "   (prior-dominated)"
        print(f"  {k:16s} {t['value']:9.2f} +/- {t['sd']:6.2f}   prior {t['prior_center']}{flag}")
    return result


if __name__ == "__main__":
    main()
