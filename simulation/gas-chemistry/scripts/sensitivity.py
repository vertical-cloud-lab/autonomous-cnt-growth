"""Which reactions set the products at 750 C, and why CRECK and AramcoMech 3.0 differ there by 10-100x.

Isothermal batch at 750 C and 1 atm, BYU feed (C2H4/H2 = 700/500), 0.83 s (the time within 50 K of the
setting at 1,200 sccm, sweeps S1). Screening: the 40 reactions with the largest time-integrated |net
rate| plus every reaction whose reactants are only C2H4 (the chain initiation). Then brute force: each
screened rate multiplied by 2, sensitivity = d ln X / d ln k for methane, acetylene, vinylacetylene and
benzene. Also the rate constants of the reaction channels both mechanisms share, compared at 1023 K
in the direction of net flux (duplicate reactions summed; an earlier version compared only the first
duplicate and overstated the gap on the ethyl + ethylene channel as 31x), and a swap test: AramcoMech
run with CRECK's rate constants for the most sensitive shared channels, and the reverse, to see how much
of the disagreement those rate constants explain.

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


def batch_multi(gas, mults: dict[int, float]):
    """Batch with several rate multipliers at once; returns the final mole fractions."""
    gas.set_multiplier(1.0)
    for i, m in mults.items():
        gas.set_multiplier(m, i)
    gas.TPX = T, P, FEED
    r = ct.IdealGasConstPressureMoleReactor(gas, energy="off", clone=False)
    net = ct.ReactorNet([r])
    net.rtol, net.atol = 1e-9, 1e-20
    net.advance(TAU)
    X = gas.X.copy()
    gas.set_multiplier(1.0)
    return X


def channel_key(rx):
    a = tuple(sorted(rx.reactants.items()))
    b = tuple(sorted(rx.products.items()))
    return (a, b) if a <= b else (b, a)


def channel_k(gas):
    """Rate constant of every channel (duplicates summed) in both directions of its key, at FEED, T, P."""
    gas.TPX = T, P, FEED
    kf, kr = gas.forward_rate_constants, gas.reverse_rate_constants
    out = {}
    for i, rx in enumerate(gas.reactions()):
        key = channel_key(rx)
        same = (tuple(sorted(rx.reactants.items())), tuple(sorted(rx.products.items()))) == key
        d = out.setdefault(key, {"idx": [], "k_ab": 0.0, "k_ba": 0.0, "eq": rx.equation})
        d["idx"].append(i)
        d["k_ab"] += kf[i] if same else kr[i]
        d["k_ba"] += kr[i] if same else kf[i]
    return out


def run(mech):
    gas = ct.Solution(M.yaml_path(mech))
    t0 = time.time()
    X0, rint = batch(gas, mech)
    net_sign = {int(i): (1 if v >= 0 else -1) for i, v in enumerate(signed_integral(gas))}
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
            "net_sign": net_sign, "cpu_s": time.time() - t0}


def signed_integral(gas, n=40):
    """Time-integrated signed net rate of every reaction in the base batch (direction of net flux)."""
    gas.set_multiplier(1.0)
    gas.TPX = T, P, FEED
    r = ct.IdealGasConstPressureMoleReactor(gas, energy="off", clone=False)
    net = ct.ReactorNet([r])
    net.rtol, net.atol = 1e-9, 1e-20
    ts = np.linspace(0, TAU, n + 1)
    acc = np.zeros(gas.n_reactions)
    for a, b in zip(ts[:-1], ts[1:]):
        q0 = gas.net_rates_of_progress.copy()
        net.advance(b)
        acc += 0.5 * (q0 + gas.net_rates_of_progress) * (b - a)
    return acc


def compare_k(net_dir: dict | None = None):
    """Channel rate constants at 1023 K in CRECK and AramcoMech 3.0, duplicates summed; the ratio is
    taken in the direction of CRECK's net flux when that is known (net_dir: equation -> +1/-1)."""
    g = {m: ct.Solution(M.yaml_path(m)) for m in ("creck", "aramco3")}
    kc, ka = channel_k(g["creck"]), channel_k(g["aramco3"])
    out = []
    for key, c in kc.items():
        a = ka.get(key)
        if a is None:
            continue
        rx = g["creck"].reaction(c["idx"][0])
        same = (tuple(sorted(rx.reactants.items())), tuple(sorted(rx.products.items()))) == key
        sgn = (net_dir or {}).get(c["eq"], +1)
        # direction as written in CRECK when sgn > 0, reverse otherwise
        use_ab = same if sgn > 0 else not same
        kC, kA = (c["k_ab"], a["k_ab"]) if use_ab else (c["k_ba"], a["k_ba"])
        if kC <= 0 or kA <= 0:
            continue
        out.append({"equation": c["eq"], "direction": "as written" if sgn > 0 else "reverse",
                    "n_dup_creck": len(c["idx"]), "n_dup_aramco": len(a["idx"]),
                    "creck_index": c["idx"], "aramco_index": a["idx"], "kf_creck": float(kC), "kf_aramco": float(kA),
                    "log10_ratio": math.log10(kC / kA), "key": repr(key)})
    return out


