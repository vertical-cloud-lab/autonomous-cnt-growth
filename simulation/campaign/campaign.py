#!/usr/bin/env python3
"""One closed-loop campaign on the virtual lab: a policy, a seed, a horizon in runs.

    python campaign.py --policy qnipv --seed 0 --runs 29270 --out out/runs/qnipv_s0.json

Every random number comes from the seed: the lab's noise (numpy Generator 10000 + seed), the policy's
choices (numpy Generator seed), the Sobol designs (scrambled with seed), torch (manual_seed(seed) before
every BoTorch hyperparameter fit, which also seeds its random restarts) and the inducing points
(Generator seed + 9173). The JSON records all of them, the package versions and the run time.

Recorded at each checkpoint (runs): the model's error on a fixed held-out set of 2,048 recipes
(noise-free truth; RMSE of ln(H + 1 um), over all recipes and over those that grow a forest taller than
50 um), its 90 % interval coverage, the recommended recipe's true height against the true maximum,
the cell time used, and what the dataset holds. At every decision: the recommendation's true height
(for time to within 1, 2 and 5 % of the maximum).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import platform
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
import torch
from scipy.stats import qmc

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine as E  # noqa: E402
import virtual_lab as V  # noqa: E402

torch.set_num_threads(1)
H_MAX_UM = None
YEAR_RUNS = 5854   # operations model, tested forests a year (proposed case)
CHECKPOINTS = [25, 50, 100, 200, 400, 800, 1600, 3200, YEAR_RUNS, 2 * YEAR_RUNS, 5 * YEAR_RUNS,
               10 * YEAR_RUNS]


def true_max(cache=HERE / "out" / "truth_max.json"):
    """The true maximum terminal height over the domain (multi-start L-BFGS-B on the noise-free truth)."""
    if cache.exists():
        return json.loads(cache.read_text())
    from scipy.optimize import minimize
    tr = V.Truth()
    f = lambda u: -tr.targets(V.from_unit(np.clip(u, 0, 1)[None]))["logH"][0]
    U = qmc.Sobol(V.D, scramble=True, seed=1).random(2 ** 16)
    vals = tr.targets(V.from_unit(U))["logH"]
    best = None
    for i in np.argsort(-vals)[:64]:
        r = minimize(f, U[i], method="L-BFGS-B", bounds=[(0, 1)] * V.D)
        if best is None or r.fun < best.fun:
            best = r
    x = V.from_unit(best.x[None])[0]
    out = dict(H_max_um=float(math.exp(-best.fun) - 1.0), u_star=[float(z) for z in best.x],
               x_star={n: float(v) for n, v in zip(V.NAMES, x)},
               sobol_65536_best_um=float(math.exp(vals.max()) - 1.0),
               method="multi-start L-BFGS-B from the 64 best of 65,536 Sobol points")
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(out, indent=1))
    return out


def test_set(n=2048, seed=777):
    U = qmc.Sobol(V.D, scramble=True, seed=seed).random(n)
    t = V.Truth().targets(V.from_unit(U))
    return U, t


def evaluate(model, Ut, tt, forest):
    mu, var = model.gp.predict(torch.as_tensor(Ut))
    var = var + 0.0
    mu, sd = mu.numpy(), np.sqrt(var.numpy())
    err = mu - tt["logH"]
    z = err / sd
    out = dict(
        rmse_logH=float(np.sqrt(np.mean(err ** 2))),
        rmse_logH_forest=float(np.sqrt(np.mean(err[forest] ** 2))),
        cover90=float(np.mean(np.abs(z) < 1.645)),
        cover90_forest=float(np.mean(np.abs(z[forest]) < 1.645)),
        mean_z2=float(np.mean(z ** 2)),
    )
    out["rel_err_forest_pct"] = 100.0 * (math.exp(out["rmse_logH_forest"]) - 1.0)
    out["rel_err_pct"] = 100.0 * (math.exp(out["rmse_logH"]) - 1.0)
    return out


def recommend(model, ds, truth, Hmax):
    """The tested stripe recipe with the highest posterior mean of ln(H + 1); its true height / max."""
    Ue = ds.get("Uend")
    if len(Ue) == 0:
        return 0.0, None
    mu = model.mean_end()
    j = int(torch.argmax(mu))
    H = float(truth.targets(V.from_unit(Ue[j][None]))["H"][0])
    return H / Hmax, float(mu[j])


def prop_model_error(ds, which, Ut, tt_key, tt, forest, seed):
    """Fit a sparse GP to the indentation (or weighing) data and score it on the forest recipes."""
    U, y = ds.arrays(which)
    if len(y) < 10:
        return None
    m = E.Model(seed + 55, m=192)
    m.update(U, y)
    mu, _ = m.gp.predict(torch.as_tensor(Ut[forest]))
    err = mu.numpy() - tt[tt_key][forest]
    return float(np.sqrt(np.mean(err ** 2)))


def run(policy, seed, n_total, out, checkpoints=CHECKPOINTS, verbose=False, save_data=False, search=None):
    """``search``: "optimize" (each pick optimized over the continuous recipe space, the default since issue 72's
    fix of 2026-12-25) or "list" (the old fixed candidate list, as every row before then was made)."""
    search = E.SEARCH if search is None else search
    if search not in E.SEARCHES:
        raise ValueError(f"unknown search {search!r}")
    dlog = E.DecisionLog(f"c70_{policy}{'' if search == E.SEARCH else '~' + search}_s{seed}")
    t_start = time.time()
    rng = np.random.default_rng(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    truth = V.Truth()
    tm = true_max()
    Hmax = tm["H_max_um"]
    lab = V.Lab(seed=10_000 + seed)
    Ut, tt = test_set()
    forest = tt["H"] > 50.0
    Uref = qmc.Sobol(V.D, scramble=True, seed=4242 + seed).random(1024)
    sob = qmc.Sobol(V.D, scramble=True, seed=seed)
    init = qmc.Sobol(V.D, scramble=True, seed=99_000 + seed).random(8)[:7]   # same first batch for every policy
    grid = E.grid_order(np.random.default_rng(seed + 31))
    ds = E.Dataset()
    model = E.Model(seed)
    cps = [c for c in checkpoints if c <= n_total]
    rec_curve = []
    records = []
    acq_s = 0.0
    while ds.n_runs < n_total:
        B, rep = E.schedule(ds.n_runs)
        B = min(B, n_total - ds.n_runs)
        Bd = max(1, B // rep)
        t0 = time.time()
        if ds.n_runs == 0 and policy not in ("sobol", "grid"):
            Ub = init[:Bd]
        elif policy == "sobol":
            Ub = sob.random(Bd)
        elif policy == "grid":
            Ub = np.array([next(grid) for _ in range(Bd)])
        else:
            kind = policy
            if policy == "hybrid":
                kind = "qnipv" if ds.n_runs < E.HYBRID_SWITCH_RUNS else "ei"
            Ucand = qmc.Sobol(V.D, scramble=True, seed=int(rng.integers(1 << 30))).random(E.n_candidates(Bd))
            best = None
            if kind in ("ucb", "ei"):
                mu = model.mean_end()
                order = torch.argsort(mu, descending=True)[:10].numpy()
                best = float(mu[order[0]])
                runs_of_best = np.repeat(ds.get("runs"), V.N_STRIPES, axis=0)[order]
                Ucand = np.vstack([Ucand, E.local_candidates(runs_of_best, E.N_LOCAL, rng)])
            cost = None
            if kind == "qnipv_cost":
                cost = V.cycle_min(V.from_unit(Ucand)[:, V.I_TG])
            Ub, _ = E.pick_batch(model.gp, Ucand, Bd, kind, search=search, Uref=Uref, cost=cost, best=best,
                                 log=dlog, meta=dict(policy=policy, seed=seed, n_runs=ds.n_runs,
                                                     n_obs=int(len(ds.get("yH")))))
        Ub = np.repeat(Ub, rep, axis=0)[:B]
        acq_s += time.time() - t0
        recs = lab.run(V.from_unit(Ub))
        ds.add(Ub, recs)
        model.update(*ds.arrays("H"), Uend=ds.get("Uend"))
        frac, _ = recommend(model, ds, truth, Hmax)
        rec_curve.append((ds.n_runs, round(ds.cell_min, 1), round(frac, 5)))
        while cps and ds.n_runs >= cps[0]:
            c = cps.pop(0)
            r = dict(n_runs=ds.n_runs, n_obs_H=int(len(ds.get("yH"))), n_indent=ds.n_indent,
                     n_fault=ds.n_fault, cell_min=ds.cell_min,
                     years_5854=float(V.years_from_minutes(ds.cell_min)), rec_frac=frac)
            r.update(evaluate(model, Ut, tt, forest))
            yr = ds.get("yH")
            r["share_runs_forest"] = float(np.mean(np.exp(ds.get("yH")[3::4]) - 1 > 50)) if len(yr) else 0.0
            runs = V.from_unit(ds.get("runs"))
            r["runs_T_q10_50_90"] = [float(q) for q in np.percentile(runs[:, 0], [10, 50, 90])]
            r["runs_tg_mean_min"] = float(runs[:, V.I_TG].mean())
            if c >= 200:
                r["rmse_logE_forest"] = prop_model_error(ds, "E", Ut, "logE", tt, forest, seed)
                r["rmse_logrho_forest"] = prop_model_error(ds, "rho", Ut, "logrho", tt, forest, seed)
            records.append(r)
            if verbose:
                print(policy, seed, c, f"{time.time() - t_start:.0f}s",
                      {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()
                       if k in ("rmse_logH", "rel_err_forest_pct", "cover90", "rec_frac", "years_5854")},
                      flush=True)
    import botorch
    result = dict(
        policy=policy, seed=seed, n_runs=ds.n_runs, H_max_um=Hmax,
        seeds=dict(lab_noise=10_000 + seed, policy=seed, sobol_scramble=seed, init_sobol=99_000 + seed,
                   reference_set=4242 + seed, torch=seed, botorch_fit="torch.manual_seed(seed + n_obs) before each fit",
                   inducing=seed + 9173, grid=seed + 31, test_set=777),
        settings=dict(M_IND=E.M_IND, N_FIT=E.N_FIT, N_CAND=E.N_CAND, N_LOCAL=E.N_LOCAL, BETA_SQRT=E.BETA_SQRT,
                      HYBRID_SWITCH_RUNS=E.HYBRID_SWITCH_RUNS,
                      schedule="7 runs a decision to 560, 16 to 2,000, 112 to 11,708 (2 years), then 224 (56 designs x 4)",
                      candidates="512 Sobol when a decision has under 50 runs, else 1,024; plus 256 local (ucb, ei, hybrid)",
                      wedge=V.WEDGE, stripes=V.N_STRIPES,
                      # rows of the old list search keep the settings they always had (the row hash replays)
                      **({} if search == "list" else dict(search=search, search_cfg=E.acqopt().SEARCH_DEFAULTS))),
        checkpoints=records, rec_curve=rec_curve,
        timing=dict(total_s=time.time() - t_start, acquisition_s=acq_s, hyperfit_s=model.fit_s),
        versions=dict(python=platform.python_version(), numpy=np.__version__, torch=torch.__version__,
                      botorch=botorch.__version__),
    )
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result))
    if save_data:
        np.savez_compressed(out.with_suffix(".npz"), runs=ds.get("runs").astype(np.float32),
                            UH=ds.get("UH").astype(np.float32), yH=ds.get("yH").astype(np.float32),
                            UE=ds.get("UE").astype(np.float32), yE=ds.get("yE").astype(np.float32),
                            yR=ds.get("yR").astype(np.float32), Urho=ds.get("Urho").astype(np.float32),
                            yrho=ds.get("yrho").astype(np.float32))
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", required=True, choices=E.POLICIES)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--runs", type=int, default=10 * YEAR_RUNS)
    ap.add_argument("--out", required=True)
    ap.add_argument("--search", default=E.SEARCH, choices=E.SEARCHES,
                    help="optimize each pick (default) or the old fixed candidate list")
    ap.add_argument("--save-data", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    run(a.policy, a.seed, a.runs, a.out, verbose=a.verbose, save_data=a.save_data, search=a.search)
