#!/usr/bin/env python3
"""Monte Carlo uncertainty of the infiltration predictions (simulation skill, rule 7).

Every uncertain input in params.py is sampled over its stated range (triangular on the central
value where one is given, log-scaled for rates and lengths that span decades); each sample runs the
four scenarios of run_cases.py with the same inputs (paired), at 900 C and 850 C on a 300 um forest.
Outputs: fill fraction when the top seals, seal time, initial balance rate on 1 cm2, and the
difference between the cold-wall cell with the preheater off and on (the instrument's own
experiment). Sensitivity: Spearman rank correlation of each input with each output.

    python uncertainty.py [--n 400] [--out out]

Writes out/uncertainty.json and out/uncertainty.md. Run time about 3 min on 4 vCPUs (n = 400).
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import cvi_model as cm
import params as P
import run_cases as rc

HERE = Path(__file__).resolve().parent
KC = P.KIN["C2H4"]


def tri(rng, lo, mode, hi, log=False):
    if log:
        return math.exp(rng.triangular(math.log(lo), math.log(mode), math.log(hi)))
    return rng.triangular(lo, mode, hi)


def sample(rng) -> dict:
    return {
        "k_C2H4": tri(rng, KC["k_low"], KC["k_ref"], KC["k_high"], log=True),
        "Ea": tri(rng, KC["Ea_low"], KC["Ea"], KC["Ea_high"]),
        "spacing": tri(rng, P.FOREST["spacing"][1], P.FOREST["spacing"][0], P.FOREST["spacing"][2]),
        "d_out": rng.uniform(P.FOREST["d_out"][1], P.FOREST["d_out"][2]),
        "eps_p": tri(rng, P.FOREST["eps_p"][1], P.FOREST["eps_p"][0], P.FOREST["eps_p"][2]),
        "alpha": rng.uniform(P.FOREST["alpha"][1], P.FOREST["alpha"][2]),
        "tau": math.exp(rng.uniform(math.log(P.FOREST["tau"][1]), math.log(P.FOREST["tau"][2]))),
        "rho_pyc": rng.uniform(P.RHO_PYC[1], P.RHO_PYC[2]),
        "delta_bl": math.exp(rng.uniform(math.log(P.DELTA_BL[1]), math.log(P.DELTA_BL[2]))),
        "k_forest": math.exp(rng.uniform(math.log(P.THERMAL["k_forest"][1]), math.log(P.THERMAL["k_forest"][2]))),
        "emissivity": rng.uniform(P.THERMAL["emissivity"][1], P.THERMAL["emissivity"][2]),
        "h": rng.uniform(P.THERMAL["h"][1], P.THERMAL["h"][2]),
        "xM_scale": math.exp(rng.normal(0.0, P.MATURED["x900_log_sd"])),
        "EM": rng.normal(P.MATURED["E"], P.MATURED["E_sd"]),
        "gamma": math.exp(rng.uniform(math.log(P.KIN["C6H6"]["gamma_low"]), math.log(P.KIN["C6H6"]["gamma_high"]))),
        "tau_off": rng.uniform(*P.TAU_HOT["preheater_off"][1:]),
        "tau_on": rng.uniform(*P.TAU_HOT["preheater_on"][1:]),
        "tau_byu": rng.uniform(*P.TAU_HOT["byu_furnace"][1:]),
    }


def run_one(args):
    s, T_C, H = args
    f = P.forest(H=H, spacing=s["spacing"], d_out=s["d_out"], d_in=s["d_out"] / 2, tau=s["tau"], eps_p=s["eps_p"])
    f = replace(f, alpha=s["alpha"])
    th = {"k_forest": s["k_forest"], "emissivity": s["emissivity"], "h": s["h"]}
    taus = {"hot-wall furnace (BYU-like)": (s["tau_byu"], False), "cold-wall, preheater on": (s["tau_on"], True),
            "cold-wall, preheater off": (s["tau_off"], True), "isothermal, no precursor": (0.0, False)}
    out = {}
    # the precursor level follows params.x_matured with this sample's scale and activation energy
    saved = dict(P.MATURED)
    P.MATURED["x900"] = saved["x900"] * s["xM_scale"]
    P.MATURED["E"] = s["EM"]
    try:
        for name, (tau_hot, cold) in taus.items():
            p = rc.process(T_C, tau_hot=tau_hot, cold_wall=cold, thermal_over=th if cold else None,
                           gamma_scale=s["gamma"] / P.KIN["C6H6"]["gamma"], delta_bl=s["delta_bl"])
            kin = dict(p.kinetics)
            kin["C2H4"] = cm.Kinetics(s["k_C2H4"], s["Ea"], KC["T_ref"])
            p = replace(p, kinetics=kin, rho_pyc=s["rho_pyc"])
            res = cm.simulate(f, p, replace(rc.numerics(t_end=6 * 3600.0, N=60, n_out=121), stop_at_seal=True))
            sm = cm.summarize(f, p, res)
            out[name] = {"fill": sm.get("fill_fraction_at_seal", sm["fill_fraction_end"]),
                         "t_seal_min": res.t_seal / 60 if np.isfinite(res.t_seal) else None,
                         "rate0_ug_min_cm2": sm["rate0_kg_m2_s"] * 1e-4 * 1e9 * 60,
                         "m_seal_mg_cm2": res.m_seal * 1e-4 * 1e6 if np.isfinite(res.m_seal) else None}
    finally:
        P.MATURED.update(saved)
    return out


def stats(x):
    x = np.array([v for v in x if v is not None and np.isfinite(v)], float)
    if len(x) == 0:
        return None
    q = np.percentile(x, [5, 25, 50, 75, 95])
    return {"n": int(len(x)), "p5": q[0], "p25": q[1], "median": q[2], "p75": q[3], "p95": q[4]}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=400)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    rng = np.random.default_rng(a.seed)
    samples = [sample(rng) for _ in range(a.n)]
    result = {"n": a.n, "seed": a.seed, "H_m": 300e-6, "cases": {}}
    md = ["# Monte Carlo uncertainty (simulation)", "",
          f"{a.n} paired samples of every uncertain input in params.py (seed {a.seed}); 300 um forest; "
          "fill = fill fraction when the top seals (1 = uniform fill).", ""]
    for T_C in (900.0, 850.0):
        with mp.get_context("fork").Pool(min(4, mp.cpu_count())) as pool:
            runs = pool.map(run_one, [(s, T_C, 300e-6) for s in samples])
        names = list(runs[0])
        case = {}
        md += [f"## {T_C:.0f} C substrate", "", "| scenario | fill, median (5-95 %) | seal time, min, median (5-95 %) | initial rate, ug/min on 1 cm2, median (5-95 %) |",
               "|---|---|---|---|"]
        for name in names:
            st = {k: stats([r[name][k] for r in runs]) for k in ("fill", "t_seal_min", "rate0_ug_min_cm2", "m_seal_mg_cm2")}
            case[name] = st
            f_, t_, r_ = st["fill"], st["t_seal_min"], st["rate0_ug_min_cm2"]
            md.append(f"| {name} | {f_['median']:.2f} ({f_['p5']:.2f}-{f_['p95']:.2f}) | "
                      + (f"{t_['median']:.0f} ({t_['p5']:.0f}-{t_['p95']:.0f})" if t_ else "no seal") + " | "
                      + f"{r_['median']:.0f} ({r_['p5']:.0f}-{r_['p95']:.0f}) |")
        diff = np.array([r["cold-wall, preheater off"]["fill"] - r["cold-wall, preheater on"]["fill"] for r in runs])
        dstat = stats(diff)
        p_gt = float(np.mean(diff > 0.05))
        case["preheater_off_minus_on_fill"] = dstat
        case["P(off - on > 0.05)"] = p_gt
        # sensitivity: Spearman rank correlation of inputs with outputs
        keys = list(samples[0])
        sens = {}
        for name in names:
            y = np.array([r[name]["fill"] for r in runs], float)
            sens[name] = {k: float(spearmanr([s[k] for s in samples], y)[0]) for k in keys}
        sens["off_minus_on"] = {k: float(spearmanr([s[k] for s in samples], diff)[0]) for k in keys}
        case["spearman_fill"] = sens
        result["cases"][f"{T_C:.0f}C"] = case
        top = sorted(sens["cold-wall, preheater off"].items(), key=lambda kv: -abs(kv[1]))[:4]
        top_on = sorted(sens["cold-wall, preheater on"].items(), key=lambda kv: -abs(kv[1]))[:4]
        md += ["", f"Preheater off minus on, fill at seal: median {dstat['median']:.2f} (5-95 % {dstat['p5']:.2f} to {dstat['p95']:.2f}); "
               f"P(difference > 0.05) = {p_gt:.2f}.", "",
               "Largest rank correlations with the fill: preheater off " + ", ".join(f"{k} {v:+.2f}" for k, v in top)
               + "; preheater on " + ", ".join(f"{k} {v:+.2f}" for k, v in top_on) + ".", ""]
    result["inputs"] = {k: stats([s[k] for s in samples]) for k in samples[0]}
    result["cpu_s"] = round(time.time() - t0, 1)
    md += [f"Run time {result['cpu_s']} s. Command: `python uncertainty.py --n {a.n} --seed {a.seed}`."]
    (a.out / "uncertainty.json").write_text(json.dumps(rc.jsonable(result), indent=1))
    (a.out / "uncertainty.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
