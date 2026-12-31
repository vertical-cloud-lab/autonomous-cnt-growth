#!/usr/bin/env python3
"""Capture the data at the sparse GP's Cholesky failure in a tier-2 twin row (issue 72, 2026-12-31), for a test.

    PYTHONHASHSEED=0 python twin/report/stall/dump_cholesky.py proposed+sparse_hybrid 1 --out twin/tests/data/...

Runs the twin bench row (``twin/bench.py`` ``simulate``, engine "twin", one year) on the current code with two hooks
on the campaign engine: ``Model.update`` keeps the data it was handed, and ``SparseGP.__init__``, when the Cholesky
of K(Z, Z) fails, writes that data (every height reading and its unit inputs, the model's seed and size, the fit's
warm start) to an ``.npz`` and stops the row. With ``--stop-after N`` it also stops after N model fits that worked
(a row that does not fail on this machine). Nothing in the row's results is changed.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import twin.repro as R  # noqa: E402

R.apply()
from twin import bench as B  # noqa: E402

B._campaign_modules()
import numpy as np  # noqa: E402
import engine as E  # noqa: E402


class Done(Exception):
    pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arm")
    ap.add_argument("seed", type=int)
    ap.add_argument("--years", type=float, default=1.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stop-after", type=int, default=6)
    a = ap.parse_args()
    stash = {}
    fits = []
    orig_update, orig_init = E.Model.update, E.SparseGP.__init__

    def update(self, U, y, Uend=None):
        stash.update(U=np.array(U, float), y=np.array(y, float), seed=int(self.seed), m=int(self.m),
                     first=self.gp is None, warm=None if self.hyp is None else
                     np.concatenate([np.asarray(self.hyp[0], float).reshape(-1), np.array(self.hyp[1:], float)]),
                     next_refit=int(self.next_refit), n_added=int(self.n_added))
        return orig_update(self, U, y, Uend)

    def init(gp, ls, os_, noise, mean, Z):
        try:
            orig_init(gp, ls, os_, noise, mean, Z)
        except RuntimeError as e:
            if "positive-definite" not in str(e):
                raise
            np.savez_compressed(a.out, U=stash["U"], y=stash["y"], seed=stash["seed"], m=stash["m"],
                                first=stash["first"], warm=(np.zeros(0) if stash["warm"] is None else stash["warm"]),
                                ls=np.asarray(ls, float), os=float(os_), noise=float(noise), mean=float(mean),
                                n_added=stash["n_added"], next_refit=stash["next_refit"], error=str(e)[:200],
                                arm=a.arm, row_seed=a.seed)
            print(json.dumps(dict(failed=True, fit=len(fits) + 1, n=len(stash["y"]), seed=stash["seed"],
                                  first=stash["first"], ls=[float(x) for x in np.asarray(ls).reshape(-1)],
                                  error=str(e)[:120])))
            raise Done()
        fits.append([float(x) for x in np.asarray(ls).reshape(-1)])
        if len(fits) >= a.stop_after:
            print(json.dumps(dict(failed=False, fits=len(fits), last_ls=fits[-1])))
            raise Done()

    E.Model.update, E.SparseGP.__init__ = update, init
    try:
        B.simulate(B.cfg("twin", a.arm, a.seed, a.years))
        print(json.dumps(dict(failed=False, fits=len(fits), finished=True)))
    except Done:
        pass


if __name__ == "__main__":
    main()
