#!/usr/bin/env python3
""""How hot" against "how long": an idealized preheat map.

The gas (recipe A's ratio, 1,300 sccm, dry) is held at a preheat temperature T for a time tau in an ideal isothermal
zone (any bore and length that give that tau), cooled at once (an ideal quench), then follows today's option C tube
from the preheat furnace body's end (x = -260 mm) to the coupon: the bare gap, the growth furnace's vestibule and
half the growth zone at 750 C (tube1d.solve with the preheat off: below 500 K nothing reacts, so the gas's colder
entry into this tail changes nothing). CRECK C1-C3 HT gives the gas at the catalyst; PR 89's coupon fits and its two
growth links (run_geom.growth_columns) give the growth. A real preheat adds the time its gas spends cooling in the
preheat furnace's unheated end (120 mm of 2 in. tube holds the gas 1 to 2 s; a 10 mm tube about 0.06 s), so it sits
on this map at a longer effective time than its heated zone alone gives.

    python map_ttau.py --workers 4          # -> out/map_ttau.csv and out/map_ttau_growth.csv
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tube1d as T1  # noqa: E402
import common as C  # noqa: E402
import run1d as R1  # noqa: E402
import run_geom as RG  # noqa: E402

OUT = HERE / "out"
TS = np.arange(650.0, 1050.1, 25.0)
TAUS = np.geomspace(0.01, 10.0, 25)
Q = 1300.0
BASE = dict(r=1.4, dil=0.0, inert="Ar", water_ppm=0.0, Tf_C=750.0)
_TAIL = {}


def tail(Tp: float):
    """Today's tube downstream of the preheat furnace's body (x > -260 mm), preheat off: gas temperature and ring
    times (the same for every preheat point)."""
    Tp = None
    if Tp not in _TAIL:
        X = C.mixture(BASE["r"], BASE["dil"], BASE["inert"], BASE["water_ppm"])
        g = T1.geometry()
        r = T1.solve(g, None, BASE["Tf_C"], gas=X, sccm=Q)
        x, Tg = r["x_mm"], r["Tg"]
        t = 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])
        dt = np.diff(np.concatenate([[0.0], 0.5 * (t[1:] + t[:-1]), [t[-1] + 0.5 * (t[-1] - t[-2])]]))
        pre, grow = r["furnaces"]
        m = (x > pre["body_b"]) & (x < 7.5)
        _TAIL[Tp] = dict(x=x[m], Tg=Tg[m], dt=dt[m], r=r, i_c=int(np.where(x[m] < 0)[0][-1]),
                         gas_C_at_coupon=float(np.interp(0.0, r["edges_mm"], r["Tg_edge"]) - 273.15),
                         seal_in=float(r["Tw"][0] - 273.15), seal_out=float(r["Tw"][-1] - 273.15),
                         q_grow=float(r["q_out"][(x >= grow["body_a"]) & (x <= grow["body_b"])].sum()))
    return _TAIL[Tp]


def point(args):
    Tp, tau = args
    import cantera as ct
    X = C.mixture(BASE["r"], BASE["dil"], BASE["inert"], BASE["water_ppm"])
    g = R1.gas()
    g.TPX = Tp + 273.15, C.P_ATM, X
    rr = ct.IdealGasConstPressureReactor(g, energy="off", clone=False)
    net = ct.ReactorNet([rr])
    net.advance(float(tau))
    Y = rr.phase.Y.copy()
    g.TPY = Tp + 273.15, C.P_ATM, Y
    after_pre = R1.composition(Y)
    tl = tail(Tp)
    Xpre = dict(zip(g.species_names, g.X))
    Xpre = {k: v for k, v in Xpre.items() if v > 0}
    rec, _ = R1.march(Xpre, tl["Tg"], tl["dt"], record_idx=(tl["i_c"],))
    # R1.march starts from 300 K at the given mole fractions: the same gas, so the march continues it
    comp = R1.composition(rec[tl["i_c"]])
    up = tl["x"] < 0
    arr = tau * math.exp(-RG.E_P / (RG.KB * (Tp + 273.15))) + float(
        np.sum(tl["dt"][up] * np.exp(-RG.E_P / (RG.KB * tl["Tg"][up]))))
    row = dict(name=f"map_T{Tp:.0f}_tau{tau:.4g}", Q_sccm=Q, Tp_C=Tp, tau_pre_s=tau, **BASE)
    row.update(gas_C_at_coupon=tl["gas_C_at_coupon"], seal_inlet_C=tl["seal_in"], seal_outlet_C=tl["seal_out"],
               heat_to_tube_growth_W=tl["q_grow"], arrhenius_int_s=arr)
    row.update({f"pre_{k}": v for k, v in after_pre.items() if k in ("x_C2H2_ppm", "x_CH4_ppm", "x_C6H6_ppm",
                                                                       "cshare_C2H4", "cshare_active", "cshare_tar",
                                                                       "cshare_saturated")})
    row.update(comp)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    pts = [(float(T), float(t)) for T in TS for t in TAUS]
    out = OUT / "map_ttau.csv"
    t0 = time.time()
    import multiprocessing as mp
    with mp.Pool(a.workers) as pool:
        rows = pool.map(point, pts, chunksize=4)
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} points in {(time.time() - t0) / 60:.1f} min")
    print("wrote", RG.growth_columns(out).relative_to(HERE))


if __name__ == "__main__":
    main()
