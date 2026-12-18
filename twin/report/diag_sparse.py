"""Why seed 1 of the twin's sparse-GP cell fails, and whether child 5's jitter retry fixes it (a diagnostic, not a result).

Reruns child 5's twin row ``twin_proposed+sparse_hybrid_s<seed>_1y`` in a checkout of ``claude/twin-repro`` under its
portable pin (``twin.repro.apply``; start Python with ``PYTHONHASHSEED=0``), with one change to the campaign engine's
``SparseGP.__init__``:

* ``--mode dump``: when the Cholesky of K(Z, Z) fails, record the hyperparameters, the leading inducing points and the
  eigenvalues of their kernel block, then fail as the row did (the lengthscales of every fit are recorded in both modes);
* ``--mode retry``: on that failure, retry with 10, 100 and 1000 times the jitter, as ``twin/bench.py`` already does for
  the campaign engine's rows (its ``_sim_campaign``) but not for the twin engine's sparse arms, and run on.
* ``--mode trace``: the same as retry, run on a seed that doesn't fail, to see whether its lengthscales move.

    PYTHONHASHSEED=0 python twin/report/diag_sparse.py --repro <checkout of claude/twin-repro at db56787> \\
        --mode retry --out twin/report/out/twin/diag_sparse_s1_retry.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time

ap = argparse.ArgumentParser()
ap.add_argument("--repro", required=True, help="a checkout of claude/twin-repro (db56787)")
ap.add_argument("--mode", choices=("dump", "retry", "trace"), default="dump",
                help="trace: as retry, for a seed that doesn't fail, to record every fit's lengthscales")
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--years", type=float, default=1.0)
ap.add_argument("--out", required=True)
a = ap.parse_args()
sys.path.insert(0, a.repro)
import twin.repro as R  # noqa: E402

R.apply()                                     # before numpy and torch load
from twin import bench as B  # noqa: E402

B._campaign_modules()                         # simulation/campaign on sys.path, as the twin's policies import it
import engine as E  # noqa: E402
import torch  # noqa: E402

NAMES = ["T_s", "Fe", "AlOx", "x_C2H4", "s_H2", "f_He", "water", "Q", "T_p", "t_g"]   # virtual_lab.DIMS order
orig = E.SparseGP.__init__
log = {"inits": 0, "failures": [], "fits": []}


def init(gp, ls, os_, noise, mean, Z):
    log["inits"] += 1
    log["fits"].append(dict(init=log["inits"], n_inducing=len(Z),
                            lengthscales={k: float(v) for k, v in zip(NAMES, torch.as_tensor(ls))}))
    try:
        return orig(gp, ls, os_, noise, mean, Z)
    except RuntimeError as e:
        if "positive-definite" not in str(e):
            raise
        Zt, lst = torch.as_tensor(Z), torch.as_tensor(ls)
        k = min(10, len(Zt))
        K = E.matern52(Zt[:k], Zt[:k], lst, float(os_))
        info = dict(init=log["inits"], error=str(e)[:160], lengthscales=dict(zip(NAMES, map(float, lst))),
                    outputscale=float(os_), noise=float(noise), n_inducing=len(Zt), Z_nan=int(torch.isnan(Zt).sum()),
                    eig_leading_block_with_jitter=torch.linalg.eigvalsh(K + 1e-6 * float(os_) * torch.eye(k)).tolist(),
                    Z_leading=[[round(float(v), 6) for v in row] for row in Zt[:k]])
        log["failures"].append(info)
        if a.mode == "dump":
            raise
        for jit in (1e-5, 1e-4, 1e-3):        # twin/bench.py's retry for the campaign engine's rows
            try:
                gp.ls, gp.os, gp.noise, gp.mean, gp.Z = lst, float(os_), float(noise), float(mean), Zt
                Kzz = E.matern52(Zt, Zt, lst, float(os_)) + jit * float(os_) * torch.eye(len(Zt))
                gp.L = torch.linalg.cholesky(Kzz)
                gp.A, gp.b, gp.n, gp._P = torch.eye(len(Zt)), torch.zeros(len(Zt)), 0, None
                info["fixed_with_jitter"] = jit
                return None
            except RuntimeError:
                pass
        raise


E.SparseGP.__init__ = init
t0 = time.time()
import subprocess  # noqa: E402

commit = subprocess.run(["git", "-C", a.repro, "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True).stdout
out = dict(row=f"twin_proposed+sparse_hybrid_s{a.seed}", years=a.years, mode=a.mode, repro_commit=commit.strip(),
           pin=R.STATE.get("pin"))
try:
    r = B.simulate(B.cfg("twin", "proposed+sparse_hybrid", a.seed, a.years))
    w = r["result"]["windows"]
    last = sorted(w, key=lambda s: float(s[:-1]))[-1]
    out.update(ok=True, forests_tested=w[last]["forests_tested"], best_curve_end=(r.get("best_curve") or [None])[-1],
               reports={k: {m: v.get(m) for m in ("model_rmse_logH", "model_cover90")}
                        for k, v in (r.get("reports") or {}).items()})
except Exception as e:                        # noqa: BLE001 - the failure is the finding
    out.update(ok=False, error=str(e)[:200])
out.update(seconds=round(time.time() - t0), sparse_inits=log["inits"], failures=log["failures"], fits=log["fits"])
with open(a.out, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ("failures", "reports", "fits")}),
      "| failures:", len(log["failures"]), [x.get("fixed_with_jitter") for x in log["failures"]])
