#!/usr/bin/env python3
"""The lots' ceiling: the tallest forest the ten cleanroom lots can reach on each hidden landscape (issue 84).

For each of the 12 landscapes the twin's campaigns play (child 2's truth seeds 0 to 11; ``TwinTruthLab(seed)``), and
for each film a lot can put under the scored stripe, it searches the noise-free truth for the tallest expected
forest (``truth_height``: the middle stripe at its growth time, the score of ``twin/policy_loop.py``) with Fe and
Al2O3 fixed and the other eight inputs free:

1. 16,384 scrambled Sobol points over the eight free inputs;
2. L-BFGS-B (central-difference gradients, in the unit cube) from the best 16, on ln(H + 1);
3. a Nelder-Mead polish from the best.

A run's three stripes carry Fe x 1/1.5, 1 and 1.5 (the wedge, DEC-201) on one Al2O3, and the common recommender
scores stripes, so a lot of Fe f reaches the films f/1.5, f and 1.5 f (clipped to 0.3 to 6 nm). The ceiling of a
lot is the best of its three; the lots' ceiling is the best lot. Both are given as a fraction of the landscape's
true maximum (``true_max()``: child 2's oracle, ``twin/out/truth/oracle.json``). Two controls: the same search with
the film fixed at the oracle's own best film (``x_star``) must come back to about 1.0, and the nominal film alone
(no wedge) is given too.

    PYTHONHASHSEED=0 python design/substrate/catalyst-module/twin-lots/ceiling.py --seeds 0-11 --workers 3
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
from twin import repro  # noqa: E402

repro.apply()

import numpy as np  # noqa: E402
from scipy import optimize  # noqa: E402
from scipy.stats import qmc  # noqa: E402

import twin.policy_loop as PL  # noqa: E402
from twin import surrogates as S  # noqa: E402
from twin.facility import DEFAULT_LOTS  # noqa: E402

OUT = HERE / "out"
WEDGE = S.VL.WEDGE
LO, HI = S.VL.lows_highs()
FREE = [i for i in range(S.D) if i not in (S.I_FE, S.I_AL)]
N_SOBOL, N_STARTS, H_FD = 2 ** 14, 16, 1e-5


def film_unit(fe, al):
    x = S.from_unit(np.full((1, S.D), 0.5))[0]
    x[S.I_FE], x[S.I_AL] = np.clip(fe, LO[S.I_FE], HI[S.I_FE]), np.clip(al, LO[S.I_AL], HI[S.I_AL])
    u = S.to_unit(x[None])[0]
    return float(u[S.I_FE]), float(u[S.I_AL])


def best_at_film(L, fe, al, seed=0, n_sobol=N_SOBOL, n_starts=N_STARTS):
    """The tallest expected forest (um) with the film fixed at (fe, al) nm and the other eight inputs free."""
    ufe, ual = film_unit(fe, al)

    def full(Z):
        Z = np.atleast_2d(Z)
        U = np.empty((len(Z), S.D))
        U[:, FREE] = np.clip(Z, 0.0, 1.0)
        U[:, S.I_FE], U[:, S.I_AL] = ufe, ual
        return U

    def H(Z):
        return np.asarray(L.truth_height(full(Z)), float)

    def f_and_g(z):
        # ln(H + 1) and its central-difference gradient, one batched truth call (one-sided at the bounds)
        P = np.repeat(z[None], 1 + 2 * len(z), axis=0)
        for i in range(len(z)):
            P[1 + 2 * i, i] = min(z[i] + H_FD, 1.0)
            P[2 + 2 * i, i] = max(z[i] - H_FD, 0.0)
        v = np.log(H(P) + 1.0)
        g = np.array([(v[1 + 2 * i] - v[2 + 2 * i]) / max(P[1 + 2 * i, i] - P[2 + 2 * i, i], 1e-12)
                      for i in range(len(z))])
        return -v[0], -g

    Z = qmc.Sobol(len(FREE), scramble=True, seed=seed).random(n_sobol)
    v = np.concatenate([H(Z[i:i + 8192]) for i in range(0, n_sobol, 8192)])
    order = np.argsort(-v, kind="stable")
    best_z, best_v = Z[order[0]].copy(), float(v[order[0]])
    nfev = n_sobol
    for j in order[:n_starts]:
        r = optimize.minimize(f_and_g, Z[j], jac=True, method="L-BFGS-B", bounds=[(0.0, 1.0)] * len(FREE),
                              options=dict(maxiter=300))
        nfev += r.nfev * (1 + 2 * len(FREE))
        hv = float(H(r.x)[0])
        if hv > best_v:
            best_z, best_v = np.clip(r.x, 0, 1), hv
    r = optimize.minimize(lambda z: -float(np.log(H(np.clip(z, 0, 1))[0] + 1.0)), best_z, method="Nelder-Mead",
                          options=dict(maxiter=1500, xatol=1e-7, fatol=1e-10))
    nfev += r.nfev
    hv = float(H(np.clip(r.x, 0, 1))[0])
    if hv > best_v:
        best_z, best_v = np.clip(r.x, 0, 1), hv
    x = S.from_unit(full(best_z))[0]
    return dict(H=best_v, x={n: float(val) for n, val in zip(S.NAMES, x)}, sobol_best=float(v[order[0]]),
                nfev=int(nfev))


def landscape(seed, n_sobol=N_SOBOL, n_starts=N_STARTS):
    """Every lot's ceiling on landscape ``seed`` (TwinTruthLab(seed): truth seed seed mod 16)."""
    t0 = time.time()
    L = PL.TwinTruthLab(seed)
    Hmax = L.true_max()
    oracle = json.loads((ROOT / "twin" / "out" / "truth" / "oracle.json").read_text())["seeds"][str(L.truth_seed)]["H"]
    xs = oracle["x_star"]
    films = {}

    def film(fe, al):
        key = (round(float(np.clip(fe, LO[S.I_FE], HI[S.I_FE])), 6), round(float(al), 6))
        if key not in films:
            films[key] = best_at_film(L, key[0], key[1], seed=1000 + seed, n_sobol=n_sobol, n_starts=n_starts)
        return films[key]

    lots = []
    for fe, al in DEFAULT_LOTS:
        per = [dict(stripe=s, Fe=float(np.clip(fe * WEDGE ** s, LO[S.I_FE], HI[S.I_FE])), AlOx=al,
                    frac=film(fe * WEDGE ** s, al)["H"] / Hmax) for s in (-1, 0, 1)]
        b = max(per, key=lambda d: d["frac"])
        lots.append(dict(Fe=fe, AlOx=al, nominal_frac=per[1]["frac"], ceiling_frac=b["frac"],
                         best_stripe_Fe=b["Fe"], stripes=per))
    ctrl = best_at_film(L, xs["Fe"], xs["AlOx"], seed=1000 + seed, n_sobol=n_sobol, n_starts=n_starts)
    best = max(lots, key=lambda d: d["ceiling_frac"])
    best_nom = max(lots, key=lambda d: d["nominal_frac"])
    bf = film(best["best_stripe_Fe"], best["AlOx"])
    return dict(seed=seed, truth_seed=L.truth_seed, H_max_um=Hmax, x_star_Fe=xs["Fe"], x_star_AlOx=xs["AlOx"],
                ceiling_frac=best["ceiling_frac"], ceiling_lot=[best["Fe"], best["AlOx"]],
                ceiling_film=[best["best_stripe_Fe"], best["AlOx"]], ceiling_x=bf["x"],
                nominal_ceiling_frac=best_nom["nominal_frac"], nominal_ceiling_lot=[best_nom["Fe"], best_nom["AlOx"]],
                control_x_star_frac=ctrl["H"] / Hmax, lots=lots,
                films={f"{k[0]}/{k[1]}": dict(frac=v["H"] / Hmax, H=v["H"], sobol_best_frac=v["sobol_best"] / Hmax,
                                              nfev=v["nfev"]) for k, v in films.items()},
                seconds=round(time.time() - t0, 1))


