#!/usr/bin/env python3
"""Option C: wall and gas temperature and the gas's make-up along the whole tube, at the four transient points.

The steady sweep (../../sweep-c/run1d.py) marches the chemistry only to 5 mm past the coupon. Carbon deposits on
every hot stretch of the tube, including the growth furnace's downstream half, so this script runs the same 1D tube
model (../../c_gas1d.py) and the same CRECK plug-flow march (each 5 mm ring an isothermal constant-pressure batch
reactor for the ring's residence time, as run1d.march) over the whole tube, inlet coupling (x = -800 mm) to outlet
coupling (x = +440 mm), and writes one CSV per point with the species that make pyrolytic carbon.

    python options/transient-c/deposition/along_tube.py         # about 10 s per point; writes out/along_<point>.csv

Nothing here is measured; the furnace wall profile is the agent-proposed one of c_gas1d (see ../profile/).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent                    # options/transient-c/deposition
TC = HERE.parent                                          # options/transient-c
OPT = TC.parent                                           # options
for p in (str(OPT / "sweep-c"), str(TC)):
    if p not in sys.path:
        sys.path.insert(0, p)
import common as C  # noqa: E402  (sweep-c/common.py; also puts options/ and coupled-cht/ on the path)
import run1d as R1  # noqa: E402
import c_gas1d as G1  # noqa: E402
import cases as K  # noqa: E402

OUT = HERE / "out"
KEEP = ("C2H4", "H2", "C2H2", "CH4", "C2H6", "C3H6", "C3H4-P", "C3H4-A", "C4H2", "C4H4", "C4H6", "C6H6", "C6H5",
        "C5H6", "C5H5", "FULVENE", "MCPTD", "C10H8", "H", "CH3", "C2H3", "H2O")


def feed(point: dict, water_ppm: float = 0.0) -> dict:
    return C.mixture(K.R_A, 0.0, "Ar", water_ppm)


def run_point(name: str, point: dict, water_ppm: float = 0.0, profile=None) -> dict:
    """1D temperatures and the full-length march. profile: an optional replacement for c_gas1d.furnace_profile."""
    base = G1.furnace_profile
    if profile is not None:
        G1.furnace_profile = profile
    try:
        X = feed(point, water_ppm)
        r = G1.solve(point["Tp_C"], point["Tf_C"], gas=X, sccm=point["Q_sccm"])
    finally:
        G1.furnace_profile = base
    x, Tg, Tw = r["x_mm"], r["Tg"], r["Tw"]
    t = 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])
    dt = np.diff(np.concatenate([[0.0], 0.5 * (t[1:] + t[:-1]), [t[-1] + 0.5 * (t[-1] - t[-2])]]))  # as run1d
    g = R1.gas()
    import cantera as ct
    g.TPX = 300.0, C.P_ATM, X
    Y = g.Y.copy()
    idx = [g.species_index(s) for s in KEEP]
    nC = np.array([g.n_atoms(s, "C") for s in g.species_names])
    tar = [g.species_index(s) for s in C.TAR if s in g.species_names]
    Xr, ctar = [], []
    for T, d in zip(Tg, dt):
        g.TPY = float(T), C.P_ATM, Y
        if T > 500.0:
            rr = ct.IdealGasConstPressureReactor(g, energy="off", clone=False)
            net = ct.ReactorNet([rr])
            net.advance(float(d))
            Y = rr.phase.Y.copy()
            g.TPY = float(T), C.P_ATM, Y
        Xa = g.X
        Xr.append(Xa[idx])
        cx = nC * Xa
        ctar.append(float(cx[tar].sum() / cx.sum()))
    Xr = np.array(Xr)
    return dict(x_mm=x, Tw_K=Tw, Tg_K=Tg, Tch_K=r["Tch"], inside=r["inside"].astype(int), t_s=np.cumsum(dt), dt_s=dt,
                X=Xr, species=KEEP, cshare_tar=np.array(ctar), mdot=r["mdot"])


def write(name: str, res: dict, tag: str = "") -> Path:
    cols = ["x_mm", "channel_C", "inside_furnace", "wall_C", "gas_C", "t_s", "dt_s"] + [f"X_{s}" for s in res["species"]] \
        + ["cshare_tar"]
    data = np.column_stack([res["x_mm"], res["Tch_K"] - 273.15, res["inside"], res["Tw_K"] - 273.15, res["Tg_K"] - 273.15,
                            res["t_s"], res["dt_s"], res["X"], res["cshare_tar"]])
    p = OUT / f"along_{name}{tag}.csv"
    np.savetxt(p, data, delimiter=",", header=",".join(cols), comments="", fmt="%.6g")
    return p


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    for name, pt in K.POINTS.items():
        t0 = time.time()
        res = run_point(name, pt)
        p = write(name, res)
        x = res["x_mm"]
        i0 = int(np.where(x < 0.0)[0][-1])
        kc = res["species"].index("C2H4")
        summary[name] = dict(Q_sccm=pt["Q_sccm"], Tf_C=pt["Tf_C"], Tp_C=pt["Tp_C"],
                             wall_C_at_coupon=float(np.interp(0.0, x, res["Tw_K"]) - 273.15),
                             gas_C_at_coupon=float(np.interp(0.0, x, res["Tg_K"]) - 273.15),
                             x_C2H4_ppm_before_coupon=float(res["X"][i0, kc] * 1e6),
                             x_C2H4_ppm_at_outlet=float(res["X"][-1, kc] * 1e6),
                             seconds=round(time.time() - t0, 1), csv=p.name)
        print(name, json.dumps(summary[name]), flush=True)
    (OUT / "along_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
