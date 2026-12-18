"""Mesh and time-step checks of the 3D cell (Run 2): the same quantities from the baseline (4 mm background mesh,
Courant limit 5, averaged over t = 3 to 6 s), the 6 mm background mesh (base-m6) and the halved Courant limit
(base-m4-co2.5, restarted at t = 6 s and averaged over its last 1.5 s), with the baseline's statistical standard
errors where the summary has them.

Usage: python cell3d/compare_cells.py [base-m4 base-m6 base-m4-co2.5]   (reads out/summary_<name>.json, writes
out/cell_checks.json)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def pick(d: dict) -> dict:
    he = d.get("hot_exposure", {})
    g = d.get("gas_1mm_above_coupon", {})
    q = d.get("coupon_q_history_W_m2", {})
    o = d.get("outlet_T_history_K", {})
    hg = d.get("heat_to_gas_W", {})
    return {
        "cells": d.get("cells"),
        "coupon_top_q_kW_m2 (time mean)": d["coupon_top_q_W_m2"]["mean"] / 1e3,
        "coupon_top_h_W_m2K": d["coupon_top_h_W_m2K"],
        "coupon_patch_q_kW_m2 (history mean)": q.get("mean", float("nan")) / 1e3,
        "coupon_patch_q_se_kW_m2": q.get("se_batch", float("nan")) / 1e3,
        "exhaust_T_C (history mean)": o.get("mean", float("nan")) - 273.15,
        "exhaust_T_se_K": o.get("se_batch", float("nan")),
        "heat_to_gas_from_hot_stage_W": sum(hg.get(k, 0.0) for k in ("heater", "carrier", "substrate")),
        "gas_1mm_above_coupon_T_C": g.get("T", {}).get("mean", float("nan")) - 273.15,
        "gas_1mm_above_coupon_hz": g.get("hz", {}).get("mean", float("nan")),
        "gas_1mm_above_coupon_age_s": g.get("age", {}).get("mean", float("nan")),
        "window_hz": d.get("window_hz_areaavg"),
        "cell_age_massavg_s": he.get("age_massavg_s"),
        "time_above_300C_s": he.get("above_300C", {}).get("mean_time_s"),
        "time_above_500C_s": he.get("above_500C", {}).get("mean_time_s"),
        "time_above_600C_s": he.get("above_600C", {}).get("mean_time_s"),
        "probe_T_C": [round(t - 273.15, 1) for t in d.get("probe_T_K", {}).get("mean", [])],
        "probe_T_se_K": d.get("probe_T_K", {}).get("se_batch", []),
    }


def main() -> None:
    names = [a for a in sys.argv[1:] if not a.startswith("-")] or ["base-m4", "base-m6", "base-m4-co2.5"]
    rows = {}
    for n in names:
        f = HERE / "out" / f"summary_{n}.json"
        if f.exists():
            rows[n] = pick(json.loads(f.read_text()))
    base = rows.get(names[0])
    out = {"cases": rows, "differences_from_" + names[0]: {}}
    keys = [k for k in base if not isinstance(base[k], list) and k != "cells"]
    print(f"{'quantity':40s}" + "".join(f"{n:>16s}" for n in rows))
    for k in keys:
        print(f"{k:40s}" + "".join(f"{(r[k] if r[k] is not None else float('nan')):16.4g}" for r in rows.values()))
    for n, r in rows.items():
        if n == names[0]:
            continue
        dd = {}
        for k in keys:
            if r[k] is None or base[k] is None:
                continue
            dd[k] = {"diff": r[k] - base[k], "rel": (r[k] - base[k]) / base[k] if base[k] else None}
        pb, pr = base["probe_T_C"], r["probe_T_C"]
        if pb and pr:
            dd["probe_T_diff_K"] = [round(b - a, 1) for a, b in zip(pb, pr)]
        out["differences_from_" + names[0]][n] = dd
        print(f"\n{n} minus {names[0]}:")
        for k, v in dd.items():
            if isinstance(v, dict):
                rel = f"{100 * v['rel']:+.1f} %" if v["rel"] is not None else ""
                print(f"  {k:40s} {v['diff']:+.4g} {rel}")
            else:
                print(f"  {k:40s} {v}")
    (HERE / "out" / "cell_checks.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
