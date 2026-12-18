#!/usr/bin/env python3
"""Option C cross-check: the chemistry of c_chem1d.py with the growth zone's thermal history taken from the 3D case
instead of the 1D model. Upstream of x = -250 (inlet coupling, preheater) the history is the 1D model's; from
x = -250 to the coupon's center it is the 3D gas field in 5 mm slices, each slice an isothermal batch reactor at its
mass-weighted mean temperature for its mass over the mass flow (plug flow; the slice's radial spread is averaged).

    python options/c_chem3d.py c_pre750      # writes options/out/c_chem3d_c_pre750.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "cht"))
from c_chem1d import MECH, march, ppm  # noqa: E402
from c_post import cell_data  # noqa: E402
from case import RUNS  # noqa: E402
from post import latest_time  # noqa: E402

OUT = HERE / "out"


def main(name: str):
    import cantera as ct
    case = RUNS / name
    spec = json.loads((case / "spec.json").read_text())
    fits = json.loads((case / "gas_fits.json").read_text())
    t = latest_time(case)
    C, V, T = cell_data(case, t, "gas")
    rho = spec["P"] * fits["W"] / 1000.0 / (8.314462618 * T)
    mdot = fits["mdot_kg_s"]
    edges = np.arange(-0.250, 0.0 + 1e-9, 0.005)
    idx = np.digitize(C[:, 0], edges) - 1
    ok = (idx >= 0) & (idx < len(edges) - 1)
    m_bin = np.bincount(idx[ok], weights=(rho * V)[ok], minlength=len(edges) - 1)
    T_bin = np.bincount(idx[ok], weights=(rho * V * T)[ok], minlength=len(edges) - 1) / m_bin
    dt3 = m_bin / mdot
    d = np.loadtxt(OUT / f"c_gas1d_{spec['preheat']}.csv", delimiter=",", skiprows=1)
    x1, Tg1, t1 = d[:, 0], d[:, 4] + 273.15, d[:, 5]
    dt1 = np.diff(np.concatenate([[0.0], 0.5 * (t1[1:] + t1[:-1]), [t1[-1] + 0.5 * (t1[-1] - t1[-2])]]))
    up = x1 < -250.0
    T_hist = np.concatenate([Tg1[up], T_bin])
    dt_hist = np.concatenate([dt1[up], dt3])
    g = ct.Solution(str(MECH))
    Y, _ = march(g, T_hist, dt_hist)
    sp = ppm(g, Y)
    one = json.loads((OUT / "c_chem1d.json").read_text())["results"][spec["preheat"]]["at_coupon_center_ppm"]
    hot1 = float(dt1[(x1 >= -250.0) & (x1 < 0.0) & (Tg1 > 973.15)].sum())
    res = dict(case=name, preheat=spec["preheat"],
               method="1D history to x = -250, then the 3D gas in 5 mm slices to the coupon; plug flow, CRECK",
               at_coupon_center_ppm={k: sp[k] for k in ("C2H2", "CH4", "C2H6", "C3H6", "C6H6")},
               one_d_at_coupon_center_ppm={k: one[k] for k in ("C2H2", "CH4", "C2H6", "C3H6", "C6H6")},
               growth_zone_time_above_700C_before_coupon_s=dict(three_d=round(float(dt3[T_bin > 973.15].sum()), 2),
                                                                one_d=round(hot1, 2)),
               growth_zone_time_to_coupon_s=dict(three_d=round(float(dt3.sum()), 2),
                                                 one_d=round(float(dt1[(x1 >= -250.0) & (x1 < 0.0)].sum()), 2)))
    (OUT / f"c_chem3d_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(json.dumps(main(sys.argv[1]), indent=1))
