"""The campaign engine's new acquisition search against its old candidate list, on the same fitted models
(issue 72, 2026-12-25).

    python twin/out/checks/engine_search/same_model.py ARM SEED YEARS OUT.jsonl [EVERY]

Runs a stand-in arm (twin/report/standin.py: ``auto`` the cell, ``conv_bo`` the furnace) on the old list's path
(``~list``), and at every EVERY-th BO decision (default 8) also hands the same fitted sparse GP and the same
candidate list to the new search (simulation/campaign/engine.py ``search_batch``). Both batches are then scored with
the same float64 score (twin/acqopt.py ``SparseRun``, picks in order with the variance update after each): the
first pick's value, the whole batch's (summed over its picks), and the CPU seconds each search took on one thread.
The campaign goes on with the old pick, so the decisions compared are the old path's.
"""
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "twin" / "report"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

import standin as SI  # noqa: E402

E, V = SI.E, SI.V
torch.set_num_threads(1)


def batch_values(gp, kind, U, Uref, best, tie):
    """Each pick's value in order (the variance updated after each), with the new search's own score."""
    A = E.acqopt()
    sc = A.SparseRun(gp, kind, Uref=Uref, best=best, stripes=E.stripes_t)
    vals = []
    for u in np.asarray(U, float):
        x = torch.as_tensor(u)[None]
        with torch.no_grad():
            vals.append(float(sc.score(x if tie is None else tie(x))[0]))
        sc.add(u)
    return vals


def main(arm, seed, years, out, every=8):
    orig = E.pick_batch
    state = dict(k=0)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    fh = open(out, "a")
    conv = SI.ARMS[arm]["lab"] == "conventional"
    fixed = SI.CONV_FIXED_BUBBLER if SI.ARMS[arm].get("water") == "bubbler" else SI.CONV_FIXED

    def wrapped(gp, Ucand, B, kind, search="list", Uref=None, cost=None, best=None, beta_sqrt=E.BETA_SQRT,
                box=None, tie=None, post=None, cfg=None, log=None, meta=None):
        k = state["k"]
        state["k"] += 1
        c0 = time.process_time()
        U_old, _ = orig(gp, Ucand, B, kind, search="list", Uref=Uref, cost=cost, best=best)
        t_old = time.process_time() - c0
        if k % every == 0:
            tie_ = SI.furnace_tie_t(fixed) if conv else None
            c1 = time.process_time()
            U_new, recs, _ = E.search_batch(gp, Ucand, B, kind, Uref=Uref, best=best, tie=tie_,
                                            post=(lambda X: SI.furnace_u(X, fixed)) if conv else None)
            t_new = time.process_time() - c1
            v_old = batch_values(gp, kind, U_old, Uref, best, tie_)
            v_new = batch_values(gp, kind, U_new, Uref, best, tie_)
            rec = dict(arm=arm, seed=seed, k=k, kind=kind, B=int(B), n_runs=(meta or {}).get("n_runs"),
                       n_obs=int(gp.n), day=(meta or {}).get("day"), first_old=v_old[0], first_new=v_new[0],
                       sum_old=float(np.sum(v_old)), sum_new=float(np.sum(v_new)),
                       picks_new_above_old=int(np.sum(np.array(v_new) > np.array(v_old))),
                       raw_picks=int(sum(r["src"] == "raw" for r in recs)),
                       nit_median=float(np.median([r["nit"] for r in recs])),
                       status_nonzero=int(sum(r["status"] != 0 for r in recs)),
                       cpu_old_s=round(t_old, 3), cpu_new_s=round(t_new, 3),
                       cpu_new_per_pick_s=round(t_new / max(1, len(recs)), 4))
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            print(json.dumps({k_: rec[k_] for k_ in ("k", "kind", "B", "n_obs", "first_old", "first_new",
                                                      "sum_old", "sum_new", "cpu_old_s", "cpu_new_s")}), flush=True)
        return U_old, None

    E.pick_batch = wrapped
    try:
        SI.run_arm(f"{arm}~list", seed, years, out_dir=Path("/tmp/same_model_rows"), anim_seeds=set())
    finally:
        E.pick_batch = orig


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]), float(a[2]), a[3], int(a[4]) if len(a) > 4 else 8)
