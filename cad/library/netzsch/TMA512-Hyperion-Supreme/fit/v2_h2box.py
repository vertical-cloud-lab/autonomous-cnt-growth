"""H2Secure box size from the S1 p.9 render (view V2), through V2's camera from the joint fit.

S1 p.9 (TMA 512 brochure, image xref 105, 755 x 535 px; not committed) shows the Select with the H2Secure
set-up: (4) the H2Secure Box, a black controller with a touch screen ("HYD 005") standing on the bench to the
left of the TMA, with a gray ZIROX H2/O2 sensor box on top; a tube runs from the sensor box to the TMA's
left-side port (the KF-clamped port, datum kf_port: its projection lands on the tube's fitting at
u 261, v 293); (2) the gas-path column; (1) a gray H2 supply cabinet (a placeholder: "from an H2 generator or
H2 cylinder"). The text: "Continuous Monitoring of Gas Concentrations - TMA exhaust gas flow is monitored for
H2 and O2 concentrations" and "connected to the special H2 gas inlet on the rear of the TMA with integrated
safety valves".

Each box is a yawed rectangular block (x0, y0 = front-left-bottom corner, yaw, W, D, H) whose projected edges
are fitted to fit/measure.py edge readings (+/- 1 px) with V2's fitted camera (fit_result.json). The controller
stands on feet; the feet are 7 +/- 2 px tall in the render (14 mm), so the fit is run for 8, 12 and 16 mm and
the spread is carried in the sd. The sensor box sits on the controller's top. A silhouette check projects
both blocks and compares them with the render's alpha mask in the box region.

Run:  python fit/v2_h2box.py [--alpha /tmp/refs/alpha/p09_x105_rgba.png]   (writes fit/v2_h2box.json)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fit import rodrigues  # noqa: E402

EDGES = {"FB": ((0, 0, 0), (1, 0, 0)), "FT": ((0, 0, 1), (1, 0, 1)), "FL": ((0, 0, 0), (0, 0, 1)), "FR": ((1, 0, 0), (1, 0, 1)),
         "BL": ((0, 1, 0), (0, 1, 1)), "LB": ((0, 0, 0), (0, 1, 0)), "LT": ((0, 0, 1), (0, 1, 1)), "BT": ((0, 1, 1), (1, 1, 1))}
CONTROLLER = [  # edge, (u, v) px in V2
    ("FT", (110, 332.5)), ("FT", (185, 329.5)), ("FT", (205, 329.5)),
    ("FB", (130, 434.5)), ("FB", (160, 433.5)), ("FB", (185, 431.5)), ("FB", (205, 430.5)), ("FB", (225, 429.5)),
    ("FL", (101.5, 350)), ("FL", (101.5, 380)), ("FL", (101.5, 400)), ("FL", (102.5, 420)),
    ("FR", (233.5, 350)), ("FR", (232.5, 380)), ("FR", (232.5, 400)), ("FR", (232.5, 420)),
    ("BL", (77.5, 350)), ("BL", (79.5, 380)), ("BL", (79.5, 400)),
    ("LB", (88, 420.5)), ("LB", (86.5, 420)), ("BT", (88, 312.5)), ("BT", (95, 312.5)), ("BT", (205, 311.5))]
SENSOR = [
    ("FT", (130, 269.5)), ("FT", (160, 268.5)), ("FT", (185, 267.5)),
    ("FB", (130, 328.5)), ("FB", (160, 327.5)), ("FB", (185, 326.5)),
    ("FL", (114.5, 285)), ("FL", (114.5, 300)), ("FL", (115.5, 315)),
    ("FR", (192.5, 285)), ("FR", (192.5, 300)), ("FR", (191.5, 315)),
    ("BL", (97.5, 285)), ("BL", (97.5, 300)), ("BT", (130, 254.5)), ("BT", (160, 253.5))]
FEET = (8.0, 12.0, 16.0)
ROI = (70, 237, 240, 446)    # u0, u1, v0, v1: the box region; the tube (u > 188, v < 300) is masked out of both


def camera():
    cam = json.loads((HERE / "fit_result.json").read_text())["cameras"]["V2"]
    return rodrigues(np.array(cam["rvec"])), np.array(cam["C_exact"]), cam["f_exact"], cam["cx_exact"], cam["cy_exact"]


R, C, F, CX, CY = camera()


def proj(X):
    Xc = (R @ (np.atleast_2d(np.asarray(X, float)) - C).T).T
    return np.stack([F * Xc[:, 0] / Xc[:, 2] + CX, F * Xc[:, 1] / Xc[:, 2] + CY], 1)


def corner(q, zb, s, t, z):
    x0, y0, psi, W, D, H = q
    return np.array([x0 + s * W * math.cos(psi) - t * D * math.sin(psi),
                     y0 + s * W * math.sin(psi) + t * D * math.cos(psi), zb + z * H])


def fit_block(obs, zb, q0):
    def res(q):
        r = []
        for e, (u, v) in obs:
            A, B = EDGES[e]
            a, b = proj([corner(q, zb, *A), corner(q, zb, *B)])
            d = b - a
            n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
            r.append(float((np.array([u, v]) - a) @ n))
        return r
    s = least_squares(res, q0)
    dof = max(1, len(obs) - len(q0))
    cov = np.linalg.pinv(s.jac.T @ s.jac) * max(1.0, float((s.fun ** 2).sum()) / dof)
    return s.x, np.sqrt(np.diag(cov)), float(np.sqrt((s.fun ** 2).mean()))


def silhouette(blocks, alpha_png):
    import cv2
    a = cv2.imread(str(alpha_png), cv2.IMREAD_UNCHANGED)
    ref = (a[:, :, 3] > 127).astype(np.uint8)
    model = np.zeros_like(ref)
    for q, zb in blocks:
        pts = proj([corner(q, zb, s, t, z) for s in (0, 1) for t in (0, 1) for z in (0, 1)])
        cv2.fillConvexPoly(model, cv2.convexHull(np.round(pts).astype(np.int32)), 1)
    u0, u1, v0, v1 = ROI
    keep = np.zeros_like(ref)
    keep[v0:v1, u0:u1] = 1
    keep[:300, 188:] = 0
    m, r = model & keep, ref & keep
    return {"iou": round(float((m & r).sum() / max(1, (m | r).sum())), 3), "model_px": int(m.sum()), "ref_px": int(r.sum()),
            "reference_sha256": hashlib.sha256(Path(alpha_png).read_bytes()).hexdigest()}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--alpha", type=Path, default=Path("/tmp/refs/alpha/p09_x105_rgba.png"))
    a = ap.parse_args()
    rows = {}
    for zb in FEET:
        qc, sc, rc = fit_block(CONTROLLER, zb, [-690.0, 120.0, 0.0, 265.0, 370.0, 212.0])
        zt = zb + qc[5]
        qs, ss, rs = fit_block(SENSOR, zt, [qc[0] + 30, qc[1] + 50, qc[2], 160.0, 270.0, 120.0])
        rows[zb] = (qc, sc, rc, qs, ss, rs, zt)

    def summ(i, which):
        k = 0 if which == "c" else 3
        mid = rows[12.0][k][i]
        spread = (max(r[k][i] for r in rows.values()) - min(r[k][i] for r in rows.values())) / 2
        sd = math.hypot(rows[12.0][k + 1][i], spread)
        if i == 2:
            return {"value": round(math.degrees(mid), 1), "sd": round(math.degrees(sd), 1)}
        return {"value": round(float(mid), 1), "sd": round(float(sd), 1)}

    qc, sc, rc, qs, ss, rs, zt = rows[12.0]
    out = {"source": {"id": "V2", "what": "S1 p.9 render, image xref 105, 755 x 535 px", "camera": "fit_result.json V2"},
           "controller": {"what": "H2Secure Box: black controller with a touch screen (HYD 005)",
                          "x0": summ(0, "c"), "y0": summ(1, "c"), "yaw_deg": summ(2, "c"),
                          "W": summ(3, "c"), "D": summ(4, "c"), "H_housing": summ(5, "c"),
                          "feet": {"value": 12.0, "sd": 4.0}, "top_z": {"value": round(float(zt), 1), "sd": round(math.hypot(sc[5], 4.0), 1)},
                          "rms_px": round(rc, 2), "n_obs": len(CONTROLLER)},
           "sensor": {"what": "ZIROX H2/O2 sensor box on the controller; tube to the TMA's left-side port",
                      "x0": summ(0, "s"), "y0": summ(1, "s"), "yaw_deg": summ(2, "s"),
                      "W": summ(3, "s"), "D": summ(4, "s"), "H": summ(5, "s"),
                      "top_z": {"value": round(float(zt + qs[5]), 1), "sd": round(math.hypot(ss[5], sc[5], 4.0), 1)},
                      "rms_px": round(rs, 2), "n_obs": len(SENSOR)},
           "per_feet_height": {str(k): {"controller": [round(float(x), 2) for x in r[0]],
                                        "sensor": [round(float(x), 2) for x in r[3]]} for k, r in rows.items()},
           "note": "x0, y0: front-left-bottom corner in the instrument frame as placed in the render (an illustration, "
                   "not a site plan); the sizes are what the integration needs"}
    if a.alpha.exists():
        out["silhouette"] = silhouette([(qc, 12.0), (qs, zt)], a.alpha)
        out["silhouette"]["roi_uv"] = list(ROI)
    (HERE / "v2_h2box.json").write_text(json.dumps(out, indent=1) + "\n")
    for k in ("controller", "sensor"):
        print(k, {kk: out[k][kk] for kk in out[k] if kk not in ("what",)})
    print("silhouette", out.get("silhouette"))


if __name__ == "__main__":
    main()
