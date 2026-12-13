#!/usr/bin/env python3
"""How long one decision of each arm takes as the dataset grows (twin child 4, issue 72), for child 5's ORC sizing.

    python twin/policy_cost.py --arms qlognei,qnipv --n 140,500,1000,2000 --out twin/out/policies/decision_cost.json

A history of n runs (scrambled Sobol recipes, every stripe indented, grown in the campaign run's virtual lab with
seed 0) is handed to a fresh policy, which proposes one batch of 7 (the first call: every fit from scratch). Then 7
more runs land and it proposes again (a later call: the incremental path, where hyperparameters are refit only when
the readings have grown 20 %). One process, one torch thread; seconds on whatever core runs it, so state the machine.
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
import time
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
warnings.filterwarnings("ignore")

from twin import policies as P  # noqa: E402
from twin import policy_loop as L  # noqa: E402
from twin import surrogates as S  # noqa: E402


def history(n, seed=0):
    from scipy.stats import qmc
    lab = L.LABS["virtual"](seed)
    U = qmc.Sobol(S.D, scramble=True, seed=1234 + seed).random(n + 7)
    X = S.from_unit(U)
    hist = []
    for i in range(0, len(U), 64):
        recs = lab.run(X[i:i + 64], indent=np.ones((len(X[i:i + 64]), S.N_STRIPES), bool))
        hist += [dict(u=u, rec=r) for u, r in zip(U[i:i + 64], recs)]
    return hist


def main():
    import torch
    torch.set_num_threads(1)
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="qnipv,qlognei,ucb,pigp_qlognei,nipv_then_lognei,mf_qnipv,cost_aware,hybrid_ucb,"
                                      "sparse_ei,sparse_qnipv")
    ap.add_argument("--n", default="140,500,1000,2000")
    ap.add_argument("--out", default=str(ROOT / "twin" / "out" / "policies" / "decision_cost.json"))
    a = ap.parse_args()
    ns = [int(v) for v in a.n.split(",")]
    hist = history(max(ns))
    rows = []
    for n in ns:
        for arm in a.arms.split(","):
            pol = P.make(arm, 0)
            budget = dict(n=7, fidelities=["insitu", "indent"])
            t0 = time.perf_counter()
            p1 = pol.propose(hist[:n], budget)
            t1 = time.perf_counter()
            p2 = pol.propose(hist[:n + 7], budget)
            t2 = time.perf_counter()
            rows.append(dict(arm=arm, n_runs=n, first_s=round(t1 - t0, 2), next_s=round(t2 - t1, 2),
                             proposed=[len(p1), len(p2)]))
            print(f"{arm:20s} n={n:5d} first {t1 - t0:7.1f} s  next {t2 - t1:7.1f} s", flush=True)
    out = dict(note=__doc__.strip().splitlines()[0], machine=dict(cpu=platform.processor() or platform.machine(),
                                                                   python=platform.python_version(),
                                                                   torch=torch.__version__, threads=1),
               rows=rows)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
