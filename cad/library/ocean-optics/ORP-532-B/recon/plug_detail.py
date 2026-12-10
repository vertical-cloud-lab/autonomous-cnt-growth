"""Plug details in P1 that the outer limbs can't give: knurl flute count and extent, plain front band, armor
pitch, sleeve hole, per-plug step positions; and whether two reference images are the same photograph.

    python recon/plug_detail.py            # writes recon/plug_detail.json

Every pixel of the plug region is back-projected through P1's fitted camera onto the model's stepped plug
cylinders (analytic ray-cylinder intersections for both plugs, the body box as an occluder), giving the
intensity on the surface as a function of (z, theta) per plug. theta is the angle about the plug axis from
+X, with +Y (the engraved top) at 90 deg. Then:
- knurl: for each 0.5 mm slice in z, the intensity over the visible arc is resampled on a 0.5 deg grid,
  high-passed (15 deg box), and its periodogram evaluated at integer flute counts n = 20..60; the knurl's
  extent is where the peak power exceeds half its maximum;
- armor: periodogram in z of the intensity in 10 deg theta bands over a 10 mm window starting 1.4 mm behind
  the model's armor start (just behind the sleeve, where the cables still follow the plug axes; a window
  that reaches the taper biases the render's own pitch by +2 %);
- hole: dark blobs on the sleeve after subtracting a median background;
- steps: the blurred step model of plug_profile.py fitted to each plug's own outer-limb profile (z positions
  only: each plug's radii carry the shared pose offset that the summed profile cancels). That model has flat
  levels; the collection sleeve's profile slopes (r 4.08 to 3.77 over 15 mm), which pulled its nut step 2 mm
  back with an inflated blur. local_steps() therefore fits each step again in a window around it, with a
  sloped level on each side, and reports how much the window's ends move it. Those are the values used.
- taper: taper_fit() models the sleeve's rear end as a linear ramp blurred like the same plug's nut step.
The images live in /tmp/views (Ocean's photographs are not committed; see sources.yaml). If
/tmp/fit-orp/P1_sidebyside.png exists (xvfb-run -a python recon/sidebyside.py P1), the same analyses run on
the model's render through the same camera as a closed-loop check of the method.
"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import camfit as C  # noqa: E402
import build as B  # noqa: E402

VIEW, BOX = "P1", (154, 0, 487, 226)   # P1 pixels holding both plugs


def zones():
    v = B.v
    zf = B.Z_THREAD_END + v("fc_thread_len") + 0.2
    zband = zf - v("plug_nut_front_len"); zr = zf - v("plug_nut_len")
    zs1 = zr - v("plug_sleeve_len") + v("plug_taper_len"); za = zr - v("plug_sleeve_len")
    return [("band", zband, zf, v("plug_nut_front_d") / 2), ("nut", zr, zband, v("plug_nut_d") / 2),
            ("sleeve", zs1, zr, v("plug_sleeve_d") / 2), ("taper", za, zs1, (v("plug_sleeve_d") + v("cable_d")) / 4),
            ("armor", -140.0, za, v("cable_d") / 2)]


def _hit_cyl(o, d, xc, r, z0, z1):
    ox, oy = o[0] - xc, o[1]
    a = d[:, 0] ** 2 + d[:, 1] ** 2; b = 2 * (ox * d[:, 0] + oy * d[:, 1]); c = ox ** 2 + oy ** 2 - r ** 2
    disc = b * b - 4 * a * c
    tt = np.full(len(d), np.inf); ok = disc > 0
    tn = (-b[ok] - np.sqrt(disc[ok])) / (2 * a[ok]); z = o[2] + tn * d[ok, 2]
    tmp = np.full(ok.sum(), np.inf); good = (z >= z0) & (z <= z1) & (tn > 0); tmp[good] = tn[good]; tt[ok] = tmp
    return tt


def _hit_box(o, d, lo, hi):
    with np.errstate(divide="ignore", invalid="ignore"):
        t1 = (np.array(lo) - o) / d; t2 = (np.array(hi) - o) / d
    tmin = np.nanmax(np.minimum(t1, t2), axis=1); tmax = np.nanmin(np.maximum(t1, t2), axis=1)
    return np.where((tmax >= tmin) & (tmax > 0), tmin, np.inf)


def unwrap(view=VIEW, box=BOX, image=None):
    from PIL import Image
    rep = json.load(open(HERE / "fit_report.json"))[view]
    R = C.rodrigues(np.array(rep["rvec"])); t = np.array(rep["t"]); f = rep["f"]; cx, cy = rep["pp"]
    x0, y0, x1, y1 = box
    uu, vv = np.meshgrid(np.arange(x0, x1) + 0.0, np.arange(y0, y1) + 0.0)
    d = np.stack([(uu - cx) / f, (vv - cy) / f, np.ones_like(uu)], -1).reshape(-1, 3) @ R
    d /= np.linalg.norm(d, axis=1, keepdims=True); o = -R.T @ t
    g = np.asarray(Image.open(image or f"/tmp/views/{view}.png").convert("L")).astype(float)
    I = g[vv.ravel().astype(int), uu.ravel().astype(int)]
    best = np.full(len(d), np.inf); who = np.full(len(d), -1); zone = np.full(len(d), -1)
    Z = zones()
    for i, x in enumerate(B.FC_X.values()):
        for k, (_, z0, z1, r) in enumerate(Z):
            tt = _hit_cyl(o, d, x, r, z0, z1); m = tt < best; best[m] = tt[m]; who[m] = i; zone[m] = k
    tb = _hit_box(o, d, (B.X_CHAMF, B.Y_BOT, B.Z_REAR), (B.X_STRAIGHT, B.Y_TOP, B.Z_FRONT))
    m = tb < best; best[m] = tb[m]; who[m] = -2
    P = o + best[:, None] * d
    out = {}
    for i, (n, x) in enumerate(B.FC_X.items()):
        m = (who == i) & np.isfinite(best)
        out[n] = {"z": P[m, 2], "th": np.degrees(np.arctan2(P[m, 1], P[m, 0] - x)), "I": I[m], "zone": zone[m]}
    return out


def knurl(q):
    m = q["zone"] <= 1
    z, th, I = q["z"][m], q["th"][m], q["I"][m]
    zb, ns = np.arange(-81.0, -62.0, 0.5), np.arange(20, 61)
    S = np.zeros((zb.size, ns.size))
    for i, z0 in enumerate(zb):
        k = (z >= z0) & (z < z0 + 0.5)
        if k.sum() < 40:
            continue
        t, y = th[k], I[k]; lo, hi = np.percentile(t, [5, 95])
        if hi - lo < 50:
            continue
        k2 = (t >= lo) & (t <= hi); t, y = t[k2], y[k2]
        grid = np.arange(lo, hi, 0.5); o = np.argsort(t); yg = np.interp(grid, t[o], y[o])
        yg = (yg - np.convolve(yg, np.ones(31) / 31, mode="same"))[15:-15]; gg = grid[15:-15]; w = np.hanning(yg.size)
        for j, n in enumerate(ns):
            S[i, j] = np.abs(np.sum(w * yg * np.exp(-1j * np.radians(gg) * n))) ** 2 / np.sum(w ** 2) / max(np.var(yg), 1e-9) / yg.size
    pk = S.max(1); on = pk > 0.5 * pk.max()
    tot = S[on].sum(0)
    return {"flutes_best": int(ns[np.argmax(tot)]), "flutes_top3": [int(x) for x in ns[np.argsort(tot)[::-1][:3]]],
            "knurl_slices_z": [float(a + 0.25) for a in zb[on]],
            "best_n_per_slice": {f"{a + 0.25:.2f}": int(ns[np.argmax(S[i])]) for i, a in enumerate(zb) if on[i]}}


ARMOR_GAP, ARMOR_WIN = 1.4, 10.0      # window from 1.4 to 11.4 mm behind the model's armor start


def armor_window():
    z_armor = zones()[-1][2]
    return z_armor - ARMOR_GAP - ARMOR_WIN, z_armor - ARMOR_GAP


def armor_pitch(q, za=None, zb=None):
    if za is None or zb is None:
        za, zb = armor_window()
    m = q["zone"] == 4
    z, th, I = q["z"][m], q["th"][m], q["I"][m]
    rows = []
    for t0 in range(60, 170, 10):
        k = (th >= t0) & (th < t0 + 10) & (z >= za) & (z <= zb)
        if k.sum() < 30:
            continue
        o = np.argsort(z[k]); zg = np.arange(za, zb, 0.02); y = np.interp(zg, z[k][o], I[k][o])
        y = (y - np.polyval(np.polyfit(zg, y, 2), zg)) * np.hanning(zg.size)
        P = np.abs(np.fft.rfft(y, n=2 ** 16)) ** 2; fr = np.fft.rfftfreq(2 ** 16, d=0.02)
        ok = (fr > 1 / 4.0) & (fr < 1 / 0.6)
        rows.append([t0, round(float(1 / fr[np.argmax(P * ok)]), 3)])
    full = [p for _, p in rows if p > 1.8]
    return {"window_z": [za, zb], "period_per_theta_band": rows, "median_full_period": round(float(np.median(full)), 3),
            "half_period_bands": [t for t, p in rows if p < 1.8]}


def sleeve_holes(q):
    from scipy import ndimage as ndi
    from scipy.interpolate import griddata
    m = q["zone"] == 2
    zg, tg = np.meshgrid(np.arange(-100, -80, 0.1), np.arange(30, 180, 0.5))
    G = griddata((q["z"][m], q["th"][m]), q["I"][m], (zg, tg), method="linear")
    bg = ndi.median_filter(np.nan_to_num(G, nan=np.nanmedian(G)), size=(31, 41))
    D = bg - np.nan_to_num(G, nan=0); D[np.isnan(G)] = 0
    lab, n = ndi.label(D > 35); blobs = []
    for k in range(1, n + 1):
        s = lab == k
        if s.sum() < 15:
            continue
        blobs.append({"z": round(float(zg[s].mean()), 2), "theta_deg": round(float(tg[s].mean()), 1),
                      "z_extent": round(float(zg[s].max() - zg[s].min()), 2), "cells": int(s.sum()), "contrast": round(float(D[s].mean()), 1)})
    return sorted(blobs, key=lambda b: -b["cells"] * b["contrast"])


def per_plug_steps(view="P1"):
    from scipy.optimize import curve_fit
    from plug_profile import step_model
    pp = json.load(open(HERE / "plug_profile.json"))
    out = {}
    for name in B.FC_X:
        a = np.array(pp[view][name], float)
        ok = np.isfinite(a[:, 1]) & (a[:, 0] > -112) & (a[:, 0] < -72)
        z, D = a[ok, 0], 2 * a[ok, 1]
        p, _ = curve_fit(step_model, z, D, p0=[D[z > -78].mean(), 6.7, 4.1, -80.5, -98.0, -102.5, 1.0],
                         bounds=([3, 2, 1, -90, -106, -112, 0.05], [14, 12, 9, -72, -88, -95, 5]))
        out[name] = {"z_step": round(float(p[3]), 2), "z_armor_start": round(float(p[5]), 2), "blur_mm": round(float(p[6]), 2),
                     "diameters_with_pose_offset": [round(float(x), 2) for x in p[:3]]}
    return out


def _erf_step(z, a1, b1, a2, b2, z0, s):
    """Level a1 + b1 (z - z0) for z > z0 and a2 + b2 (z - z0) below, blended by a Gaussian edge of width s."""
    from scipy.special import erf
    w = 0.5 * (1 + erf((z - z0) / (np.sqrt(2) * max(s, 0.05))))
    return w * (a1 + b1 * (z - z0)) + (1 - w) * (a2 + b2 * (z - z0))


# step windows (z from, z to, start) per plug: the nut's rear step and the armor start
LOCAL_WINDOWS = {"collection": {"nut_step": (-90.0, -68.0, -79.0), "armor_start": (-110.0, -90.0, -100.5)},
                 "excitation": {"nut_step": (-93.0, -73.5, -82.0), "armor_start": (-112.0, -92.0, -102.5)}}


def local_steps(view="P1"):
    from scipy.optimize import curve_fit
    pp = json.load(open(HERE / "plug_profile.json"))
    out = {}
    for name, steps in LOCAL_WINDOWS.items():
        a = np.array(pp[view][name], float)
        out[name] = {}
        for step, (lo, hi, z0) in steps.items():
            lb, ub = [0, -1, 0, -1, z0 - 6, 0.05], [10, 1, 10, 1, z0 + 6, 4]

            def fit(lo_, hi_, p0=None):
                ok = np.isfinite(a[:, 1]) & (a[:, 0] > lo_) & (a[:, 0] < hi_)
                z, r = a[ok, 0], a[ok, 1]
                if p0 is None:
                    p0 = [r[z > z0 + 2].mean(), 0, r[z < z0 - 2].mean(), 0, z0, 0.8]
                p, cov = curve_fit(_erf_step, z, r, p0=p0, bounds=(lb, ub))
                return p, np.sqrt(np.diag(cov)), float(np.sqrt(np.mean((_erf_step(z, *p) - r) ** 2))), int(ok.sum())
            try:
                p, sig, rms, n = fit(lo, hi)
            except Exception as e:  # noqa: BLE001
                out[name][step] = {"error": str(e)}; continue
            zs = []
            for dlo, dhi in [(-3, 0), (3, 0), (0, -2), (0, 2), (-3, -2), (3, 2)]:
                try:
                    zs.append(fit(lo + dlo, hi + dhi, p0=p)[0][4])
                except Exception:  # noqa: BLE001
                    pass
            out[name][step] = {"z": round(float(p[4]), 2), "sigma_fit": round(float(sig[4]), 2),
                               "window_spread": [round(float(min(zs)), 2), round(float(max(zs)), 2)] if zs else None,
                               "blur_mm": round(float(p[5]), 2), "levels_with_pose_offset": [round(float(p[0]), 3), round(float(p[2]), 3)],
                               "slopes_per_mm": [round(float(p[1]), 4), round(float(p[3]), 4)], "rms_mm": round(rms, 3),
                               "window": [lo, hi], "samples": n}
    return out


def taper_fit(view="P1", name="collection", window=(-110.0, -90.0), z3=-101.0):
    """The sleeve's rear taper: a linear ramp from the sleeve level to the armor level, convolved with a Gaussian
    whose width is fixed at the same plug's nut-step blur (local_steps), both levels sloped. Fits the taper
    length T and the armor start, and profiles the rms over T. Only the collection plug in P1 has a usable
    nut-step blur (the excitation's is inflated to 2.7 mm, P2's is unstable)."""
    from scipy.ndimage import gaussian_filter1d
    from scipy.optimize import curve_fit
    pp = json.load(open(HERE / "plug_profile.json"))
    s_fix = local_steps(view)[name]["nut_step"]["blur_mm"]
    a = np.array(pp[view][name], float)
    ok = np.isfinite(a[:, 1]) & (a[:, 0] > window[0]) & (a[:, 0] < window[1])
    z, r = a[ok, 0], a[ok, 1]
    zz = np.arange(-130, -70, 0.02)

    def model(z_, a1, b1, a2, b2, z3_, T):
        w = np.clip((zz - z3_) / max(T, 1e-3), 0, 1)
        D = w * (a1 + b1 * (zz - z3_)) + (1 - w) * (a2 + b2 * (zz - z3_))
        return np.interp(z_, zz, gaussian_filter1d(D, s_fix / 0.02))
    p0 = [r[z > z3 + 5].mean(), 0, r[z < z3 - 3].mean(), 0, z3, 2.0]
    p, cov = curve_fit(model, z, r, p0=p0, bounds=([0, -1, 0, -1, z3 - 6, 0.0], [10, 1, 10, 1, z3 + 6, 10]))
    prof = []
    for T in (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0):
        q, _ = curve_fit(lambda z_, a1, b1, a2, b2, z3_: model(z_, a1, b1, a2, b2, z3_, T), z, r, p0=p[:5],
                         bounds=([0, -1, 0, -1, z3 - 8], [10, 1, 10, 1, z3 + 8]))
        prof.append([T, round(float(np.sqrt(np.mean((model(z, *q, T) - r) ** 2))), 4), round(float(q[4]), 2)])
    return {"view": view, "plug": name, "blur_fixed_mm": s_fix, "taper_len": round(float(p[5]), 2),
            "taper_sigma_fit": round(float(np.sqrt(cov[5, 5])), 2), "armor_start_z": round(float(p[4]), 2),
            "taper_start_z": round(float(p[4] + p[5]), 2),
            "rms_mm": round(float(np.sqrt(np.mean((model(z, *p) - r) ** 2))), 4),
            "rms_profile_T_rms_armorstart": prof}


def same_photo(a_path, b_path):
    import cv2
    a = cv2.imread(a_path, cv2.IMREAD_GRAYSCALE); b = cv2.imread(b_path, cv2.IMREAD_GRAYSCALE)
    s = cv2.SIFT_create(4000); ka, da = s.detectAndCompute(a, None); kb, db = s.detectAndCompute(b, None)
    good = [x for x, y in cv2.BFMatcher().knnMatch(da, db, k=2) if x.distance < 0.75 * y.distance]
    A = np.float32([ka[g.queryIdx].pt for g in good]); Bp = np.float32([kb[g.trainIdx].pt for g in good])
    M, inl = cv2.estimateAffinePartial2D(A, Bp, method=cv2.RANSAC, ransacReprojThreshold=2.0); inl = inl.ravel().astype(bool)
    res = (A[inl] @ M[:, :2].T + M[:, 2]) - Bp[inl]
    return {"matches": len(good), "inliers": int(inl.sum()), "rms_px": round(float(np.sqrt((res ** 2).sum(1).mean())), 2),
            "scale": round(float(np.hypot(M[0, 0], M[1, 0])), 4), "rotation_deg": round(float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), 2),
            "shift_px": [round(float(x), 1) for x in M[:, 2]]}


def closed_loop(render_png):
    """Run the knurl and armor analyses on the model rendered through P1's camera (recon/sidebyside.py writes
    /tmp/fit-orp/P1_sidebyside.png; its right half below the 40 px caption is the render). The model's own
    flute count and pitch should come back."""
    from PIL import Image
    im = Image.open(render_png); W = im.width // 2; hdr = im.height - 935
    tmp = "/tmp/fit-orp/P1_render_only.png"; im.crop((W, hdr, 2 * W, im.height)).save(tmp)
    res = {"model": {"flutes": int(B.v("plug_knurl_n")), "armor_pitch": B.v("armor_pitch")}}
    for n, q in unwrap(image=tmp).items():
        res[n] = {"flutes_best": knurl(q)["flutes_best"], "armor_median_full_period": armor_pitch(q)["median_full_period"]}
    return res


if __name__ == "__main__":
    out = unwrap()
    res = {"view": VIEW, "box_px": list(BOX), "model_zones_used": [[n, round(a, 2), round(b, 2), round(r, 3)] for n, a, b, r in zones()],
           "per_plug": {}}
    for name, q in out.items():
        res["per_plug"][name] = {"pixels": int(q["z"].size), "knurl": knurl(q), "armor": armor_pitch(q), "sleeve_dark_blobs": sleeve_holes(q)[:3]}
    res["per_plug_steps_P1"] = per_plug_steps("P1")
    res["per_plug_steps_local"] = {v: local_steps(v) for v in ("P1", "P2")}
    res["taper_P1_collection"] = taper_fit("P1", "collection")
    res["per_plug_steps_local"]["note"] = ("P2 is the P1 photograph at 0.400 scale (a resolution check). The flat-level "
                                           "fit above put the collection step at -80.56 with a 2.88 mm blur because that "
                                           "plug's sleeve profile slopes; the local fit is used.")
    res["same_photograph"] = {"P1_to_P2": same_photo("/tmp/views/P1.png", "/tmp/views/P2.png"),
                              "P3_to_P4": same_photo("/tmp/views/P3.png", "/tmp/views/P4.png")}
    # the video's unit (V2, SN ORP-000145) carries a different connector set: hexagonal sleeves, finer armor
    v2 = unwrap(view="V2_6.5_vggt_f", box=(290, 20, 540, 270), image="/tmp/views/V2_6.5.png")
    res["video_unit_V2_6.5"] = {n: {"armor": armor_pitch(q), "knurl_flutes_best": knurl(q)["flutes_best"],
                                    "knurl_flutes_top3": knurl(q)["flutes_top3"]} for n, q in v2.items()}
    res["video_unit_V2_6.5"]["note"] = ("hexagonal sleeves (flat facets and lengthwise edges at 0:06.5 and 0:09.0), no hole seen; "
                                        "the knurl count is unreliable here (6 px per flute)")
    sbs = Path("/tmp/fit-orp/P1_sidebyside.png")
    if sbs.exists():
        res["closed_loop_on_render"] = closed_loop(sbs)
    json.dump(res, open(HERE / "plug_detail.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "per_plug"}, indent=1))
    for n, v in res["per_plug"].items():
        print(n, "knurl", v["knurl"]["flutes_best"], v["knurl"]["flutes_top3"], "z", v["knurl"]["knurl_slices_z"][:1], "...", v["knurl"]["knurl_slices_z"][-1:],
              "| armor", v["armor"]["median_full_period"], "half-period bands", v["armor"]["half_period_bands"], "| holes", v["sleeve_dark_blobs"][:2])
