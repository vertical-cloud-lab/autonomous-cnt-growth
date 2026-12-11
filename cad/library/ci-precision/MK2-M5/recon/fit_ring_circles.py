"""Base of the cover in P1: fit each front arc as a horizontal circle about the cover axis.

The P1 camera comes from joint_fit.py (DISBAL scale) and is rescaled by k from scale_from_hangdowns.py; the
cover axis (xc, yc) is fixed from the joint fit. Each family of LSD segments in annotations/p1_ring_segments.json
gets its own radius R and height z (two parameters, endpoints and midpoints as data). Writes results/ring_circles.json.

Reading of the five circles (checked by overlaying them on the photo, side-by-side kept in /tmp only):
    cover_bottom_edge  R ~ Rc at T+10.1    the cover's lower edge
    spigot_bottom      R 56.3 at T+5.1     where the narrower band under the cover meets the ring's top face
    ring_top_outer     R 60.3 at T+5.3     the ring's top outer edge (the ring's top face shows as a dark band)
    ring_bottom        R 60.1 at T+0.2     the ring's foot on the plate
    gasket_outer       R 62.8 at T+0.4     a thin black line at the foot (gasket or shadow; loose fit)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fitlib import Cam, circle_pts, curve_dist  # noqa: E402


def main() -> None:
    J = json.loads((HERE / "results/joint_disbal.json").read_text())
    S = json.loads((HERE / "results/scale.json").read_text())
    A = json.loads((HERE / "annotations/p1_ring_segments.json").read_text())["families"]
    k, H, C = S["k"], S["head"], J["P1_camera"]
    cam = Cam(C["f"], C["cx"], C["cy"], C["rvec"], np.array(C["tvec"]) * k)
    out = {"k": k, "axis_xy": [H["xc"], H["yc"]], "T": H["T"], "circles": {}}
    for name, segs in A.items():
        pts = []
        for s in segs:
            a, b = np.array(s[:2]), np.array(s[2:4])
            pts += [a, b, (a + b) / 2]
        pts = np.array(pts)

        def res(x):
            uv = cam.project(circle_pts((H["xc"], H["yc"], x[1]), x[0], 720))
            return curve_dist(uv, pts)

        best = None
        for z0 in (H["T"], H["T"] + 5, H["T"] + 10):
            s = least_squares(res, [62.0, z0], x_scale="jac")
            best = s if best is None or s.cost < best.cost else best
        r = best.fun
        cov = np.linalg.pinv(best.jac.T @ best.jac) * (r ** 2).sum() / max(1, len(r) - 2)
        sd = np.sqrt(np.diag(cov))
        # add the scale uncertainty (relative k_sd) in quadrature
        rel = S["k_sd"] / k
        R, z = best.x
        out["circles"][name] = {"R": round(R, 2), "R_sd": round(float(np.hypot(sd[0], rel * R)), 2),
                                "z_above_plate_top": round(z - H["T"], 2),
                                "z_sd": round(float(np.hypot(sd[1], rel * z)), 2),
                                "rms_px": round(float(np.sqrt(np.mean(r ** 2))), 2), "n_points": len(pts)}
        print(f"{name:18s} R {R:6.2f}  z T+{z - H['T']:5.2f}  rms {np.sqrt(np.mean(r ** 2)):.2f} px")
    (HERE / "results/ring_circles.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
