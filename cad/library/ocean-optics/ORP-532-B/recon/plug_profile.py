"""Radius profile r(z) of each FC plug and its cable, from the outer silhouette edge in a calibrated view.

    python recon/plug_profile.py P1 [P2 V2_6.5 ...]      # no views: P1 P2 V2_6.5, the set in the committed json

The two plugs sit 11.0 mm apart and overlap in most views, so a limb-to-limb width is not available;
each plug's *outer* limb is (the excitation plug's on the chamfered side, the collection plug's on the
straight side). With the calibrated pose (recon/fit_report.json), for each z along a plug axis:
  1. project the axis point and the unit image normal to the projected axis, pointing to the plug's outer side;
  2. scan the mask outward along that normal and take the last mask pixel before background (sub-pixel,
     from the anti-aliased mask value where available);
  3. invert the projection: the radius r whose circle at z projects its outermost point at that distance.
The result is r(z) per plug and view; nut, sleeve, taper and armor appear as plateaus and steps.
Writes recon/plug_profile.json (per-plug profiles, the summed profile and its step fits, `_steps`) and a
plot in /tmp/fit-orp. recon/plug_detail.py fits each plug's own profile.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import camfit as C  # noqa: E402
from mesh import load_build  # noqa: E402

TH = np.linspace(0, 2 * np.pi, 361)[:-1]


def outer_offset(p, cx, cy, xa, z, r, nrm, ua):
    """Largest image offset along nrm of the circle (xa + r cos t, r sin t, z)."""
    P = np.stack([xa + r * np.cos(TH), r * np.sin(TH), np.full_like(TH, z)], 1)
    u, _ = C.project(P, p[:3], p[3:6], p[6], cx, cy)
    return float(((u - ua) @ nrm).max())


def profile(view, b, rep, cfg, z0=-125.0, z1=-58.0, dz=0.25):
    m = np.array(Image.open(cfg["mask"]).convert("L")).astype(np.float32) / 255.0
    p = np.r_[rep["rvec"], rep["t"], rep["f"]]
    cx, cy = rep["pp"]
    out = {}
    cen = np.array([b.X_BODY_C, 0.0, 0.0])
    for name, xa in b.FC_X.items():
        side = np.sign(xa - b.X_BODY_C)          # outer side: -X for excitation, +X for collection
        zs = np.arange(z0, z1, dz)
        rows = []
        for z in zs:
            A = np.array([[xa, 0, z], [xa, 0, z - 1.0], [xa + side * 1.0, 0, z]])
            u, _ = C.project(A, p[:3], p[3:6], p[6], cx, cy)
            ua, ax = u[0], u[1] - u[0]
            ax /= np.linalg.norm(ax)
            nrm = np.array([-ax[1], ax[0]])
            if (u[2] - ua) @ nrm < 0:              # normal toward the plug's outer side (projected +side*X)
                nrm = -nrm
            s = np.arange(0, 120, 0.25)
            pts = ua[None, :] + s[:, None] * nrm[None, :]
            val = map_coordinates(m, [pts[:, 1], pts[:, 0]], order=1, mode="constant", cval=0.0)
            inside = val >= 0.5
            if not inside[:8].any():
                rows.append((z, np.nan, np.nan)); continue
            # first exit from the mask going outward (the plug's own outer limb)
            k = np.argmax(~inside[8:]) + 8 if (~inside[8:]).any() else None
            if k is None:
                rows.append((z, np.nan, np.nan)); continue
            # sub-pixel: linear interpolation of the 0.5 crossing
            v0, v1 = val[k - 1], val[k]
            se = s[k - 1] + (v0 - 0.5) / max(v0 - v1, 1e-6) * (s[k] - s[k - 1])
            # invert: find r with outer_offset = se (monotonic in r)
            rr = np.array([1.0, 3.0, 5.0, 7.0])
            oo = np.array([outer_offset(p, cx, cy, xa, z, r, nrm, ua) for r in rr])
            r_est = float(np.interp(se, oo, rr))
            px_per_mm = (oo[-1] - oo[0]) / (rr[-1] - rr[0])
            rows.append((z, r_est, px_per_mm))
        out[name] = rows
    return out


def main():
    views = sys.argv[1:] or ["P1", "P2", "V2_6.5"]        # the json is rewritten from these views only
    cfgs = yaml.safe_load(open(HERE / "views.yaml"))["views"]
    rep = json.load(open(HERE / "fit_report.json"))
    b = load_build()
    res = {}
    for v in views:
        res[v] = profile(v, b, rep[v], cfgs[v])
    json.dump(res, open(HERE / "plug_profile.json", "w"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # the two plugs are the same connector: r_exc + r_col cancels a common shift of the projected axes
    # (a pose error at the rear of the probe moves both outer-limb estimates by the same amount, opposite sign)
    summ = {}
    for v in views:
        a = np.array(res[v]["excitation"], float)
        c = np.array(res[v]["collection"], float)
        summ[v] = np.stack([a[:, 0], a[:, 1] + c[:, 1]], 1)
    res["_sum_diameter"] = {v: summ[v].tolist() for v in views}
    json.dump(res, open(HERE / "plug_profile.json", "w"))
    fig, axs = plt.subplots(len(views), 1, figsize=(10, 3.2 * len(views)), squeeze=False)
    for ax, v in zip(axs[:, 0], views):
        for name, rows in res[v].items():
            a = np.array(rows, float)
            ax.plot(a[:, 0], 2 * a[:, 1], lw=0.8, alpha=0.6, label=f"{name}: 2 x outer-limb radius")
        ax.plot(summ[v][:, 0], summ[v][:, 1], "k", lw=1.6, label="r_exc + r_col (common pose error cancels)")
        ax.axvline(b.Z_REAR, color="k", lw=0.8); ax.axvline(b.Z_THREAD_END, color="gray", lw=0.8, ls="--")
        ax.set_ylim(0, 14); ax.set_xlim(-125, -56); ax.grid(alpha=0.3)
        ax.set_ylabel("diameter (mm)"); ax.set_title(v); ax.legend(fontsize=8)
    axs[-1, 0].set_xlabel("z along the probe axis (mm); body rear face solid, receptacle thread end dashed")
    fig.tight_layout(); fig.savefig("/tmp/fit-orp/plug_profile.png", dpi=110)


def step_model(z, Dn, Ds, Da, z1, z2, z3, sb):
    """Nut (z > z1), sleeve (z2 < z < z1), linear taper (z3 < z < z2), armor (z < z3), Gaussian-blurred."""
    from scipy.ndimage import gaussian_filter1d
    zz = np.arange(-125, -60, 0.05)
    D = np.where(zz > z1, Dn, np.where(zz > z2, Ds, np.where(zz > z3, Da + (Ds - Da) * (zz - z3) / max(z2 - z3, 1e-3), Da)))
    D = gaussian_filter1d(D, max(sb, 0.05) / 0.05)
    return np.interp(z, zz, D)


def fit_steps(path=HERE / "plug_profile.json", zmin=-112.0, zmax=-69.0):
    from scipy.optimize import curve_fit
    res = json.load(open(path))
    out = {}
    for v, a in res["_sum_diameter"].items():
        a = np.array(a, float)
        ok = np.isfinite(a[:, 1]) & (a[:, 0] > zmin) & (a[:, 0] < zmax)
        z, D = a[ok, 0], a[ok, 1]
        p0 = [8.5, 6.7, 4.1, -80.5, -98.0, -102.5, 1.0]
        lb = [6, 4, 2, -90, -106, -110, 0.05]; ub = [12, 9, 6, -72, -90, -95, 4]
        try:
            p, cov = curve_fit(step_model, z, D, p0=p0, bounds=(lb, ub))
        except Exception as e:  # noqa: BLE001
            out[v] = {"error": str(e)}; continue
        resid = D - step_model(z, *p)
        # samples every 0.25 mm are correlated over the blur width: inflate by sqrt(blur / spacing)
        infl = np.sqrt(max(p[6], 0.25) * 2.0 / 0.25)
        sig = np.sqrt(np.diag(cov)) * infl
        names = ["nut_grip_d", "sleeve_d", "armor_d", "z_nut_rear", "z_taper_start", "z_armor_start", "blur_mm"]
        out[v] = {"value": dict(zip(names, np.round(p, 3).tolist())), "sigma": dict(zip(names, np.round(sig, 3).tolist())),
                  "rms_mm": round(float(np.sqrt(np.mean(resid ** 2))), 3), "z_range": [zmin, zmax]}
    comb = {}
    names = ["nut_grip_d", "sleeve_d", "armor_d", "z_nut_rear", "z_taper_start", "z_armor_start"]
    good = [v for v in out if "value" in out[v] and v != "V2_6.5"] or [v for v in out if "value" in out[v]]
    for n in names:
        x = np.array([out[v]["value"][n] for v in good]); s = np.array([out[v]["sigma"][n] for v in good])
        w = 1 / np.maximum(s, 1e-3) ** 2
        m = float((w * x).sum() / w.sum()); se = float(np.sqrt(1 / w.sum()))
        sc = float(x.std(ddof=1)) if len(x) > 1 else 0.0
        comb[n] = {"mean": round(m, 3), "sigma": round(max(se, sc), 3), "views": good}
    res["_steps"] = {"per_view": out, "combined": comb,
                     "note": "V2_6.5 left out of the combination: its cables bend within 5 mm of the sleeve (armor and taper unreliable) "
                             "and the video's unit carries a different connector set (hexagonal sleeves); its nut and sleeve "
                             "values are listed per view as a check. P2 is the P1 photograph at 0.4 scale, so P1 and P2 are "
                             "not independent; P1 dominates the weighted mean"}
    json.dump(res, open(path, "w"))
    return res["_steps"]


if __name__ == "__main__":
    main()
    fit_steps()
