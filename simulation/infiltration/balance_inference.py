#!/usr/bin/env python3
"""What can the in-situ balance's mass record of one infiltration tell us? (labeled "Simulation")

A Fisher-information (Cramer-Rao) analysis of the noisy mass record m(t_i), sampled every 10 s from
the start of infiltration to 15 min after the top seals, for the cold-wall cell at 900 C (REQ-312
Ar + C2H4 recipe, 300 um BYU forest, params.py central values):

    m(t_i) = A m_area(t_i; theta) + offset + drift t_i + noise,  noise ~ N(0, sigma) per 10-s sample

theta = (ln k_C2H4, ln tau, eps_p, alpha) for the preheater-off run, plus (ln x_M, ln gamma) of the
capping precursor for the preheater-on run; offset and drift are nuisance parameters (the
blank-subtracted buoyancy step and POC-IS-02's 20 ug per 10 min drift). The Jacobian is taken by
central differences of the model (cvi_model.py), so the standard errors are local (at the central
inputs) and assume the model's form is right. sigma: REQ-404's 10 ug (1 sigma, 10 s average);
3.2 ug (SQ-01's 10 ug per 1 Hz sample, averaged over 10 s) and 100 ug (a balance ten times worse).

Designs compared: one forest (300 um), two forests (300 and 1000 um, two runs sharing theta), and
one forest with tau's partners eps_p and alpha known (fixed).

    python balance_inference.py [--out out]

Writes out/balance_inference.json and .md. Run time about 1 min on the runner.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

import cvi_model as cm
import params as P
import run_cases as rc

HERE = Path(__file__).resolve().parent
T_C = 900.0
AREA_M2 = 1e-4                    # 1 cm2 chip
DT = 10.0                         # s, one balance sample per 10 s average
SIGMAS_UG = (3.2, 10.0, 100.0)
PHYS = ["ln_k_C2H4", "ln_tau", "eps_p", "alpha"]
PREC = ["ln_xM", "ln_gamma"]
EXTRA = ["ln_rho_pyc", "ln_k_forest", "ln_delta_bl"]   # inputs the run does not measure, freed in the "all free" design
STEP = {"ln_k_C2H4": 0.02, "ln_tau": 0.02, "eps_p": 0.002, "alpha": 0.01, "ln_xM": 0.02, "ln_gamma": 0.02,
        "ln_rho_pyc": 0.02, "ln_k_forest": 0.05, "ln_delta_bl": 0.05}


def model_record(theta: dict, scen: str, H: float, t_obs: np.ndarray) -> tuple[np.ndarray, float]:
    """Deposited mass (ug) on the chip at the observation times, and the seal time (s)."""
    f = P.forest(H=H, tau=math.exp(theta["ln_tau"]), eps_p=theta["eps_p"])
    f = replace(f, alpha=theta["alpha"])
    saved = dict(P.MATURED)
    try:
        P.MATURED["x900"] = saved["x900"] * math.exp(theta.get("ln_xM", 0.0))
        p = rc.scenario_process(scen, T_C, k_scale=math.exp(theta["ln_k_C2H4"]), gamma_scale=math.exp(theta.get("ln_gamma", 0.0)),
                                delta_bl=P.DELTA_BL[0] * math.exp(theta.get("ln_delta_bl", 0.0)))
        p = replace(p, rho_pyc=P.RHO_PYC[0] * math.exp(theta.get("ln_rho_pyc", 0.0)))
        if p.thermal is not None:
            p = replace(p, thermal=replace(p.thermal, k_forest=p.thermal.k_forest * math.exp(theta.get("ln_k_forest", 0.0))))
    finally:
        P.MATURED.update(saved)
    nm = replace(rc.numerics(t_end=float(t_obs[-1]) + 60.0, N=100, n_out=int(t_obs[-1] // 20) + 2), max_step=20.0)
    res = cm.simulate(f, p, nm)
    m = np.interp(t_obs, res.t, res.m_area) * AREA_M2 * 1e9          # kg/m2 -> ug on the chip
    return m, float(res.t_seal)


def jacobian(theta0: dict, names: list[str], scen: str, H: float, t_obs: np.ndarray) -> np.ndarray:
    cols = []
    for n in names:
        tp, tm = dict(theta0), dict(theta0)
        tp[n] += STEP[n]
        tm[n] -= STEP[n]
        mp_, _ = model_record(tp, scen, H, t_obs)
        mm_, _ = model_record(tm, scen, H, t_obs)
        cols.append((mp_ - mm_) / (2 * STEP[n]))
    return np.column_stack(cols)


def nuisance_cols(t_obs: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones_like(t_obs), t_obs])            # offset (ug), drift (ug/s)


def summarize_cov(F: np.ndarray, names: list[str]) -> dict:
    cov = np.linalg.inv(F)
    se = np.sqrt(np.diag(cov))
    corr = cov / np.outer(se, se)
    return {"se": {n: float(s) for n, s in zip(names, se)},
            "corr": {f"{names[i]}|{names[j]}": float(corr[i, j]) for i in range(len(names)) for j in range(i + 1, len(names))},
            "cond": float(np.linalg.cond(F))}


def design(scen: str, heights: list[float], fixed: list[str], sigma_ug: float, cache: dict, extra: bool = False) -> dict:
    """Fisher matrix over one or more runs sharing the physical parameters (each run has its own
    offset and drift)."""
    names_phys = [n for n in PHYS + (PREC if "preheater on" in scen else []) + (EXTRA if extra else []) if n not in fixed]
    blocks = []
    for H in heights:
        J, t_obs = cache[(scen, H)]
        cols = [J[:, (PHYS + PREC + EXTRA).index(n)] for n in names_phys]
        blocks.append((np.column_stack(cols), nuisance_cols(t_obs)))
    nphys = len(names_phys)
    nn = 2 * len(heights)
    F = np.zeros((nphys + nn, nphys + nn))
    for i, (Jp, Jn) in enumerate(blocks):
        Jfull = np.zeros((Jp.shape[0], nphys + nn))
        Jfull[:, :nphys] = Jp
        Jfull[:, nphys + 2 * i: nphys + 2 * i + 2] = Jn
        F += Jfull.T @ Jfull / sigma_ug**2
    names = names_phys + [f"offset_{i}" for i in range(len(heights))] + [f"drift_{i}" for i in range(len(heights))]
    # reorder nuisance names to match columns (offset_0, drift_0, offset_1, drift_1, ...)
    names = names_phys + [x for i in range(len(heights)) for x in (f"offset_{i}", f"drift_{i}")]
    s = summarize_cov(F, names)
    s["names"] = names
    return s


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args()
    t0 = time.time()
    theta0 = {"ln_k_C2H4": 0.0, "ln_tau": math.log(P.FOREST["tau"][0]), "eps_p": P.FOREST["eps_p"][0],
              "alpha": P.FOREST["alpha"][0], "ln_xM": 0.0, "ln_gamma": 0.0, "ln_rho_pyc": 0.0, "ln_k_forest": 0.0, "ln_delta_bl": 0.0}
    scens = ["cold-wall, preheater off", "cold-wall, preheater on"]
    heights = [300e-6, 1000e-6]
    cache, nominal = {}, {}
    for scen in scens:
        for H in heights:
            # observation window: start to 15 min after the nominal seal
            _, ts = model_record(theta0, scen, H, np.array([0.0, 6 * 3600.0]))
            t_end = (ts if np.isfinite(ts) else 6 * 3600.0) + 900.0
            t_obs = np.arange(0.0, t_end + DT / 2, DT)
            m0, ts0 = model_record(theta0, scen, H, t_obs)
            J = jacobian(theta0, PHYS + PREC + EXTRA, scen, H, t_obs)
            cache[(scen, H)] = (J, t_obs)
            nominal[f"{scen}|{H*1e6:.0f}um"] = {"t_seal_min": ts0 / 60.0, "mass_at_end_mg": float(m0[-1] / 1e3),
                                                 "n_samples": int(t_obs.size)}
    rows = []
    for scen in scens:
        for label, hs, fixed, extra in (("one forest, 300 um", [300e-6], [], False),
                                        ("one forest, 300 um, eps_p and alpha known", [300e-6], ["eps_p", "alpha"], False),
                                        ("two forests, 300 and 1000 um", heights, [], False),
                                        ("one forest, 1000 um", [1000e-6], [], False),
                                        ("two forests, deposit density, forest conductivity and boundary layer also free", heights, [], True)):
            for sig in SIGMAS_UG:
                d = design(scen, hs, fixed, sig, cache, extra)
                rows.append({"scenario": scen, "design": label, "sigma_ug": sig, **d})
    out = {"inputs": {"T_C": T_C, "area_cm2": AREA_M2 * 1e4, "dt_s": DT, "theta0": theta0, "steps": STEP,
                      "window": "from the start to 15 min after the nominal seal"},
           "nominal": nominal, "rows": rows, "cpu_s": round(time.time() - t0, 1)}
    (a.out / "balance_inference.json").write_text(json.dumps(out, indent=1))

    md = ["# What one infiltration's mass record identifies (simulation)", "",
          f"Cramer-Rao standard errors at the central inputs, {T_C:.0f} C cold-wall cell, REQ-312 recipe, 1 cm2 chip, "
          f"one balance sample per {DT:.0f} s from the start to 15 min after the seal; offset and drift fitted per run. "
          "ln quantities: the SE is a relative error (0.1 = 10 %).", "",
          "Nominal runs: " + "; ".join(f"{k}: seal {v['t_seal_min']:.0f} min, {v['mass_at_end_mg']:.1f} mg" for k, v in nominal.items()) + ".", ""]
    for scen in scens:
        names = PHYS + (PREC if "preheater on" in scen else [])
        md += [f"## {scen}", "", "| design | sigma (ug per 10 s) | " + " | ".join(f"SE {n}" for n in names) + " | corr(ln_tau, eps_p) | corr(ln_tau, alpha) |",
               "|---|---|" + "---|" * len(names) + "---|---|"]
        for r in rows:
            if r["scenario"] != scen:
                continue
            se = [f"{r['se'][n]:.3g}" if n in r["se"] else "fixed" for n in names]
            c1 = r["corr"].get("ln_tau|eps_p", float("nan"))
            c2 = r["corr"].get("ln_tau|alpha", float("nan"))
            md.append(f"| {r['design']} | {r['sigma_ug']:g} | " + " | ".join(se) + f" | {c1:+.3f} | {c2:+.3f} |")
        md.append("")
    md += [f"Run time {out['cpu_s']} s. Command: `python balance_inference.py`."]
    (a.out / "balance_inference.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
