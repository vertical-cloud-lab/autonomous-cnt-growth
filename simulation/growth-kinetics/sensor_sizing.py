#!/usr/bin/env python3
"""How fast and how finely must the in-situ height sensor sample to measure catalyst termination?

Question: what sampling interval and height noise let one growth run determine the termination
shape k (and lifetime lam) of the stretched model well enough to tell recipes apart and to tell
k < 1 (a spread of catalyst lifetimes) from k = 1 (one lifetime) or k > 1 (abrupt stop)?
Decides the in-situ height sensor's rate and resolution (the in-situ characterization task's
requirement; growth-kinetics model A in the simulation skill).

Method: Fisher information. For H(t) = beta * integral_0^t exp(-(s/lam)^k) ds sampled every dt to
t_end with independent noise sigma, Cov(ln beta, ln lam, k) = sigma^2 (J^T J)^-1, J the Jacobian at
the true values. Everything is dimensionless: noise relative to the final height and sampling
relative to lam, so it carries over to mm-tall forests. A Monte Carlo check (repeated fits of
noisy synthetic curves) is run inside the script and must agree with the Fisher value within 20 %.

Requirement used (agent-proposed): se(k) <= 0.03, so that two recipes whose k differ by 0.15 (the
spread across Einarsson et al.'s curves) differ by 3.5 standard errors, and k = 0.7 is 10 standard
errors from k = 1.

    python sensor_sizing.py [--out out/]
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import scipy
from scipy import optimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kinetics import h_stretched  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def jac(t, beta, lam, k, eps=1e-6):
    """d H / d(ln beta, ln lam, k), central differences."""
    p = np.array([math.log(beta), math.log(lam), k])
    J = np.empty((t.size, 3))
    for j in range(3):
        d = np.zeros(3)
        d[j] = eps * max(1.0, abs(p[j]))
        hp = h_stretched(t, math.exp(p[0] + d[0]), math.exp(p[1] + d[1]), p[2] + d[2])
        hm = h_stretched(t, math.exp(p[0] - d[0]), math.exp(p[1] - d[1]), p[2] - d[2])
        J[:, j] = (hp - hm) / (2 * d[j])
    return J


def fisher_se(dt_over_lam, rel_noise, k, tend_over_lam, lam=100.0, beta=1.0):
    t = np.arange(dt_over_lam * lam, tend_over_lam * lam + 1e-9, dt_over_lam * lam)
    if t.size < 4:
        return None
    sigma = rel_noise * float(h_stretched(tend_over_lam * lam, beta, lam, k))
    J = jac(t, beta, lam, k)
    cov = sigma ** 2 * np.linalg.inv(J.T @ J)
    return np.sqrt(np.diag(cov))           # se(ln beta), se(ln lam), se(k)


def monte_carlo_se(dt_over_lam, rel_noise, k, tend_over_lam, n=300, seed=0, lam=100.0, beta=1.0):
    rng = np.random.default_rng(seed)
    t = np.arange(dt_over_lam * lam, tend_over_lam * lam + 1e-9, dt_over_lam * lam)
    sigma = rel_noise * float(h_stretched(tend_over_lam * lam, beta, lam, k))
    h0 = h_stretched(t, beta, lam, k)
    est = []
    for _ in range(n):
        h = h0 + rng.normal(0, sigma, t.size)
        p, _ = optimize.curve_fit(lambda tt, lb, ll, kk: h_stretched(tt, math.exp(lb), math.exp(ll), kk), t, h,
                                  p0=[0.0, math.log(lam), k], maxfev=5000)
        est.append(p)
    return np.std(np.array(est), axis=0, ddof=1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--se-k-max", type=float, default=0.03)
    a = ap.parse_args(argv)
    t0 = time.time()
    dts = [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5]           # dt / lam
    noises = [0.001, 0.003, 0.01, 0.03, 0.1]                  # sigma / H(t_end)
    ks = [0.5, 0.7, 1.0, 1.5]
    tends = [2.0, 4.0, 7.5]                                   # t_end / lam (7.5 = Einarsson's 600 s at lam 80 s)
    table = []
    for k in ks:
        for te in tends:
            for dt in dts:
                for nz in noises:
                    se = fisher_se(dt, nz, k, te)
                    if se is None:
                        continue
                    table.append({"k": k, "tend_over_lam": te, "dt_over_lam": dt, "rel_noise": nz,
                                  "se_ln_beta": float(se[0]), "se_ln_lam": float(se[1]), "se_k": float(se[2])})
    # Monte Carlo check at three points
    checks = []
    for (dt, nz, k, te) in [(0.2, 0.01, 0.7, 7.5), (0.05, 0.03, 0.7, 4.0), (0.1, 0.003, 1.0, 4.0)]:
        f = fisher_se(dt, nz, k, te)
        mc = monte_carlo_se(dt, nz, k, te)
        ratio = float(mc[2] / f[2])
        checks.append({"dt_over_lam": dt, "rel_noise": nz, "k": k, "tend_over_lam": te, "fisher_se_k": float(f[2]),
                       "monte_carlo_se_k": float(mc[2]), "ratio": ratio})
        print(f"check dt/lam {dt}, noise {nz:.1%}, k {k}, t_end/lam {te}: se(k) Fisher {f[2]:.4f}, "
              f"Monte Carlo {mc[2]:.4f} (ratio {ratio:.2f})")
        assert 0.8 < ratio < 1.25, "Fisher and Monte Carlo disagree"
    # requirement: largest dt and noise meeting se(k) <= limit, for k = 0.7 and each run length
    req = []
    for te in tends:
        for nz in noises:
            ok = [r for r in table if r["k"] == 0.7 and r["tend_over_lam"] == te and r["rel_noise"] == nz
                  and r["se_k"] <= a.se_k_max]
            req.append({"tend_over_lam": te, "rel_noise": nz,
                        "largest_dt_over_lam_meeting": max((r["dt_over_lam"] for r in ok), default=None)})
    print(f"\nlargest sampling interval (in units of lam) giving se(k) <= {a.se_k_max} at k = 0.7:")
    print(f"{'noise / H_end':>14} | " + " | ".join(f"t_end = {te:g} lam" for te in tends))
    for nz in noises:
        row = [next(r["largest_dt_over_lam_meeting"] for r in req if r["tend_over_lam"] == te and r["rel_noise"] == nz)
               for te in tends]
        print(f"{nz:>14.1%} | " + " | ".join(f"{('none' if v is None else f'{v:g}'):>15}" for v in row))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.2), dpi=120)
    for ax, te in zip(axs, tends):
        M = np.full((len(noises), len(dts)), np.nan)
        for i, nz in enumerate(noises):
            for j, dt in enumerate(dts):
                r = [x for x in table if x["k"] == 0.7 and x["tend_over_lam"] == te and x["dt_over_lam"] == dt
                     and x["rel_noise"] == nz]
                if r:
                    M[i, j] = r[0]["se_k"]
        im = ax.imshow(np.log10(M), origin="lower", cmap="viridis_r", vmin=-3, vmax=0, aspect="auto")
        for i in range(len(noises)):
            for j in range(len(dts)):
                if np.isfinite(M[i, j]):
                    ax.text(j, i, f"{M[i, j]:.3f}" if M[i, j] < 1 else f"{M[i, j]:.1f}", ha="center", va="center",
                            fontsize=7, color="w" if M[i, j] > 0.03 else "k")
        ax.set_xticks(range(len(dts)), [f"{d:g}" for d in dts])
        ax.set_yticks(range(len(noises)), [f"{n:.1%}" for n in noises])
        ax.set_xlabel("sampling interval / catalyst lifetime lam")
        ax.set_ylabel("height noise / final height")
        ax.set_title(f"se(k) at k = 0.7, run length {te:g} lam", fontsize=10)
    fig.colorbar(im, ax=axs, label="log10 se(k)", shrink=0.85)
    fig.suptitle(f"Simulation (Fisher information): in-situ height sensor needed to measure the termination shape k; "
                 f"dark text = se(k) <= {a.se_k_max}", fontsize=9.5)
    fig.savefig(a.out / "sensor_sizing.png", bbox_inches="tight")
    out = {"question": "Sampling interval and height noise needed to measure the termination shape k from one run",
           "requirement_se_k": a.se_k_max, "table": table, "monte_carlo_checks": checks, "largest_dt": req,
           "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
           "commit": subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                                    cwd=REPO).stdout.strip(),
           "run_time_s": round(time.time() - t0, 1), "validation": "simulation, not validated"}
    (a.out / "sensor_sizing.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"wrote {a.out / 'sensor_sizing.json'} and .png in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
