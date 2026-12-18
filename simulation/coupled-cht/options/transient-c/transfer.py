#!/usr/bin/env python3
"""Option C, the x arm's stroke: how warm the sled is when it reaches the hot zone, and how cool when it reaches the
load lock. A lumped model of the sled, carrier and coupon (about 40 g of fused quartz and Si) moving along the tube at
the arm's speed (cycle-time.md: 10 to 15 mm/s over 856 mm, from the load lock at x = +865 mm to the growth zone at
x = 0), exchanging radiation with the bore wall at the 1D model's temperature where it is (tube1d_t.py / c_gas1d.py,
gray, the sled's own emissivity 0.75 for a small body in a long tube) and heat with the gas (laminar, h about
10 W/m2 K at the 1D gas temperature).

The coupled 3D load run starts the parts at room temperature; this says how much of the heat-up the stroke itself
does, and what the 3D runs' cold start leaves out.

    python options/transient-c/transfer.py          # out/transfer.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OPT = HERE.parent
ROOT = OPT.parent
for p in (str(HERE), str(ROOT), str(OPT)):
    if p not in sys.path:
        sys.path.insert(0, p)
import cases as K  # noqa: E402
import c_gas1d as G1  # noqa: E402
import c_mesh as CM  # noqa: E402
import props as P  # noqa: E402

SIGMA = 5.670374419e-8
EPS = 0.75
H_GAS = 10.0
X_LL = 865.0                          # load lock (params.yaml)


def lumped_parts():
    """Mass (kg), heat capacity per K at 300/800/1200 K (J/K) and outside area (m2) of sled, carrier and coupon."""
    rho_q, rho_si = P.MAT["quartz"]["rho"], P.MAT["silicon"]["rho"]
    z_plate_bot = CM.CAR_TOP - CM.CAR[2] - CM.SLED_T
    v_plate = CM.SLED_L * CM.SLED_W * CM.SLED_T
    v_run = 2 * CM.SLED_L * CM.RUN_W * (z_plate_bot - CM.Z_RUN_BOT)
    v_car = CM.CAR[0] * CM.CAR[1] * CM.CAR[2] - CM.SUB[0] * CM.SUB[1] * CM.POCKET
    v_sub = CM.SUB[0] * CM.SUB[1] * CM.SUB[2]
    mq = rho_q * (v_plate + v_run + v_car) * 1e-9
    ms = rho_si * v_sub * 1e-9
    C = [mq * a + ms * b for a, b in zip(P.MAT["quartz"]["cp"], P.MAT["silicon"]["cp"])]
    A = (2 * CM.SLED_L * CM.SLED_W + 2 * CM.SLED_L * CM.SLED_T + 4 * CM.SLED_L * (z_plate_bot - CM.Z_RUN_BOT)
         + CM.CAR[0] * CM.CAR[1] + 2 * (CM.CAR[0] + CM.CAR[1]) * CM.CAR[2]) * 1e-6
    return dict(m_quartz_kg=mq, m_si_kg=ms, C_J_K=C, A_m2=A)


def stroke(point: dict, speed_mm_s: float, direction: str, T0_K: float, dt=0.25):
    X = {k: v / sum(point["pregrowth_sccm"].values()) for k, v in point["pregrowth_sccm"].items()}
    r = G1.solve(point["Tp_C"], point["Tf_C"], gas=X, sccm=point["Q_sccm"])
    xw, Tw, Tg = r["x_mm"], r["Tw"], r["Tg"]
    lp = lumped_parts()
    Cf = lambda T: np.interp(T, P.T3, lp["C_J_K"])  # noqa: E731
    x = X_LL if direction == "in" else 0.0
    x_end = 0.0 if direction == "in" else X_LL
    sgn = -1.0 if direction == "in" else 1.0
    T = T0_K
    t = 0.0
    hist = []
    while (x - x_end) * sgn < 0:
        Tw_x = float(np.interp(x, xw, Tw, right=G1.T_ROOM))
        Tg_x = float(np.interp(x, xw, Tg, right=G1.T_ROOM))
        q = EPS * SIGMA * (Tw_x ** 4 - T ** 4) * lp["A_m2"] + H_GAS * lp["A_m2"] * (Tg_x - T)
        T += q * dt / Cf(T)
        x += sgn * speed_mm_s * dt
        t += dt
        hist.append((t, x, T - 273.15))
    return dict(speed_mm_s=speed_mm_s, direction=direction, T_start_C=T0_K - 273.15, T_end_C=T - 273.15,
                stroke_s=t, history=hist[::20])


def main():
    out = dict(parts=lumped_parts(), eps=EPS, h_gas=H_GAS, points={})
    for key, pt in K.POINTS.items():
        res = []
        for v in K.TRANSFER_SPEED_MM_S:
            res.append(stroke(pt, v, "in", 295.15))
            res.append(stroke(pt, v, "out", pt["Tf_C"] + 273.15 - 12.0))
        out["points"][key] = res
        print(key, [(r_["direction"], r_["speed_mm_s"], round(r_["T_end_C"], 1), round(r_["stroke_s"], 1)) for r_ in res])
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "transfer.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
