"""Joint fit of the head's upper part (plate, cover, base ring) to P1 and P2, each view with its own camera.

P1 alone is ill-conditioned: only part of the plate is in the frame and the photo has no EXIF, so focal
length, principal point and plate size trade off (calib_p1.py shows the spread). P2's camera is pinned by
the DISBAL's published box (calib_p2.py, 1.1 px rms), so fitting both views to one set of head parameters
carries P2's absolute scale and plate proportions into P1. The cover's axis is held at the Y that makes
the front-left and back-left clamp blocks symmetric about it (0.42 mm at the DISBAL scale, measure_p1.py):
the base ring's front arcs alone pull it 7 mm back, which would hang the cover 4 mm and the ring 13 mm past
the plate's back edge, and the blocks would then sit at radii 10 mm apart. Without the ring arcs and with
the axis held there the fit is better (0.88 px against 1.18 px). The underside (S35 fittings, NW10 port) is
fitted afterwards in P1's camera (fit_underside.py).

    python joint_fit.py [--scale disbal|free] [--pp-sigma 150]   # writes results/joint_<scale>.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import calib_p1 as c1
import calib_p2 as c2
import headmodel as hm
from fitlib import Cam, line_res

HERE = Path(__file__).resolve().parent
SHARED = ["W", "D", "T", "Rc", "Hc", "xc", "yc", "R_ring", "h_ring"]
UPPER = ("plate", "cover", "ring")  # the underside (fittings, NW10 port) is fitted afterwards by fit_underside.py
P2_HEAD = ["x0", "y0", "yaw", "zb"]
P2_RENAME = {  # P2 annotation keys -> head-model features (P2's "contact" line is the table, z = -zb)
    "plate_bottom_front": "plate_bottom_front", "plate_top_front": "plate_top_front",
    "plate_top_back": "plate_top_back", "plate_top_right": "plate_top_right",
    "plate_front_right_vertical": "plate_front_right_vertical", "plate_bottom_left": "plate_bottom_left",
    "plate_top_left": "plate_top_left", "cover_limb_right": "cover_limb_right",
    "cover_limb_left": "cover_limb_left", "cover_top_front": "cover_top_front",
}


def p2_ann():
    a = c2.ANN["head"]
    return {P2_RENAME[k]: v for k, v in a.items() if k in P2_RENAME}


MODE = {"scale": "disbal"}  # set by main(); see the docstring


def names():
    return SHARED


def unpack(x, n1=9, n2=7):
    cam1 = Cam(x[0], x[1], x[2], x[3:6], x[6:9])
    o = n1
    cam2 = Cam(x[o], c2.W_IMG / 2, c2.H_IMG / 2, x[o + 1:o + 4], x[o + 4:o + 7])
    o += n2
    dis = x[o:o + 3]  # h1, s, zf of the DISBAL
    o += 3
    pose2 = dict(zip(P2_HEAD, x[o:o + 4]))
    o += 4
    p = dict(hm.DEFAULTS)
    p.update(zip(names(), x[o:o + len(names())]))
    return cam1, cam2, dis, pose2, p


def p2_world(pose2):
    x0, y0, yaw, zb = pose2["x0"], pose2["y0"], pose2["yaw"], pose2["zb"]
    cy, sy = np.cos(yaw), np.sin(yaw)

    def tw(P):
        P = np.atleast_2d(np.asarray(P, float))
        return np.column_stack([x0 + cy * P[:, 0] - sy * P[:, 1], y0 + sy * P[:, 0] + cy * P[:, 1], P[:, 2] + zb])
    return tw


def residuals(x, ann1, ann2, use_p2=True, detail=False):
    cam1, cam2, dis, pose2, p = unpack(x)
    out, tags = [], []
    r, t = hm.residuals(cam1, p, ann1)
    out.append(r)
    tags += ["P1:" + k for k in t]
    out.append([(cam1.cx - c1.PP0[0]) / MODE.get("pp_sigma", 150.0), (cam1.cy - c1.PP0[1]) / MODE.get("pp_sigma", 150.0)])
    tags += ["prior:pp", "prior:pp"]
    if use_p2:
        E = c2.disbal_edges(*dis)
        rd = []
        for k, segs in c2.ANN["disbal"].items():
            for sg in segs:
                rd.extend(line_res(cam2, sg, *E[k]))
        out.append(rd)
        tags += ["P2:disbal"] * len(rd)
        tw = p2_world(pose2)
        r, t = hm.residuals(cam2, p, ann2, to_world=tw)
        out.append(r)
        tags += ["P2:" + k for k in t]
        # P2's table contact line under the plate's front edge (z = 0 in the DISBAL frame); in hangdown
        # mode the head's height above the DISBAL's table is free, which releases P2's absolute scale
    if use_p2 and MODE["scale"] == "disbal":
        A, B = tw([(-p["W"] / 2, -p["D"] / 2, -pose2["zb"]), (p["W"] / 2, -p["D"] / 2, -pose2["zb"])])
        rc = []
        for sg in c2.ANN["head"]["plate_contact_front"]:
            rc.extend(line_res(cam2, sg, A, B))
        out.append(rc)
        tags += ["P2:plate_contact_front"] * len(rc)
    r = np.concatenate([np.atleast_1d(np.asarray(v, float)) for v in out])
    return (r, tags) if detail else r


def start():
    """Start from the single-view fits: P2's camera and head pose, P1 at W = 176.5 (the P2 value)."""
    r2 = json.loads((HERE / "results" / "p2.json").read_text())["pp_center"]
    cam2 = r2["camera"]
    hd = r2["head"]
    p = dict(hm.DEFAULTS)
    p.update(W=hd["W"], D=hd["D"], T=hd["T"])
    from fitlib import look_at
    rv, tv = look_at((-341.0, -888.0, 359.0), (0.0, 0.0, 30.0))
    first = ["T", "Rc", "Hc", "xc", "yc"]
    pc = [k for k in c1.ANN if k.startswith(("plate", "cover"))]
    s, u = c1.run(first, p, np.r_[4400.0, c1.PP0, rv, tv, [p[n] for n in first]],
                  skip=[k for k in c1.ANN if k not in pc], pp_sigma=150.0)
    cam1, p = u(s.x)
    x = np.r_[cam1.f, cam1.cx, cam1.cy, cam1.rvec, cam1.tvec,
              cam2["f"], cam2["rvec"], cam2["tvec"],
              r2["disbal_fit"]["h1"], r2["disbal_fit"]["s"], r2["disbal_fit"]["zf"],
              hd["x0"], hd["y0"], hd["yaw"], hd["zb"],
              [p[n] for n in names()]]
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=["disbal", "free"], default="disbal",
                    help="disbal: P2's head stands on the DISBAL's table (absolute scale); free: head height free")
    ap.add_argument("--tag", default="")
    ap.add_argument("--pp-sigma", type=float, default=150.0, help="P1 principal point prior (px) about the panel center")
    ap.add_argument("--yc", type=float, default=0.42,
                    help="cover axis Y (mm, DISBAL scale) from the clamp blocks' symmetry (measure_p1.py); 'nan' frees it")
    ap.add_argument("--with-ring", action="store_true", help="also fit the base ring's front arcs (biased; see docstring)")
    a = ap.parse_args()
    MODE.update(scale=a.scale, pp_sigma=a.pp_sigma)
    keep = UPPER if a.with_ring else ("plate", "cover")
    ann1, ann2 = {k: v for k, v in c1.ANN.items() if k.startswith(keep)}, p2_ann()
    x0 = start()
    use_p2 = True
    iyc = 9 + 7 + 3 + 4 + SHARED.index("yc")
    fix_yc = not np.isnan(a.yc)

    def fun(x):
        r = residuals(x, ann1, ann2, use_p2)
        return np.r_[r, (x[iyc] - a.yc) * 20.0] if fix_yc else r
    sol = least_squares(fun, x0, x_scale="jac", max_nfev=40000)
    r, tags = residuals(sol.x, ann1, ann2, use_p2, detail=True)
    J = sol.jac
    dof = max(1, len(r) - len(sol.x))
    s2 = (r ** 2).sum() / dof
    cov = np.linalg.pinv(J.T @ J) * s2
    sd = np.sqrt(np.clip(np.diag(cov), 0, None))
    cam1, cam2, dis, pose2, p = unpack(sol.x)
    o = 9 + 7 + 3 + 4
    per = {}
    for t, v in zip(tags, r):
        per.setdefault(t, []).append(v)
    print(f"joint rms {np.sqrt(np.mean(r ** 2)):.2f} px over {len(r)} residuals")
    print(f"P1 camera f {cam1.f:.0f}+-{sd[0]:.0f} pp ({cam1.cx:.0f}+-{sd[1]:.0f}, {cam1.cy:.0f}+-{sd[2]:.0f})")
    print(f"P2 camera f {cam2.f:.0f}+-{sd[9]:.0f}; DISBAL h1 {dis[0]:.1f} s {dis[1]:.1f} zf {dis[2]:.1f}")
    sdn = dict(zip(names(), sd[o:]))
    for n in SHARED:
        print(f"  {n:7s} {p[n]:8.2f} +- {sdn.get(n, 0.0):5.2f}")
    for k, v in per.items():
        if k.startswith("prior"):
            print(f"  {k:34s} {np.round(v, 2)}")
        else:
            print(f"  {k:34s} rms {np.sqrt(np.mean(np.square(v))):5.2f} px  n {len(v)}")
    out = {"views": {"P1": c1.ANN["image"], "P2": c2.ANN["image"]},
           "P1_camera": cam1.as_dict(), "P2_camera": cam2.as_dict(),
           "P1_camera_sd": {"f": float(sd[0]), "cx": float(sd[1]), "cy": float(sd[2])},
           "P2_camera_sd": {"f": float(sd[9])},
           "P2_head_pose": {k: float(v) for k, v in pose2.items()},
           "disbal": {"h1": float(dis[0]), "s": float(dis[1]), "zf": float(dis[2])},
           "mode": dict(MODE, yc_fixed=(a.yc if fix_yc else None), ring_arcs=a.with_ring),
           "params": {n: float(p[n]) for n in SHARED if a.with_ring or n != "R_ring"},
           "params_sd": {n: float(sdn.get(n, 0.0)) for n in SHARED if a.with_ring or n != "R_ring"},
           "fixed": {"S_hangdown": hm.S_HANGDOWN, "R_nw10": hm.R_NW10},
           "rms_px": float(np.sqrt(np.mean(r ** 2))), "n_res": int(len(r)),
           "rms_by_feature_px": {k: float(np.sqrt(np.mean(np.square(v)))) for k, v in per.items() if not k.startswith("prior")},
           "priors": {k: [float(t) for t in v] for k, v in per.items() if k.startswith("prior")}}
    name = f"joint_{a.scale}{a.tag}.json"
    (HERE / "results" / name).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
