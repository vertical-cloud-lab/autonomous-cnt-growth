#!/usr/bin/env python3
"""Collect the transient study's key numbers into out/summary.json and out/summary.md, from the files the other
scripts wrote (post_c.py, stress_c.py, unload_c.py, tube1d_t.py, full_run.py, and the forks' chem/, kinetics/,
deposition/, profile/ outputs). Re-run it after any run lands; the README quotes these tables.

    python options/transient-c/summary_tc.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

T_LOAD_C = 22.0          # the cold carrier's start temperature in every load run (T_load 295.15 K)
HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
CO = OUT / "coupled"
sys.path.insert(0, str(HERE))
import cases as K  # noqa: E402


def jload(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


def first_settled(t, y, target, tol):
    """First time after which y stays within tol of target."""
    bad = np.where(np.abs(np.asarray(y) - target) > tol)[0]
    if len(bad) == 0:
        return float(t[0])
    if bad[-1] + 1 >= len(t):
        return None
    return float(t[bad[-1] + 1])


def load_row(run: str, ref: str):
    d = pd.read_csv(CO / f"{run}.csv") if (CO / f"{run}.csv").exists() else None
    r = jload(CO / f"{ref}.json")
    if d is None or r is None:
        return None
    Tref = r["final"]["coupon_center_C"]
    t = d["t_s"].to_numpy()
    y = d["coupon_center_C"].to_numpy()
    w_ref = r["final"]["window_out_min_C"]
    i_w = int(np.argmin(d["window_out_min_C"]))
    i_s = int(np.argmax(d["coupon_spread_K"]))
    t2 = first_settled(t, y, Tref, 2.0)
    t3 = first_settled(t, y, Tref, 3.0)
    t5 = first_settled(t, y, Tref, 5.0)
    row = dict(run=run, ref=ref, coupon_steady_C=round(Tref, 1), set_point_minus_coupon_K=None,
               t_within_5K_s=t5, t_within_3K_s=t3, t_within_2K_s=t2,
               recipe_ready_s=(t3 + 60.0) if t3 is not None else None,
               coupon_at_210s_C=round(float(np.interp(210.0, t, y)), 1),
               coupon_spread_peak_K=round(float(d["coupon_spread_K"].iloc[i_s]), 1),
               coupon_spread_peak_at_s=float(t[i_s]),
               window_out_min_C=round(float(d["window_out_min_C"].iloc[i_w]), 1), window_out_min_at_s=float(t[i_w]),
               window_out_steady_C=round(w_ref, 1), window_dip_K=round(w_ref - float(d["window_out_min_C"].iloc[i_w]), 1),
               tau_fit_s=None)
    # first-order lag fitted on (T_ref - T) / (T_ref - T0) between 20 % and 99 % of the rise
    T0 = 22.0
    f = (Tref - y) / (Tref - T0)
    m = (f < 0.8) & (f > 0.01)
    if m.sum() > 3:
        row["tau_fit_s"] = round(float(-np.polyfit(t[m], np.log(f[m]), 1)[0] ** -1), 1)
    return row


def stress_row(run: str):
    js = jload(OUT / "stress" / f"{run}.json")
    if js is None:
        return None
    rows = js["rows"]
    res = dict(run=run, times_s=sorted({r["t_s"] for r in rows}))
    for part in ("TUBE", "SLED", "CARRIER", "COUPON"):
        pr = [r for r in rows if r["part"] == part]
        if not pr:
            continue
        key = "window_flat_max_principal_MPa" if part == "TUBE" else "max_principal_MPa"
        vals = [(r.get(key, r["max_principal_MPa"]), r["t_s"]) for r in pr]
        v, tt = max(vals)
        res[part] = dict(peak_MPa=round(v, 2), at_s=tt, first_MPa=round(vals[0][0], 2),
                         last_MPa=round(sorted(pr, key=lambda r: r["t_s"])[-1].get(key, 0.0), 2))
    return res


def main():
    S = {}
    loads = {}
    for p in ("center", "high775", "low", "high725"):
        r = load_row(f"tc_load_{p}", f"tc_s_pre_{p}")
        if r:
            loads[p] = r
    S["load"] = loads
    for k in ("tc_load_center_ow_frozen", "tc_load_center_ow_radiation", "tc_load_center_h05"):
        r = load_row(k, "tc_s_pre_center")
        if r:
            S.setdefault("load_variants", {})[k] = r
    for k in ("tc_load_center_w1", "tc_load_center_n24"):
        d = pd.read_csv(CO / f"{k}.csv") if (CO / f"{k}.csv").exists() else None
        b = pd.read_csv(CO / "tc_load_center.csv")
        if d is not None:
            tt = d["t_s"].to_numpy()
            # Both runs start from the cold carrier (22 C) at t = 0; the 4 s run writes its first row at t = 4 s.
            tb, cb = b["t_s"].to_numpy(), b["coupon_center_C"].to_numpy()
            if tb[0] > 0:
                tb, cb = np.r_[0.0, tb], np.r_[T_LOAD_C, cb]
            yb = np.interp(tt, tb, cb)
            S.setdefault("load_checks", {})[k] = dict(
                t_end_s=float(tt[-1]), max_abs_diff_from_4s_explicit_K=round(float(np.max(np.abs(d["coupon_center_C"] - yb))), 1),
                t_of_max_diff_s=float(tt[int(np.argmax(np.abs(d["coupon_center_C"] - yb)))]),
                max_abs_diff_after_40s_K=round(float(np.max(np.abs((d["coupon_center_C"] - yb)[tt >= 40.0]))), 2)
                if (tt >= 40.0).any() else None,
                window_out_min_diff_K=round(float(d["window_out_min_C"].min() - b["window_out_min_C"][b["t_s"] <= tt[-1]].min()), 2),
                at_end_diff_K=round(float(d["coupon_center_C"].iloc[-1] - yb[-1]), 1))
            m = b.merge(d, on="t_s", suffixes=("_b", "_d"))        # the times both runs wrote (the 4 s window ends)
            dm = (m["coupon_center_C_d"] - m["coupon_center_C_b"]).to_numpy()
            S["load_checks"][k].update(at_shared_times=dict(
                t_first_s=float(m["t_s"].iloc[0]), first_diff_K=round(float(dm[0]), 2),
                later_min_K=round(float(dm[1:].min()), 2) if len(dm) > 1 else None,
                later_max_K=round(float(dm[1:].max()), 2) if len(dm) > 1 else None))
    steady = {}
    ex = pd.read_csv(HERE / "kinetics" / "out" / "examples.csv")
    ex = ex[ex.ppm == 0].set_index("point")["T_coupon_C"].to_dict()     # PR 89's 1D coupon temperature, dry
    for p in ("center", "high775", "low", "high725"):
        js = jload(CO / f"tc_s_pre_{p}.json")
        of = jload(OUT / "steady3d" / f"tc_{p}_ss.json")
        if js:
            steady[p] = dict(two_way_coupon_C=round(js["final"]["coupon_center_C"], 2),
                             two_way_spread_K=round(js["final"]["coupon_spread_K"], 2),
                             two_way_window_out_min_C=round(js["final"]["window_out_min_C"], 1),
                             openfoam_coupon_C=(of or {}).get("coupon_top", {}).get("center_C") if of else None,
                             pr89_1d_coupon_C=ex.get(p))
    S["steady"] = steady
    for p in ("center", "high775", "low", "high725"):
        sw = jload(CO / f"tc_switch_{p}.json")
        if not sw:
            continue
        dsw = pd.read_csv(CO / f"tc_switch_{p}.csv")
        row = dict(start_C=round(sw["first"]["coupon_center_C"], 2),
                   end_C=round(sw["final"]["coupon_center_C"], 2),
                   change_K=round(sw["final"]["coupon_center_C"] - sw["first"]["coupon_center_C"], 2),
                   within_1K_of_end_s=sw["time_within_1K_of_run_end_s"],
                   drift_last_60s_K=round(sw["coupon_change_last_60s_K"], 2),
                   window_out_start_C=round(float(dsw["window_out_min_C"].iloc[0]), 1),
                   window_out_end_C=round(float(dsw["window_out_min_C"].iloc[-1]), 1),
                   window_out_max_C=round(float(dsw["window_out_min_C"].max()), 1))
        S.setdefault("switch", {})[p] = row
        if p == "center":
            S["switch_center"] = row
    for k in [f"tc_{m}_{p}" for p in ("center", "high775", "low", "high725") for m in ("heatup", "cool")]:
        f = CO / f"{k}.csv"
        if not f.exists():
            continue
        d = pd.read_csv(f)
        t = d["t_s"].to_numpy()
        y = d["coupon_center_C"].to_numpy()
        r = dict(t_end_s=float(t[-1]), coupon_end_C=round(float(y[-1]), 1),
                 window_out_min_C=round(float(d["window_out_min_C"].min()), 1),
                 window_out_max_C=round(float(d["window_out_max_C"].max()), 1),
                 window_dT_through_max_K=round(float(d["window_dT_through_K"].max()), 1),
                 coupon_spread_max_K=round(float(d["coupon_spread_K"].max()), 1))
        if "heatup" in k:
            pt = k.split("_", 2)[2]
            ref = jload(CO / f"tc_s_pre_{pt}.json")["final"]["coupon_center_C"]
            ramp_end_s = (K.POINTS[pt]["Tf_C"] - (K.T_ROOM_K - 273.15)) / 20.0 * 60.0     # 20 C/min from the room
            t2 = first_settled(t, y, ref, 2.0)
            r.update(coupon_steady_C=round(ref, 1), t_within_2K_s=t2, t_within_5K_s=first_settled(t, y, ref, 5.0),
                     ramp_end_s=round(ramp_end_s, 1),
                     t_within_2K_after_ramp_end_s=round(t2 - ramp_end_s, 1) if t2 is not None else None)
        else:
            for lim in (300.0, 100.0, 60.0):
                below = np.where(y <= lim)[0]
                r[f"t_coupon_below_{lim:.0f}C_s"] = float(t[below[0]]) if len(below) else None
        S[k] = r
    S["stress"] = {k: v for k in [f"tc_{m}_{p}" for m in ("load", "heatup", "cool")
                                  for p in ("center", "high775", "low", "high725")]
                   + [f"unload_tc_s_pre_center_{c}" for c in ("HE_stroke379", "AR_stroke379", "HE", "AR")]
                   if (v := stress_row(k))}
    un = {}
    for f in sorted((OUT / "unload").glob("*.json")):
        js = jload(f)
        un[f.stem] = dict(gas=js["gas"], start=("stroke end, mean %.0f C" % js["stroke_C"]) if js.get("stroke_C")
                          else "hot zone, mean %.0f C" % js["T_start_mean_C"],
                          carrier_below_60C_min=round(js["time_carrier_below_60C_min"], 1),
                          carrier_below_50C_min=round(js["time_carrier_below_50C_min"], 1))
    S["unload"] = un
    t1 = jload(OUT / "tube1d" / "summary.json")
    if t1:
        S["tube1d"] = {p: dict(ramp_min=v["ramp_min"], x0_within_2K_min=v["time_x0_within_2K_of_steady_min"],
                               seal_max_C=round(max(v["heatup_max_C"]["inlet_coupling"], v["heatup_max_C"]["outlet_coupling"],
                                                    v["steady_C"]["inlet_coupling"], v["steady_C"]["outlet_coupling"]), 1),
                               cool_x0_below_300C_min=v["cool_time_x0_below_300C_min"],
                               cool_x0_below_100C_min=v["cool_time_x0_below_100C_min"])
                       for p, v in t1["points"].items()}
    fr = {}
    exf = HERE / "kinetics" / "out" / "examples.csv"
    ex = pd.read_csv(exf) if exf.exists() else None
    for f in sorted((OUT / "full_run").glob("*_argon.json")):
        js = jload(f)
        c = js["catalyst"]
        key = f"{js['point']}_w{js['water_ppm']:g}"
        row = fr.setdefault(key, dict(point=js["point"], water_ppm=js["water_ppm"],
                                      coupon_sources=js["coupon_sources"], coupon_growth_C=js["coupon_growth_C"],
                                      coupon_at_reduce_start_C=js["coupon_at_reduce_start_C"]))
        row[js.get("variant", "transient")] = dict(
            height_um=round(c["H_final_um"]), height_p16_50_84_um=[round(x) for x in c["H_final_um_p16_50_84"]])
        if ex is not None:
            m = ex[(ex.point == js["point"]) & (ex.ppm == js["water_ppm"])]
            if len(m):
                row["example"] = dict(height_um=round(float(m.H_end_of_growth_um.iloc[0])),
                                      coupon_C=float(m.T_coupon_C.iloc[0]),
                                      note="kinetics/examples.py: PR 89's 1D coupon temperature, 60 s lag, gas as a step")
    for row in fr.values():
        tr, ig, lg, exr = (row.get(k, {}).get("height_um") for k in ("transient", "instant_gas", "lag60", "example"))
        if tr and ig:
            row["gas_delay_cost_pct"] = round(100.0 * (ig - tr) / ig, 1)
        if lg and exr:
            row["coupon_level_cost_pct"] = round(100.0 * (exr - lg) / exr, 1)
        if ig and lg:
            row["coupon_shape_effect_pct"] = round(100.0 * (ig - lg) / lg, 1)
    S["full_run"] = fr
    (OUT / "summary.json").write_text(json.dumps(S, indent=1, default=str) + "\n")
    print(json.dumps(S, indent=1, default=str))


if __name__ == "__main__":
    main()
