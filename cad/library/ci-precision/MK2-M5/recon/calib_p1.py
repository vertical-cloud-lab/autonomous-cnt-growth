"""P1 (CI's kit photo, the head's panel): camera and head measured together.

The panel shows the plate's front-left corner, the cover, both S35 fittings and the NW10 port from the front
left and above. Unknowns: the camera (f, principal point, pose) and the head's parameters (headmodel.py).
Stage 1 fits the camera, plate and cover with the plate's short side D held at P2's DISBAL-scaled value (P1
has no absolute scale of its own for the plate: the fittings hang free below it, so their depth and the
plate's size trade off). Stage 2 adds the fittings and the NW10 port, whose depths follow from the published
80 mm hang-down spacing and the 30 mm NW10 flange.

    python calib_p1.py           # writes results/p1.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import headmodel as hm
from fitlib import Cam, look_at

HERE = Path(__file__).resolve().parent
ANN = json.loads((HERE / "annotations" / "p1_lines.json").read_text())
PANEL = (1001.0, 0.0, 1881.0, 1127.0)  # the head's panel within the composite image (x0, y0, x1, y1)
PP0 = ((PANEL[0] + PANEL[2]) / 2, (PANEL[1] + PANEL[3]) / 2)

STAGE1 = ["W", "T", "Rc", "Hc", "xc", "yc", "R_ring", "h_ring"]  # D held as the gauge in stage 1
STAGE2 = ["W", "T", "Rc", "Hc", "xc", "yc", "R_ring", "h_ring", "xb", "yb", "R_cyl", "z_j", "R_or", "z_ot", "z_ob",
          "R_neck", "z_neck", "xv", "yv", "zv_top", "tf", "R_tube"]


def make(names, p_fixed):
    def unpack(x):
        cam = Cam(x[0], x[1], x[2], x[3:6], x[6:9])
        p = dict(p_fixed)
        p.update(dict(zip(names, x[9:])))
        return cam, p
    return unpack


def run(names, p_fixed, x0, skip=(), pp_sigma=80.0):
    unpack = make(names, p_fixed)

    def res(x):
        cam, p = unpack(x)
        r, _ = hm.residuals(cam, p, ANN, skip=skip)
        return np.r_[r, (x[1] - PP0[0]) / pp_sigma, (x[2] - PP0[1]) / pp_sigma]

    sol = least_squares(res, x0, x_scale="jac", max_nfev=30000)
    return sol, unpack


# image points (full-res px) read off the annotated segments, used only to start the underside fit
FIT_CENTER_PX = {"L": (1360.0, 820.0), "R": (1686.0, 767.0)}  # cone-to-ball junction ellipse centers
NECK_ROW, ORING_TOP_ROW, ORING_BOTTOM_ROW = 784.0, 870.0, 880.0  # rows on the left fitting's axis
NW10_CENTER_PX, NW10_WIDTH_PX = (1562.0, 810.0), 115.0  # flange top: center and apparent width


def init_underside(cam, p):
    """Start values for the fittings and NW10 port from the stage-1 camera (published 80 mm and 30 mm)."""
    c = cam.center()
    rL, rR = cam.ray(FIT_CENTER_PX["L"]), cam.ray(FIT_CENTER_PX["R"])

    def on_plane(r, y):  # point of the ray on the plane Y = y
        s = (y - c[1]) / r[1]
        return c + s * r

    ys = np.linspace(-200, 200, 4001)
    gap = [on_plane(rR, y)[0] - on_plane(rL, y)[0] for y in ys]
    yb = float(ys[int(np.argmin(np.abs(np.array(gap) - hm.S_HANGDOWN)))])
    PL, PR = on_plane(rL, yb), on_plane(rR, yb)
    q = dict(p)
    q.update(xb=float((PL[0] + PR[0]) / 2), yb=yb, z_j=float((PL[2] + PR[2]) / 2))
    q["z_neck"] = float(on_plane(cam.ray((FIT_CENTER_PX["L"][0], NECK_ROW)), yb)[2])
    q["z_ot"] = float(on_plane(cam.ray((FIT_CENTER_PX["L"][0], ORING_TOP_ROW)), yb)[2])
    q["z_ob"] = float(on_plane(cam.ray((FIT_CENTER_PX["L"][0], ORING_BOTTOM_ROW)), yb)[2])
    depth = cam.f * 2 * hm.R_NW10 / NW10_WIDTH_PX
    d_cam = np.array([(NW10_CENTER_PX[0] - cam.cx) / cam.f, (NW10_CENTER_PX[1] - cam.cy) / cam.f, 1.0]) * depth
    V = cam.R.T @ (d_cam - cam.tvec)
    q.update(xv=float(V[0]), yv=float(V[1]), zv_top=float(V[2]))
    return q


def main():
    p = dict(hm.DEFAULTS)
    rv, tv = look_at((-341.0, -888.0, 359.0), (0.0, 0.0, 30.0))
    x0 = np.r_[4400.0, PP0, rv, tv, [p[n] for n in STAGE1]]
    plate_cover = [k for k in ANN if k.startswith(("plate", "cover"))]
    skip1 = [k for k in ANN if k not in plate_cover]
    s1, unpack1 = run(STAGE1, p, x0, skip=skip1)
    cam, p = unpack1(s1.x)
    r1, _ = hm.residuals(cam, p, ANN, skip=skip1)
    print(f"stage 1 (plate and cover, D = {p['D']} from P2 as gauge): rms {np.sqrt(np.mean(r1 ** 2)):.2f} px, "
          f"f {cam.f:.0f}, W {p['W']:.1f} T {p['T']:.1f} Rc {p['Rc']:.1f} Hc {p['Hc']:.1f} "
          f"xc {p['xc']:.1f} yc {p['yc']:.1f}")
    p = init_underside(cam, p)
    print("underside start:", {k: round(p[k], 1) for k in ("xb", "yb", "z_j", "z_neck", "z_ot", "z_ob", "xv", "yv", "zv_top")})
    # stage 2: everything except D (the plate's short side stays P2's DISBAL-scaled value; P1 alone has no
    # absolute scale for the plate because the fittings hang free below it)
    x0 = np.r_[s1.x[:9], [p[n] for n in STAGE2]]
    s2, unpack2 = run(STAGE2, p, x0)
    cam, p = unpack2(s2.x)
    r, tags = hm.residuals(cam, p, ANN)
    J = s2.jac
    dof = max(1, len(s2.fun) - len(s2.x))
    s2var = (s2.fun ** 2).sum() / dof
    sd = np.sqrt(np.diag(np.linalg.pinv(J.T @ J) * s2var))
    per = {}
    for t, v in zip(tags, r):
        per.setdefault(t, []).append(v)
    print(f"stage 2 (all, published scale): rms {np.sqrt(np.mean(r ** 2)):.2f} px over {len(r)} residuals; "
          f"f {cam.f:.0f}+-{sd[0]:.0f} pp ({cam.cx:.0f}, {cam.cy:.0f})")
    for n, v, e in zip(STAGE2, s2.x[9:], sd[9:]):
        print(f"  {n:7s} {v:8.2f} +- {e:5.2f}")
    for k, v in per.items():
        print(f"  {k:28s} rms {np.sqrt(np.mean(np.square(v))):5.2f} px  n {len(v)}")
    out = {"image": ANN["image"], "panel": PANEL, "camera": cam.as_dict(),
           "camera_sd": {"f": float(sd[0]), "cx": float(sd[1]), "cy": float(sd[2])},
           "params": {n: float(v) for n, v in zip(STAGE2, s2.x[9:])},
           "params_sd": {n: float(e) for n, e in zip(STAGE2, sd[9:])},
           "fixed": {"S_hangdown": hm.S_HANGDOWN, "R_nw10": hm.R_NW10},
           "rms_px": float(np.sqrt(np.mean(r ** 2))), "n_res": int(len(r)),
           "rms_by_feature_px": {k: float(np.sqrt(np.mean(np.square(v)))) for k, v in per.items()}}
    (HERE / "results" / "p1.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
