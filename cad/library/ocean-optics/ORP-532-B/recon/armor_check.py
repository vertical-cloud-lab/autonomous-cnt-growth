"""Armored cable in P1: its diameter from each cable's own two outlines, and whether its ridges show as a helix.

    python recon/armor_check.py            # writes recon/armor_check.json

Diameter. plug_profile.py reads each plug's *outer* outline only (the plugs overlap in most views) and sums
the two plugs' radii so that a common pose error cancels. That works for the nuts and sleeves, which are
rigid on the receptacles. The cables are not: behind the boots they leave the plug axes, and the sum only
cancels a drift that is the same for both cables. Where a cable has white background on both sides, its
width needs no such assumption. For each z behind the armor start, the gray level is sampled across the
cable (perpendicular to the projected plug axis, averaged over +-0.6 mm along it to smooth the ridges);
the cable's two edges are the outermost 50 % crossings between the cable's median and the background;
the width is corrected for the cable's tilt against the plug axis (from the drift of its two edges, fitted
with outlier rejection) and converted to mm with the projected outline-to-outline width of the model's own
cylinder at that z (f / d at the axis point is 8 % short here: the cables sit 22 deg off the optical axis). Run on the model's own render through P1's camera
(/tmp/fit-orp/P1_render_only.png, from recon/sidebyside.py P1 and plug_detail.py), the method must return
the model's cable_d: the closed-loop check.

Helix. A cylinder's outline lies on two generator lines (theta_top, theta_bot) fixed along z. With rings,
the ridge notches on the two outlines line up (phase difference 0 at the pitch frequency); with a
single-start helix they are offset by (theta_top - theta_bot) / 2 pi of a pitch, about half a pitch (180
deg). Only the silhouette is used, so lighting can't fake it, but it needs notches deep enough to resolve.
"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import camfit as C  # noqa: E402
import build as B  # noqa: E402
import plug_detail as PD  # noqa: E402


def camera(view="P1"):
    rep = json.load(open(HERE / "fit_report.json"))[view]
    R = C.rodrigues(np.array(rep["rvec"])); t = np.array(rep["t"])
    return R, t, rep["f"], rep["pp"]


def project(cam, P):
    R, t, f, (cx, cy) = cam
    X = (R @ np.atleast_2d(P).T).T + t
    return np.c_[f * X[:, 0] / X[:, 2] + cx, f * X[:, 1] / X[:, 2] + cy]


def bilinear(g, x, y):
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0
    ok = (x0 >= 0) & (y0 >= 0) & (x0 < g.shape[1] - 1) & (y0 < g.shape[0] - 1)
    x0c = np.clip(x0, 0, g.shape[1] - 2); y0c = np.clip(y0, 0, g.shape[0] - 2)
    v = (g[y0c, x0c] * (1 - fx) * (1 - fy) + g[y0c, x0c + 1] * fx * (1 - fy) + g[y0c + 1, x0c] * (1 - fx) * fy
         + g[y0c + 1, x0c + 1] * fx * fy)
    return np.where(ok, v, np.nan)


def _axis_frame(cam, xc, z):
    p0 = project(cam, np.array([[xc, 0.0, z]]))[0]
    pa = project(cam, np.array([[xc, 0.0, z - 0.5], [xc, 0.0, z + 0.5]]))
    u = pa[1] - pa[0]; along = np.linalg.norm(u); u /= along
    return p0, u, np.array([-u[1], u[0]]), along          # along: px per mm of z


def cable_widths(g, cam, name, zs, smax=30.0, ds=0.25, bg_min=240.0):
    """Per z: (z, left edge, right edge, width px, center px, px per mm at the axis, px per mm along z)."""
    xc = B.FC_X[name]
    s = np.arange(-smax, smax + 1e-9, ds); rows = []
    for z in zs:
        prof = []
        for dz in np.linspace(-0.6, 0.6, 7):
            p0, u, n, _ = _axis_frame(cam, xc, z + dz)
            prof.append(bilinear(g, p0[0] + n[0] * s, p0[1] + n[1] * s))
        prof = np.mean(prof, 0)
        _, _, _, along = _axis_frame(cam, xc, z)
        if np.isnan(prof).any():
            continue
        dark = prof < 200.0
        i0 = int(np.argmin(np.abs(s)))
        if not dark[i0]:
            continue
        # walk outward to the first run of >= 3 px of background on each side
        def walk(step):
            j = i0
            while 0 < j < len(s) - 1:
                k = j + step; seg = prof[k:k + step * int(3 / ds):step] if step > 0 else prof[k:k + step * int(3 / ds):step]
                if seg.size and np.all(seg > bg_min):
                    return j
                j = k
            return None
        jr, jl = walk(+1), walk(-1)
        if jr is None or jl is None:
            continue
        obj = float(np.median(prof[jl:jr + 1])); bg = float(np.median(np.r_[prof[max(0, jl - int(4 / ds)):jl - int(1 / ds)],
                                                                            prof[jr + int(1 / ds):jr + int(4 / ds)]]))
        th = 0.5 * (obj + bg)
        def cross(j, step):
            while 0 < j < len(s) - 1 and not ((prof[j] - th) * (prof[j + step] - th) <= 0):
                j += step
            a, b = prof[j], prof[j + step]
            return s[j] + step * ds * (th - a) / (b - a) if b != a else s[j]
        # search the crossing from a little inside each outer edge
        er = cross(max(i0, jr - int(4 / ds)), +1); el = cross(min(i0, jl + int(4 / ds)), -1)
        w = er - el
        if not (15.0 < w < 70.0):
            continue
        p0, u, n, _ = _axis_frame(cam, xc, z); r = B.v("cable_d") / 2
        lp = project(cam, np.array([[xc + r * np.cos(th_), r * np.sin(th_), z] for th_ in limb_angles(cam, xc, r)]))
        ppm = abs(float((lp[0] - lp[1]) @ n)) / (2 * r)          # px per mm of diameter, perpendicular to the axis
        rows.append((float(z), float(el), float(er), float(w), float(0.5 * (el + er)), ppm, float(along)))
    return rows


def diameter_from_rows(rows):
    if len(rows) < 3:
        return None
    a = np.array(rows)
    z, el, er, w, c, ppm, along = a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5], a[:, 6]
    # tilt of the cable against the projected plug axis: slope of its edges per along-axis px (outliers rejected)
    x = (z - z[0]) * np.median(along)                     # position along the projected axis, px
    def robust_slope(y):
        keep = np.ones(len(y), bool)
        for _ in range(4):
            k = np.polyfit(x[keep], y[keep], 1); res = y - np.polyval(k, x)
            mad = np.median(np.abs(res[keep] - np.median(res[keep]))) + 1e-6
            keep = np.abs(res) < 3.0 * 1.4826 * mad + 0.3
        return k[0]
    slope = 0.5 * (robust_slope(el) + robust_slope(er)) if len(x) >= 6 else 0.0
    cosg = 1.0 / np.sqrt(1.0 + slope ** 2)
    D = w * cosg / ppm
    return {"n": int(len(D)), "z_range": [round(float(z.min()), 2), round(float(z.max()), 2)],
            "tilt_deg": round(float(np.degrees(np.arctan(slope))), 1),
            "D_median_mm": round(float(np.median(D)), 3), "D_iqr_mm": [round(float(np.percentile(D, 25)), 3), round(float(np.percentile(D, 75)), 3)],
            "D_each_mm": [round(float(x), 3) for x in D],
            "center_offset_mm": [round(float(x), 3) for x in c / ppm]}


def limb_angles(cam, xc, r):
    R, t, f, pp = cam
    O = -R.T @ t
    a, b = xc - O[0], -O[1]
    base, half = np.arctan2(b, a), np.arccos(-r / np.hypot(a, b))
    return base + half, base - half


def outline_notches(g, cam, name, za, zb, dz=0.05, half=10.0, step=0.1):
    """Phase difference of the two outlines' ridge notches at the pitch frequency (0 rings, ~180 helix)."""
    xc, r = B.FC_X[name], B.v("cable_d") / 2
    zs = np.arange(za, zb, dz); sig = {}
    for lab, th in zip(("a", "b"), limb_angles(cam, xc, r)):
        P = np.c_[xc + r * np.cos(th) * np.ones_like(zs), r * np.sin(th) * np.ones_like(zs), zs]
        A = np.c_[xc * np.ones_like(zs), np.zeros_like(zs), zs]
        p, a = project(cam, P), project(cam, A)
        tang = np.gradient(p, axis=0); tang /= np.linalg.norm(tang, axis=1, keepdims=True)
        nrm = np.c_[-tang[:, 1], tang[:, 0]]; nrm[np.sum(nrm * (p - a), axis=1) < 0] *= -1
        s = np.arange(-half, half + 1e-9, step)
        V = bilinear(g, p[:, 0:1] + nrm[:, 0:1] * s[None], p[:, 1:2] + nrm[:, 1:2] * s[None])
        e = np.full(len(zs), np.nan)
        for i, v in enumerate(V):
            if np.isnan(v).any():
                continue
            lo, hi = np.median(v[s < -half + 2.5]), np.median(v[s > half - 2.5])
            if hi - lo < 40:
                continue
            mid = 0.5 * (lo + hi); j = np.where((v[:-1] <= mid) & (v[1:] > mid))[0]
            if j.size:
                j = j[np.argmin(np.abs(s[j]))]; e[i] = s[j] + step * (mid - v[j]) / (v[j + 1] - v[j])
        sig[lab] = e
    both = np.isfinite(sig["a"]) & np.isfinite(sig["b"])
    if both.sum() < 120:
        return {"note": "too little outline with background on both sides"}
    idx = np.where(both)[0]; runs = np.split(idx, np.where(np.diff(idx) > 3)[0] + 1); run = max(runs, key=len)
    zz = zs[run]; ps = np.linspace(1.6, 3.4, 361); out = {"z": [round(float(zz.min()), 2), round(float(zz.max()), 2)]}
    cs = {}
    for lab in ("a", "b"):
        y = sig[lab][run]; y = y - np.polyval(np.polyfit(zz, y, 2), zz); w = np.hanning(y.size)
        cs[lab] = np.array([np.sum(w * y * np.exp(-2j * np.pi * zz / p)) for p in ps]) / np.sum(w)
    pw = np.abs(cs["a"]) ** 2 + np.abs(cs["b"]) ** 2
    k = int(np.argmin(np.abs(ps - B.v("armor_pitch"))))
    out.update({"peak_pitch": round(float(ps[np.argmax(pw)]), 3), "power_at_model_pitch_over_median": round(float(pw[k] / np.median(pw)), 2),
                "notch_amplitude_px": [round(float(2 * abs(cs["a"][k])), 3), round(float(2 * abs(cs["b"][k])), 3)],
                "phase_difference_deg": round(float(np.degrees(np.angle(cs["a"][k] * np.conj(cs["b"][k])))), 1)})
    return out


