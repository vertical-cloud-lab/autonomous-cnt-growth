"""Monte Carlo over the stage heater model's uncertain inputs (stage_heater.py), plus the heat-up and
cool-down transients on the present supply (Z20-10, 10 A) and on a 20 A supply.

    python stage_heater_mc.py [--n 400] [--seed 5]      # writes ../out/stage_heater_mc.json and .png

Distributions (agent-proposed ranges; README section "Inputs"): uniform unless noted.
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import replace
from pathlib import Path

import numpy as np

from stage_heater import CASES, Params, steady, transient

OUT = Path(__file__).resolve().parents[1] / "out"

RANGES = {
    "eps_face": (0.30, 0.60),
    "eps_top": (0.50, 0.85),
    "eps_q": (0.50, 0.85),
    "eps_int": (0.30, 0.60),
    "k_q": (1.6, 2.2),
    "gap": ("log", 0.02e-3, 0.5e-3),
    "conv_factor": (0.5, 1.5),
    "vendor_factor": (0.85, 1.15),
    "r_wall": (0.030, 0.050),
    "t_wall_c": (20.0, 40.0),
    "heat_capacity": (20.0, 35.0),
}


def sample(rng: np.random.Generator, n: int) -> list[Params]:
    """Latin hypercube over RANGES."""
    keys = list(RANGES)
    u = (rng.permuted(np.tile(np.arange(n), (len(keys), 1)), axis=1).T + rng.random((n, len(keys)))) / n
    out = []
    for row in u:
        kw = {}
        for k, x in zip(keys, row):
            r = RANGES[k]
            if r[0] == "log":
                kw[k] = float(math.exp(math.log(r[1]) + x * (math.log(r[2]) - math.log(r[1]))))
            else:
                kw[k] = float(r[0] + x * (r[1] - r[0]))
        out.append(replace(Params(), **kw))
    return out


def q(a, ps=(5, 50, 95)):
    return [float(np.percentile(a, p)) for p in ps]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=400)
    ap.add_argument("--seed", type=int, default=5)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    ps = sample(rng, a.n)
    res = {"n": a.n, "seed": a.seed, "ranges": {k: list(v) for k, v in RANGES.items()}, "cases": {}}
    for key in ("ar_purge", "anneal", "grow", "grow_byu", "grow_he", "infiltrate"):
        case = CASES[key]
        temps = (650.0, 750.0, 900.0) if key != "infiltrate" else (800.0, 900.0)
        for t in temps:
            rows = [steady(t, case, p) for p in ps]
            P = np.array([r["p_el_w"] for r in rows])
            I = np.array([r["current_a"] for r in rows])
            V = np.array([r["voltage_v"] for r in rows])
            Tb = np.array([r["t_btn_c"] for r in rows])
            short = np.array([r["margin_w"] < 0 for r in rows])
            res["cases"][f"{key}@{t:.0f}"] = {
                "name": case.name, "t_sub_c": t, "p_el_w_p5_p50_p95": q(P), "current_a_p5_p50_p95": q(I),
                "voltage_v_p5_p50_p95": q(V), "t_btn_c_p5_p50_p95": q(Tb),
                "frac_supply_short_10A": float(short.mean()),
                "frac_current_over_20A": float((I > 20).mean()),
                "frac_btn_over_1200C": float((Tb > 1200).mean()),
            }
            c = res["cases"][f"{key}@{t:.0f}"]
            print(f"{case.name:45s} {t:4.0f} C  P {c['p_el_w_p5_p50_p95'][1]:6.1f} W "
                  f"[{c['p_el_w_p5_p50_p95'][0]:.0f}-{c['p_el_w_p5_p50_p95'][2]:.0f}]  I {c['current_a_p5_p50_p95'][1]:5.2f} A "
                  f"[{c['current_a_p5_p50_p95'][0]:.1f}-{c['current_a_p5_p50_p95'][2]:.1f}]  short@10A {100*c['frac_supply_short_10A']:.0f} %  "
                  f"btn>1200C {100*c['frac_btn_over_1200C']:.0f} %")
    # transients at the nominal parameters: 10 A (present G84) against a 20 A supply
    p10 = Params()
    p20 = replace(Params(), i_max=20.0)
    tr = {}
    for label, p in (("Z20-10 (10 A)", p10), ("20 V 20 A supply", p20)):
        for ramp in (100.0, 150.0):
            t, T, P, t_reach, _ = transient(750.0, CASES["anneal"], p, ramp, hold_s=0.0)
            tr[f"{label}, {ramp:.0f} C/min, Ar/H2"] = {"t_reach_s": t_reach, "t_final_c": float(T[-1]),
                                                       "p_peak_w": float(P.max())}
    # cool-down from 750 C with the heater off, in Ar 1000 sccm (recipe 'cool') and in He 1000 sccm
    for label, case in (("Ar 1000 sccm", CASES["ar_purge"]),):
        p = Params()
        t, T, P, t_reach, t_cool = transient(750.0, case, p, 150.0, hold_s=0.0, cool_to_c=150.0, max_s=4000)
        tr[f"cool 750 to 150 C, {label}"] = {"t_cool_s": t_cool}
        t, T, P, t_reach, t_cool = transient(750.0, case, p, 150.0, hold_s=0.0, cool_to_c=50.0, max_s=8000)
        tr[f"cool 750 to 50 C, {label}"] = {"t_cool_s": t_cool}
    res["transients_nominal"] = tr
    for k, v in tr.items():
        print(k, v)
    OUT.mkdir(exist_ok=True)
    (OUT / "stage_heater_mc.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
