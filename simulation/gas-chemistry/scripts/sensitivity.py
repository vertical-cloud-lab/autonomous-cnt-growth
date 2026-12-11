"""Which reactions set the products at 750 C, and why CRECK and AramcoMech 3.0 differ there by 10-100x.

Isothermal batch at 750 C and 1 atm, BYU feed (C2H4/H2 = 700/500), 0.83 s (the time within 50 K of the
setting at 1,200 sccm, sweeps S1). Screening: the 40 reactions with the largest time-integrated |net
rate| plus every reaction whose reactants are only C2H4 (the chain initiation). Then brute force: each
screened rate multiplied by 2, sensitivity = d ln X / d ln k for methane, acetylene, vinylacetylene and
benzene. Also the rate constants of the reactions both mechanisms share, compared at 1023 K.

    python simulation/gas-chemistry/scripts/sensitivity.py
"""
from __future__ import annotations

import csv
import json
import math
import time
from pathlib import Path

import cantera as ct
import numpy as np

import mechanisms as M
import species as S

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "sensitivity"
T, P, TAU = 1023.15, ct.one_atm, 0.83
FEED = {"C2H4": 700.0, "H2": 500.0}
TARGETS = ["CH4", "C2H2", "C4H4", "C6H6"]


def batch(gas, mech, mult=None, n=40):
    if mult is not None:
        gas.set_multiplier(1.0)
        gas.set_multiplier(mult[1], mult[0])
    gas.TPX = T, P, FEED
    r = ct.IdealGasConstPressureMoleReactor(gas, energy="off", clone=False)
    net = ct.ReactorNet([r])
    net.rtol, net.atol = 1e-9, 1e-20
    ts = np.linspace(0, TAU, n + 1)
    rint = np.zeros(gas.n_reactions)
    for a, b in zip(ts[:-1], ts[1:]):
        q0 = gas.net_rates_of_progress.copy()
        net.advance(b)
        rint += 0.5 * (np.abs(q0) + np.abs(gas.net_rates_of_progress)) * (b - a)
    X = gas.X.copy()
    if mult is not None:
        gas.set_multiplier(1.0)
    return X, rint


def run(mech):
    gas = ct.Solution(M.yaml_path(mech))
    t0 = time.time()
    X0, rint = batch(gas, mech)
    base = {k: S.value(gas, mech, X0, k) for k in TARGETS}
    # C4 products of the ethyl + ethylene channel and of ethyl recombination (names differ by mechanism)
    c4 = {n: float(X0[gas.species_index(n)]) * 1e6 for n in ("C4H8-1", "C4H8-2", "NC4H10", "C4H10", "C3H8", "C3H6")
          if n in gas.species_names}
    top = list(np.argsort(rint)[::-1][:40])
    init = [i for i, rx in enumerate(gas.reactions()) if set(rx.reactants) == {"C2H4"}]
    idx = sorted(set(top) | set(init))
    rows = []
    for i in idx:
        X, _ = batch(gas, mech, mult=(i, 2.0))
        sens = {k: math.log(max(S.value(gas, mech, X, k), 1e-30) / max(base[k], 1e-30)) / math.log(2.0) for k in TARGETS}
        rows.append({"mech": mech, "index": i, "equation": gas.reaction(i).equation,
                     "integrated_abs_rate": float(rint[i]), **{f"S_{k}": sens[k] for k in TARGETS}})
    rows.sort(key=lambda r: -max(abs(r[f"S_{k}"]) for k in TARGETS))
    return {"mech": mech, "base_ppm": {k: 1e6 * v for k, v in base.items()}, "c4_ppm": c4, "rows": rows,
            "cpu_s": time.time() - t0}


def compare_k():
    """Forward rate constants at 1023 K of reactions written the same way in both mechanisms."""
    g = {m: ct.Solution(M.yaml_path(m)) for m in ("creck", "aramco3")}
    for m in g:
        g[m].TPX = T, P, FEED
    def key(rx):
        return (tuple(sorted(rx.reactants.items())), tuple(sorted(rx.products.items())))
    # species names differ for a few species; compare only reactions whose species exist in both by name
    ka = {}
    for i, rx in enumerate(g["aramco3"].reactions()):
        ka.setdefault(key(rx), i)
    out = []
    kf_c, kf_a = g["creck"].forward_rate_constants, g["aramco3"].forward_rate_constants
    for i, rx in enumerate(g["creck"].reactions()):
        j = ka.get(key(rx))
        if j is None or kf_c[i] <= 0 or kf_a[j] <= 0:
            continue
        out.append({"equation": rx.equation, "creck_index": i, "aramco_index": j,
                    "kf_creck": float(kf_c[i]), "kf_aramco": float(kf_a[j]), "log10_ratio": math.log10(kf_c[i] / kf_a[j])})
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {m: run(m) for m in ("creck", "aramco3")}
    cmp_ = {(r["equation"]): r for r in compare_k()}
    for m, d in res.items():
        print(f"== {m}: base ppm", {k: f"{v:.3g}" for k, v in d["base_ppm"].items()}, f"cpu {d['cpu_s']:.0f} s")
        print("   C3/C4 ppm", {k: f"{v:.3g}" for k, v in d["c4_ppm"].items()})
        for r in d["rows"][:14]:
            c = cmp_.get(r["equation"])
            kr = f"k_creck/k_aramco 10^{c['log10_ratio']:+.2f}" if c else ""
            print(f"  {r['equation'][:44]:44s} " + " ".join(f"{k}:{r[f'S_{k}']:+.2f}" for k in TARGETS) + "  " + kr)
    with open(OUT / "sensitivity_750C.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mech", "equation", "integrated_abs_rate"] + [f"S_{k}" for k in TARGETS] + ["log10_kf_creck_over_aramco"])
        for m, d in res.items():
            for r in d["rows"]:
                c = cmp_.get(r["equation"])
                w.writerow([m, r["equation"], f"{r['integrated_abs_rate']:.3e}"] + [f"{r[f'S_{k}']:+.3f}" for k in TARGETS]
                           + [f"{c['log10_ratio']:+.2f}" if c else ""])
    (OUT / "sensitivity_750C.json").write_text(json.dumps({"conditions": {"T_K": T, "P_Pa": P, "tau_s": TAU, "feed": FEED},
                                                            "results": res, "shared_k": list(cmp_.values())}, indent=1))


if __name__ == "__main__":
    main()
