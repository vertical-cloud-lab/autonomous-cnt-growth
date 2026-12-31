#!/usr/bin/env python3
"""A first offline look at the model side (issue 72, the recommendation study): refit the cell's sparse GP once on
each row's year-end data (its full data log) in a few configurations, and ask where it puts the ceiling recipe
(``diagnose.py``: the tested recipe with the highest expected reading) and what its highest mean would recommend.
No new runs; the search that made the data is unchanged, so this says whether a different model would rank the
data's peak higher, not what a campaign run with that model would find.

Configurations: the default (384 inducing points, hyperparameters fitted on a random subset), more inducing points,
the hyperparameter subset half drawn from the tallest readings (``Model(fit_subset="top")``), and both with half
the inducing points among the tallest readings (``inducing="top"``).

    python twin/report/rec/model_probe.py --logs /tmp/rec/rebuilt_full --match s30_sweep_rp_rebuilt_y1 \
        --diagnosis twin/report/out_rec/diagnosis.json --out twin/report/out_rec/model_probe.json --workers 4
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

CONFIGS = {
    "default": dict(m=384),
    "m1024": dict(m=1024),
    "fit_top": dict(m=384, fit_subset="top"),
    "m1024_top": dict(m=1024, fit_subset="top", inducing="top"),
}


def one(task):
    path, seed, ceil_frac, ceil_Ey = task
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(HERE.parent))
    sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
    import torch
    torch.set_num_threads(1)
    import engine as E
    from replay import load
    d = load(path)
    hmax = float(d["meta"]["Hmax"])
    UH, yH, Ue = np.asarray(d["UH"], float), np.asarray(d["yH"], float), np.asarray(d["Uend"], float)
    frac = np.asarray(d["htrue"], float) / hmax
    j_c = int(np.flatnonzero(np.isclose(frac, ceil_frac, atol=5e-6))[0])
    out = dict(seed=seed, n_obs=int(len(yH)), n_stripes=int(len(Ue)), ceiling_frac=ceil_frac)
    for name, kw in CONFIGS.items():
        torch.manual_seed(1000 + seed)
        m = E.Model(seed, **kw)
        m.update(UH, yH, Uend=Ue)
        mu = m.mean_end().numpy()
        j = int(np.argmax(mu))
        out[name] = dict(pick_frac=round(float(frac[j]), 5), ceiling_rank=int(1 + np.sum(mu > mu[j_c])),
                         ceiling_error=round(float(mu[j_c] - ceil_Ey), 3),
                         ls_Tp=round(float(np.asarray(m.hyp[0], float)[E.V.NAMES.index("T_p")]), 4)
                         if hasattr(E, "V") and "T_p" in getattr(E.V, "NAMES", []) else None,
                         noise=round(float(m.hyp[2]), 5), fit_s=round(m.fit_s, 1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", required=True)
    ap.add_argument("--match", required=True)
    ap.add_argument("--diagnosis", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    diag = {e["seed"]: e for e in json.loads(Path(a.diagnosis).read_text())}
    tasks = []
    for p in sorted(Path(a.logs).glob("*.npz")):
        if a.match not in p.name:
            continue
        s = int(p.stem.rsplit("_s", 1)[1])
        if s in diag:
            tasks.append((str(p), s, diag[s]["ceiling"]["frac"], diag[s]["ceiling"]["Ey"]))
    with ProcessPoolExecutor(a.workers) as ex:
        res = sorted(ex.map(one, tasks), key=lambda r: r["seed"])
    summ = {}
    for name in CONFIGS:
        pf = np.array([r[name]["pick_frac"] for r in res])
        summ[name] = dict(pick_median=round(float(np.median(pf)), 4), within5=int(np.sum(np.round(pf, 5) >= 0.95)),
                          ceiling_rank_median=float(np.median([r[name]["ceiling_rank"] for r in res])),
                          ceiling_error_median=round(float(np.median([r[name]["ceiling_error"] for r in res])), 3))
        if name != "default":
            dlt = pf - np.array([r["default"]["pick_frac"] for r in res])
            summ[name]["vs_default_mean"] = round(float(np.mean(dlt)), 4)
            summ[name]["better_worse"] = [int(np.sum(dlt > 1e-6)), int(np.sum(dlt < -1e-6))]
    Path(a.out).write_text(json.dumps(dict(configs=CONFIGS, summary=summ, seeds=res), indent=1) + "\n")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
