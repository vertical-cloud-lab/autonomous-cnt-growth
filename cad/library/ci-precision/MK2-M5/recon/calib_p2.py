"""P2 (CI's standard-kit photo): calibrate the camera from the DISBAL controller, then measure the head on the same table.

The DISBAL's published case is 260 W x 285 D x 100 H mm (S3). Its front has a vertical lower band and a sloped
upper panel, so the fold height h1 and the slope's setback s are fitted too, with the foot height zf (the case's
bottom edge above the contact line). Residuals are the distances (px) of each annotated segment's endpoints
from the projected model edge (annotations/p2_lines.json). The head's plate is then fitted as a box standing on
the same table (yaw, position, W, D, T, foot gap) and its cover as a vertical cylinder (radius, height, center),
with the camera held fixed. The image itself is not committed; fetch_sources.py downloads it.

    python calib_p2.py            # writes results/p2.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

from fitlib import Cam, circle_pts, curve_dist, hull_dist, line_res, look_at

HERE = Path(__file__).resolve().parent
ANN = json.loads((HERE / "annotations" / "p2_lines.json").read_text())
W_IMG, H_IMG = 744, 388
DW, DD, DH = 260.0, 285.0, 100.0


def disbal_edges(h1, s, zf):
    a, b = -DW / 2, DW / 2
    return {
        "bottom_front": ((a, 0, zf), (b, 0, zf)),
        "contact_front": ((a, 0, 0), (b, 0, 0)),
        "fold": ((a, 0, h1), (b, 0, h1)),
        "top_front": ((a, s, DH), (b, s, DH)),
        "top_back": ((a, DD, DH), (b, DD, DH)),
        "top_left": ((a, s, DH), (a, DD, DH)),
        "front_left_lower": ((a, 0, zf), (a, 0, h1)),
        "front_left_slope": ((a, 0, h1), (a, s, DH)),
        "front_right_lower": ((b, 0, zf), (b, 0, h1)),
        "front_right_slope": ((b, 0, h1), (b, s, DH)),
        "back_right_vertical": ((b, DD, zf), (b, DD, DH)),
        "bottom_right": ((b, 0, zf), (b, DD, zf)),
    }


def unpack_cam(p, pp_free):
    f, rv, tv = p[0], p[1:4], p[4:7]
    cx, cy = (p[7], p[8]) if pp_free else (W_IMG / 2, H_IMG / 2)
    return Cam(f, cx, cy, rv, tv)


def fit_disbal(pp_free=False, f0=1800.0):
    # initial pose: camera in front, right and above the DISBAL, looking at its center
    rv0, tv0 = look_at((450, -1500, 700), (0, 140, 50))
    p0 = [f0, *rv0, *tv0] + ([W_IMG / 2, H_IMG / 2] if pp_free else []) + [30.0, 25.0, 4.0]
    n_cam = 9 if pp_free else 7

    def res(p):
        cam = unpack_cam(p, pp_free)
        h1, s, zf = p[n_cam:n_cam + 3]
        E = disbal_edges(h1, s, zf)
        r = []
        for k, segs in ANN["disbal"].items():
            for sg in segs:
                r.extend(line_res(cam, sg, *E[k]))
        if pp_free:  # weak prior: principal point within about 15 % of the frame from the center
            r.extend([(p[7] - W_IMG / 2) / 60.0, (p[8] - H_IMG / 2) / 60.0])
        return np.array(r)

    sol = least_squares(res, p0, x_scale="jac", max_nfev=20000)
    return sol, n_cam


def plate_edges(W, D, T, zb):
    a, b, c, d = -W / 2, W / 2, -D / 2, D / 2
    return {
        "plate_bottom_front": ((a, c, zb), (b, c, zb)),
        "plate_contact_front": ((a, c, 0), (b, c, 0)),
        "plate_top_front": ((a, c, T), (b, c, T)),
        "plate_top_back": ((a, d, T), (b, d, T)),
        "plate_top_right": ((b, c, T), (b, d, T)),
        "plate_front_right_vertical": ((b, c, zb), (b, c, T)),
        "plate_bottom_left": ((a, c, zb), (a, d, zb)),
        "plate_top_left": ((a, c, T), (a, d, T)),
    }


def to_world(P, x0, y0, yaw):
    c, s = np.cos(yaw), np.sin(yaw)
    P = np.atleast_2d(np.asarray(P, float))
    return np.column_stack([x0 + c * P[:, 0] - s * P[:, 1], y0 + s * P[:, 0] + c * P[:, 1], P[:, 2]])


def initial_head(cam):
    """Back-project the plate's front-bottom corners and back-left corner onto the table (z = 0)."""
    n = np.array([0.0, 0.0, 1.0])
    fl = cam.backproject_plane((75.6, 263.4), n, 0.0)
    fr = cam.backproject_plane((265.7, 247.7), n, 0.0)
    bl = cam.backproject_plane((62.7, 191.1), n, 0.0)  # top-back-left corner, raised by T below
    yaw = np.arctan2(fr[1] - fl[1], fr[0] - fl[0])
    W = np.linalg.norm(fr - fl)
    D = 150.0
    mid = (fl + fr) / 2 + D / 2 * np.array([-np.sin(yaw), np.cos(yaw), 0.0])
    return [mid[0], mid[1], yaw, W, D, 15.0, 1.5]


