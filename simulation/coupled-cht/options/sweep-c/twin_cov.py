#!/usr/bin/env python3
"""Covariance of the twin's calibrated growth parameters, for the sweep's uncertainty.

The twin's calibration (twin/calibrate_truth.py on PR 76, claude/twin-truth) stores each parameter's standard error
but not their covariance, and its 32 constants are strongly correlated (the rate prefactor trades against the
activation energy and the preheat gain), so drawing them independently would overstate the spread of a prediction.
This rebuilds the calibration problem at the stored optimum, takes the Jacobian the way the fit did (finite
differences, relative step 1e-3, in the fit's own variables: logs for the log-scaled constants), and writes
cov = pinv(J'J) * max(s2, 1), the fit's own formula. Check: its diagonal must give back the stored standard errors.

The linearized covariance is only an approximation: the twin's predictions are curved in its constants, so draws
from it give predictions whose median sits below the best fit (the twin's own BYU recipe: 617 um terminal height at
the best fit, 526 um median of the draws). `weights` corrects this by importance weighting: each draw growth.py
uses is weighted by the fit's likelihood at that draw (the calibration's own residuals, with the variance scale the
covariance used) over the Gaussian density it was drawn from. growth.py then reports weighted percentiles.

    TWIN_ROOT=<checkout of claude/twin-truth> python options/sweep-c/twin_cov.py   # writes out/growth/twin_cov.json
    TWIN_ROOT=... python options/sweep-c/twin_cov.py scales                         # out/growth/twin_draw_scales.json
    TWIN_ROOT=... python options/sweep-c/twin_cov.py weights 400                    # out/growth/twin_draw_weights.json
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

TWIN_ROOT = Path(os.environ.get("TWIN_ROOT", "/home/runner/work/wt-twin"))
sys.path.insert(0, str(TWIN_ROOT))


def problem():
    from twin import calibrate_truth as CT
    A = CT.stage_a()
    kf = A[A.T_C.notna() & (A.r2 > 0.95) & ~A.curve.str.contains("signal lost") & (A.k < 2.4) & (A.k > 0.31)
           & (A.tau < 2.0 * A.t_max)][["dataset", "curve", "T_C", "k"]]
    return CT.Problem(CT.build_datasets(), *CT.norinaga(), kf)


def scales(cap: float = 2.0):
    """Along each eigendirection of the covariance, the steps (+ and -) at which the fit's cost rises by s2/2, its
    one-sigma rise if the cost were quadratic. The linearized covariance is far too wide along a few sloppy
    directions (R_v, v_ref, p_sat, Fe_opt_v: a one-sigma step raises the cost 5 to 75 times more than it should),
    so growth.py draws along each direction with these measured widths (a split normal), capped at cap times the
    linearized width. Writes out/growth/twin_draw_scales.json."""
    from scipy.optimize import brentq
    t0 = time.time()
    cv = json.loads((C.OUT / "growth" / "twin_cov.json").read_text())
    z0, cov = np.array(cv["z"]), np.array(cv["cov"])
    lo, hi = np.array(cv["lo"]), np.array(cv["hi"])
    s2 = max(cv["s2"], 1.0)
    w, V = np.linalg.eigh(0.5 * (cov + cov.T))
    prob = problem()
    c0 = 0.5 * float(np.sum(prob.residuals(z0) ** 2))
    sp, sm, rise1 = np.zeros(len(w)), np.zeros(len(w)), []
    for j in range(len(w)):
        if w[j] <= 0:
            continue
        s_lin = math.sqrt(w[j])
        for sign, store in ((1.0, sp), (-1.0, sm)):
            def f(t):
                r = prob.residuals(np.clip(z0 + sign * t * s_lin * V[:, j], lo, hi))
                return (0.5 * float(np.sum(r ** 2)) - c0 - 0.5 * s2) if np.all(np.isfinite(r)) else 1e9
            f1 = f(1.0)
            rise1.append(round((f1 + 0.5 * s2) / (0.5 * s2), 2))
            if f(cap) < 0:
                t = cap
            elif f1 > 0:
                t = brentq(f, 1e-4, 1.0, xtol=0.01)
            else:
                t = brentq(f, 1.0, cap, xtol=0.01)
            store[j] = t * s_lin
    out = dict(note="Split-normal widths along the covariance's eigendirections (np.linalg.eigh of the symmetrized "
                    "covariance in twin_cov.json): the steps at which the fit's cost rises by s2/2, capped at "
                    f"{cap} times the linearized width", cap=cap, s2_scale=s2, cost_best=c0,
               lin=np.sqrt(np.clip(w, 0, None)).tolist(), plus=sp.tolist(), minus=sm.tolist(),
               ratio_plus=(sp / np.sqrt(np.clip(w, 1e-300, None))).tolist(),
               ratio_minus=(sm / np.sqrt(np.clip(w, 1e-300, None))).tolist(),
               cost_rise_at_linear_sigma_over_quadratic=rise1, seconds=round(time.time() - t0, 1))
    (C.OUT / "growth" / "twin_draw_scales.json").write_text(json.dumps(out, indent=1) + "\n")
    print("scales: median ratio %.2f, min %.3f; %.0f s" % (np.median(out["ratio_plus"] + out["ratio_minus"]),
                                                           min(out["ratio_plus"] + out["ratio_minus"]),
                                                           out["seconds"]))


def weights(n: int = 400, seed: int = 84):
    """Importance weights for growth.py's n draws: likelihood (exp(-cost / max(s2, 1)), the scale the covariance
    used) over the Gaussian proposal (exp(-|xi|^2 / 2) over the covariance's positive directions)."""
    import growth as GR
    t0 = time.time()
    cv, z0, Z, xi, w = GR.draw_z(n, seed)
    prob = problem()
    assert prob.names == cv["names"]
    s2 = max(cv["s2"], 1.0)
    cost0 = 0.5 * float(np.sum(prob.residuals(z0) ** 2))
    pos = w > 0
    logw, costs = [], []
    for i in range(n):
        r = prob.residuals(Z[i])
        c = 0.5 * float(np.sum(r ** 2)) if np.all(np.isfinite(r)) else np.inf
        costs.append(c)
        logw.append(-(c - cost0) / s2 + 0.5 * float(np.sum(xi[i, pos] ** 2)))
    logw = np.array(logw)
    wt = np.exp(logw - np.max(logw[np.isfinite(logw)]))
    wt[~np.isfinite(wt)] = 0.0
    wt /= wt.sum()
    ess = float(1.0 / np.sum(wt ** 2))
    out = dict(note="Importance weights of growth.py's parameter draws (twin_cov.py weights)", n=n, seed=seed,
               cost_best=cost0, s2_scale=s2, cost_draws_p16_p50_p84=np.percentile(costs, [16, 50, 84]).tolist(),
               effective_sample_size=ess, max_weight=float(wt.max()), w=wt.tolist(),
               seconds=round(time.time() - t0, 1))
    (C.OUT / "growth" / "twin_draw_weights.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("n", "cost_best", "cost_draws_p16_p50_p84", "effective_sample_size",
                                          "max_weight", "seconds")}))


