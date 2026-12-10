"""Fit the dimensions the drawings leave out, in the calibrated views (recon/fit_report.json).

    python recon/fit_dims.py plugs P1 P2 V2_6.5      # FC plug nut, sleeve and armor sizes
    python recon/fit_dims.py body P1 P2 P3 V2_6.5    # body width, height, length relative to the drawing

Each run solves the camera pose again together with the dimension parameters (contour least squares,
recon/contour.py): the parameters act on the tessellated model as affine maps (a diameter as a radial
scale about its own axis, a length as a stretch along the probe axis with everything behind it shifted).
Per view the result is the value and a 1-sigma from the Gauss-Newton covariance, inflated for the
correlation of neighboring contour samples; views are combined by inverse-variance weighting, and the
scatter between views is reported next to it (when the scatter is larger, it is the uncertainty used).

Outcome (2026-12-10): "plugs" was abandoned (overlapping plugs, bending cables: the fit ran to its
bounds); recon/plug_profile.py measures the plugs. "body" is degenerate with the pose and f: the four
views scatter by +/- 5 % (fit_dims.json), so it cannot tell 23.24 from 24.4 mm; recon/side_residuals.py
is the decisive test. Kept for the record.

"body" is a consistency test, not a measurement: the drawing fixes the body, so the fitted scale
factors should come out at 1 within their uncertainty. The product sheet's 0.96 in. (24.4 mm) width
would be a factor 1.050 on the drawing's 23.238 mm.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import camfit as C  # noqa: E402
import contour as K  # noqa: E402
import fit_views as FV  # noqa: E402
from mesh import load_build, meshes  # noqa: E402

OUT = HERE / "fit_dims.json"


def plug_affine(b):
    """d = [nut_d, nut_len, sleeve_d, sleeve_len, cable_d] -> per-part affine maps (both plugs)."""
    d0 = np.array([b.v("plug_nut_d"), b.v("plug_nut_len"), b.v("plug_sleeve_d"), b.v("plug_sleeve_len"), b.v("cable_d")])
    z_nf = b.Z_THREAD_END + b.v("fc_thread_len") + 0.2
    z_nr0 = z_nf - d0[1]
    z_sr0 = z_nr0 - d0[3]

    def aff(d):
        out = {}
        z_nr = z_nf - d[1]
        z_sr = z_nr - d[3]
        for name, xa in b.FC_X.items():
            a = np.array([xa, 0.0, 0.0])
            for part, sr, sz, z_old, z_new in (("fc_nut_", d[0] / d0[0], d[1] / d0[1], z_nf, z_nf),
                                              ("fc_plug_", d[2] / d0[2], d[3] / d0[3], z_nr0, z_nr),
                                              ("armor_", d[4] / d0[4], 1.0, z_sr0, z_sr)):
                M = np.diag([sr, sr, sz])
                # x' = a + M (x - a - z_old e_z) + z_new e_z
                ref_old = a + np.array([0, 0, z_old])
                ref_new = a + np.array([0, 0, z_new])
                out[part + name] = (M, ref_new - M @ ref_old)
        return out
    return d0, aff, ["plug_nut_d", "plug_nut_len", "plug_sleeve_d", "plug_sleeve_len", "cable_d"]


def body_affine(b):
    """d = [width scale, height scale, length scale] about the body's width center, mid-height and front face."""
    d0 = np.array([1.0, 1.0, 1.0])
    xc, yc, zf = b.X_BODY_C, 0.5 * (b.Y_TOP + b.Y_BOT), b.Z_FRONT

    def aff(d):
        M = np.diag(d)
        ref = np.array([xc, yc, zf])
        return {n: (M, ref - M @ ref) for n in ("body_housing", "body_cover", "cover_screw_1", "cover_screw_2")}
    return d0, aff, ["body_w_scale", "body_h_scale", "body_len_scale"]


def stub_roi(b, p, cx, cy, shape, roi, stub):
    """Exclude the image beyond the modeled cable stub: per plug, the half-plane behind the stub's end."""
    H, W = shape
    z_nf = b.Z_THREAD_END + b.v("fc_thread_len") + 0.2
    z_end = z_nf - b.v("plug_nut_len") - b.v("plug_sleeve_len") - stub
    yy, xx = np.mgrid[0:H, 0:W]
    out = roi.copy()
    for xa in b.FC_X.values():
        P = np.array([[xa, 0, z_end], [xa, 0, z_end - 10.0]])
        u, _ = C.project(P, p[:3], p[3:6], p[6], cx, cy)
        dvec = u[1] - u[0]
        dvec /= np.linalg.norm(dvec)
        beyond = ((xx - u[0][0]) * dvec[0] + (yy - u[0][1]) * dvec[1]) > -1.0
        out &= ~beyond
    return out


