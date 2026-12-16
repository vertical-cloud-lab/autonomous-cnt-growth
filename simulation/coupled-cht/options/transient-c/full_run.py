#!/usr/bin/env python3
"""One whole growth run at a point, put together from the three time-dependent pieces and fed to the catalyst model:

- the coupon's temperature from the two-way runs (coupled.py through post_c.py): the cold carrier's heat-up after it
  arrives (load), held at its end value until the growth gas comes on, then the gas switch (switch), then held;
- the gas at the catalyst from the transient chemistry (chem/transient_chem.py: out/cat_<point>_<style>_w<ppm>.csv,
  time from the valve switch), shifted to the moment the recipe switches the gas on;
- before that, the pre-growth gas (argon where the ethylene will be, hydrogen as in the growth gas).

The recipe (cases.TIMING_MIN): arrival at t = 0, heat 3.5 min, reduce 5 min, grow 10 min. The result is compared with
kinetics/examples.py's run of the same point, which assumed a 60 s heat-up and the gas at the catalyst at once.

    python options/transient-c/full_run.py center --water 0 [--draws 200]
Writes out/full_run/<point>_w<ppm>.csv (the catalyst model's input) and its _growth.csv and .json.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as K  # noqa: E402

OUT = HERE / "out" / "full_run"
CO = HERE / "out" / "coupled"
COLS = ["t_s", "T_C", "X_C2H4", "X_C2H2", "X_ACT_other", "X_TAR", "X_H2", "X_C3H6", "X_H2O"]


def coupon_history(point: str):
    """(t from arrival, coupon center C) for the load and (t from the switch, C) for the switch, from the two-way runs
    at the point, or at the center scaled to the point's steady offset when the point has no run of its own."""
    load = CO / f"tc_load_{point}.csv"
    sw = CO / f"tc_switch_{point}.csv"
    src = dict(load=load.name if load.exists() else "tc_load_center.csv (scaled)",
               switch=sw.name if sw.exists() else "tc_switch_center.csv (shifted)")
    L = pd.read_csv(load if load.exists() else CO / "tc_load_center.csv")
    W = pd.read_csv(sw if sw.exists() else CO / "tc_switch_center.csv")
    tl = np.concatenate([[0.0], L["t_s"].values])
    yl = np.concatenate([[K.T_ROOM_K - 273.15], L["coupon_center_C"].values])
    tw = np.concatenate([[0.0], W["t_s"].values])
    yw = np.concatenate([[float(yl[-1])], W["coupon_center_C"].values])
    if not load.exists():                         # scale the center's curve to the point's own steady offset
        Tf_c, Tf_p = K.POINTS["center"]["Tf_C"], K.POINTS[point]["Tf_C"]
        f = (Tf_p - 12.7 - 22.0) / (Tf_c - 12.7 - 22.0)
        yl = 22.0 + (yl - 22.0) * f
        yw = 22.0 + (yw - 22.0) * f
    if not sw.exists() and load.exists():
        yw = yw - yw[0] + yl[-1]
    return (tl, yl), (tw, yw), src


def build(point: str, water: float, style="argon"):
    t_on = (K.TIMING_MIN["heat"] + K.TIMING_MIN["reduce"]) * 60.0
    t_end = t_on + K.TIMING_MIN["grow"] * 60.0 + 120.0
    (tl, yl), (tw, yw), src = coupon_history(point)
    chem = HERE / "chem" / "out" / f"cat_{point}_{style}_w{water:g}.csv"
    if not chem.exists():
        raise SystemExit(f"no transient chemistry for {point} at {water:g} ppm: {chem}")
    G = pd.read_csv(chem)
    pre = K.POINTS[point]["pregrowth_sccm"] if style == "argon" else K.POINTS[point]["byu_style_pregrowth_sccm"]
    xh2_pre = pre["H2"] / sum(pre.values())
    t = np.unique(np.concatenate([np.arange(0, t_on, 5.0), [t_on - 1e-3], t_on + G["t_s"].values,
                                  np.arange(t_on + G["t_s"].max(), t_end, 5.0), [t_end]]))
    T = np.where(t < t_on, np.interp(t, tl, yl, right=yl[-1]), np.interp(t - t_on, tw, yw, right=yw[-1]))
    rows = pd.DataFrame({"t_s": t, "T_C": T})
    for c in COLS[2:]:
        g = G[c].values if c in G else np.zeros(len(G))
        last = float(g[-1])
        rows[c] = np.where(t < t_on, xh2_pre if c == "X_H2" else 0.0,
                           np.interp(t - t_on, G["t_s"].values, g, right=last))
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"{point}_w{water:g}.csv"
    with open(f, "w") as fh:
        fh.write(f"# full_run.py: option C {point}, {water:g} ppm water, {style} pre-growth gas. t_s from arrival in the "
                 f"hot zone; gas on at {t_on:.0f} s; coupon T from {src['load']} then {src['switch']}; gas from "
                 f"{chem.name}\n")
        rows[COLS].to_csv(fh, index=False, float_format="%.6g")
    return f, dict(point=point, water_ppm=water, style=style, t_gas_on_s=t_on, coupon_sources=src,
                   chem_source=chem.name, coupon_at_gas_on_C=round(float(np.interp(t_on, t, T)), 2),
                   coupon_at_reduce_start_C=round(float(np.interp(K.TIMING_MIN["heat"] * 60.0, t, T)), 2))


def main(point, water, draws, style):
    f, info = build(point, water, style)
    r = subprocess.run([sys.executable, str(HERE / "kinetics" / "catalyst.py"), "run", str(f), "--draws", str(draws)],
                       capture_output=True, text=True, cwd=str(HERE / "kinetics"))
    if r.returncode:
        raise SystemExit(r.stderr[-3000:])
    js = f.with_name(f.stem + "_growth.json")
    summ = json.loads(js.read_text()) if js.exists() else dict(stdout=r.stdout[-2000:])
    info["catalyst"] = summ
    ex = HERE / "kinetics" / "series" / f"{point}_{water:g}ppm_growth.json"
    if ex.exists():
        info["example_assumed_heatup"] = json.loads(ex.read_text())
    (OUT / f"{point}_w{water:g}_{style}.json").write_text(json.dumps(info, indent=1, default=str) + "\n")
    print(json.dumps({k: v for k, v in info.items() if k != "example_assumed_heatup"}, default=str)[:3000])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("point")
    ap.add_argument("--water", type=float, default=0.0)
    ap.add_argument("--draws", type=int, default=200)
    ap.add_argument("--style", default="argon")
    a = ap.parse_args()
    main(a.point, a.water, a.draws, a.style)
