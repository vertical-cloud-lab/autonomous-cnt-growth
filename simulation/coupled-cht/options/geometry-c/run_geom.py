#!/usr/bin/env python3
"""Option C geometry study: one case = a tube geometry (tube1d.geometry) and an operating setting (PR 89's five
knobs). Per case: the thermal history along the whole tube (tube1d.solve), CRECK C1-C3 HT plug flow along it (PR 89's
march, each 5 mm ring an isothermal constant-pressure batch reactor), the gas at named stations (end of the preheat
zone, the gap's coldest point, the coupon, the growth zone's end, the outlet coupling), the flow regime, and then the
coupon temperature (PR 89's 3D fits) and growth (PR 89's two links, 400 draws) for the whole design at once.

    python run_geom.py doe/<design>.csv --workers 4        # -> out/<design>.csv (and out/<design>_growth.csv)
    python run_geom.py doe/<design>.csv --growth-only       # redo the coupon and growth columns

A design CSV has one row per case: name, the geometry keys of tube1d.TODAY that differ from today's (as columns),
Q_sccm, r, dil, inert, water_ppm, Tp_C (off or a number), Tf_C.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tube1d as T1  # noqa: E402  (puts options/, options/sweep-c and coupled-cht on the path)
import common as C  # noqa: E402  (sweep-c)
import run1d as R1  # noqa: E402  (sweep-c)

OUT = HERE / "out"
DOE = HERE / "doe"
KB = 8.617333262e-5
E_P = 1.5271                     # eV, as run1d.py (the twin's calibrated ethylene pyrolysis energy)
GEOM_KEYS = [k for k in T1.TODAY if k != "name"]
HIST = ("C2H4", "C2H6", "CH4", "C2H2", "C4H4", "C4H6", "C6H6", "H")


def _num(v):
    if v is None:
        return None
    if isinstance(v, str):
        s = v.strip()
        if s == "" or s.lower() in ("none", "nan"):
            return None
        if s.lower() in ("true", "false"):
            return s.lower() == "true"
        try:
            return float(s)
        except ValueError:
            return s
    return v


def read_design(path: Path) -> list[dict]:
    rows = []
    for r in csv.DictReader(open(path)):
        geo = {k: _num(r[k]) for k in GEOM_KEYS if k in r and r[k] not in ("",)}
        if "layout" in geo and geo["layout"] is None:
            geo.pop("layout")
        rows.append(dict(name=r["name"], geo=geo, Q_sccm=float(r["Q_sccm"]), r=float(r["r"]), dil=float(r["dil"]),
                         inert=r["inert"], water_ppm=float(r["water_ppm"] or 0.0), Tp_C=C.tp_value(r["Tp_C"]),
                         Tf_C=float(r["Tf_C"]), group=r.get("group", "")))
    return rows


def write_design(path: Path, cases: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    cols = ["name", "group"] + GEOM_KEYS + ["Q_sccm", "r", "dil", "inert", "water_ppm", "Tp_C", "Tf_C"]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for c in cases:
            row = {k: c["geo"].get(k, "") for k in GEOM_KEYS}
            row.update(name=c["name"], group=c.get("group", ""), Q_sccm=c["Q_sccm"], r=c["r"], dil=c["dil"],
                       inert=c["inert"], water_ppm=c["water_ppm"], Tp_C="off" if c["Tp_C"] is None else c["Tp_C"],
                       Tf_C=c["Tf_C"])
            w.writerow(row)


def run_case(c: dict, hist: bool = False) -> tuple[dict, dict | None]:
    g = T1.geometry(**c["geo"])
    X = C.mixture(c["r"], c["dil"], c["inert"], c["water_ppm"])
    r = T1.solve(g, c["Tp_C"], c["Tf_C"], gas=X, sccm=c["Q_sccm"])
    x, Tg = r["x_mm"], r["Tg"]
    t = 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])
    dt = np.diff(np.concatenate([[0.0], 0.5 * (t[1:] + t[:-1]), [t[-1] + 0.5 * (t[-1] - t[-2])]]))  # run1d.py
    pre, grow = r["furnaces"]
    up = x < 0.0
    st = {}
    st["pre_end"] = int(np.where(x <= pre["b"])[0][-1])
    gapm = (x > pre["b"]) & (x < grow["a"])
    st["gap_min"] = int(np.where(gapm)[0][np.argmin(Tg[gapm])]) if gapm.any() else st["pre_end"]
    st["coupon"] = int(np.where(up)[0][-1])
    st["trail"] = int(np.where(x < 7.5)[0][-1])
    st["grow_end"] = int(np.where(x <= grow["b"])[0][-1])
    st["outlet"] = len(x) - 1
    rec, H = R1.march(X, Tg, dt, record_idx=tuple(st.values()), hist=hist)
    comp = {k: R1.composition(rec[i]) for k, i in st.items()}
    hot = (Tg > 973.15) & up
    mpre = (x >= pre["a"]) & (x <= pre["b"])
    reg = T1.regime(r, g, c["Tp_C"])
    tp = c["Tp_C"]
    arr_pre = float(np.sum(dt[mpre] * np.exp(-E_P / (KB * Tg[mpre]))))
    row = dict(name=c["name"], group=c.get("group", ""), **{f"g_{k}": v for k, v in g.items() if k != "name"},
               Q_sccm=c["Q_sccm"], r=c["r"], dil=c["dil"], inert=c["inert"], water_ppm=c["water_ppm"],
               Tp_C="off" if tp is None else tp, Tf_C=c["Tf_C"])
    row.update(
        mdot_mg_s=r["mdot"] * 1e6, x_inlet_mm=float(r["edges_mm"][0]), x_reducer_mm=float(r["x_red"]),
        pre_a_mm=pre["a"], pre_b_mm=pre["b"], grow_a_mm=grow["a"], gap_heated_mm=grow["a"] - pre["b"],
        gas_C_at_coupon=float(np.interp(0.0, r["edges_mm"], r["Tg_edge"]) - 273.15),
        wall_C_at_coupon=float(np.interp(0.0, x, r["Tw"]) - 273.15),
        gas_C_pre_max=float(Tg[mpre].max() - 273.15) if mpre.any() else float("nan"),
        gas_C_leaving_preheat=float(Tg[st["pre_end"]] - 273.15),
        gas_C_gap_min=float(Tg[st["gap_min"]] - 273.15), x_gap_min_mm=float(x[st["gap_min"]]),
        time_inlet_to_coupon_s=float(dt[up].sum()), time_above_700C_before_coupon_s=float(dt[hot].sum()),
        time_above_700C_growth_zone_s=float(dt[hot & (x > grow["body_a"])].sum()),
        time_above_600C_before_coupon_s=float(dt[(Tg > 873.15) & up].sum()),
        time_gap_400_to_700C_s=float(dt[(Tg > 673.15) & (Tg < 973.15) & up & (x > pre["b"])].sum()),
        preheat_zone_residence_s=float(dt[mpre].sum()),
        preheat_tau_eq_at_setpoint_s=(arr_pre / math.exp(-E_P / (KB * (tp + 273.15))) if tp is not None else 0.0),
        arrhenius_int_s=float(np.sum(dt[up] * np.exp(-E_P / (KB * Tg[up])))),
        arrhenius_int_preheat_s=arr_pre,
        seal_inlet_C=float(r["Tw"][0] - 273.15), seal_outlet_C=float(r["Tw"][-1] - 273.15),
        heat_to_tube_growth_W=float(r["q_out"][(x >= grow["body_a"]) & (x <= grow["body_b"])].sum()),
        heat_to_tube_preheat_W=float(r["q_out"][(x >= pre["body_a"]) & (x <= (pre["body_b"] if pre["body_b"] is not None
                                                                            else grow["a"]))].sum()),
        dp_total_Pa=reg["dp_total_Pa"], dp_preheat_Pa=reg["dp_preheat_section_Pa"], dp_reducer_Pa=reg["dp_reducer_Pa"],
    )
    for lab in ("preheat", "growth_zone"):
        for k in ("Re", "u_m_s", "entry_thermal_mm", "Ri", "radial_diffusion_s", "axial_peclet", "mach"):
            if lab in reg:
                row[f"{lab}_{k}"] = reg[lab][k]
    row.update(comp["coupon"])
    for k, cmp_ in comp.items():
        if k == "coupon":
            continue
        for key in ("x_C2H2_ppm", "x_CH4_ppm", "x_C2H6_ppm", "x_C6H6_ppm", "x_C10H8_ppm", "x_C5H6_ppm",
                    "cshare_C2H4", "cshare_active", "cshare_tar", "cshare_saturated"):
            row[f"{k}_{key}"] = cmp_[key]
    h = None
    if hist:
        h = dict(x_mm=x.tolist(), gas_C=(Tg - 273.15).tolist(), wall_C=(r["Tw"] - 273.15).tolist(),
                 channel_C=(r["Tch"] - 273.15).tolist(), t_s=np.cumsum(dt).tolist(), bore_mm=(2e3 * r["Ri"]).tolist(),
                 species=list(R1.HIST_SPECIES), X_ppm=H.tolist(), stations={k: int(v) for k, v in st.items()})
    return row, h


def _work(args):
    c, hist = args
    t0 = time.time()
    try:
        row, h = run_case(c, hist)
        row["seconds"] = round(time.time() - t0, 2)
        return row, h, None
    except Exception as e:  # noqa: BLE001
        import traceback
        return dict(name=c["name"]), None, traceback.format_exc()[-600:]


def run_design(path: Path, workers: int = 4, hist_names=(), limit=0) -> Path:
    cases = read_design(path)
    if limit:
        cases = cases[:limit]
    out = OUT / (path.stem + ".csv")
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        done = {r["name"] for r in csv.DictReader(open(out))}
    todo = [c for c in cases if c["name"] not in done]
    print(f"{path.name}: {len(cases)} cases, {len(done)} done, {len(todo)} to run", flush=True)
    hfile = OUT / (path.stem + "_histories.json")
    hists = json.loads(hfile.read_text()) if hfile.exists() else {}
    fields = next(csv.reader(open(out))) if (out.exists() and done) else None
    args = [(c, c["name"] in hist_names) for c in todo]
    t0 = time.time()
    if workers > 1 and len(args) > 1:
        import multiprocessing as mp
        pool = mp.Pool(workers)
        it = pool.imap_unordered(_work, args, chunksize=1)
    else:
        pool = None
        it = map(_work, args)
    n = 0
    for row, h, err in it:
        n += 1
        if err:
            print("FAILED", row["name"], err, flush=True)
            continue
        if fields is None:
            fields = list(row.keys())
            with open(out, "w", newline="") as fh:
                csv.DictWriter(fh, fieldnames=fields).writeheader()
        with open(out, "a", newline="") as fh:
            csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore").writerow(row)
        if h is not None:
            hists[row["name"]] = h
            hfile.write_text(json.dumps(hists))
        if n % 50 == 0 or n == len(args):
            el = time.time() - t0
            print(f"  {n}/{len(args)} in {el / 60:.1f} min ({el / n:.2f} s per case)", flush=True)
    if pool is not None:
        pool.close()
    return out


# ------------------------------------------------------------------ coupon and growth (PR 89's fits and links)
LIM = dict(tar_life_loss=0.20, c2h4_left=0.50, spread_K=5.0, window_frac=0.5, seal_C=150.0, rate_min=10.0)


def growth_columns(csv_path: Path, n_draws=400) -> Path:
    import pandas as pd
    import coupon as CP
    import growth as GR
    df = pd.read_csv(csv_path)
    fits = json.loads((C.OUT / "coupon_fits.json").read_text())["fits"]
    cp = CP.apply(fits, df)
    out, meta = GR.predict(cp, cp["T_coupon_C"].values, n_draws, spread_lo=cp["coupon_below_center_K"].values,
                           spread_hi=cp["coupon_above_center_K"].values)
    full = cp.merge(out.drop(columns=["T_coupon_C"]), on="name", how="left")
    full["tar_life_loss_M2"] = 1.0 - full.L_pah_M2_nominal
    full["tar_life_loss_M1"] = 1.0 - full.L_pah_M1_nominal
    full["ok_tar"] = full.tar_life_loss_M2 <= LIM["tar_life_loss"]
    full["ok_crack"] = full.cshare_C2H4 >= LIM["c2h4_left"]
    full["ok_unif"] = full.coupon_spread_K <= LIM["spread_K"]
    full["ok_window"] = full.window_tension_frac <= LIM["window_frac"]
    full["ok_seal"] = (full.seal_inlet_C <= LIM["seal_C"]) & (full.seal_outlet_C <= LIM["seal_C"])
    full["ok_rate"] = full.v0_M2_p50 >= LIM["rate_min"]
    full["in_window"] = full[["ok_tar", "ok_crack", "ok_unif", "ok_window", "ok_seal", "ok_rate"]].all(axis=1)
    full["in_window_M1"] = (full.ok_crack & full.ok_unif & full.ok_window & full.ok_seal
                            & (full.tar_life_loss_M1 <= LIM["tar_life_loss"]) & (full.v0_M1_p50 >= LIM["rate_min"]))
    dst = csv_path.with_name(csv_path.stem + "_growth.csv")
    full.to_csv(dst, index=False, float_format="%.6g")
    meta["cases"] = str(csv_path.relative_to(HERE))
    import subprocess
    meta["twin_root_commit"] = subprocess.run(["git", "-C", str(GR.TWIN_ROOT), "rev-parse", "--short=7", "HEAD"],
                                              capture_output=True, text=True).stdout.strip()
    meta["limits"] = LIM
    dst.with_suffix(".json").write_text(json.dumps(meta, indent=1, default=float) + "\n")
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("design")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--hist", default="", help="comma-separated case names whose along-tube histories to keep, or 'all'")
    ap.add_argument("--growth-only", action="store_true")
    ap.add_argument("--draws", type=int, default=400)
    a = ap.parse_args()
    path = Path(a.design) if Path(a.design).is_absolute() else HERE / a.design
    if not a.growth_only:
        names = [c["name"] for c in read_design(path)] if a.hist == "all" else [s for s in a.hist.split(",") if s]
        run_design(path, a.workers, set(names), a.limit)
    dst = growth_columns(OUT / (path.stem + ".csv"), a.draws)
    print("wrote", dst.relative_to(HERE))


if __name__ == "__main__":
    main()
