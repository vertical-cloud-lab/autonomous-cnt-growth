"""Discretization and solver-tolerance convergence of the preheater model (one change at a time).

Case: BYU's recipe at the BYU flow, C2H4/H2 = 700/500 sccm (Hutchison 2008 thesis via
design/growth/analysis/sizing.py, "BYU growth A"), substrate 750 C, nominal wall bracket, Nu = 3.66,
CRECK C1-C3 HT; preheat 750 C and 1000 C. Criterion: every reported species at the catalyst and the hot
residence change by less than 1 % between the last two refinements.

    python simulation/gas-chemistry/scripts/convergence.py
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

import mechanisms as M
import pfr
import species as S

OUT = Path(__file__).resolve().parent.parent / "out"
KEYS = ["C2H4", "CH4", "C2H2", "C2H6", "C3H6", "C4H4", "C4H6", "C6H6"]
X0 = {"C2H4": 700.0, "H2": 500.0}


def t_hot(tr, t_set_c, band=50.0):
    T, t = tr["T_K"], tr["t_s"]
    hot = T > t_set_c + 273.15 - band
    return float(np.sum(np.diff(t)[hot[1:]]))


def one(m, t_pre, ds, record_mm=5.0):
    t0 = time.time()
    r = pfr.run_case(m, X0, 1200.0, t_pre, 750.0, "nominal", nu=3.66, ds_mm=ds)
    out = {k: S.value(m.gas, "creck", r["X_cat"], k) for k in KEYS}
    out["t_hot_s"] = t_hot(r["track"], t_pre)
    out["cpu_s"] = time.time() - t0
    return out


def rel_change(a, b):
    return {k: abs(a[k] - b[k]) / max(abs(b[k]), 1e-30) for k in KEYS + ["t_hot_s"]}


def main():
    res = {"case": "C2H4/H2 700/500 sccm, substrate 750 C, nominal bracket, Nu 3.66, CRECK", "ds": {}, "tol": {}}
    for t_pre in (750.0, 1000.0):
        # segment length
        m = pfr.Model(M.yaml_path("creck"), rtol=1e-9, atol=1e-20)
        seq = []
        for ds in (4.0, 2.0, 1.0, 0.5, 0.25):
            seq.append((ds, one(m, t_pre, ds)))
        rows = []
        for i, (ds, o) in enumerate(seq):
            ch = rel_change(o, seq[i - 1][1]) if i else None
            rows.append({"ds_mm": ds, **o, "max_rel_change_vs_previous": max(ch.values()) if ch else None,
                         "worst_key": max(ch, key=ch.get) if ch else None})
        res["ds"][f"{t_pre:g}"] = rows
        # tolerances at ds = 1 mm
        seqt = []
        failed = []
        for rtol, atol in ((1e-6, 1e-15), (1e-7, 1e-17), (1e-8, 1e-18), (1e-9, 1e-20), (1e-10, 1e-21)):
            m = pfr.Model(M.yaml_path("creck"), rtol=rtol, atol=atol)
            try:
                seqt.append(((rtol, atol), one(m, t_pre, 1.0)))
            except Exception as e:  # CVODES failure at loose tolerance: recorded, not hidden
                failed.append({"rtol": rtol, "atol": atol, "error": str(e).strip().splitlines()[3][:160]})
        res.setdefault("tol_failed", {})[f"{t_pre:g}"] = failed
        rows = []
        for i, (tol, o) in enumerate(seqt):
            ch = rel_change(o, seqt[-1][1])
            rows.append({"rtol": tol[0], "atol": tol[1], **o, "max_rel_change_vs_tightest": max(ch.values()),
                         "worst_key": max(ch, key=ch.get)})
        res["tol"][f"{t_pre:g}"] = rows
    OUT.mkdir(exist_ok=True)
    (OUT / "convergence.json").write_text(json.dumps(res, indent=1))
    for t_pre in res["ds"]:
        print("preheat", t_pre)
        for r in res["ds"][t_pre]:
            print(f"  ds {r['ds_mm']:5.2f} mm  cpu {r['cpu_s']:5.1f}s  C2H2 {r['C2H2']:.4e}  C4H4 {r['C4H4']:.4e}  C6H6 {r['C6H6']:.4e}  "
                  f"t_hot {r['t_hot_s']:.3f}  max change {r['max_rel_change_vs_previous'] if r['max_rel_change_vs_previous'] is None else round(100*r['max_rel_change_vs_previous'],2)} % ({r['worst_key']})")
        for r in res["tol"][t_pre]:
            print(f"  rtol {r['rtol']:.0e} atol {r['atol']:.0e} cpu {r['cpu_s']:5.1f}s  max change vs tightest {100*r['max_rel_change_vs_tightest']:.3f} % ({r['worst_key']})")


if __name__ == "__main__":
    main()
