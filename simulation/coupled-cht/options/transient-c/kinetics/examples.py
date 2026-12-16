#!/usr/bin/env python3
"""Example time series for catalyst.py at option C's four points (issue 84, part 3), until the preCICE transients
and the time-dependent gas chemistry supply the real ones. Agent-built; the coupon's heat-up is assumed.

The run follows ../cases.py (TIMING_MIN): the carrier is loaded and pushed into the hot zone (1.5 min), the coupon
heats (3.5 min) and the catalyst is reduced (5 min) in the pre-growth gas (argon in place of the ethylene, same H2
flow), the growth gas is switched on for 10 min, then the sled is pulled back (1.5 min) in the pre-growth gas.
Assumed until the transients report: the coupon at 25 C in the load lock, then a first-order approach to its steady
temperature (PR 89's 1D sweep, links.T_COUPON) with a 60 s time constant once in the hot zone, and the gas at the
catalyst jumping to its steady CRECK composition (out/chem_inputs.json) when the growth gas is switched on.

    python examples.py      # -> series/<point>_<ppm>ppm.csv, out/examples.csv, out/examples_curves.json
    python catalyst.py run series/center_0ppm.csv          # the CLI on one of them
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SER = HERE / "series"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import catalyst as CAT  # noqa: E402
import cases as CS  # noqa: E402

CHEM = json.loads((OUT / "chem_inputs.json").read_text())
T_COUPON = {"center": 737.1, "low": 737.8, "high725": 712.1, "high775": 762.1}     # links.T_COUPON
TAU_HEAT_S = 60.0          # assumed coupon heat-up time constant in the hot zone
DT_S = 5.0
N_DRAWS = int(os.environ.get("EX_DRAWS", "60"))
COLS = ("X_C2H4", "X_C2H2", "X_ACT_other", "X_TAR", "X_H2", "X_C3H6", "X_H2O")


def build(point: str, ppm: float) -> pd.DataFrame:
    tm = CS.TIMING_MIN
    p = CS.POINTS[point]
    t_load = tm["load_stroke"] * 60.0
    t_on = t_load + (tm["heat"] + tm["reduce"]) * 60.0
    t_off = t_on + tm["grow"] * 60.0
    t_end = t_off + tm["unload_stroke"] * 60.0
    t = np.arange(0.0, t_end + 1e-9, DT_S)
    T_ss = T_COUPON[point]
    T = np.where(t < t_load, 25.0, 25.0 + (T_ss - 25.0) * (1.0 - np.exp(-(t - t_load) / TAU_HEAT_S)))
    T = np.where(t > t_off, 25.0 + (T - 25.0) * np.exp(-(t - t_off) / TAU_HEAT_S), T)
    Q = p["Q_sccm"]
    xh_pre = p["pregrowth_sccm"]["H2"] / Q
    g = CHEM[f"optc_{point}"]
    on = (t >= t_on) & (t < t_off)
    df = pd.DataFrame({"t_s": t, "T_C": T})
    for c in COLS:
        if c == "X_H2":
            df[c] = np.where(on, g["X_H2"], xh_pre)
        elif c == "X_H2O":
            df[c] = ppm * 1e-6
        else:
            df[c] = np.where(on, g[c], 0.0)
    df.attrs.update(t_on=t_on, t_off=t_off)
    return df


def write(df: pd.DataFrame, path: Path, point: str, ppm: float):
    path.parent.mkdir(parents=True, exist_ok=True)
    head = ("# catalyst.py input (examples.py): option C {pt}, {ppm:g} ppm water. Columns: t_s time (s); T_C coupon "
            "temperature (C, assumed 60 s heat-up); X_* mole fractions at the catalyst (CRECK, out/chem_inputs.json "
            "optc_{pt}); X_ACT_other = C3H4-P + C3H4-A + C4H2 + C4H4 + C4H6; X_TAR = C6H6 + C10H8 + C5H6 + FULVENE + "
            "MCPTD; the rest is inert (argon before and after growth).\n").format(pt=point, ppm=ppm)
    with open(path, "w") as fh:
        fh.write(head)
        df.to_csv(fh, index=False, float_format="%.6g")


def summarize(res: dict, t_on: float, t_off: float) -> dict:
    t, v, H, L = res["t_s"], res["rate_um_min"], res["height_um"], res["live_fraction"]
    g = (t >= t_on) & (t <= t_off)
    vmax = float(np.max(v[g])) if g.any() else 0.0
    i90 = np.nonzero(g & (v >= 0.9 * vmax))[0]
    i10 = np.nonzero(g & (v >= 0.1 * vmax))[0]
    return dict(v_max_um_min=vmax,
                t_to_10pct_rate_s=float(t[i10[0]] - t_on) if len(i10) else math.nan,
                t_to_90pct_rate_s=float(t[i90[0]] - t_on) if len(i90) else math.nan,
                H_end_of_growth_um=float(np.interp(t_off, t, H)),
                live_fraction_end=float(np.interp(t_off, t, L)),
                n_end_pre_growth=float(np.interp(t_on, t, res["n"])), phi_at_gas_on=float(np.interp(t_on, t,
                                                                                                   res["phi"])),
                stopped_during_growth=bool(math.isfinite(res["t_stop_s"]) and res["t_stop_s"] <= t_off),
                t_stop_after_gas_on_s=float(res["t_stop_s"] - t_on) if math.isfinite(res["t_stop_s"]) else math.nan)


def main():
    P0 = CAT.load()
    Ps = [P0] + CAT.draws(N_DRAWS)
    rows, curves = [], {}
    for point in CS.POINTS:
        for ppm in sorted(set(CS.WATER_PPM) | {10.0}) if point == "center" else (0.0,):
            df = build(point, ppm)
            t_on, t_off = df.attrs["t_on"], df.attrs["t_off"]
            write(df, SER / f"{point}_{ppm:g}ppm.csv", point, ppm)
            X = {c: df[c].values for c in COLS}
            sims = []
            for j, P in enumerate(Ps):
                r = CAT.simulate(P, df.t_s.values, df.T_C.values, X, P.get("lv_byu", 0.0), P.get("lt_byu", 0.0),
                                 phi0=0.0, dt_s=1.0 if j == 0 else 2.0)
                sims.append((r, summarize(r, t_on, t_off)))
            nom = sims[0][1]
            row = dict(point=point, ppm=ppm, T_coupon_C=T_COUPON[point], **nom)
            for k in ("v_max_um_min", "H_end_of_growth_um", "t_to_90pct_rate_s", "live_fraction_end"):
                vals = np.array([s[1][k] for s in sims[1:]], float)
                row[k + "_p16"], row[k + "_p84"] = (float(x) for x in np.nanpercentile(vals, [16, 84]))
            rows.append(row)
            # curves on a common 10 s grid from gas-on, for the figure
            tg = np.arange(-60.0, (t_off - t_on) + 90.0 + 1e-9, 10.0)
            Hs = np.array([np.interp(t_on + tg, s[0]["t_s"], s[0]["height_um"]) for s in sims])
            vs = np.array([np.interp(t_on + tg, s[0]["t_s"], s[0]["rate_um_min"]) for s in sims])
            curves[f"{point}_{ppm:g}"] = dict(t_from_gas_on_s=tg.tolist(), H_nominal=Hs[0].tolist(),
                                             H_p16=np.percentile(Hs[1:], 16, axis=0).tolist(),
                                             H_p84=np.percentile(Hs[1:], 84, axis=0).tolist(),
                                             v_nominal=vs[0].tolist())
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "examples.csv", index=False, float_format="%.4g")
    (OUT / "examples_curves.json").write_text(json.dumps(dict(curves=curves, tau_heat_s=TAU_HEAT_S,
                                                              n_draws=N_DRAWS), indent=0) + "\n")
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
