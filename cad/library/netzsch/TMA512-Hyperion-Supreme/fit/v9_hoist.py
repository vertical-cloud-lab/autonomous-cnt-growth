"""Hoist travel, lift column and swivel axis from one raised-and-swapped frame (V9).

V9 is S5 = https://youtu.be/vyrlophdTXE at 0:09 (1920 x 1080; not committed, cite by URL and time): the steel
furnace (black hose) is raised over the sample, the SiC furnace (finned cap) is parked behind it on the left,
and the lift column shows under the carrier, behind the sample position. The body is front-on, so the camera
pose comes from the body's own fitted landmarks (geom.landmarks) with cv2.solvePnP; the focal length is not
constrained by a near-planar target, so the pose is solved over f = 1500..3000 px (28..56 mm full-frame
equivalent for a lab wide shot) and the spread is reported as a systematic uncertainty.

What it measures (pixel coordinates from fit/measure.py scanlines, +/- 1 px):
  * hoist travel: the active furnace's lowest front point (its ring sits on the sample axis) on the plane
    y = ys - r; travel = that z minus the closed underside (f2_z_bot);
  * lift column: its two limbs at v 420 give its x and diameter at the depth of the swivel axis;
  * parked SiC furnace: its bottom edge and left limb give its axis (x, y) at the lifted height;
  * swivel axis: on the perpendicular bisector of the steel furnace's parked axis and the sample axis (so the
    turn brings that furnace's bore over the sample), at the point that best fits the column x and the parked
    SiC position (weighted least squares).

Run:  python fit/v9_hoist.py        (writes fit/v9_hoist.json)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import geom  # noqa: E402

SOURCE = {"id": "V9", "url": "https://youtu.be/vyrlophdTXE?t=9", "time_s": 9.0, "size": [1920, 1080],
          "state": "raised, swapped (steel furnace over the sample, SiC furnace parked left)"}
BODY = {  # landmark -> (u, v) px
    "body_ff_top_L": (1119.5, 463.5), "body_ff_top_R": (1380.5, 458.5),
    "body_ff_bot_L": (1119.5, 550.5), "body_ff_bot_R": (1380.5, 550.5),
    "scr_TL": (1212.5, 468.5), "scr_TR": (1283.5, 467.5), "scr_BL": (1211.5, 504.5), "scr_BR": (1282.5, 503.5),
    "bz_bot_L": (1184.5, 525.5), "bz_bot_R": (1309.5, 524.5),
}
ACTIVE_BOTTOM = (1215.0, 359.5)       # flat from u 1200 to 1240
PARKED_BOTTOM_V, PARKED_BOTTOM_U = 368.8, 1150.0   # 369.5 at u 1140, 368.5 at u 1160
PARKED_LEFT_LIMB_U = 1125.5           # 1124.5..1126.5 for v 300..365
COLUMN_LIMBS = (1204.0, 1246.0, 420.0)  # 1203.5/1204.5 and 1244.5/1247.5 at v 400/440
F_RANGE = (1500.0, 2000.0, 2500.0, 3000.0)
PX = 1.0


def pose(p, f, body=BODY):
    X = np.array([geom.landmarks(p)[k] for k in body], float)
    U = np.array([body[k] for k in body], float)
    K = np.array([[f, 0, 960.0], [0, f, 540.0], [0, 0, 1.0]])
    R0 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])
    rv, _ = cv2.Rodrigues(R0)
    tv = (-R0 @ np.array([0.0, -f / 0.435, p.Hb])).reshape(3, 1)
    _, rv, tv = cv2.solvePnP(X, U, K, None, rv, tv, True, flags=cv2.SOLVEPNP_ITERATIVE)
    R, _ = cv2.Rodrigues(rv)
    e = cv2.projectPoints(X, rv, tv, K, None)[0][:, 0] - U
    return K, R, rv, tv, (-R.T @ tv).ravel(), float(np.sqrt((e ** 2).mean()))


def measure(p, f, du=0.0, dv=0.0):
    """All V9 quantities for one focal length; du/dv shift the feature edges (for the pixel uncertainty)."""
    K, R, rv, tv, C, rms = pose(p, f)
    proj = lambda P3: cv2.projectPoints(np.array([P3], float), rv, tv, K, None)[0][0, 0]

    def hit(u, v, y):
        d = R.T @ np.linalg.solve(K, [u, v, 1.0])
        return C + (y - C[1]) / d[1] * d

    sx, sy = p.xs + p.mh_dx, p.ys
    z_act = hit(ACTIVE_BOTTOM[0], ACTIVE_BOTTOM[1] + dv, sy - p.f2_d_ring / 2)[2]
    travel = z_act - p.f2_z_bot
    zb = p.f_z_bot + travel
    r1 = p.f_d_ring / 2

    def res(q):
        x, y = q
        vb = proj((x, y - r1, zb))[1]
        ul = min(proj((x + r1 * math.cos(a), y + r1 * math.sin(a), zb + 25))[0] for a in np.linspace(0, 2 * math.pi, 361))
        return [vb - (PARKED_BOTTOM_V + dv), ul - (PARKED_LEFT_LIMB_U + du)]

    park = least_squares(res, [-300.0, 300.0]).x
    return {"rms_px": rms, "camera": C.tolist(), "z_active_bottom": float(z_act), "travel": float(travel),
            "park": park.tolist(), "hit": hit}


def column(meas, y):
    a = meas["hit"](COLUMN_LIMBS[0], COLUMN_LIMBS[2], y)
    b = meas["hit"](COLUMN_LIMBS[1], COLUMN_LIMBS[2], y)
    return 0.5 * (a[0] + b[0]), b[0] - a[0]


def swivel_fit(p, col_x, sd_col, park, sd_park):
    """Axis on the bisector of the steel furnace's parked axis B and the sample axis S, fitted to the column x
    and the parked SiC position."""
    S = np.array([p.xs + p.mh_dx, p.ys])
    B = np.array([p.xs + p.f2_dx, p.ys + p.f2_dy])
    A1 = np.array([p.xs, p.ys])
    m = (B + S) / 2
    n = np.array([-(S - B)[1], (S - B)[0]])
    n /= np.linalg.norm(n)

    def parked(t):
        A = m + t * n
        ang = lambda P: math.atan2(P[1] - A[1], P[0] - A[0])
        turn = ang(S) - ang(B)
        c, s = math.cos(turn), math.sin(turn)
        d = A1 - A
        return A, A + np.array([c * d[0] - s * d[1], s * d[0] + c * d[1]]), math.degrees(turn)

    def res(t):
        A, P1, _ = parked(t[0])
        return [(A[0] - col_x) / sd_col, (P1[0] - park[0]) / sd_park[0], (P1[1] - park[1]) / sd_park[1]]

    s = least_squares(res, [0.0])
    J = s.jac
    sd_t = float(np.sqrt(np.linalg.inv(J.T @ J))[0, 0])
    A, P1, turn = parked(s.x[0])
    Ap, _, _ = parked(s.x[0] + sd_t)
    return {"axis": A.tolist(), "axis_sd": [abs(Ap[0] - A[0]), abs(Ap[1] - A[1])], "parked_sic": P1.tolist(),
            "turn_deg": turn, "residuals": [float(r) for r in s.fun]}


def main():
    p = geom.P()
    rows = []
    for f in F_RANGE:
        m = measure(p, f)
        cx, cd = column(m, 460.0)
        rows.append({"f_px": f, "pose_rms_px": round(m["rms_px"], 2), "travel": round(m["travel"], 1),
                     "park": [round(v, 1) for v in m["park"]], "column_x": round(cx, 1), "column_d": round(cd, 1)})
    arr = lambda k: np.array([r[k] for r in rows], float)
    # pixel uncertainty: shift the feature edges by +/- 1 px at the middle focal length
    m0, mu, mv = measure(p, 2000.0), measure(p, 2000.0, du=PX), measure(p, 2000.0, dv=PX)
    sd_px_travel = abs(mv["travel"] - m0["travel"])
    sd_px_park = [abs(mu["park"][0] - m0["park"][0]) + abs(mv["park"][0] - m0["park"][0]),
                  abs(mu["park"][1] - m0["park"][1]) + abs(mv["park"][1] - m0["park"][1])]
    half = lambda a: 0.5 * (a.max() - a.min())
    travel = float(arr("travel").mean())
    sd_travel = math.hypot(half(arr("travel")), sd_px_travel)
    parks = np.array([r["park"] for r in rows])
    park = parks.mean(axis=0)
    sd_park = [math.hypot(half(parks[:, i]), sd_px_park[i]) for i in (0, 1)]
    col_x, col_d = float(arr("column_x").mean()), float(arr("column_d").mean())
    sd_col_x = math.hypot(half(arr("column_x")), 2 * PX / 0.42)
    sd_col_d = math.hypot(half(arr("column_d")), 2 * PX / 0.42)
    sw = swivel_fit(p, col_x, sd_col_x, park, [max(s, 15.0) for s in sd_park])
    out = {"source": SOURCE, "per_focal_length": rows,
           "hoist_travel": {"value": round(travel, 1), "sd": round(sd_travel, 1),
                            "note": "active (steel) furnace's underside z %.1f vs %.1f closed" % (travel + p.f2_z_bot, p.f2_z_bot)},
           "lift_column": {"x": round(col_x, 1), "x_sd": round(sd_col_x, 1), "d": round(col_d, 1), "d_sd": round(sd_col_d, 1),
                           "note": "limbs at v 420, depth taken at the swivel axis (y 460); d changes 1 %% per 20 mm of depth"},
           "parked_sic_axis": {"value": [round(v, 1) for v in park], "sd": [round(v, 1) for v in sd_park]},
           "swivel_axis": {"value": [round(v, 1) for v in sw["axis"]], "sd": [round(v, 1) for v in sw["axis_sd"]],
                           "turn_deg": round(sw["turn_deg"], 1),
                           "parked_sic_predicted": [round(v, 1) for v in sw["parked_sic"]],
                           "normalized_residuals": [round(v, 2) for v in sw["residuals"]]}}
    (HERE / "v9_hoist.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("per_focal_length", "hoist_travel", "lift_column", "parked_sic_axis", "swivel_axis")}, indent=1))


if __name__ == "__main__":
    main()
