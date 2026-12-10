#!/usr/bin/env python3
"""Model-based bundle adjustment of the G200X reconstruction.

Every reference view (KLA's renders, the NSYSU photos, frames of KLA's video) has hand-annotated, edge-refined
image points of named model features (annotations.yaml; pixel coordinates only, the images are never committed).
This fits, jointly, the shared model parameters (model_points.START) and one pinhole camera per view (focal
length, rotation, translation; principal point and one radial term for photos and video; the lid angle for views
with the lid up), minimizing the reprojection error. W = 813 mm is fixed, so it sets the scale.

    python fit_views.py annotations.yaml --params D,zc,... --out fit_result.yaml
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_points as mp  # noqa: E402


def rodrigues(r):
    th = np.linalg.norm(r)
    if th < 1e-12:
        return np.eye(3)
    k = r / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def rodrigues_inv(R):
    import cv2
    return cv2.Rodrigues(np.asarray(R, float))[0].ravel()


def project(X, cam):
    R = rodrigues(cam["r"])
    Xc = X @ R.T + cam["t"]
    x, y = Xc[:, 0] / Xc[:, 2], Xc[:, 1] / Xc[:, 2]
    r2 = x * x + y * y
    d = 1 + cam.get("k1", 0.0) * r2
    return np.stack([cam["f"] * x * d + cam["cx"], cam["f"] * cam.get("asp", 1.0) * y * d + cam["cy"]], 1), Xc[:, 2]


def pnp_init(X, uv, w, h, f0=None):
    """Camera from correspondences: solvePnP (SQPnP) over a 1-D scan of the focal length, principal point at the
    image center; returns the focal length with the smallest reprojection error."""
    import cv2
    best = None
    fs = [f0] if f0 else list(np.geomspace(0.5 * max(w, h), 12 * max(w, h), 60))
    for f in fs:
        K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1.0]])
        ok, r, t = cv2.solvePnP(X.astype(np.float64), uv.astype(np.float64), K, None, flags=cv2.SOLVEPNP_SQPNP)
        if not ok:
            continue
        ok, r, t = cv2.solvePnP(X.astype(np.float64), uv.astype(np.float64), K, None, r, t, True,
                                flags=cv2.SOLVEPNP_ITERATIVE)
        pr, _ = cv2.projectPoints(X.astype(np.float64), r, t, K, None)
        e = float(np.sqrt(np.mean(np.sum((pr[:, 0] - uv) ** 2, 1))))
        if best is None or e < best[0]:
            best = (e, f, r.ravel(), t.ravel())
    e, f, r, t = best
    return dict(f=f, r=r, t=t, cx=w / 2, cy=h / 2, init_rms=e)


class Problem:
    def __init__(self, ann, params, fixed=None):
        self.views = ann["views"]
        self.names = list(self.views)
        # clips: frames of one video shot whose camera intrinsics and relative poses come from SfM (pycolmap);
        # the unknowns are one similarity (rotation, translation, log scale) from the model frame to the SfM frame
        self.clips = ann.get("clips") or {}
        for c in self.clips.values():
            if "poses_file" in c and "poses" not in c:
                import json
                c.update({k: v for k, v in json.load(open(c["poses_file"])).items() if k not in c or k == "poses"})
        self.params = params
        self.base = dict(mp.START)
        if fixed:
            self.base.update(fixed)
        self.layout = []          # (kind, view, key) for every unknown
        for k in params:
            self.layout.append(("p", None, k))
        for cl, c in self.clips.items():
            for k in ["r0", "r1", "r2", "t0", "t1", "t2", "ls"] + (["f"] if c.get("fit_f") else []):
                self.layout.append(("s", cl, k))
        for v in self.names:
            spec = self.views[v]
            if spec.get("clip"):
                continue
            keys = ["f", "r0", "r1", "r2", "t0", "t1", "t2"]
            if spec.get("free_pp"):
                keys += ["cx", "cy"]
            if spec.get("free_k1"):
                keys += ["k1"]
            if spec.get("free_asp"):
                keys += ["asp"]
            if spec.get("lid", 0) not in (0, None) and spec.get("fit_lid", True):
                keys += ["lid"]
            for k in keys:
                self.layout.append(("c", v, k))

    def unpack(self, x):
        p = dict(self.base); cams = {}
        for v in self.names:
            s = self.views[v]
            cams[v] = dict(f=None, r=np.zeros(3), t=np.zeros(3), cx=s["size"][0] / 2, cy=s["size"][1] / 2,
                           k1=float(s.get("k1", 0.0)), asp=1.0, lid=float(s.get("lid", 0) or 0))
        sim = {cl: dict(r=np.zeros(3), t=np.zeros(3), ls=0.0, f=c["f"]) for cl, c in self.clips.items()}
        for val, (kind, v, k) in zip(x, self.layout):
            if kind == "p":
                p[k] = val
            elif kind == "s":
                if k in ("ls", "f"):
                    sim[v][k] = val
                else:
                    a = "r" if k[0] == "r" else "t"; sim[v][a] = sim[v][a].copy(); sim[v][a][int(k[1])] = val
            else:
                c = cams[v]
                if k[0] == "r" and k != "r":
                    c["r"] = c["r"].copy(); c["r"][int(k[1])] = val
                elif k[0] == "t" and len(k) == 2:
                    c["t"] = c["t"].copy(); c["t"][int(k[1])] = val
                else:
                    c[k] = val
        for v in self.names:
            s_ = self.views[v]
            if not s_.get("clip"):
                continue
            cl = self.clips[s_["clip"]]; sm = sim[s_["clip"]]
            pr = cl["poses"][s_["frame"]]
            Ri = rodrigues(np.asarray(pr[:3])); ti = np.asarray(pr[3:6]); Rs = rodrigues(sm["r"]); sc = np.exp(sm["ls"])
            R = Ri @ Rs; t = (Ri @ sm["t"] + ti) / sc
            cams[v].update(f=sm["f"], r=rodrigues_inv(R), t=t, cx=cl["cx"], cy=cl["cy"], k1=cl.get("k1", 0.0))
        self._sim = sim
        return p, cams

    def pack(self, p, cams):
        x = []
        for kind, v, k in self.layout:
            if kind == "p":
                x.append(p[k])
            elif kind == "s":
                sm = self.sim0[v]
                x.append(sm[k] if k in ("ls", "f") else sm["r" if k[0] == "r" else "t"][int(k[1])])
            else:
                c = cams[v]
                if k[0] == "r" and len(k) == 2:
                    x.append(c["r"][int(k[1])])
                elif k[0] == "t" and len(k) == 2:
                    x.append(c["t"][int(k[1])])
                else:
                    x.append(c[k])
        return np.asarray(x, float)

    def residuals(self, x, per_view=False):
        p, cams = self.unpack(x)
        res, out = [], {}
        for v in self.names:
            s = self.views[v]; c = cams[v]
            P3 = mp.points(p, c["lid"])
            names = [n for n in s["points"] if n in P3]
            X = np.array([P3[n] for n in names])
            uv = np.array([s["points"][n][:2] for n in names], float)
            sig = np.array([s["points"][n][2] if len(s["points"][n]) > 2 else s.get("sigma", 1.5) for n in names])
            pr, z = project(X, c)
            r = (pr - uv) / sig[:, None]
            res.append(r.ravel())
            out[v] = dict(names=names, err=pr - uv, z=z, line_err=[])
            # line observations: an image segment [x0, y0, x1, y1(, sigma)] on the projection of the model edge A-B
            for ln, seg in (s.get("lines") or {}).items():
                a_, b_ = ln.split("-")[:2]
                if a_ not in P3 or b_ not in P3:
                    continue
                pab, _ = project(np.array([P3[a_], P3[b_]]), c)
                d = pab[1] - pab[0]; nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-12)
                e = np.array([[seg[0], seg[1]], [seg[2], seg[3]]], float)
                dist = (e - pab[0]) @ nrm
                sg = seg[4] if len(seg) > 4 else s.get("line_sigma", 1.0)
                res.append(dist / sg)
                out[v]["line_err"].append((ln, float(np.sqrt(np.mean(dist ** 2)))))
            # weak priors
            if s.get("free_pp"):
                w, h = s["size"]
                res.append(np.array([(c["cx"] - w / 2) / (0.05 * w), (c["cy"] - h / 2) / (0.05 * h)]))
            if s.get("free_k1"):
                res.append(np.array([c["k1"] / s.get("k1_sigma", 0.5)]))
            if s.get("free_asp"):
                res.append(np.array([(c["asp"] - 1.0) / s.get("asp_sigma", 0.05)]))
            if s.get("f_prior"):          # [value, sigma]: e.g. another clip's calibration of the same lens
                res.append(np.array([(c["f"] - s["f_prior"][0]) / s["f_prior"][1]]))
        for cl, c in self.clips.items():
            if c.get("fit_f"):
                res.append(np.array([(self._sim[cl]["f"] - c["f"]) / c.get("f_sigma", 0.02 * c["f"])]))
        for k, (mu, sd) in (self.priors or {}).items():
            res.append(np.array([(p[k] - mu) / sd]))
        r = np.concatenate(res)
        return (r, out) if per_view else r

    priors = None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("annotations")
    ap.add_argument("--params", default="D,zc,fy,lip_z,slant_y,tz,hy,sz,y6")
    ap.add_argument("--views", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--loss", default="linear")
    ap.add_argument("--init", default="", help="start from the parameters of an earlier fit result")
    a = ap.parse_args(argv)
    ann = yaml.safe_load(open(a.annotations))
    if a.views:
        keep = a.views.split(",")
        ann["views"] = {k: v for k, v in ann["views"].items() if k in keep}
        used = {v.get("clip") for v in ann["views"].values()}
        ann["clips"] = {k: v for k, v in (ann.get("clips") or {}).items() if k in used}
    params = [k for k in a.params.split(",") if k]
    prob = Problem(ann, params, ann.get("fixed"))
    prob.priors = {k: tuple(v) for k, v in (ann.get("priors") or {}).items() if k in params}
    # initialize cameras by PnP on the start model (or on an earlier fit's parameters)
    p0 = dict(prob.base)
    init = yaml.safe_load(open(a.init)) if a.init else None
    if init:
        p0.update({k: v[0] for k, v in init["params"].items()})
        # parameters the earlier fit solved for but this one holds keep the earlier values
        prob.base.update({k: v[0] for k, v in init["params"].items() if k not in params and k not in (ann.get("fixed") or {})})
    cams = {}
    for v in prob.names:
        s = prob.views[v]
        if s.get("clip"):
            cams[v] = dict(f=1.0, r=np.zeros(3), t=np.zeros(3), cx=0.0, cy=0.0, k1=0.0, lid=0.0)
            continue
        P3 = mp.points(p0, float(s.get("lid", 0) or 0))
        names = [n for n in s["points"] if n in P3]
        X = np.array([P3[n] for n in names]); uv = np.array([s["points"][n][:2] for n in names], float)
        if init and v in init["views"]:
            iv = init["views"][v]
            c = dict(f=iv["f_px"][0], r=np.array(iv["r"], float), t=np.array(iv["t"], float), cx=iv["cx"], cy=iv["cy"],
                     init_rms=-1.0)
            cams[v] = dict(c, k1=iv.get("k1", 0.0), asp=(iv.get("asp", 1.0)[0] if isinstance(iv.get("asp"), list) else iv.get("asp", 1.0)), lid=float(iv["lid_deg"][0]) if s.get("lid") else 0.0)
            print(v, "init from", a.init)
            continue
        c = pnp_init(X, uv, *s["size"], s.get("f0"))
        print(v, "init f", round(c["f"], 1), "rms", round(c["init_rms"], 2))
        if not s.get("free_pp"):
            c["cx"], c["cy"] = s["size"][0] / 2, s["size"][1] / 2
        c["k1"] = float(s.get("k1", 0.0)); c["asp"] = 1.0; c["lid"] = float(s.get("lid", 0) or 0)
        if s.get("f0"):
            c["f"] = s["f0"]
        cams[v] = c
    prob.sim0 = {}
    for cl, c in prob.clips.items():
        fr = [v for v in prob.names if prob.views[v].get("clip") == cl]
        Cs, cs, Rcs = [], [], []
        for v in (fr[0], fr[-1]):
            s = prob.views[v]
            P3 = mp.points(p0, 0.0)
            pts = {n: q for n, q in s["points"].items() if n in P3}
            X = np.array([P3[n] for n in pts]); uv = np.array([q[:2] for q in pts.values()], float)
            import cv2
            K = np.array([[c["f"], 0, c["cx"]], [0, c["f"], c["cy"]], [0, 0, 1.0]])
            dist = np.array([c.get("k1", 0.0), 0, 0, 0])
            ok, r, t = cv2.solvePnP(X, uv, K, dist, flags=cv2.SOLVEPNP_SQPNP)
            ok, r, t = cv2.solvePnP(X, uv, K, dist, r, t, True, flags=cv2.SOLVEPNP_ITERATIVE)
            Rc = rodrigues(r.ravel()); Cs.append(-Rc.T @ t.ravel()); Rcs.append((Rc, t.ravel()))
            pr = c["poses"][s["frame"]]; Ri = rodrigues(np.asarray(pr[:3])); cs.append(-Ri.T @ np.asarray(pr[3:6]))
        sc = np.linalg.norm(cs[1] - cs[0]) / max(np.linalg.norm(Cs[1] - Cs[0]), 1e-9)
        pr = c["poses"][prob.views[fr[0]]["frame"]]; Ri = rodrigues(np.asarray(pr[:3])); ti = np.asarray(pr[3:6])
        Rc, tc = Rcs[0]
        Rs = Ri.T @ Rc; ts = Ri.T @ (sc * tc - ti)
        prob.sim0[cl] = dict(r=rodrigues_inv(Rs), t=ts, ls=float(np.log(sc)), f=c["f"])
        print(cl, "init scale", round(sc, 6), "baseline mm", round(float(np.linalg.norm(Cs[1] - Cs[0])), 1))
    x0 = prob.pack(p0, cams)
    # first cameras only, then everything
    lay = prob.layout
    cam_idx = [i for i, l in enumerate(lay) if l[0] in ("c", "s")]

    def rcam(xc):
        x = x0.copy(); x[cam_idx] = xc
        return prob.residuals(x)
    s1 = least_squares(rcam, x0[cam_idx], method="lm" if len(cam_idx) < 400 else "trf", max_nfev=20000)
    x0[cam_idx] = s1.x
    sol = least_squares(prob.residuals, x0, loss=a.loss, f_scale=2.0, max_nfev=50000, x_scale="jac")
    r, out = prob.residuals(sol.x, per_view=True)
    J = sol.jac
    dof = max(len(r) - len(sol.x), 1)
    chi2 = float(np.sum(r ** 2)); s2 = chi2 / dof
    try:
        cov = np.linalg.pinv(J.T @ J) * max(s2, 1.0)
        sd = np.sqrt(np.clip(np.diag(cov), 0, None))
    except Exception:
        sd = np.full(len(sol.x), np.nan)
    p, cams = prob.unpack(sol.x)
    res = {"chi2_reduced": round(s2, 3), "dof": dof, "params": {}, "views": {}}
    for i, (kind, v, k) in enumerate(lay):
        if kind == "p":
            res["params"][k] = [round(float(sol.x[i]), 2), round(float(sd[i]), 2)]
    for v in prob.names:
        e = out[v]["err"]; c = cams[v]
        sdv = {k: float(sd[i]) for i, (kind, vv, k) in enumerate(lay) if vv == v}
        le = out[v]["line_err"]
        rms = float(np.sqrt(np.mean(np.sum(e ** 2, 1)))) if len(e) else 0.0
        res["views"][v] = {"rms_px": round(rms, 2), "max_px": round(float(np.max(np.hypot(*e.T))), 2) if len(e) else 0.0,
                           "n": len(e), "f_px": [round(float(c["f"]), 1), round(sdv.get("f", 0), 1)],
                           "cx": round(float(c["cx"]), 1), "cy": round(float(c["cy"]), 1),
                           "k1": round(float(c.get("k1", 0)), 4), "asp": [round(float(c.get("asp", 1.0)), 5), round(sdv.get("asp", 0), 5)],
                           "lid_deg": [round(float(c["lid"]), 2), round(sdv.get("lid", 0), 2)],
                           "r": [round(float(t), 6) for t in c["r"]], "t": [round(float(t), 2) for t in c["t"]],
                           "line_rms_px": round(float(np.sqrt(np.mean([q[1] ** 2 for q in le]))), 2) if le else None,
                           "n_lines": len(le),
                           "worst_lines": sorted(((round(q[1], 2), q[0]) for q in le), reverse=True)[:4],
                           "worst": sorted(((round(float(np.hypot(*ee)), 2), n) for n, ee in zip(out[v]["names"], e)),
                                           reverse=True)[:4]}
    for cl in prob.clips:
        sdc = {k: float(sd[i]) for i, (kind, vv, k) in enumerate(lay) if kind == "s" and vv == cl}
        res.setdefault("clips", {})[cl] = {"f_px": [round(float(prob._sim[cl]["f"]), 1), round(sdc.get("f", 0.0), 1)],
                                           "mm_per_sfm_unit": round(float(np.exp(-prob._sim[cl]["ls"])), 3)}
    txt = yaml.safe_dump(res, sort_keys=False, width=140)
    print(txt)
    if a.out:
        Path(a.out).write_text(txt)
    return res


if __name__ == "__main__":
    main()
