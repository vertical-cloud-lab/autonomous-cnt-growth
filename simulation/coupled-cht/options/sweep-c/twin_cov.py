#!/usr/bin/env python3
"""Covariance of the twin's calibrated growth parameters, for the sweep's uncertainty.

The twin's calibration (twin/calibrate_truth.py on PR 76, claude/twin-truth) stores each parameter's standard error
but not their covariance, and its 32 constants are strongly correlated (the rate prefactor trades against the
activation energy and the preheat gain), so drawing them independently would overstate the spread of a prediction.
This rebuilds the calibration problem at the stored optimum, takes the Jacobian the way the fit did (finite
differences, relative step 1e-3, in the fit's own variables: logs for the log-scaled constants), and writes
cov = pinv(J'J) * max(s2, 1), the fit's own formula. Check: its diagonal must give back the stored standard errors.

    TWIN_ROOT=<checkout of claude/twin-truth> python options/sweep-c/twin_cov.py   # writes out/growth/twin_cov.json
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


def main():
    from scipy.optimize._numdiff import approx_derivative
    from twin import calibrate_truth as CT
    from twin import truth_growth as G
    t0 = time.time()
    meta = json.loads(G.PARAMS_FILE.read_text())
    A = CT.stage_a()
    kf = A[A.T_C.notna() & (A.r2 > 0.95) & ~A.curve.str.contains("signal lost") & (A.k < 2.4) & (A.k > 0.31)
           & (A.tau < 2.0 * A.t_max)][["dataset", "curve", "T_C", "k"]]
    prob = CT.Problem(CT.build_datasets(), *CT.norinaga(), kf)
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
    main()