def fit_head(cam, use_back=False):
    """p: x0, y0, yaw, W, D, T, zb (plate) then Rc, Hc, xc, yc (cover); plate first, then cover, then both."""
    names = ["x0", "y0", "yaw", "W", "D", "T", "zb", "Rc", "Hc", "xc", "yc"]

    def res(p, detail=False, parts=("plate", "cover")):
        x0, y0, yaw, W, D, T, zb, Rc, Hc, xc, yc = p
        E = plate_edges(W, D, T, zb)
        out, tags = [], []
        if "plate" in parts:
            for k, segs in ANN["head"].items():
                if not k.startswith("plate"):
                    continue
                for sg in segs:
                    A, B = to_world(E[k], x0, y0, yaw)
                    out.extend(line_res(cam, sg, A, B))
                    tags += [k] * 2
        if "cover" in parts:
            top = to_world(circle_pts((xc, yc, Hc), Rc, 240), x0, y0, yaw)
            body = np.vstack([top, to_world(circle_pts((xc, yc, T + 2.0), Rc, 240), x0, y0, yaw)])
            for k in ("cover_limb_right", "cover_limb_left"):
                for sg in ANN["head"][k]:
                    out.extend(hull_dist(cam, body, np.asarray(sg).reshape(2, 2)))
                    tags += [k] * 2
            top_uv = cam.project(top)
            keys = ["cover_top_front"] + (["cover_top_back_candidate"] if use_back else [])
            for k in keys:
                for sg in ANN["head"][k]:
                    pts = np.asarray(sg).reshape(2, 2)
                    pts = np.vstack([pts, pts.mean(0)])
                    out.extend(curve_dist(top_uv, pts))
                    tags += [k] * 3
        return (np.array(out), tags) if detail else np.array(out)

    p = np.array(initial_head(cam) + [50.0, 100.0, 0.0, 0.0])
    s1 = least_squares(lambda q: res(np.r_[q, p[7:]], parts=("plate",)), p[:7], x_scale="jac", max_nfev=5000)
    p[:7] = s1.x
    # cover: start at the plate center with a radius from the limbs' separation
    s2 = least_squares(lambda q: res(np.r_[p[:7], q], parts=("cover",)), p[7:], x_scale="jac", max_nfev=5000)
    p[7:] = s2.x
    sol = least_squares(res, p, x_scale="jac", max_nfev=20000)
    return sol, res


def covariance(sol, n_extra=0):
    J = sol.jac
    dof = max(1, len(sol.fun) - len(sol.x))
    s2 = (sol.fun ** 2).sum() / dof
    C = np.linalg.pinv(J.T @ J) * s2
    return np.sqrt(np.diag(C)), np.sqrt(s2)


def main():
    out = {"image": ANN["image"], "disbal_published_mm": [DW, DD, DH]}
    for pp_free in (False, True):
        sol, n_cam = fit_disbal(pp_free)
        sd, rms = covariance(sol)
        cam = unpack_cam(sol.x, pp_free)
        h1, s, zf = sol.x[n_cam:n_cam + 3]
        key = "pp_free" if pp_free else "pp_center"
        hs, hres = fit_head(cam)
        hsd, hrms = covariance(hs)
        names = ["x0", "y0", "yaw", "W", "D", "T", "zb", "Rc", "Hc", "xc", "yc"]
        r, tags = hres(hs.x, True)
        per = {}
        for t, v in zip(tags, r):
            per.setdefault(t, []).append(abs(v))
        out[key] = {
            "camera": cam.as_dict(), "f_sd": float(sd[0]),
            "disbal_fit": {"h1": float(h1), "s": float(s), "zf": float(zf),
                           "h1_sd": float(sd[n_cam]), "s_sd": float(sd[n_cam + 1]), "zf_sd": float(sd[n_cam + 2]),
                           "rms_px": float(rms), "n_res": int(len(sol.fun))},
            "head": {n: float(v) for n, v in zip(names, hs.x)},
            "head_sd": {n: float(v) for n, v in zip(names, hsd)},
            "head_rms_px": float(hrms),
            "head_res_by_feature_px": {k: float(np.sqrt(np.mean(np.square(v)))) for k, v in per.items()},
        }
        hd = out[key]["head"]
        print(f"[{key}] f={cam.f:.0f}+-{sd[0]:.0f} pp=({cam.cx:.1f},{cam.cy:.1f}) DISBAL rms {rms:.2f}px "
              f"h1={h1:.1f} s={s:.1f} zf={zf:.1f} | head rms {hrms:.2f}px")
        print("   W={W:.1f} D={D:.1f} T={T:.1f} zb={zb:.1f} Rc={Rc:.1f} (dia {d:.1f}) Hc={Hc:.1f} xc={xc:.1f} yc={yc:.1f} "
              "yaw={y:.1f}deg".format(d=2 * hd["Rc"], y=np.degrees(hd["yaw"]), **hd))
        print("   sd:", {k: round(v, 2) for k, v in out[key]["head_sd"].items()})
        print("   per feature:", {k: round(v, 2) for k, v in out[key]["head_res_by_feature_px"].items()})
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "p2.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