def swap_test(res, n_top=(1, 3, 6, 10)):
    """Run each mechanism with the other's rate constants (at 1023 K, direction of net flux) for its n
    most sensitive shared channels; report how much of the log gap on each target that closes."""
    g = {m: ct.Solution(M.yaml_path(m)) for m in ("creck", "aramco3")}
    k = {m: channel_k(g[m]) for m in g}
    base = {m: res[m]["base_ppm"] for m in g}
    out = []
    for m, other in (("aramco3", "creck"), ("creck", "aramco3")):
        # channels ranked by the larger |S| either mechanism gives them (CH4 and C6H6)
        rank = {}
        for mm in g:
            for r in res[mm]["rows"]:
                key = channel_key(g[mm].reaction(r["index"]))
                rank[key] = max(rank.get(key, 0.0), abs(r["S_CH4"]), abs(r["S_C6H6"]))
        shared = [key for key, _ in sorted(rank.items(), key=lambda kv: -kv[1]) if key in k[m] and key in k[other]]
        for n in n_top:
            mults, used = {}, []
            for key in shared[:n]:
                a, b = k[m][key], k[other][key]
                # direction of net flux in the base run of mechanism m
                i0 = a["idx"][0]
                rx = g[m].reaction(i0)
                same = (tuple(sorted(rx.reactants.items())), tuple(sorted(rx.products.items()))) == key
                sgn = res[m]["net_sign"].get(i0, 1)
                ab = same if sgn > 0 else not same
                ka_, kb_ = (a["k_ab"], b["k_ab"]) if ab else (a["k_ba"], b["k_ba"])
                if ka_ <= 0 or kb_ <= 0:
                    continue
                for i in a["idx"]:
                    mults[i] = kb_ / ka_
                used.append(f"{rx.equation} x{kb_ / ka_:.3g}")
            X = batch_multi(g[m], mults)
            ppm = {t: 1e6 * S.value(g[m], m, X, t) for t in TARGETS}
            closed = {t: (math.log10(ppm[t] / base[m][t]) / math.log10(base[other][t] / base[m][t])
                          if abs(math.log10(base[other][t] / base[m][t])) > 0.05 else float("nan")) for t in TARGETS}
            out.append({"mech": m, "rates_from": other, "n_channels": n, "channels": used, "ppm": ppm,
                        "fraction_of_log_gap_closed": closed})
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {m: run(m) for m in ("creck", "aramco3")}
    g = {m: ct.Solution(M.yaml_path(m)) for m in res}
    net_dir = {}
    for i, sgn in res["creck"]["net_sign"].items():
        net_dir.setdefault(g["creck"].reaction(i).equation, sgn)
    shared = compare_k(net_dir)
    by_key = {r["key"]: r for r in shared}
    for m, d in res.items():
        print(f"== {m}: base ppm", {k: f"{v:.3g}" for k, v in d["base_ppm"].items()}, f"cpu {d['cpu_s']:.0f} s")
        print("   C3/C4 ppm", {k: f"{v:.3g}" for k, v in d["c4_ppm"].items()})
        for r in d["rows"]:
            r["shared"] = by_key.get(repr(channel_key(g[m].reaction(r["index"]))))
        for r in d["rows"][:14]:
            c = r["shared"]
            kr = f"k_creck/k_aramco 10^{c['log10_ratio']:+.2f} ({c['direction']})" if c else ""
            print(f"  {r['equation'][:44]:44s} " + " ".join(f"{k}:{r[f'S_{k}']:+.2f}" for k in TARGETS) + "  " + kr)
    swap = swap_test(res)
    for s_ in swap:
        print(f"swap: {s_['mech']} with {s_['rates_from']} k for top {s_['n_channels']}: "
              + " ".join(f"{t} {s_['ppm'][t]:.3g} ppm ({100 * s_['fraction_of_log_gap_closed'][t]:.0f}% of log gap)" for t in TARGETS))
    with open(OUT / "sensitivity_750C.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mech", "equation", "integrated_abs_rate"] + [f"S_{k}" for k in TARGETS]
                   + ["log10_k_creck_over_aramco", "direction_compared", "duplicates_creck", "duplicates_aramco"])
        for m, d in res.items():
            for r in d["rows"]:
                c = r["shared"]
                w.writerow([m, r["equation"], f"{r['integrated_abs_rate']:.3e}"] + [f"{r[f'S_{k}']:+.3f}" for k in TARGETS]
                           + ([f"{c['log10_ratio']:+.2f}", c["direction"], c["n_dup_creck"], c["n_dup_aramco"]] if c else ["", "", "", ""]))
    with open(OUT / "swap_test_750C.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mech", "rate_constants_from", "n_channels"] + [f"{t}_ppm" for t in TARGETS]
                   + [f"{t}_fraction_of_log_gap_closed" for t in TARGETS] + ["channels_and_multipliers"])
        for s_ in swap:
            w.writerow([s_["mech"], s_["rates_from"], s_["n_channels"]] + [f"{s_['ppm'][t]:.4g}" for t in TARGETS]
                       + [f"{s_['fraction_of_log_gap_closed'][t]:.2f}" for t in TARGETS] + ["; ".join(s_["channels"])])
    (OUT / "sensitivity_750C.json").write_text(json.dumps({"conditions": {"T_K": T, "P_Pa": P, "tau_s": TAU, "feed": FEED},
                                                            "results": res, "shared_k": shared, "swap": swap},
                                                           indent=1, default=float))


if __name__ == "__main__":
    main()
