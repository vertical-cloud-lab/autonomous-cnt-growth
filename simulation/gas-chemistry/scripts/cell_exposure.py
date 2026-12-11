"""The cell as run 2's 3-D CFD sees it: a graded hot exposure in place of a flat 0.2 s at the substrate.

Run 2 (simulation/cfd/cell3d/out/summary_<case>.json, "hot_exposure") gives the mean time a parcel of gas
spends above 100, 200, ..., 700 C in the 1.9 L cell: the mass of gas above that temperature over the mass
flow, exact for a steady flow. The coupon is at 750 C. Run 2's HANDOFF (item 9) asks for the cell to be
modeled as a stirred reactor whose hot zone is the stage's boundary layer and plume: the gas 1 mm above the
coupon is 53 s old and 95 % of it has touched the hot stage, so the gas at the catalyst carries about the
cell's mean exposure.

Here the gas leaving the preheater tube (BYU feed 1200 sccm, the S1 settings) is held for each temperature
band's time, coolest band first, with each band at its midpoint (nominal), its lower edge (low) or its
upper edge (high; the top band at the coupon temperature). Both of run 2's cases are used: the base cell
and the one with a 200 sccm window purge (the purge's dilution is not modeled, only its exposure times).
The flat substrate zone of the sweeps (0.2 s at 750 C) is recomputed from the same tube exit for
comparison. Output: out/cell/cell_exposure.json and .csv.

    python simulation/gas-chemistry/scripts/cell_exposure.py [--workers 4]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parent.parent
CELL = REPO / "simulation" / "cfd" / "cell3d" / "out"
OUT = ROOT / "out" / "cell"
CASES = {"base": "summary_base-m4.json", "purge200": "summary_purge200-m4.json"}
T_COUPON_C = 750.0
TPRE = [None, 700.0, 750.0, 800.0, 850.0, 900.0]
MECHS = {"creck": TPRE, "aramco3": [750.0, 850.0]}
KEYS = ["CH4", "C2H2", "C2H6", "C3H6", "C4H4", "C4H6", "C6H6"]


def bands(summary: dict) -> list[dict]:
    """Temperature bands [lo, hi) with the mean time a parcel spends in each (s)."""
    he = summary["hot_exposure"]
    th = sorted(int(k.split("_")[1][:-1]) for k in he if k.startswith("above_"))
    t_above = {t: he[f"above_{t}C"]["mean_time_s"] for t in th}
    out = []
    for i, lo in enumerate(th):
        hi = th[i + 1] if i + 1 < len(th) else T_COUPON_C
        dt = t_above[lo] - (t_above[th[i + 1]] if i + 1 < len(th) else 0.0)
        out.append({"lo_C": float(lo), "hi_C": float(hi), "time_s": float(dt)})
    return out


def run(job):
    import mechanisms as M
    import pfr
    import profiles as P
    import species as S
    mech, t_pre, exposures = job
    m = pfr.Model(M.yaml_path(mech), precondition=(mech != "aramco3"))
    feed = {"C2H4": 700.0, "H2": 500.0}
    t0 = time.time()
    tr, (T_out, X_out) = m.tube(feed, 1200.0, lambda s: P.wall_c(s, t_pre, "nominal"))
    res = {"mech": mech, "t_pre": t_pre, "X_exit": S.table(m.gas, mech, X_out, KEYS)}
    _, Xs = m.isothermal(T_COUPON_C + 273.15, X_out, 0.2)
    res["flat_0.2s_750C"] = S.table(m.gas, mech, Xs[-1], KEYS)
    for name, bl in exposures.items():
        for mode in ("low", "nominal", "high"):
            X = X_out.copy()
            for b in bl:
                T = {"low": b["lo_C"], "nominal": 0.5 * (b["lo_C"] + b["hi_C"]), "high": b["hi_C"]}[mode]
                if b["time_s"] > 0:
                    _, Xb = m.isothermal(T + 273.15, X, b["time_s"], n_out=4)
                    X = Xb[-1]
            res[f"cell_{name}_{mode}"] = S.table(m.gas, mech, X, KEYS)
    res["cpu_s"] = time.time() - t0
    return res


def lg(a: float, b: float) -> str:
    return f"{math.log10(a / b):+.3f}" if a > 0 and b > 0 else ""


def write_csv(res: list):
    variants = ["X_exit", "flat_0.2s_750C"] + [f"cell_{n}_{m}" for n in CASES for m in ("low", "nominal", "high")]
    with open(OUT / "cell_exposure.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mech", "t_pre_C", "variant"] + [f"{k}_ppm" for k in KEYS]
                   + [f"{k}_log10_vs_flat" for k in KEYS])
        for r in res:
            for v in variants:
                w.writerow([r["mech"], "off" if r["t_pre"] is None else r["t_pre"], v]
                           + [f"{1e6 * r[v][k]:.4g}" for k in KEYS]
                           + [lg(r[v][k], r["flat_0.2s_750C"][k]) for k in KEYS])
    for r in res:
        print(r["mech"], r["t_pre"], " ".join(
            f"{k} {1e6 * r['cell_base_nominal'][k]:.3g} ({lg(r['cell_base_nominal'][k], r['flat_0.2s_750C'][k])})"
            for k in ("CH4", "C2H2", "C4H4", "C6H6")), f"cpu {r['cpu_s']:.0f} s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--from-json", action="store_true", help="rewrite the CSV from out/cell/cell_exposure.json")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.from_json:
        write_csv(json.loads((OUT / "cell_exposure.json").read_text())["results"])
        return
    src, exposures = {}, {}
    for name, fn in CASES.items():
        p = CELL / fn
        src[name] = {"path": str(p.relative_to(REPO)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        summ = json.loads(p.read_text())
        exposures[name] = bands(summ)
        src[name]["gas_1mm_above_coupon"] = summ.get("gas_1mm_above_coupon")
        src[name]["hold_up_over_throughput_s"] = summ["hot_exposure"]["hold_up_over_throughput_s"]
    jobs = [(mech, t, exposures) for mech, tl in MECHS.items() for t in tl]
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(run, jobs))
    (OUT / "cell_exposure.json").write_text(json.dumps({"sources": src, "bands": exposures, "coupon_C": T_COUPON_C,
                                                         "results": res, "wall_s": time.time() - t0},
                                                        indent=1, default=float))
    write_csv(res)
    print(f"{len(res)} jobs in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