def run(image, label):
    from PIL import Image
    g = np.asarray(Image.open(image).convert("L")).astype(float)
    cam = camera("P1"); z_arm = PD.zones()[-1][2]
    res = {"image": label}
    for name in B.FC_X:
        rows = cable_widths(g, cam, name, np.arange(z_arm - 1.5, z_arm - 30.0, -0.5))
        res[name] = {"width": diameter_from_rows(rows),
                     "outline_notches": outline_notches(g, cam, name, z_arm - 30.0, z_arm - 1.4)}
    ds = [res[n]["width"]["D_median_mm"] for n in B.FC_X if res[n]["width"]]
    res["D_mean_of_cables_mm"] = round(float(np.mean(ds)), 3) if ds else None
    return res


if __name__ == "__main__":
    out = {"model_cable_d": B.v("cable_d"), "photo": run("/tmp/views/P1.png", "P1 photograph")}
    rnd = Path("/tmp/fit-orp/P1_render_only.png")
    if rnd.exists():
        out["closed_loop_render"] = run(str(rnd), "model render through P1's camera (cable_d %.2f at render time)" % B.v("cable_d"))
    out["ocean_jacket_table"] = {"source": "https://www.oceanoptics.com/accessories/fibers-and-probes/optical-fiber-technical-information/",
                                 "stainless-steel BX": 5.0, "stainless-steel fully interlocked BX": 7.0, "silicone monocoil": 5.6,
                                 "PVDF zip tube": [3.8, 5.0], "PVC monocoil": 3.4}
    json.dump(out, open(HERE / "armor_check.json", "w"), indent=1)
    for k in ("photo", "closed_loop_render"):
        if k in out:
            for n in B.FC_X:
                w = out[k][n]["width"]
                print(k, n, {kk: w[kk] for kk in ("n", "z_range", "tilt_deg", "D_median_mm", "D_iqr_mm")} if w else None,
                      out[k][n]["outline_notches"])
            print(k, "mean", out[k]["D_mean_of_cables_mm"])