def _one(args):
    import warnings
    warnings.filterwarnings("ignore")
    return landscape(*args)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seeds", default="0-11")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--sobol", type=int, default=N_SOBOL)
    ap.add_argument("--starts", type=int, default=N_STARTS)
    ap.add_argument("--out", default=str(OUT / "ceiling.json"))
    a = ap.parse_args()
    from concurrent.futures import ProcessPoolExecutor
    seeds = PL.parse_range(a.seeds)
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(_one, [(s, a.sobol, a.starts) for s in seeds]))
    for r in res:
        print(f"seed {r['seed']}: lots ceiling {r['ceiling_frac']:.3f} (lot {r['ceiling_lot']}, stripe film "
              f"{r['ceiling_film']}), nominal {r['nominal_ceiling_frac']:.3f}, control {r['control_x_star_frac']:.4f},"
              f" {r['seconds']} s", flush=True)
    c = np.array([r["ceiling_frac"] for r in res])
    cn = np.array([r["nominal_ceiling_frac"] for r in res])
    ctrl = np.array([r["control_x_star_frac"] for r in res])
    out = dict(
        note="The best true expected height (middle stripe at its growth time) the ten default cleanroom lots can "
             "reach, Fe and Al2O3 fixed and the other eight inputs free, as a fraction of each landscape's true "
             "maximum (child 2's oracle). ceiling_frac includes the wedge's outer stripes (Fe x 1/1.5 and 1.5), which "
             "the recommender scores; nominal_ceiling_frac is the lot's own Fe only. control_x_star_frac is the same "
             "search at the oracle's best film (should be about 1).",
        method=f"{a.sobol} scrambled Sobol points over the 8 free inputs, L-BFGS-B on ln(H + 1) from the best {a.starts} "
               f"(central differences, h = {H_FD}), Nelder-Mead polish from the best",
        lots=[list(map(float, l)) for l in DEFAULT_LOTS], wedge=WEDGE,
        summary=dict(ceiling_median=float(np.median(c)), ceiling_min=float(c.min()), ceiling_max=float(c.max()),
                     nominal_median=float(np.median(cn)), nominal_min=float(cn.min()), nominal_max=float(cn.max()),
                     control_median=float(np.median(ctrl)), control_min=float(ctrl.min()),
                     control_max=float(ctrl.max()), n_landscapes=len(res)),
        landscapes=res, seconds=round(time.time() - t0, 1),
        versions=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=__import__("scipy").__version__,
                      pin=repro.STATE["pin"]),
        code=PL.code_version())
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(out["summary"], indent=1))
