"""The tallest forest a hot-wall tube furnace can grow on child 2's truth (``twin/truth.py``), for each truth seed.

The stand-in comparison's furnace-ceiling finding (``furnace_ceiling.py``, on the campaign run's virtual lab) is that
the tallest forest needs water control but neither He nor a separate preheat, so a furnace with a bubbler can reach
it. This checks the same question on child 2's truth, with child 2's own search (``twin/oracle.py``: 65,536
scrambled Sobol points, L-BFGS-B from the best 32, a Nelder-Mead polish) over the inputs a furnace can set.

A furnace has no He line (f_He = 0; one case adds one, to separate He from the preheat). Its gas is heated on the way
in; the stand-ins read that as a preheat at the
substrate temperature (T_p = T_s), while child 2's ``byu_baseline`` writes BYU's hot-wall recipe with the preheat off
(T_p = 25 C). Both readings are run. Water is either what the lines carry (10 ppm, as in ``byu_baseline``) or set by
a bubbler (free).

    TWIN_TRUTH_ROOT=<checkout of claude/twin-truth> python twin/report/furnace_ceiling_twin.py --seeds 16
    # -> twin/report/out/twin_truth/furnace_ceilings.json and .md
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import optimize
from scipy.stats import qmc

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "twin_truth"
ROOT = Path(os.environ.get("TWIN_TRUTH_ROOT", HERE.parents[1]))
sys.path.insert(0, str(ROOT))
from twin import truth as T  # noqa: E402
from twin import truth_growth as G  # noqa: E402

N_SOBOL, N_STARTS = 2 ** 16, 32          # child 2's oracle budget
CASES = {
    "full box (the cell)": dict(fixed={}, tied={}),
    "furnace with an He line, water set by a bubbler, gas at the substrate temperature": dict(fixed={},
                                                                                             tied={"T_p": "T_s"}),
    "furnace, water set by a bubbler, gas at the substrate temperature": dict(fixed={"f_He": 0.0}, tied={"T_p": "T_s"}),
    "furnace, water not set (10 ppm), gas at the substrate temperature": dict(fixed={"f_He": 0.0, "water": 10.0},
                                                                              tied={"T_p": "T_s"}),
    "furnace, water set by a bubbler, preheat off": dict(fixed={"f_He": 0.0, "T_p": 25.0}, tied={}),
    "furnace, water not set (10 ppm), preheat off": dict(fixed={"f_He": 0.0, "water": 10.0, "T_p": 25.0}, tied={}),
}


def _recipes(Uf, free, fixed, tied):
    """Physical recipes from unit-cube values of the free inputs, with the fixed and tied inputs filled in."""
    U = np.full((len(Uf), G.D), 0.5)
    U[:, free] = np.clip(Uf, 0.0, 1.0)
    X = G.from_unit(U)
    for name, v in fixed.items():
        X[:, G.NAMES.index(name)] = v
    for name, src in tied.items():
        X[:, G.NAMES.index(name)] = X[:, G.NAMES.index(src)]
    return X


def search(seed: int, case: str) -> dict:
    fixed, tied = CASES[case]["fixed"], CASES[case]["tied"]
    free = [i for i, n in enumerate(G.NAMES) if n not in fixed and n not in tied]
    truth = T.Truth(seed=seed)
    H = lambda Uf: truth.expected_batch(_recipes(Uf, free, fixed, tied))["H"]
    t0 = time.time()
    U = qmc.Sobol(len(free), scramble=True, seed=seed).random(N_SOBOL)
    vals = np.concatenate([H(U[i:i + 8192]) for i in range(0, N_SOBOL, 8192)])
    order = np.argsort(-vals)
    f = lambda u: -float(H(u[None, :])[0])
    best_u, best_v = U[order[0]].copy(), float(vals[order[0]])
    for j in order[:N_STARTS]:
        r = optimize.minimize(f, U[j], method="L-BFGS-B", bounds=[(0.0, 1.0)] * len(free),
                              options=dict(maxiter=300, eps=1e-6))
        if -r.fun > best_v:
            best_u, best_v = np.clip(r.x, 0, 1), -float(r.fun)
    r = optimize.minimize(lambda u: f(np.clip(u, 0, 1)), best_u, method="Nelder-Mead",
                          options=dict(maxiter=4000, xatol=1e-7, fatol=1e-10))
    if -r.fun > best_v:
        best_u, best_v = np.clip(r.x, 0, 1), -float(r.fun)
    x = _recipes(best_u[None, :], free, fixed, tied)[0]
    return dict(seed=seed, case=case, H_max_um=best_v, x_star={n: float(v) for n, v in zip(G.NAMES, x)},
                seconds=round(time.time() - t0, 1))


def _commit(path: Path) -> str:
    r = subprocess.run(["git", "-C", str(path), "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "unknown"


def main(seeds=16, procs=4):
    jobs = [(s, c) for s in range(seeds) for c in CASES]
    with ProcessPoolExecutor(procs) as ex:
        res = list(ex.map(search, *zip(*jobs)))
    oracle = json.loads((ROOT / "twin" / "out" / "truth" / "oracle.json").read_text())
    by = {c: [r for r in res if r["case"] == c] for c in CASES}
    full = {r["seed"]: r["H_max_um"] for r in by["full box (the cell)"]}
    summ = {}
    for c, rs in by.items():
        frac = np.array([r["H_max_um"] / full[r["seed"]] for r in rs])
        summ[c] = dict(H_max_um_median=float(np.median([r["H_max_um"] for r in rs])),
                       share_of_full_median=float(np.median(frac)), share_of_full_min=float(frac.min()),
                       share_of_full_max=float(frac.max()), seeds_within_5pct=int(np.sum(frac >= 0.95)))
    out = dict(truth=f"child 2's twin/truth.py (claude/twin-truth {_commit(ROOT)}), Truth.expected_batch, noise-free",
               method=f"child 2's oracle search over the free inputs: {N_SOBOL} Sobol points, L-BFGS-B from the best "
                      f"{N_STARTS}, Nelder-Mead polish; fixed and tied inputs as in CASES",
               cases={c: dict(CASES[c]) for c in CASES}, summary=summ,
               oracle_check={str(s): dict(oracle=oracle["seeds"][str(s)]["H"]["max"], here=full[s]) for s in full},
               rows=res, code_commit=_commit(HERE))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "furnace_ceilings.json").write_text(json.dumps(out, indent=1))
    L = ["# Furnace ceilings on child 2's truth", "",
         f"Made by `python twin/report/furnace_ceiling_twin.py` on {out['truth']}; {seeds} truth seeds. Share: each "
         "seed's furnace maximum over its full-box maximum.", "",
         "| Case | Median maximum (um) | Share of the full box's maximum (median, range) | Seeds within 5 % |",
         "|---|---|---|---|"]
    for c, v in summ.items():
        L.append(f"| {c} | {v['H_max_um_median']:,.0f} | {100 * v['share_of_full_median']:.0f} % "
                 f"({100 * v['share_of_full_min']:.0f} to {100 * v['share_of_full_max']:.0f}) | "
                 f"{v['seeds_within_5pct']} of {len(by[c])} |")
    (OUT / "furnace_ceilings.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seeds", type=int, default=16)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    main(a.seeds, a.procs)
