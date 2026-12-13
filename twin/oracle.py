"""What the truth says, with no lab in the way: the true optima the campaigns are scored against.

    python -m twin.oracle                 # 16 truth seeds -> twin/out/truth/oracle.json
    python -m twin.oracle --seeds 2       # quicker

The CNT counterpart of byu-vcl's ``vertical-lab/twin/oracle.py``. For each truth seed (the seed moves the hidden
random fields, so the optimum moves a little) and each objective it runs a dense search of the noise-free truth
(``Truth.expected_batch``, the middle stripe at its growth time, the coupon map included, reactor seasoned):

1. 65,536 scrambled Sobol points in the 10-D recipe box (``truth_growth.DIMS``);
2. L-BFGS-B from the best 32 of them, in the unit cube;
3. a final polish from the best (Nelder-Mead).

Objectives:

* ``H``: forest height at the recipe's own growth time (um). The campaign run's first objective (PR 70,
  ``simulation/campaign/out/truth_max.json``).
* ``perf``: a stated performance target, until Rob picks one (``truth.perf_score``): a tall forest that is stiff and
  recovers, the geometric mean of three desirabilities, height from 20 to 1000 um (log), axial modulus from the
  flat punch from 1 to 100 MPa (log) and recovery after 30 % strain from 0.3 to 0.9. 0 = useless, 1 = all three
  at their goals.

It also writes the thresholds for the time-to-within-1, 2 and 5 % metric, the share of the box that grows a forest,
quantiles, the values at the reference recipes (BYU's baseline, Oliver 2013's standard), and how well models without
the hidden effects rank recipes (``screens``). The campaigns read
``twin/out/truth/oracle.json``; a policy never does (the hidden-truth check in ``twin/tests/test_truth.py``).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy import optimize
from scipy.stats import qmc

from twin import truth as T
from twin import truth_growth as G

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "truth" / "oracle.json"
N_SOBOL, N_STARTS = 2 ** 16, 32


perf_score = T.perf_score
OBJECTIVES = dict(H=lambda e: e["H"], perf=lambda e: e["perf"])   # keys of Truth.expected()


def evaluate(truth, U, objective):
    e = truth.expected_batch(G.from_unit(np.clip(U, 0.0, 1.0)))
    return OBJECTIVES[objective](e), e


def search(truth, objective, seed=0, n_sobol=N_SOBOL, n_starts=N_STARTS):
    t0 = time.time()
    U = qmc.Sobol(G.D, scramble=True, seed=seed).random(n_sobol)
    vals = np.concatenate([evaluate(truth, U[i:i + 8192], objective)[0] for i in range(0, n_sobol, 8192)])
    order = np.argsort(-vals)
    f = lambda u: -float(evaluate(truth, u[None, :], objective)[0][0])
    best_u, best_v = U[order[0]].copy(), float(vals[order[0]])
    for j in order[:n_starts]:
        r = optimize.minimize(f, U[j], method="L-BFGS-B", bounds=[(0.0, 1.0)] * G.D,
                              options=dict(maxiter=300, eps=1e-6))
        if -r.fun > best_v:
            best_u, best_v = np.clip(r.x, 0, 1), -float(r.fun)
    r = optimize.minimize(lambda u: f(np.clip(u, 0, 1)), best_u, method="Nelder-Mead",
                          options=dict(maxiter=4000, xatol=1e-7, fatol=1e-10))
    if -r.fun > best_v:
        best_u, best_v = np.clip(r.x, 0, 1), -float(r.fun)
    _, e = evaluate(truth, best_u[None, :], objective)
    x = G.from_unit(best_u[None, :])[0]
    q = np.quantile(vals, [0.05, 0.5, 0.9, 0.99, 0.999])
    return dict(
        max=best_v, u_star=[float(v) for v in best_u], x_star={n: float(v) for n, v in zip(G.NAMES, x)},
        at_star={k: float(np.asarray(v)[0]) for k, v in e.items()},
        within={f"{p}pct": best_v * (1 - p / 100.0) for p in (1, 2, 5)},
        sobol=dict(n=int(n_sobol), best=float(vals.max()), quantiles_5_50_90_99_999=[float(v) for v in q],
                   frac_within_5pct=float(np.mean(vals >= 0.95 * best_v)),
                   frac_within_1pct=float(np.mean(vals >= 0.99 * best_v))),
        on_bounds=[G.NAMES[i] for i in range(G.D) if best_u[i] < 1e-4 or best_u[i] > 1 - 1e-4],
        seconds=round(time.time() - t0, 1))


def references(truth):
    from twin.calibrate_truth import oliver2013_recipe
    byu = G.byu_baseline()[0].copy()
    byu10 = byu.copy()
    byu10[G.I_TG] = 10.0
    out = {}
    for name, x in [("byu_baseline_5min", byu), ("byu_baseline_10min", byu10), ("oliver2013_standard", oliver2013_recipe())]:
        e = truth.expected(x)
        out[name] = dict(x={n: float(v) for n, v in zip(G.NAMES, x)}, H=float(e["H"]), rho=float(e["rho"]),
                         E=float(e["E"]), R=float(e["R"]), perf=float(e["perf"]))
    return out


def screens(truth, n=4096, seed=7):
    """How well models without the hidden effects rank recipes against the truth (byu-vcl's oracle reports the same
    for its cheap screens): Spearman rank correlation of height over n Sobol recipes, overall and among recipes
    that grow a testable forest. 'prior' is the kinetic model at the expert's starting constants (what child 4's
    tiered screen stands on); 'calibrated' is the literature fit with the seed's field, seasoning and coupon map
    removed."""
    from scipy.stats import spearmanr
    X = G.from_unit(qmc.Sobol(G.D, scramble=True, seed=seed).random(n))
    H = truth.expected_batch(X)["H"]
    no_hidden = dict(field_lv=0.0, field_lt=0.0, field_ln=0.0)
    out = dict(n=int(n), forest_frac=float(np.mean(H >= T.MIN_INDENT_UM)))
    for name, params in (("prior", G.load_params(Path("/nonexistent"))), ("calibrated", None)):
        gm = G.GrowthTruth(0, params=params, hidden=no_hidden, coupon_map=None)
        Hm = G.height(gm.state(X), X[:, G.I_TG])
        ok = H >= T.MIN_INDENT_UM
        top = H >= np.quantile(H, 0.9)
        out[name] = dict(spearman_all=float(spearmanr(Hm, H).correlation),
                         spearman_forests=float(spearmanr(Hm[ok], H[ok]).correlation),
                         top10pct_recall=float(np.mean(Hm[top] >= np.quantile(Hm, 0.9))))
    return out


def add_screens(path=OUT, seed=0):
    """Add the screen check to an existing oracle file without redoing the search."""
    d = load(path)
    d["screens_seed%d" % seed] = screens(T.Truth(seed=seed))
    Path(path).write_text(json.dumps(d, indent=1))
    return d["screens_seed%d" % seed]


def main(seeds=16, n_sobol=N_SOBOL, n_starts=N_STARTS, out=OUT, verbose=True):
    t0 = time.time()
    res = dict(note="True optima of the CNT twin's truth (twin/oracle.py): noise-free, middle stripe, coupon map "
                    "included, reactor seasoned. A model of the literature, not of this instrument.",
               objectives=dict(H="forest height at the recipe's growth time, um",
                               perf="geometric mean of height 20-1000 um (log), axial modulus 1-100 MPa (log) "
                                    "and recovery after 30 % strain 0.3-0.9 (stated target; Rob to pick)"),
               dims=[dict(name=d[0], unit=d[2], low=d[3], high=d[4], scale=d[5]) for d in G.DIMS],
               method=f"{n_sobol} scrambled Sobol points, L-BFGS-B from the best {n_starts}, Nelder-Mead polish",
               seeds={})
    for s in range(seeds):
        tr = T.Truth(seed=s)
        res["seeds"][str(s)] = {obj: search(tr, obj, seed=1000 + s, n_sobol=n_sobol, n_starts=n_starts)
                                for obj in OBJECTIVES}
        if s == 0:
            res["references_seed0"] = references(tr)
            res["screens_seed0"] = screens(tr)
        if verbose:
            r = res["seeds"][str(s)]
            print(f"seed {s}: H_max {r['H']['max']:.1f} um ({r['H']['seconds']} s), perf {r['perf']['max']:.3f} "
                  f"({r['perf']['seconds']} s); H on bounds {r['H']['on_bounds']}", flush=True)
    Hs = np.array([v["H"]["max"] for v in res["seeds"].values()])
    Ps = np.array([v["perf"]["max"] for v in res["seeds"].values()])
    res["summary"] = dict(H_max_mean=float(Hs.mean()), H_max_sd=float(Hs.std()), H_max_min=float(Hs.min()),
                          H_max_max=float(Hs.max()), perf_max_mean=float(Ps.mean()), perf_max_sd=float(Ps.std()),
                          n_seeds=int(seeds))
    res["versions"] = dict(python=sys.version.split()[0], numpy=np.__version__,
                           scipy=__import__("scipy").__version__)
    res["seconds"] = round(time.time() - t0, 1)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    return res


def load(path=OUT) -> dict:
    """The oracle file, for campaigns and scoring (never for policies)."""
    return json.loads(Path(path).read_text())


def true_max(seed=0, objective="H", path=OUT) -> float:
    return float(load(path)["seeds"][str(seed)][objective]["max"])


def campaign_true_max(seed=0, path=OUT) -> dict:
    """The height optimum in the keys of the campaign run's ``simulation/campaign/campaign.true_max()`` (which children
    5 and 6 read today), so switching to this truth is a one-line change."""
    r = load(path)["seeds"][str(seed)]["H"]
    return dict(H_max_um=float(r["max"]), u_star=r["u_star"], x_star=r["x_star"],
                sobol_65536_best_um=float(r["sobol"]["best"]), seed=int(seed), method=load(path)["method"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=16)
    ap.add_argument("--sobol", type=int, default=N_SOBOL)
    ap.add_argument("--starts", type=int, default=N_STARTS)
    ap.add_argument("--screens-only", action="store_true", help="add the screen check to the existing file")
    a = ap.parse_args()
    if a.screens_only:
        print(add_screens())
    else:
        main(a.seeds, a.sobol, a.starts)
