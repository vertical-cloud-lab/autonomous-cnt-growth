"""Does this preheater reach the thermal-treatment range of the published CNT studies, and at what setting?

Plata et al. (2010, ACS Nano 4, 7185, Fig. 2) found the forest growth rate linear in the methane,
vinylacetylene and benzene leaving their preheater (4 mm i.d., 75 mm heated quartz, C2H4/H2 = 70/330 sccm,
860 to 1040 C) and hyperbolic in propyne; the rate rose from 1.7 to 9.1 um/s across that range. The
species values used here are the same runs' preheater output as measured in Plata's thesis (2009, Ch. 4
Fig. 3; Meshot et al. 2009 Fig. 2b is its 1040 C column), because Plata 2010 Fig. 2's methane axis had to
be read with an assumed scale. Those measured partial pressures are the targets.

For this instrument, the preheat setting is swept in 25 C steps for two flows of the BYU feed (1200 sccm,
the REQ-302 flow, and 200 sccm, MTI's limit for the quartz tube) and for Plata's own feed (70/330 scaled to
400 sccm), with CRECK and AramcoMech 3.0 (the two mechanisms that bracket the measurements at 710-770 C,
validation V3) and the Norinaga-Deutschmann carbon-CVD mechanism as a third opinion. The gas compared is the gas leaving the tube (X_exit, what reaches the cell), as Plata
sampled after the preheater. The output is the preheat setting at which each species first reaches each
published level.

    python simulation/gas-chemistry/scripts/dose.py [--workers 4]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import sweeps as SW

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VD = ROOT / "literature" / "validation_data"
OUT = ROOT / "out" / "dose"
TP = [None] + [float(t) for t in range(600, 1001, 25)]
CONDITIONS = {
    "BYU feed 1200 sccm": {"C2H4": 700.0, "H2": 500.0},
    "BYU feed 200 sccm": {"C2H4": 700.0 / 6, "H2": 500.0 / 6},
    "Plata feed 400 sccm": {"C2H4": 70.0, "H2": 330.0},
}
MECHS = ["creck", "aramco3", "norinaga"]
SPECIES = {"methane": "CH4", "1-buten-3-yne": "C4H4", "benzene": "C6H6", "propyne": "propyne",
           "1,3-butadiene": "C4H6", "propene": "C3H6"}


def targets() -> list[dict]:
    """Plata 2009 thesis Ch. 4 Fig. 3 (the preheater output of the runs whose growth rates Plata 2010 Fig. 2
    plots; Meshot 2009 Fig. 2b is the 1040 C column again). Plata 2010 Fig. 2's own species values are not
    used: its methane axis segment had to be assumed linear and its values differ 2-4x from these."""
    rate = {}
    with open(VD / "plata2009_thesis_growth_vs_preheat.csv") as f:
        for r in csv.DictReader(ln for ln in f if not ln.startswith("#")):
            rate[float(r["preheat_T_C"])] = float(r["average_growth_rate_mm_per_min"]) * 1e3 / 60.0
    out = []
    with open(VD / "plata2009_thesis_effluent.csv") as f:
        rows = list(csv.DictReader(ln for ln in f if not ln.startswith("#")))
    for r in rows:
        if r["condition_id"] not in ("F3_1.75A", "F3_1.86A", "F3_2.00A") or r["species"] not in SPECIES:
            continue
        tp = float(r["preheat_T_C"])
        out.append({"source": "Plata 2009 Ch. 4 Fig. 3", "Tp_C": tp, "growth_rate_um_s": rate.get(tp),
                    "species": SPECIES[r["species"]], "X": float(r["value_atm"])})
    return out


def crossing(tp: list, x: np.ndarray, target: float):
    """First preheat setting where x reaches target (log-linear interpolation); None if never."""
    for i in range(1, len(tp)):
        a, b = x[i - 1], x[i]
        if a < target <= b and a > 0:
            u = (math.log10(target) - math.log10(a)) / (math.log10(b) - math.log10(a))
            return tp[i - 1] + u * (tp[i] - tp[i - 1])
    return None


def hotwall_equivalence(res: list) -> list[dict]:
    """The preheat setting that gives the gas the same treatment as BYU's own hot-wall furnace.

    BYU's published recipe (Sypherd 2019 thesis, as in simulation/reactor): C2H4/H2 338/311 sccm at 750 C in
    a 24 mm tube; 3.4 s through a 30 cm hot zone (zone length agent-proposed there), so a substrate at the
    zone center sees gas about 1.7 s old. Each mechanism is compared with itself (isothermal batch at 750 C
    against its own preheater sweep), so most of the mechanism error cancels.
    """
    import mechanisms as M
    import pfr
    import species as S
    rows = []
    for mech in MECHS:
        m = pfr.Model(M.yaml_path(mech))
        ts, Xs = m.isothermal(1023.15, {"C2H4": 338.0, "H2": 311.0}, 3.4, n_out=34)
        for age in (1.7, 3.4):
            Xa = Xs[int(round(age / 0.1))]
            for cname in ("BYU feed 1200 sccm", "BYU feed 200 sccm"):
                rr = sorted([r for r in res if r["case"]["mech"] == mech and r["case"]["condition"] == cname
                             and r["case"]["t_pre"] is not None and "error" not in r], key=lambda r: r["case"]["t_pre"])
                tp = [r["case"]["t_pre"] for r in rr]
                for k in ("CH4", "C2H2", "C4H4", "C6H6"):
                    tgt = S.value(m.gas, mech, Xa, k)
                    tx = crossing(tp, np.array([r["X_exit"][k] for r in rr]), tgt)
                    rows.append({"mech": mech, "hotwall_gas_age_s": age, "condition": cname, "species": k,
                                 "hotwall_X": tgt, "Tpre_needed_C": tx})
    with open(OUT / "hotwall_equivalence.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--rerun", action="store_true", help="rerun the sweep even if out/dose/dose_sweep.json exists")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = []
    for mech in MECHS:
        for cname, feed in CONDITIONS.items():
            for t in TP:
                jobs.append(dict(SW.BASE, mech=mech, feed=feed, t_pre=t, condition=cname))
    t0 = time.time()
    cache = OUT / "dose_sweep.json"
    res = json.loads(cache.read_text())["results"] if cache.exists() and not a.rerun else []
    have = {r["case"]["mech"] for r in res}
    todo = [j for j in jobs if j["mech"] not in have]  # mechanisms missing from the cache are added
    if todo:
        with ProcessPoolExecutor(a.workers) as ex:
            res += list(ex.map(SW.run_one, todo))
        cache.write_text(json.dumps({"results": res, "wall_s": time.time() - t0}, indent=1, default=float))
    tg = targets()
    rows = []
    for mech in MECHS:
        for cname in CONDITIONS:
            rr = [r for r in res if r["case"]["mech"] == mech and r["case"]["condition"] == cname
                  and r["case"]["t_pre"] is not None and "error" not in r]
            tp = [r["case"]["t_pre"] for r in rr]
            for t in tg:
                x = np.array([r["X_exit"][t["species"]] for r in rr])
                tx = crossing(tp, x, t["X"])
                hot = None
                if tx is not None:
                    hot = float(np.interp(tx, tp, [r["t_hot_s"] for r in rr]))
                rows.append({"mech": mech, "condition": cname, **t, "Tpre_needed_C": tx, "t_hot_s_at_match": hot})
    with open(OUT / "dose_match.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(res)} runs, {time.time() - t0:.0f} s, errors {sum('error' in r for r in res)}")
    for r in hotwall_equivalence(res):
        tn = "never" if r["Tpre_needed_C"] is None else f"{r['Tpre_needed_C']:.0f} C"
        print(f"hot-wall 750 C, gas age {r['hotwall_gas_age_s']} s, {r['mech']:8s} {r['condition']:20s} {r['species']:5s} "
              f"{1e6 * r['hotwall_X']:9.3g} ppm -> preheat {tn}")
    for r in rows:
        if r["species"] in ("CH4", "C4H4", "C6H6", "propyne"):
            tn = "never" if r["Tpre_needed_C"] is None else f"{r['Tpre_needed_C']:.0f} C"
            print(f"{r['mech']:8s} {r['condition']:20s} {r['source']:18s} Tp {r['Tp_C']:5.0f} {r['species']:8s} "
                  f"{1e6 * r['X']:9.1f} ppm -> preheat {tn}")


if __name__ == "__main__":
    main()
