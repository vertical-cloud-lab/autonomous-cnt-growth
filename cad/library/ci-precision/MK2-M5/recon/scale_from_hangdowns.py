"""Absolute scale of the head from the published 80 mm hang-down spacing (and a check against the DISBAL).

joint_fit.py fixes every shape (plate, cover, ring) and P1's camera, with P2's DISBAL setting the absolute
scale. In P1 the two S35 fittings hang free below the plate, so the image fixes them only up to a trade-off
between their depth and the scene's scale: with the spacing held at the published 80 mm, scaling the head by
k moves the fittings' fitted axis line along the plate (fit_underside.py; the residual stays 1.4 px for any k).
P7 (the cover-off movement) shows the beam centered on the movement and the clamp blocks (so on the cover's
axis) in X, so k is set where the fitted beam center lies on the cover's axis in X. The beam's Y offset from
the cover's axis then comes out of the same fit and is checked against P7 (the beam is on the movement's
front face, so it should sit some 10 to 25 mm in front of the axis).

    python scale_from_hangdowns.py     # writes results/scale.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, least_squares

import fit_underside as fu
import headmodel as hm
from fitlib import Cam

HERE = Path(__file__).resolve().parent
C = fu.C
LENGTHS = [n for n in ["W", "D", "T", "Rc", "Hc", "xc", "yc", "R_ring", "h_ring"] if n in fu.J["params"]]
FIT_FREE = ["xb", "yb", "z_j", "R_cyl", "R_or", "z_ot", "z_ob"]


def scaled(k):
    cam = Cam(C["f"], C["cx"], C["cy"], C["rvec"], np.array(C["tvec"]) * k)
    up = dict(fu.UPPER)
    for n in LENGTHS:
        up[n] = fu.UPPER[n] * k
    return cam, up


def fit_fittings(k):
    cam, up = scaled(k)
    hm.S_HANGDOWN = 80.0
    best = None
    for y0 in (-50.0, -15.0, 20.0):
        for z0 in (-25.0, -45.0):
            def res(x):
                p = dict(up)
                p.update(zip(FIT_FREE, x))
                return hm.residuals(cam, p, {kk: fu.ANN[kk] for kk in fu.FIT_KEYS})[0]
            s = least_squares(res, [up["xc"], y0, z0, 16.0, 16.5, z0 - 10, z0 - 14], x_scale="jac", max_nfev=6000)
            if best is None or s.cost < best.cost:
                best = s
    r = best.fun
    dof = max(1, len(r) - len(best.x))
    sd = np.sqrt(np.clip(np.diag(np.linalg.pinv(best.jac.T @ best.jac) * (r ** 2).sum() / dof), 0, None))
    return dict(zip(FIT_FREE, best.x)), dict(zip(FIT_FREE, sd)), float(np.sqrt(np.mean(r ** 2))), up


def fit_nw10(k):
    """NW10 flange (30 mm OD) and tube in the scaled scene; candidates outside the plate are rejected."""
    cam, up = scaled(k)
    names = ["xv", "yv", "zv_top", "tf", "R_tube"]
    sols = []
    for y0 in (-30.0, 0.0, 30.0):
        for tf0 in (3.0, 10.0):
            def res(x):
                p = dict(up)
                p.update(zip(names, x))
                return hm.residuals(cam, p, {kk: fu.ANN[kk] for kk in fu.NW_KEYS})[0]
            s = least_squares(res, [20.0, y0, -60.0, tf0, 7.0], x_scale="jac", max_nfev=5000)
            q = dict(zip(names, s.x))
            inside = abs(q["xv"]) < up["W"] / 2 - 15 and abs(q["yv"]) < up["D"] / 2 - 15 and q["zv_top"] < 0
            sols.append((not inside, s.cost, q, float(np.sqrt(np.mean(s.fun ** 2)))))
    sols.sort(key=lambda t: (t[0], t[1]))
    return sols[0][2], sols[0][3], not sols[0][0], [(round(t[1], 1), {a: round(b, 1) for a, b in t[2].items()}) for t in sols[:4]]


def main():
    dx = lambda k: fit_fittings(k)[0]["xb"] - scaled(k)[1]["xc"]
    ks = np.arange(0.92, 1.001, 0.01)
    table = []
    for k in ks:
        q, sd, rms, up = fit_fittings(k)
        table.append({"k": round(float(k), 3), "rms_px": round(rms, 2), "dx": round(q["xb"] - up["xc"], 1),
                      "dy": round(q["yb"] - up["yc"], 1)})
        print(table[-1])
    k0 = brentq(dx, 0.93, 0.99, xtol=1e-4)
    # the X centering is known to about +-2 mm (P7: movement centered between the clamp blocks within 5 px of 400)
    slope = (dx(k0 + 0.005) - dx(k0 - 0.005)) / 0.01
    k_sd = 2.0 / abs(slope)
    q, sd, rms, up = fit_fittings(k0)
    nw, nw_rms, nw_inside, nw_cands = fit_nw10(k0)
    print(f"k = {k0:.4f} +- {k_sd:.4f} (DISBAL scale x k); fittings rms {rms:.2f} px; beam offset from the cover "
          f"axis: dx {q['xb'] - up['xc']:.1f}, dy {q['yb'] - up['yc']:.1f} mm")
    print("head:", {n: round(up[n], 2) for n in LENGTHS})
    print("fittings:", {n: round(v, 2) for n, v in q.items()}, "O-ring OD", round(2 * q["R_or"], 1))
    print("NW10:", {n: round(v, 1) for n, v in nw.items()}, f"rms {nw_rms:.2f} inside {nw_inside}")
    print("NW10 candidates:", nw_cands)
    out = {"k": k0, "k_sd": k_sd, "k_scan": table, "head": {n: up[n] for n in LENGTHS},
           "fittings": q, "fittings_sd": sd, "fittings_rms_px": rms,
           "beam_offset_from_cover_axis": {"dx": q["xb"] - up["xc"], "dy": q["yb"] - up["yc"]},
           "nw10": nw, "nw10_rms_px": nw_rms, "nw10_inside_plate": nw_inside,
           "disbal_implied": {"case_mm": [260 * k0, 285 * k0, 100 * k0],
                              "note": "if the head in P2 stands on the DISBAL's table, the DISBAL in that photo "
                                      "measures k x 260 x 285 x 100 mm; or the head stands that much nearer the camera"}}
    (HERE / "results" / "scale.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