def main():
    from scipy.optimize._numdiff import approx_derivative
    from twin import calibrate_truth as CT
    from twin import truth_growth as G
    t0 = time.time()
    meta = json.loads(G.PARAMS_FILE.read_text())
    prob = problem()
    z = []
    for nm in prob.names:
        if nm in G.PRIOR:
            v, sp = meta["params"][nm], G.PRIOR[nm][2]
        elif nm in CT.NUIS:
            v, sp = meta["nuisance"][nm], CT.NUIS[nm][2]
        else:
            v, sp = meta["source_offsets"][nm], "lin"
        z.append(math.log(v) if sp == "log" else v)
    z = np.array(z)
    lo, hi = prob.bounds()
    res = prob.residuals(z)
    J = approx_derivative(prob.residuals, z, rel_step=1e-3, bounds=(lo, hi), method="2-point")
    dof = max(len(res) - len(z), 1)
    s2 = float(np.sum(res ** 2) / dof)
    cov = np.linalg.pinv(J.T @ J) * max(s2, 1.0)
    se_z = np.sqrt(np.clip(np.diag(cov), 0, None))
    at_bound = [(nm, float(z[i])) for i, nm in enumerate(prob.names)
                if (abs(z[i] - lo[i]) < 1e-6 or abs(z[i] - hi[i]) < 1e-6)]
    check = {}
    for i, nm in enumerate(prob.names):
        if nm in G.PRIOR:
            se_nat = float(se_z[i] * (meta["params"][nm] if G.PRIOR[nm][2] == "log" else 1.0))
            check[nm] = dict(stored=meta["se"][nm], here=se_nat,
                             ratio=se_nat / meta["se"][nm] if meta["se"][nm] else None)
    ratios = [v["ratio"] for v in check.values() if v["ratio"] is not None and np.isfinite(v["ratio"])]
    sd = np.sqrt(np.diag(cov))
    corr = cov / np.outer(np.maximum(sd, 1e-300), np.maximum(sd, 1e-300))
    strong = sorted(((abs(corr[i, j]), prob.names[i], prob.names[j]) for i in range(len(z)) for j in range(i)
                     if abs(corr[i, j]) > 0.8), reverse=True)[:15]
    commit = subprocess.run(["git", "-C", str(TWIN_ROOT), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
    out = dict(note="Covariance of the twin's growth-truth fit in its own variables (logs for log-scaled constants), "
                    "rebuilt at the stored optimum by options/sweep-c/twin_cov.py",
               twin_commit=commit, names=prob.names,
               space=[G.PRIOR[nm][2] if nm in G.PRIOR else (CT.NUIS[nm][2] if nm in CT.NUIS else "lin")
                      for nm in prob.names],
               z=z.tolist(), lo=lo.tolist(), hi=hi.tolist(), cov=cov.tolist(), s2=s2, n_residuals=int(len(res)),
               cost_here=float(0.5 * np.sum(res ** 2)), cost_stored=meta["cost_end"], at_bound=at_bound,
               se_check=dict(median_ratio=float(np.median(ratios)), min_ratio=float(np.min(ratios)),
                             max_ratio=float(np.max(ratios)), per_param=check),
               strongest_correlations=[dict(a=a, b=b, r=round(float(corr[prob.names.index(a), prob.names.index(b)]), 3))
                                       for _, a, b in strong],
               seconds=round(time.time() - t0, 1))
    (C.OUT / "growth").mkdir(parents=True, exist_ok=True)
    (C.OUT / "growth" / "twin_cov.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("twin_commit", "s2", "cost_here", "cost_stored", "at_bound", "seconds")}))
    print("se check", json.dumps(out["se_check"]["median_ratio"]), out["se_check"]["min_ratio"],
          out["se_check"]["max_ratio"])
    print("strongest", out["strongest_correlations"][:6])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "weights":
        weights(int(sys.argv[2]) if len(sys.argv) > 2 else 400)
    elif len(sys.argv) > 1 and sys.argv[1] == "scales":
        scales()
    else:
        main()
