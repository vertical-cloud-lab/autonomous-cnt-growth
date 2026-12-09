#!/usr/bin/env python3
"""In-silico closed loop: how many growth runs does each planning strategy need?

Question: on a growth model fitted to published data, how many runs do a designed grid, random
recipes and a closed loop (Bayesian optimization, with and without the in-situ height curve) need
to find a recipe within 90 % of the best final forest height? Decides whether the closed loop and
the in-situ height sensor earn their place in the proposal (Rob's question: what can only this
instrument do?), and gives the number that the national-priorities mapping (PR 15, "AI as an
Instrument of Scientific Discovery", memo p. 5) asks for as evidence.

The simulated instrument is the global model of kinetics.py (out/kinetics.json): for a recipe
(T in 750-825 C, ethanol P in 340-2900 Pa) it draws the run's (beta, lam, k) from the model plus
run-to-run scatter (the curve-to-curve scatter found in kinetics.py, times --noise-scale) and
returns the height every 15 s for 600 s with sensor noise --sigma-h. Strategies:

  grid        4 temperatures x 7 log-spaced pressures (Einarsson et al.'s design), random order
  random      uniform T, log-uniform P
  bo_end      Gaussian-process BO on the final height only (what ex-situ measurement gives)
  bo_insitu   BO on the in-situ curve: each run's fitted (ln beta, ln lam, k) is modeled by its
              own Gaussian process and the final height is predicted from them
  bo_prior    bo_insitu, plus a physics prior: the GP models the residual from a kinetic model
              that is deliberately wrong (cliff pressure 30 % low, rates 30 % low), standing in
              for a literature model of a different reactor

All strategies start from the same 4 random recipes per seed (the grid excepted), and all use the
same recommendation rule: the tested recipe with the highest Gaussian-process posterior mean of
ln(final height) (the highest observed one before run 3). Recommending the highest single
observation instead rewards lucky runs when run-to-run scatter is large. The score is the
recommended recipe's true (noise-free) final height divided by the best on a 76 x 200 grid. A
second score, the best recipe tested so far (true value), measures exploration alone; it does not
depend on the recommendation rule, which on this sharp-cliffed landscape can recommend worse than
the best recipe tested (the grid shows it).

    python closed_loop.py [--seeds 30] [--runs 30] [--noise-scale 1.0 0.25] [--out out/]

Simulation, not validated: the model is fitted to one paper's data and the run-to-run scatter
is an upper bound (it includes model misfit).
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import subprocess
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
import sklearn
from scipy import optimize
from scipy.stats import norm
from sklearn.exceptions import ConvergenceWarning
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kinetics import global_params, h_stretched  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
T_LO, T_HI, P_LO, P_HI = 750.0, 825.0, 340.0, 2900.0
T_END, DT = 600.0, 15.0
TIMES = np.arange(DT, T_END + 1e-9, DT)
STRATEGIES = ["grid", "random", "bo_end", "bo_insitu", "bo_prior"]


def to_unit(T, P):
    return np.column_stack([(np.asarray(T) - T_LO) / (T_HI - T_LO),
                            (np.log(P) - math.log(P_LO)) / (math.log(P_HI) - math.log(P_LO))])


def from_unit(u):
    u = np.atleast_2d(u)
    return T_LO + u[:, 0] * (T_HI - T_LO), np.exp(math.log(P_LO) + u[:, 1] * (math.log(P_HI) - math.log(P_LO)))


class Instrument:
    """The simulated growth instrument: one call is one growth run."""

    def __init__(self, theta, scatter, noise_scale, sigma_h, rng):
        self.theta, self.rng, self.sigma_h = theta, rng, sigma_h
        sd = np.array([scatter["sd_log_beta"], scatter["sd_log_lam"], scatter["sd_k"]]) * noise_scale
        C = np.array(scatter["corr"])
        self.L = np.linalg.cholesky(C * np.outer(sd, sd) + 1e-12 * np.eye(3))

    def true_final(self, T, P):
        b, l, k = global_params(self.theta, T, P)
        return h_stretched(T_END, b, l, k)

    def run(self, T, P):
        b, l, k = global_params(self.theta, T, P)
        e = self.L @ self.rng.standard_normal(3)
        b, l, k = float(b) * math.exp(e[0]), float(l) * math.exp(e[1]), float(np.clip(k + e[2], 0.25, 2.5))
        h = h_stretched(TIMES, b, l, k) + self.rng.normal(0.0, self.sigma_h, TIMES.size)
        return h


def fit_run(h):
    """Stretched fit of one simulated in-situ curve -> (ln beta, ln lam, k)."""
    p0 = [max(h[1] / TIMES[1], 1e-4), 100.0, 0.8]
    try:
        p, _ = optimize.curve_fit(h_stretched, TIMES, h, p0=p0, bounds=([1e-5, 2.0, 0.25], [5.0, 2e4, 2.5]),
                                  maxfev=4000)
    except (RuntimeError, ValueError):
        p = p0
    return math.log(p[0]), math.log(p[1]), p[2]


def gp():
    k = ConstantKernel(1.0, (1e-3, 1e3)) * Matern([0.3, 0.3], (0.03, 3.0), nu=2.5) + WhiteKernel(0.05, (1e-6, 1.0))
    return GaussianProcessRegressor(k, normalize_y=True, n_restarts_optimizer=1, random_state=0)


def ei(mu, sd, best):
    sd = np.maximum(sd, 1e-9)
    z = (mu - best) / sd
    return (mu - best) * norm.cdf(z) + sd * norm.pdf(z)


def recommend(X, yend):
    """The same rule for every strategy: the tested recipe with the highest GP posterior mean of
    ln(final height); with fewer than 3 runs, the highest observed final height."""
    if len(X) < 3:
        return int(np.argmax(yend))
    U = to_unit(*np.array(X).T)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        g = gp().fit(U, np.log(yend))
    return int(np.argmax(g.predict(U)))


def campaign(strategy, inst, prior_theta, n_runs, n_init, rng, cand_u):
    X, yend, kin = [], [], []
    if strategy == "grid":
        Ts = np.repeat([750.0, 775.0, 800.0, 825.0], 7)
        Ps = np.tile(np.geomspace(P_LO, P_HI, 7), 4)
        order = rng.permutation(len(Ts))
        plan = list(zip(Ts[order], Ps[order]))
    init_u = rng.random((n_init, 2))
    rec_true, best_tested = [], []
    for i in range(n_runs):
        if strategy == "grid":
            if i >= len(plan):
                rec_true.append(rec_true[-1])
                best_tested.append(best_tested[-1])
                continue
            T, P = plan[i]
        elif i < n_init or strategy == "random":
            u = init_u[i] if i < n_init else rng.random(2)
            T, P = (float(v[0]) for v in from_unit(u))
        else:
            U = to_unit(*np.array(X).T)
            best = max(yend)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", ConvergenceWarning)
                if strategy == "bo_end":
                    g = gp().fit(U, np.log(yend))
                    mu, sd = g.predict(cand_u, return_std=True)
                    a = ei(mu, sd, math.log(best))
                else:
                    Tc, Pc = from_unit(cand_u)
                    Kin = np.array(kin)
                    if strategy == "bo_prior":
                        pb, pl, pk = global_params(prior_theta, *np.array(X).T)
                        base_obs = np.column_stack([np.log(pb), np.log(pl), pk])
                        cb, cl, ck = global_params(prior_theta, Tc, Pc)
                        base_c = np.column_stack([np.log(cb), np.log(cl), ck])
                    else:
                        base_obs = np.zeros_like(Kin)
                        base_c = np.zeros((len(cand_u), 3))
                    S = 48
                    samp = np.empty((S, len(cand_u), 3))
                    for j in range(3):
                        g = gp().fit(U, Kin[:, j] - base_obs[:, j])
                        mu, sd = g.predict(cand_u, return_std=True)
                        samp[:, :, j] = base_c[:, j] + mu + sd * rng.standard_normal((S, 1))
                    hpred = h_stretched(T_END, np.exp(samp[:, :, 0]), np.exp(samp[:, :, 1]),
                                        np.clip(samp[:, :, 2], 0.25, 2.5))
                    a = np.maximum(hpred - best, 0.0).mean(axis=0)
            j = int(np.argmax(a + 1e-12 * rng.random(len(a))))
            T, P = (float(v[0]) for v in from_unit(cand_u[j:j + 1]))
        h = inst.run(T, P)
        X.append((T, P))
        yend.append(max(float(np.mean(h[-2:])), 1e-3))
        if strategy in ("bo_insitu", "bo_prior"):
            kin.append(fit_run(h))
        rec_true.append(float(inst.true_final(*X[recommend(X, yend)])))
        best_tested.append(max(best_tested[-1] if best_tested else 0.0, float(inst.true_final(T, P))))
    return np.array(rec_true), np.array(best_tested), X


def _one(args):
    strat, seed, theta, scatter, ns, sigma_h, prior, n_runs, n_init, cand_u = args
    rng = np.random.default_rng(1000 * seed + 7)
    inst = Instrument(theta, scatter, ns, sigma_h, np.random.default_rng(seed))
    rec, best, _ = campaign(strat, inst, prior, n_runs, n_init, rng, cand_u)
    return rec, best


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", type=Path, default=HERE / "out/kinetics.json")
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--runs", type=int, default=30)
    ap.add_argument("--init", type=int, default=4)
    ap.add_argument("--noise-scale", type=float, nargs="+", default=[1.0, 0.25])
    ap.add_argument("--sigma-h", type=float, default=0.05, help="in-situ height noise, um (agent-proposed)")
    ap.add_argument("--target", type=float, default=0.90)
    ap.add_argument("--strategies", nargs="+", default=STRATEGIES)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--tag", default="closed_loop")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--cliff-n", type=float, default=None,
                    help="override the lifetime cliff's sharpness n (fitted value is poorly determined)")
    a = ap.parse_args(argv)
    t0 = time.time()
    m = json.loads(a.model.read_text())["global_model"]
    theta = np.array(m["theta"])
    if a.cliff_n is not None:
        theta[9] = a.cliff_n
    prior = theta.copy()
    prior[0] *= 0.7     # initial growth rate 30 % low
    prior[3] *= 0.7     # catalyst lifetime 30 % low
    prior[7] *= 0.7     # cliff pressure 30 % low
    gu = np.linspace(0, 1, 41)
    cand_u = np.array([(x, y) for x in gu for y in gu])
    fine_T, fine_P = np.meshgrid(np.linspace(T_LO, T_HI, 76), np.geomspace(P_LO, P_HI, 200))
    b, l, k = global_params(theta, fine_T, fine_P)
    H = h_stretched(T_END, b, l, k)
    i_opt = np.unravel_index(np.argmax(H), H.shape)
    h_opt = float(H[i_opt])
    opt = {"T_C": float(fine_T[i_opt]), "P_Pa": float(fine_P[i_opt]), "H_um": h_opt}
    print(f"true optimum on the 76 x 200 grid: {h_opt:.2f} um at {opt['T_C']:.0f} C, {opt['P_Pa']:.0f} Pa")
    grid_T = np.repeat([750.0, 775.0, 800.0, 825.0], 7)
    grid_P = np.tile(np.geomspace(P_LO, P_HI, 7), 4)
    gb, gl, gk = global_params(theta, grid_T, grid_P)
    grid_best = float(np.max(h_stretched(T_END, gb, gl, gk))) / h_opt
    print(f"best recipe on the 4 x 7 grid reaches {grid_best:.0%} of the optimum")
    results = {"question": __doc__.split("\n\n")[1].replace("\n", " "), "optimum": opt,
               "grid_best_fraction": grid_best, "settings": vars(a) | {"model": str(a.model), "out": str(a.out)},
               "cases": {}}
    for ns in a.noise_scale:
        case = {}
        for strat in a.strategies:
            jobs = [(strat, seed, theta, m["scatter"], ns, a.sigma_h, prior, a.runs, a.init, cand_u)
                    for seed in range(a.seeds)]
            with ProcessPoolExecutor(max_workers=a.workers) as ex:
                outs = list(ex.map(_one, jobs))
            C = np.array([o[0] / h_opt for o in outs])          # recommended recipe (GP mean)
            B = np.array([o[1] / h_opt for o in outs])          # best recipe tested so far
            # runs after which the recommendation stays at or above the target to the end of the campaign
            reach = []
            for c in C:
                below = np.nonzero(c < a.target)[0]
                n_ok = 1 if below.size == 0 else int(below[-1]) + 2
                reach.append(n_ok if n_ok <= a.runs else None)
            ok = [r for r in reach if r is not None]
            reach_b = [int(np.argmax(b >= a.target)) + 1 if np.any(b >= a.target) else None for b in B]
            ok_b = [r for r in reach_b if r is not None]
            case[strat] = {
                "median_fraction_by_run": np.median(C, axis=0).round(4).tolist(),
                "q25_fraction_by_run": np.percentile(C, 25, axis=0).round(4).tolist(),
                "q75_fraction_by_run": np.percentile(C, 75, axis=0).round(4).tolist(),
                "runs_to_target": reach,
                "share_reaching_target": len(ok) / len(reach),
                "median_runs_to_target": float(np.median(ok)) if len(ok) >= len(reach) / 2 else None,
                "best_tested_median_fraction_by_run": np.median(B, axis=0).round(4).tolist(),
                "best_tested_runs_to_target": reach_b,
                "best_tested_share_reaching_target": len(ok_b) / len(reach_b),
                "best_tested_median_runs_to_target": float(np.median(ok_b)) if len(ok_b) >= len(reach_b) / 2 else None,
            }
            mr = case[strat]["median_runs_to_target"]
            mb = case[strat]["best_tested_median_runs_to_target"]
            print(f"noise x{ns:g} {strat:<10} best tested reaches {a.target:.0%} in {len(ok_b)}/{len(reach_b)} "
                  f"(median run {mb if mb is not None else '>' + str(a.runs)}); recommendation "
                  f"stays above {a.target:.0%} in {len(ok)}/{len(reach)} campaigns; "
                  f"median runs {mr if mr is not None else '>' + str(a.runs)}; median fraction after "
                  f"{min(10, a.runs)}/{min(20, a.runs)}/{a.runs} runs {np.median(C[:, min(9, a.runs - 1)]):.2f}/"
                  f"{np.median(C[:, min(19, a.runs - 1)]):.2f}/{np.median(C[:, -1]):.2f} "
                  f"({time.time() - t0:.0f} s)", flush=True)
        results["cases"][f"noise_x{ns:g}"] = case
    results["versions"] = {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                           "scikit-learn": sklearn.__version__}
    results["commit"] = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                                       cwd=REPO).stdout.strip()
    results["run_time_s"] = round(time.time() - t0, 1)
    results["validation"] = "simulation, not validated"
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / f"{a.tag}.json").write_text(json.dumps(results, indent=1) + "\n")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = {"grid": "#7f7f7f", "random": "#bcbd22", "bo_end": "#1f77b4", "bo_insitu": "#d62728",
              "bo_prior": "#9467bd"}
    labels = {"grid": "4 x 7 grid, random order", "random": "random recipes",
              "bo_end": "closed loop, final height only", "bo_insitu": "closed loop, in-situ curve",
              "bo_prior": "closed loop, in-situ + wrong physics prior"}
    fig, axs = plt.subplots(1, len(a.noise_scale), figsize=(6.2 * len(a.noise_scale), 4.4), dpi=120, squeeze=False)
    for ax, (cname, case) in zip(axs[0], results["cases"].items()):
        n = np.arange(1, a.runs + 1)
        for strat, d in case.items():
            ax.plot(n, d["median_fraction_by_run"], color=colors[strat], lw=1.8, label=labels[strat])
            ax.fill_between(n, d["q25_fraction_by_run"], d["q75_fraction_by_run"], color=colors[strat], alpha=0.12)
        ax.axhline(a.target, color="0.3", ls=":", lw=0.8)
        ax.set_ylim(0.2, 1.02)
        ax.set_xlabel("growth runs")
        ax.set_ylabel("true final height of recommended recipe / optimum")
        ax.set_title(f"run-to-run scatter x{cname.split('_x')[1]} of the fitted scatter", fontsize=10)
        ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    fig.suptitle(f"Simulation: closed loop vs grid on the fitted growth model (median and IQR of {a.seeds} campaigns)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out / f"{a.tag}.png")
    print(f"wrote {a.out / (a.tag + '.json')} and .png in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
