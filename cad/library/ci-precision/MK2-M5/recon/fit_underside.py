"""Underside of the head in P1's camera (from joint_fit.py): the two S35 fittings and the NW10 port.

The camera and the upper head (plate, cover, ring; DISBAL scale) are held fixed. Each underside part is a
solid of revolution hanging below the plate, so its depth comes from a known size:

* NW10 port: the flange's 30 mm OD (ISO 2861) fixes its position (xv, yv, zv_top) and thickness tf.
* S35 fittings, two hypotheses:
  (a) "published": the datasheet's arm radius 40 mm, so the axes are 80 mm apart; their position is free.
  (b) "under the cover": the beam's center sits under the cover's axis in X (P7 shows the beam centered on
      the movement, and the cover on the movement), dy in front of it in Y; the spacing S is then measured.
  The fittings' O-ring outer diameter is an independent check: an S35 ball joint's ball is 35 mm.

    python fit_underside.py            # writes results/underside.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import headmodel as hm
from fitlib import Cam

HERE = Path(__file__).resolve().parent
ANN = json.loads((HERE / "annotations" / "p1_lines.json").read_text())
J = json.loads((HERE / "results" / "joint_disbal.json").read_text())
C = J["P1_camera"]
CAM = Cam(C["f"], C["cx"], C["cy"], C["rvec"], C["tvec"])
UPPER = dict(hm.DEFAULTS)
UPPER.update(J["params"])

FIT_KEYS = [k for k in ANN if k.startswith(("fitL_junction", "fitR_junction", "fitL_oring", "fitR_oring",
                                            "fitL_cyl", "fitR_cyl"))]
NW_KEYS = ["nw10_flange_top_front", "nw10_flange_bottom_front", "nw10_tube_limb_left", "nw10_tube_limb_right"]


def residuals(p, keys):
    r, t = hm.residuals(CAM, p, {k: ANN[k] for k in keys})
    return r, t


def fit_nw10():
    names = ["xv", "yv", "zv_top", "tf", "R_tube"]
    sols = []
    for y0 in (-40.0, 0.0, 30.0, 50.0):
        for tf0 in (3.0, 10.0):
            def res(x):
                p = dict(UPPER)
                p.update(zip(names, x))
                return residuals(p, NW_KEYS)[0]
            s = least_squares(res, [20.0, y0, -60.0, tf0, 7.0], x_scale="jac", max_nfev=5000)
            sols.append(s)
    sols.sort(key=lambda s: s.cost)
    for s in sols[:4]:
        print("   NW10 candidate:", np.round(s.x, 1), f"rms {np.sqrt(np.mean(s.fun ** 2)):.2f}")
    best = sols[0]
    return dict(zip(names, best.x)), best


def fit_fittings(mode, dy=0.0):
    names = ["R_cyl", "z_j", "R_or", "z_ot", "z_ob"]
    if mode == "published":
        names = ["xb", "yb"] + names
    else:
        names = ["S"] + names
    best = None
    for y0 in (-40.0, -15.0, 10.0):
        for z0 in (-25.0, -45.0):
            x0 = {"xb": 0.0, "yb": y0, "S": 80.0, "R_cyl": 16.0, "z_j": z0, "R_or": 16.5,
                  "z_ot": z0 - 10, "z_ob": z0 - 14}

            def res(x):
                p = dict(UPPER)
                q = dict(zip(names, x))
                if mode != "published":
                    hm.S_HANGDOWN = q.pop("S")
                    q["xb"], q["yb"] = UPPER["xc"], UPPER["yc"] + dy
                else:
                    hm.S_HANGDOWN = 80.0
                p.update(q)
                return residuals(p, FIT_KEYS)[0]
            s = least_squares(res, [x0[n] for n in names], x_scale="jac", max_nfev=8000)
            if best is None or s.cost < best[0].cost:
                best = (s, res)
    s, res = best
    r = res(s.x)
    dof = max(1, len(r) - len(s.x))
    cov = np.linalg.pinv(s.jac.T @ s.jac) * (r ** 2).sum() / dof
    sd = np.sqrt(np.clip(np.diag(cov), 0, None))
    out = dict(zip(names, s.x))
    if mode != "published":
        out.update(xb=UPPER["xc"], yb=UPPER["yc"] + dy)
    hm.S_HANGDOWN = 80.0
    return out, dict(zip(names, sd)), float(np.sqrt(np.mean(r ** 2)))


def main():
    nw, s = fit_nw10()
    rn = np.sqrt(np.mean(s.fun ** 2))
    print(f"NW10 (30 mm OD fixed): {', '.join(f'{k} {v:.1f}' for k, v in nw.items())}; rms {rn:.2f} px")
    res = {"camera": "P1 from joint_disbal.json", "upper": J["params"], "nw10": nw, "nw10_rms_px": float(rn),
           "fittings": {}}
    pa, sa, ra = fit_fittings("published")
    print(f"(a) published 80 mm: rms {ra:.2f} px; " + ", ".join(f"{k} {v:.1f}+-{sa.get(k, 0):.1f}" for k, v in pa.items())
          + f"; O-ring OD {2 * pa['R_or']:.1f} mm")
    res["fittings"]["published_80"] = {"params": pa, "sd": sa, "rms_px": ra}
    for dy in (-28.0, -14.0, 0.0):
        pb, sb, rb = fit_fittings("under_cover", dy)
        print(f"(b) under the cover, dy {dy:+.0f}: rms {rb:.2f} px; S {pb['S']:.1f}+-{sb['S']:.1f}, "
              + ", ".join(f"{k} {pb[k]:.1f}" for k in ("z_j", "R_cyl", "R_or", "z_ot", "z_ob"))
              + f"; O-ring OD {2 * pb['R_or']:.1f} mm")
        res["fittings"][f"under_cover_dy{int(dy)}"] = {"params": pb, "sd": sb, "rms_px": rb}
    (HERE / "results" / "underside.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