def run(mode, views, b, cfgs, rep, stub=6.0):
    res = {}
    for vname in views:
        cfg = dict(cfgs[vname])
        img, mask, roi = FV.load_view(cfg)
        H, W = mask.shape
        cx, cy = rep[vname]["pp"]
        p = np.r_[rep[vname]["rvec"], rep[vname]["t"], rep[vname]["f"]]
        if mode == "plugs":
            ms = meshes(barrel=cfg.get("barrel", "standard"), fibers=True, markings=False, stub=stub, tol=0.04, ang=0.25, build=b)
            ms = {k: m for k, m in ms.items() if not k.startswith("fc_receptacle")}
            # the calibration excluded the plugs; here only the cable beyond the stub (and the view's own extra polygons)
            roi = np.ones((H, W), bool)
            for poly in cfg.get("exclude_dims", []):
                r8 = roi.astype(np.uint8)
                cv2.fillPoly(r8, [np.round(np.array(poly, float)).astype(np.int32)], 0)
                roi = r8 > 0
            roi = stub_roi(b, p, cx, cy, (H, W), roi, stub)
            d0, aff, names = plug_affine(b)
            dsc = np.array([0.2, 0.3, 0.2, 0.5, 0.1])
            bounds = [(6, 12), (4, 12), (5, 11), (5, 25), (3, 7)]
        else:
            ms = meshes(barrel=cfg.get("barrel", "standard"), fibers=True, markings=False, stub=1.0, tol=0.04, ang=0.25, build=b)
            ms = {k: m for k, m in ms.items() if not any(h in k for h in ("fc_nut", "fc_plug", "armor"))}
            d0, aff, names = body_affine(b)
            dsc = np.array([0.01, 0.01, 0.01])
            bounds = [(0.8, 1.2)] * 3
        # reverse term region: around the parts being sized (their silhouette at the start, dilated)
        sized = [n for n in aff(d0) if n in ms]
        reg = C.rasterize({n: ms[n] for n in sized}, p[:3], p[3:6], p[6], cx, cy, (H, W)) > 0
        reg = cv2.dilate(reg.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0
        r = K.solve(K.Contour(ms), ms, mask, roi, p, cx, cy, fit_f=True, affine=aff, d0=d0, d_scale=dsc, outer=10,
                    verbose=True, d_bounds=bounds, rev_region=reg, w_rev=1.0)
        nd = len(d0)
        sig = np.sqrt(np.diag(r["cov"])[-nd:])
        # IoU with the fitted dimensions, inside this ROI
        msd = dict(ms)
        for n, (M, bb) in aff(r["d"]).items():
            if n in msd:
                msd[n] = dict(msd[n], V=msd[n]["V"] @ M.T + bb)
        sil, j, md, p90 = FV.score(msd, mask, roi, r["p"], cx, cy)
        _, j0, md0, _ = FV.score(ms, mask, roi, r["p"], cx, cy)
        res[vname] = {"value": dict(zip(names, np.round(r["d"], 4).tolist())), "sigma": dict(zip(names, np.round(sig, 4).tolist())),
                      "f": float(r["p"][6]), "contour_rms_px": round(r["rms_px"], 2), "iou": round(j, 4), "iou_before": round(j0, 4),
                      "boundary_mean_px": round(md, 2), "n_samples": r["n_samples"],
                      "per_part_rms_px": {k: round(v, 2) for k, v in r["per_part_rms_px"].items()}}
        print(vname, json.dumps(res[vname]), flush=True)
        o = FV.overlay(img, sil, mask, roi)
        o.save(f"/tmp/fit-orp/{vname}_{mode}_overlay.png")
    # combine
    comb = {}
    names = list(next(iter(res.values()))["value"])
    for n in names:
        x = np.array([res[v]["value"][n] for v in res])
        s = np.array([res[v]["sigma"][n] for v in res])
        w = 1 / np.maximum(s, 1e-6) ** 2
        m = float((w * x).sum() / w.sum())
        se = float(np.sqrt(1 / w.sum()))
        scatter = float(x.std(ddof=1)) if len(x) > 1 else float("nan")
        comb[n] = {"mean": round(m, 4), "sigma_weighted": round(se, 4), "scatter_between_views": round(scatter, 4),
                   "sigma_used": round(max(se, scatter if np.isfinite(scatter) else 0.0), 4), "views": len(x)}
    return {"per_view": res, "combined": comb}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["plugs", "body"])
    ap.add_argument("views", nargs="+")
    ap.add_argument("--stub", type=float, default=6.0)
    a = ap.parse_args()
    cfgs = yaml.safe_load(open(HERE / "views.yaml"))["views"]
    rep = json.load(open(HERE / "fit_report.json"))
    b = load_build()
    out = run(a.mode, a.views, b, cfgs, rep, a.stub)
    print(json.dumps(out["combined"], indent=1))
    allr = json.load(open(OUT)) if OUT.exists() else {}
    allr[a.mode] = out
    json.dump(allr, open(OUT, "w"), indent=1)


if __name__ == "__main__":
    main()
