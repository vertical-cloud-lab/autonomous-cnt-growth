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
    yw_raw = W["coupon_center_C"].values
    if not sw.exists() and load.exists():         # the center's switch, moved to this point's own load end value
        yw_raw = yw_raw - yw_raw[0] + yl[-1]
    yw = np.concatenate([[float(yl[-1])], yw_raw])
    if not load.exists():                         # scale the center's curve to the point's own steady offset
        Tf_c, Tf_p = K.POINTS["center"]["Tf_C"], K.POINTS[point]["Tf_C"]
        f = (Tf_p - 12.7 - 22.0) / (Tf_c - 12.7 - 22.0)
        yl = 22.0 + (yl - 22.0) * f
        yw = 22.0 + (yw - 22.0) * f
    return (tl, yl), (tw, yw), src


TAU_OUT_S = 60.0   # coupon cooling after the growth step (the stroke out), as kinetics/examples.py (TAU_HEAT_S)
VARIANTS = {
    "transient": "two-way coupon history; gas at the catalyst from the transient chemistry (on and off)",
    "instant_gas": "two-way coupon history; gas at the catalyst as a step at the valve switch",
    "lag60": "coupon as a 60 s lag to the two-way run's growth-gas value; gas as a step (the example's shape)",
}


def build(point: str, water: float, style="argon", variant="transient"):
    tm = K.TIMING_MIN
    t_on = (tm["heat"] + tm["reduce"]) * 60.0
    t_off = t_on + tm["grow"] * 60.0
    t_end = t_off + tm["unload_stroke"] * 60.0
    (tl, yl), (tw, yw), src = coupon_history(point)
    chem = HERE / "chem" / "out" / f"cat_{point}_{style}_w{water:g}.csv"
    if not chem.exists():
        raise SystemExit(f"no transient chemistry for {point} at {water:g} ppm: {chem}")
    G = pd.read_csv(chem)
    pre = K.POINTS[point]["pregrowth_sccm"] if style == "argon" else K.POINTS[point]["byu_style_pregrowth_sccm"]
    xh2_pre = pre["H2"] / sum(pre.values())
    tg = G["t_s"].values
    t = np.unique(np.concatenate([np.arange(0, t_end, 5.0), [t_on - 1e-3, t_off - 1e-3, t_end], t_on + tg,
                                  t_off + tg[tg < tm["unload_stroke"] * 60.0]]))
    t = t[t <= t_end]
    T_hold = float(yw[-1])
    if variant == "lag60":
        T = 22.0 + (T_hold - 22.0) * (1.0 - np.exp(-t / 60.0))
    else:
        T = np.where(t < t_on, np.interp(t, tl, yl, right=yl[-1]), np.interp(t - t_on, tw, yw, right=yw[-1]))
    T_off = float(np.interp(t_off, t, T))
    T = np.where(t > t_off, 22.0 + (T_off - 22.0) * np.exp(-(t - t_off) / TAU_OUT_S), T)
    rows = pd.DataFrame({"t_s": t, "T_C": T})
    for c in COLS[2:]:
        g = G[c].values if c in G else np.zeros(len(G))
        last = float(g[-1])
        pre_v = xh2_pre if c == "X_H2" else 0.0
        if variant == "transient":     # on: the chemistry's front; off: the same front leaving (mirror image)
            on = np.interp(t - t_on, tg, g, left=pre_v, right=last)
            share_off = np.interp(t - t_off, tg, (g - pre_v) / (last - pre_v) if last != pre_v else np.ones_like(g),
                                  left=0.0, right=1.0)
            val = np.where(t < t_off, on, last + (pre_v - last) * share_off)
        else:
            val = np.where((t >= t_on) & (t < t_off), last, pre_v)
        rows[c] = np.where(t < t_on, pre_v, val)
    OUT.mkdir(parents=True, exist_ok=True)
    tag = f"{point}_w{water:g}" + ("" if variant == "transient" else f"_{variant}")
    f = OUT / f"{tag}.csv"
    with open(f, "w") as fh:
        fh.write(f"# full_run.py: option C {point}, {water:g} ppm water, {style} pre-growth gas, variant {variant} "
                 f"({VARIANTS[variant]}). t_s from arrival in the hot zone; valves to the growth gas at {t_on:.0f} s "
                 f"and back at {t_off:.0f} s; coupon T from {src['load']} then {src['switch']}, cooling with a "
                 f"{TAU_OUT_S:.0f} s time constant after the growth step; gas from {chem.name}\n")
        rows[COLS].to_csv(fh, index=False, float_format="%.6g")
    return f, dict(point=point, water_ppm=water, style=style, variant=variant, t_gas_on_s=t_on, t_gas_off_s=t_off,
                   coupon_sources=src, chem_source=chem.name, coupon_growth_C=round(T_hold, 2),
                   coupon_at_gas_on_C=round(float(np.interp(t_on, t, T)), 2),
                   coupon_at_reduce_start_C=round(float(np.interp(tm["heat"] * 60.0, t, T)), 2))


def main(point, water, draws, style, variant):
    f, info = build(point, water, style, variant)
    r = subprocess.run([sys.executable, str(HERE / "kinetics" / "catalyst.py"), "run", str(f), "--draws", str(draws)],
                       capture_output=True, text=True, cwd=str(HERE / "kinetics"))
    if r.returncode:
        raise SystemExit(r.stderr[-3000:])
    js = f.with_name(f.stem + "_growth.json")
    summ = json.loads(js.read_text()) if js.exists() else dict(stdout=r.stdout[-2000:])
    gc = pd.read_csv(f.with_name(f.stem + "_growth.csv"))
    summ["H_end_of_growth_um"] = float(np.interp(info["t_gas_off_s"], gc["t_s"], gc["height_um"]))
    info["catalyst"] = summ
    ex = HERE / "kinetics" / "series" / f"{point}_{water:g}ppm_growth.json"
    if ex.exists():
        info["example_assumed_heatup"] = json.loads(ex.read_text())
    (OUT / f"{f.stem}_{style}.json").write_text(json.dumps(info, indent=1, default=str) + "\n")
    print(json.dumps({k: v for k, v in info.items() if k != "example_assumed_heatup"}, default=str)[:3000])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("point")
    ap.add_argument("--water", type=float, default=0.0)
    ap.add_argument("--draws", type=int, default=200)
    ap.add_argument("--style", default="argon")
    ap.add_argument("--variant", default="transient", choices=sorted(VARIANTS))
    a = ap.parse_args()
    main(a.point, a.water, a.draws, a.style, a.variant)
