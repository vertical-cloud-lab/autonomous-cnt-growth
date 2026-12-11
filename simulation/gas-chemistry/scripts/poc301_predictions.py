"""Predictions for POC-301's exit-gas sampling, written before the measurement so it can pick a mechanism.

HANDOFF.md (section 4) proposes gas-bag samples after the preheater tube outlet at preheat 700, 750, 800
and 850 C and 1200 and 600 sccm of the BYU feed (C2H4/H2 = 700/500), and from BYU's hot-wall furnace at
750 C (Sypherd 2019 recipe, 338/311 sccm, 3.4 s through the hot zone). This script gives each mechanism's
prediction of what those samples contain: the tube exit (what a bag after the outlet holds; no cell
chemistry), CRECK with the cold and hot wall brackets as the model-input spread, and the three full
mechanisms (CRECK, AramcoMech 3.0, Norinaga-Deutschmann). It also flags, per sample, the species whose
predictions differ most between mechanisms while staying above 1 ppm (a GC-FID can see them).

    python simulation/gas-chemistry/scripts/poc301_predictions.py [--workers 4]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "out" / "poc301"
MECHS = ["creck", "aramco3", "norinaga"]
TPRE = [700.0, 750.0, 800.0, 850.0]
FLOWS = [1200.0, 600.0]
KEYS = ["H2", "C2H4", "CH4", "C2H2", "C2H6", "C3H6", "propyne", "1-butene", "n-butane", "C4H4", "C4H6", "C6H6"]
HOTWALL = {"C2H4": 338.0, "H2": 311.0}


def run(job):
    import mechanisms as M
    import pfr
    import profiles as P
    import species as S
    kind, mech, t_pre, q, bracket = job
    m = pfr.Model(M.yaml_path(mech))
    t0 = time.time()
    if kind == "tube":
        feed = {"C2H4": 700.0 * q / 1200.0, "H2": 500.0 * q / 1200.0}
        tr, (T_out, X) = m.tube(feed, q, lambda s: P.wall_c(s, t_pre, bracket))
        out = {"sample": f"tube exit, preheat {t_pre:.0f} C, {q:.0f} sccm", "t_pre": t_pre, "sccm": q}
    else:
        ts, Xs = m.isothermal(1023.15, HOTWALL, 3.4, n_out=34)
        X = Xs[-1]
        out = {"sample": "hot-wall furnace exit, 750 C, 3.4 s", "t_pre": None, "sccm": 649.0}
    out.update({"kind": kind, "mech": mech, "bracket": bracket,
                "X": {k: S.value(m.gas, mech, X, k) for k in KEYS}, "cpu_s": time.time() - t0})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [("tube", m, t, q, "nominal") for m in MECHS for t in TPRE for q in FLOWS]
    jobs += [("tube", "creck", t, q, b) for b in ("cold", "hot") for t in TPRE for q in FLOWS]
    jobs += [("hotwall", m, None, None, "nominal") for m in MECHS]
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(run, jobs))
    # discrimination: per sample, log10(CRECK / other) for species above 1 ppm in both
    samples = sorted({r["sample"] for r in res}, key=lambda x: (x.startswith("hot"), x))
    disc = []
    for smp in samples:
        nom = {r["mech"]: r["X"] for r in res if r["sample"] == smp and r["bracket"] == "nominal"}
        br = [r["X"] for r in res if r["sample"] == smp and r["mech"] == "creck" and r["bracket"] != "nominal"]
        for k in KEYS:
            c = nom["creck"][k]
            row = {"sample": smp, "species": k, "creck_ppm": 1e6 * c,
                   "creck_bracket_ppm": [1e6 * b[k] for b in br]}
            for o in ("aramco3", "norinaga"):
                v = nom[o][k]
                row[f"{o}_ppm"] = 1e6 * v if v == v else None
                row[f"log10_creck_over_{o}"] = (math.log10(c / v) if (v == v and v > 1e-6 and c > 1e-6) else None)
            disc.append(row)
    (OUT / "predictions.json").write_text(json.dumps({"keys": KEYS, "results": res, "discrimination": disc,
                                                      "wall_s": time.time() - t0}, indent=1, default=float))
    with open(OUT / "predictions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sample", "species", "CRECK_ppm", "CRECK_wall_cold_ppm", "CRECK_wall_hot_ppm", "AramcoMech3_ppm",
                    "Norinaga2005_ppm", "log10_CRECK_over_Aramco", "log10_CRECK_over_Norinaga"])
        for r in disc:
            bc = r["creck_bracket_ppm"] + [None, None]
            fmt = lambda v: "" if v is None or v != v else f"{v:.4g}"
            fl = lambda v: "" if v is None else f"{v:+.2f}"
            w.writerow([r["sample"], r["species"], fmt(r["creck_ppm"]), fmt(bc[0]), fmt(bc[1]), fmt(r["aramco3_ppm"]),
                        fmt(r["norinaga_ppm"]), fl(r["log10_creck_over_aramco3"]), fl(r["log10_creck_over_norinaga"])])
    for smp in samples:
        best = sorted([r for r in disc if r["sample"] == smp and r["log10_creck_over_aramco3"] is not None],
                      key=lambda r: -abs(r["log10_creck_over_aramco3"]))[:3]
        print(smp, "|", "; ".join(f"{r['species']} CRECK {r['creck_ppm']:.3g} / Aramco {r['aramco3_ppm']:.3g} / "
                                  f"Norinaga {r['norinaga_ppm'] if r['norinaga_ppm'] is None else round(r['norinaga_ppm'], 3)} ppm"
                                  for r in best))
    print(f"{len(res)} runs in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
