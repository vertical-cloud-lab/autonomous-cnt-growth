#!/usr/bin/env python3
"""Option C sweep: from the 3D growth-zone cases to every case of the 1D design.

The 1D tube model has no slots and no coupon, so it reads the coupon a few kelvin warm (options/README.md: the 1D gas
at the coupon is 4.0 K above the 3D coupon at BYU recipe A). The 3D cases (out/3d/*.json, run3d.py) give, at each of
their settings: the coupon's center temperature, its spread over 15 mm and its +-5 K square, the window flat's
coldest and hottest points and its peak tension (CalculiX), the slots' heat loss, and the gas's time above 700 C in
the growth zone. This fits each of those, across the 3D cases, to three physical drivers the 1D model gives for every
case, and checks each fit by leaving one 3D case out at a time:

- s = ((T_f + 273.15)^4 - T_room^4) / (1023.15^4 - T_room^4): the furnace's radiation, 1 at 750 C (what the cold
  slots take from the coupon and the window grows with it);
- g = T_f - T_gas,1D(coupon): how far below the furnace the gas arrives at the coupon (flow, mixture, preheat);
- k = the gas's thermal conductivity at T_f over BYU recipe A's (H2 and He conduct 5 to 10 times better than Ar):
  how strongly the gas pulls the coupon toward its own temperature.

Writes out/coupon_fits.json (coefficients, leave-one-out errors, the 3D table) and out/cases_<design>.csv (the 1D
results with the coupon, window and slot columns added).

    python options/sweep-c/coupon.py out/1d/runner_1d.csv
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import props as PR  # noqa: E402

T_ROOM = 295.15
OUT3 = C.OUT / "3d"


def k_ratio(df: pd.DataFrame) -> np.ndarray:
    ref = None
    out = []
    cache = {}
    for r, d, i, tf in zip(df.r, df.dil, df.inert, df.Tf_C):
        key = (round(float(r), 4), round(float(d), 4), i if d > 0 else "Ar")
        if key not in cache:
            p = PR.gas_props(C.mixture(*key, 0.0))
            cache[key] = p
        p = cache[key]
        out.append(float(np.interp(tf + 273.15, p["T"], p["k"])))
    if ref is None:
        p = PR.gas_props(C.mixture(1.4, 0.0, "Ar", 0.0))
        ref = float(np.interp(1023.15, p["T"], p["k"]))
    return np.array(out) / ref


def drivers(df: pd.DataFrame) -> pd.DataFrame:
    X = pd.DataFrame(index=df.index)
    X["s"] = ((df.Tf_C + 273.15) ** 4 - T_ROOM ** 4) / (1023.15 ** 4 - T_ROOM ** 4)
    X["g"] = df.Tf_C - df.gas_C_at_coupon
    X["k"] = k_ratio(df)
    return X


def load_3d() -> pd.DataFrame:
    rows = []
    for f in sorted(OUT3.glob("c3_*.json")):
        if f.name.endswith("_window_stress.json"):
            continue
        s = json.loads(f.read_text())
        sc = s.get("sweep_case") or s["spec"].get("sweep_case")
        ct = s["coupon_top"]
        z = s.get("uniform_zone_coupon") or {}
        ws = s.get("window_stress") or {}
        g1 = np.loadtxt(OUT3 / "gas1d" / f"{s['name']}.csv", delimiter=",", skiprows=1)
        x, Tg = g1[:, 0], g1[:, 4]
        rows.append(dict(
            name=s["name"], Q_sccm=sc["Q_sccm"], r=sc["r"], dil=sc["dil"], inert=sc["inert"], Tp_C=sc["Tp_C"],
            Tf_C=sc["Tf_C"], gas_C_at_coupon=float(np.interp(0.0, x, Tg)),
            coupon_C=ct["center_C"], coupon_min_C=ct["min_C"], coupon_max_C=ct["max_C"], spread_K=ct["range_K"],
            sq13_range_K=s["squares"].get("13mm", {}).get("range_K"),
            zone5_mm=z.get("square_pm5K_mm", np.nan) if isinstance(z, dict) else np.nan,
            window_out_min_C=s["window"]["outer_face"]["min_C"], window_out_max_C=s["window"]["outer_face"]["max_C"],
            window_in_min_C=s["window"]["inner_face"]["min_C"], window_in_max_C=s["window"]["inner_face"]["max_C"],
            window_tension_MPa=(ws.get("window_flat") or {}).get("max_principal_MPa", np.nan),
            slot_W=s["outside_heat_W_full_tube"].get("slot", np.nan),
            tube_in_W=sum(v for v in s["outside_heat_W_full_tube"].values() if v > 0),
            t700_zone_s=s["gas"]["time_above_700C_s_upstream_of_coupon"],
            conv_K=max(abs(v) for v in s["convergence"].get("coupon_change_last_200_it_K", [np.nan])),
            iterations=s.get("timing", {}).get("iterations"), minutes=round(s.get("timing", {}).get(
                "solve_and_post_s", np.nan) / 60, 1)))
    return pd.DataFrame(rows)


TARGETS = {
    "offset_K": ("Tf_C - coupon_C", ["s", "g", "k"]),
    "below_center_K": ("coupon_C - coupon_min_C", ["s", "g"]),
    "above_center_K": ("coupon_max_C - coupon_C", ["s", "g"]),
    "window_out_min_drop_K": ("Tf_C - window_out_min_C", ["s", "g"]),
    "window_out_max_drop_K": ("Tf_C - window_out_max_C", ["s", "g"]),
    "window_tension_MPa": ("window_tension_MPa", ["s", "g"]),
    "slot_W": ("slot_W", ["s"]),
}


def fit(D: pd.DataFrame):
    X3 = drivers(D)
    res = {}
    for key, (expr, feats) in TARGETS.items():
        y = D.eval(expr).values.astype(float)
        ok = np.isfinite(y)
        feats = feats[:max(0, int(ok.sum()) - 3)]   # with few 3D cases yet, fit fewer drivers (n >= drivers + 3, so each leave-one-out fit has a spare point)
        A = np.column_stack([np.ones(len(D))] + [X3[f].values for f in feats])[ok]
        yy = y[ok]
        beta, *_ = np.linalg.lstsq(A, yy, rcond=None)
        loo = []
        for i in range(len(yy)):
            m = np.arange(len(yy)) != i
            b, *_ = np.linalg.lstsq(A[m], yy[m], rcond=None)
            loo.append(float(A[i] @ b - yy[i]) if m.any() else np.nan)
        res[key] = dict(expr=expr, features=["1"] + feats, beta=beta.tolist(), n=int(ok.sum()),
                        rms_fit=float(np.sqrt(np.mean((A @ beta - yy) ** 2))),
                        rms_loo=float(np.sqrt(np.mean(np.square(loo)))), max_loo=float(np.max(np.abs(loo))),
                        y_range=[float(yy.min()), float(yy.max())])
    return res


def apply(fits: dict, df: pd.DataFrame) -> pd.DataFrame:
    X = drivers(df)
    out = df.copy()
    out["k_ratio"] = X["k"].values
    for key, f in fits.items():
        A = np.column_stack([np.ones(len(df))] + [X[c].values for c in f["features"][1:]])
        out[key] = A @ np.array(f["beta"])
    out["T_coupon_C"] = out.Tf_C - out.offset_K
    out["coupon_below_center_K"] = out.below_center_K.clip(lower=0.0)
    out["coupon_above_center_K"] = out.above_center_K.clip(lower=0.0)
    out["coupon_spread_K"] = out.coupon_below_center_K + out.coupon_above_center_K
    out["window_out_min_C"] = out.Tf_C - out.window_out_min_drop_K
    out["window_out_max_C"] = out.Tf_C - out.window_out_max_drop_K
    out["window_tension_frac"] = out.window_tension_MPa / C.QUARTZ_TENSION_MPA
    out["growth_furnace_tube_load_W"] = out.heat_to_tube_growth_W + out.slot_W
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="?", default="out/1d/runner_1d.csv")
    a = ap.parse_args()
    D = load_3d()
    D.to_csv(C.OUT / "c3d_table.csv", index=False, float_format="%.4g")
    fits = fit(D)
    (C.OUT / "coupon_fits.json").write_text(json.dumps(dict(
        note="Linear fits of the 3D growth-zone results to s (furnace radiation), g (gas below the furnace at the "
             "coupon, 1D model) and k (gas conductivity ratio); rms_loo is the leave-one-out error",
        fits=fits, cases=D.name.tolist()), indent=1) + "\n")
    for k, f in fits.items():
        print(f"{k:24s} n={f['n']:2d} rms fit {f['rms_fit']:.3f}  rms LOO {f['rms_loo']:.3f}  max LOO "
              f"{f['max_loo']:.3f}  range {f['y_range'][0]:.2f} to {f['y_range'][1]:.2f}")
    path = C.HERE / a.cases
    df = pd.read_csv(path)
    out = apply(fits, df)
    out.to_csv(C.OUT / f"cases_{path.stem}.csv", index=False, float_format="%.6g")
    print("wrote", f"cases_{path.stem}.csv", len(out))


if __name__ == "__main__":
    main()
