"""Does the twin's acquisition search (twin/acqopt.py ``optimize_pick``) reach what BoTorch's own optimizer reaches on
the same acquisition? (issue 72, 2026-12-25)

    OMP_NUM_THREADS=1 python twin/out/checks/acqopt/botorch_check.py LAB RUNS SEEDS ARMS OUT.jsonl [EVERY]

Runs each arm through twin/policy_loop.py with both fixes. At every EVERY-th decision (default 2), each pick's
acquisition (the same function of a run's design that the search optimizes: its three stripes scored jointly, the
earlier picks and pending runs as BoTorch's X_pending) is also handed to BoTorch's ``optimize_acqf`` (q = 1, 8
restarts from 768 raw samples, its default L-BFGS-B through ``gen_candidates_scipy``, the same box bounds), and both
values and CPU seconds are recorded. The campaign always continues with the twin's own pick, so the rows are the
arm's. In the clockless loop there are no catalyst lots (all ten inputs are free), so ``optimize_acqf_mixed`` is not
needed here; in the facility it would take one ``fixed_features`` entry per lot.
"""
import json
import os
import sys
import time
import warnings

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
warnings.filterwarnings("ignore")
import numpy as np  # noqa: E402
import torch  # noqa: E402

from twin import acqopt as A  # noqa: E402
from twin import policies as P  # noqa: E402
from twin import policy_loop as PL  # noqa: E402

LAB, RUNS, SEEDS, ARMS, OUT = sys.argv[1], int(sys.argv[2]), PL.parse_range(sys.argv[3]), sys.argv[4].split(","), \
    sys.argv[5]
EVERY = int(sys.argv[6]) if len(sys.argv) > 6 else 2
D = A.D
STATE = dict(decision=0, arm=None, seed=None, rows=[], pick=0)
_orig = A.optimize_pick


class RunAcq(torch.nn.Module):
    """A run's acquisition as BoTorch's optimizers expect it: X (b, 1, D) -> (b,)."""

    def __init__(self, fun):
        super().__init__()
        self.fun = fun

    def forward(self, X):
        return self.fun(X.reshape(-1, D))


def patched(fun, U_raw, v_raw, box=None, lot_units=None, cfg=None, grad="autograd", taken=None):
    u, val, rec = _orig(fun, U_raw, v_raw, box, lot_units, cfg, grad, taken)
    if STATE["decision"] % EVERY == 0 and lot_units is None and grad == "autograd":
        from botorch.optim import optimize_acqf
        lo, hi = A.bounds_for(np.asarray(U_raw, float)[:1], box, None)
        bounds = torch.stack([torch.as_tensor(lo[0], dtype=torch.float64), torch.as_tensor(hi[0], dtype=torch.float64)])
        t0 = time.process_time()
        with torch.random.fork_rng():
            torch.manual_seed(1000 * STATE["decision"] + STATE["pick"])
            Xb, vb = optimize_acqf(RunAcq(fun), bounds=bounds, q=1, num_restarts=8, raw_samples=768)
        cpu_b = time.process_time() - t0
        with torch.no_grad():
            vb = float(fun(Xb.reshape(-1, D))[0])
        STATE["rows"].append(dict(arm=STATE["arm"], seed=STATE["seed"], decision=STATE["decision"],
                                  pick=STATE["pick"], twin=float(val), botorch=vb, raw_best=float(rec["raw_best"]),
                                  twin_cpu_s=rec["cpu_s"], botorch_cpu_s=round(cpu_b, 4),
                                  twin_minus_botorch=float(val) - vb))
    STATE["pick"] += 1
    return u, val, rec


A.optimize_pick = patched


def wrap(pol):
    orig_propose = pol.propose

    def propose(history, budget, *a, **k):
        STATE["decision"] += 1
        STATE["pick"] = 0
        return orig_propose(history, budget, *a, **k)
    pol.propose = propose
    return pol


_make = P.make


def make(name, *a, **k):
    return wrap(_make(name, *a, **k))


P.make = make
PL.P.make = make

with open(OUT, "a") as fh:
    for arm in ARMS:
        for seed in SEEDS:
            STATE.update(decision=0, arm=arm, seed=seed, rows=[])
            t0 = time.time()
            PL.run(arm, seed, RUNS, batch=7, lab=LAB)
            for r in STATE["rows"]:
                fh.write(json.dumps(r) + "\n")
            fh.flush()
            d = np.array([r["twin_minus_botorch"] for r in STATE["rows"]])
            rel = np.array([(r["twin"] - r["botorch"]) / max(abs(r["botorch"] - r["raw_best"]), 1e-12)
                            for r in STATE["rows"]])
            print(f"{arm} s{seed}: {len(d)} picks, twin >= botorch in {int((d >= -1e-9).sum())}, median gap "
                  f"{np.median(rel) if len(rel) else float('nan'):+.3f} of botorch's gain, {time.time() - t0:.0f} s",
                  flush=True)
