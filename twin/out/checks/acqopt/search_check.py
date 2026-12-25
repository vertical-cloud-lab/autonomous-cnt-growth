"""Does the new acquisition search beat the old candidate list on the same fitted model, has it converged, and what
does it cost? (issue 72, 2026-12-25)

    OMP_NUM_THREADS=1 python twin/out/checks/acqopt/search_check.py LAB K SEEDS ARMS OUT.jsonl

Runs each arm through twin/policy_loop.py with both fixes (7 runs a decision) up to decision K, then, on the fitted
model of that decision and with the same pending runs and seeds:

- the old path (the arm's candidate list, scored and picked as on main at ade0b72; exact-GP arms) for the batch;
- the new search with the defaults (twin/acqopt.py ``SEARCH_DEFAULTS``) for the batch, pick by pick;
- the first pick again with 1, 2, 4, 8, 16 and 32 starts (80 iterations) and with 10, 20, 40, 80, 160 and 320
  iterations (8 starts), the convergence check;
- for the exact-GP arms, the batch's joint value under one acquisition function: the integrated variance the 7 runs
  remove together (qNIPV), or BoTorch's q-batch qLogNEI or qUCB of their 21 stripes on the same MC samples.

Then stops that campaign (nothing after decision K is used). One JSON line per arm and seed.
"""
import inspect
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

from twin import policies as P  # noqa: E402
from twin import policy_loop as PL  # noqa: E402
from twin import surrogates as S  # noqa: E402

D = P.D
LAB, K, SEEDS, ARMS, OUT = sys.argv[1], int(sys.argv[2]), PL.parse_range(sys.argv[3]), sys.argv[4].split(","), \
    sys.argv[5]
RESTARTS = (1, 2, 4, 8, 16, 32)
ITERS = (10, 20, 40, 80, 160, 320)


class Stop(Exception):
    pass


def acq_seed(pol):
    s = [x[2] for x in pol.seed_log if x[0] == pol.k and x[1] == "acq"]
    return s[-1] if s else None


def old_list(pol, kind, Uc, n, Up):
    """The candidate list's batch as GPArm._propose picks it with acq_search="list" (main at ade0b72)."""
    Xs = torch.as_tensor(S.stripes_unit(Uc))
    Xp = torch.as_tensor(S.stripes_unit(Up).reshape(-1, D)) if len(Up) else None
    if kind in ("qnipv", "qnipv_cost"):
        idx, vals = pol._ipv_cost(Uc, Xs, n, unit=kind == "qnipv", Xp=Xp)
    elif kind in ("qlognei", "ucb") and len(pol.data.get("Uend")) > pol.TABULATE_ABOVE:
        idx, vals = pol._greedy_table(kind, Xs, n, Xp)
    else:
        acqf = pol._acqf(kind, pol.sur.model)
        idx, vals = P.greedy_runs(acqf, Xs, n, pending=Xp)
    return np.asarray(idx), [float(v) for v in vals]


def joint_value(pol, kind, U, Up, seed):
    """One number for a batch U (runs, D) under one acquisition function on the same fitted model."""
    from twin import acqopt as A
    X = A.stripes_t(torch.as_tensor(np.asarray(U))).reshape(-1, D)
    Xp = A.stripes_t(torch.as_tensor(np.asarray(Up))).reshape(-1, D) if len(Up) else torch.empty((0, D))
    if kind in ("qnipv", "qnipv_cost"):
        ipv = A.ExactIPV(pol.sur.model, pol.ref)
        ipv.add(Xp)
        tot = 0.0
        for i in range(0, len(X), S.N_STRIPES):
            with torch.no_grad():
                tot += float(ipv.score(X[i:i + S.N_STRIPES][None]).reshape(-1)[0])
            ipv.add(X[i:i + S.N_STRIPES])
        return tot
    with torch.random.fork_rng():
        torch.manual_seed(seed)
        acqf = pol._acqf(kind, pol.sur.model)
        if len(Xp):
            acqf.set_X_pending(Xp)
        with torch.no_grad():
            return float(acqf(X[None]).reshape(-1)[0])


RESULT = {}


def wrap(cls, meth):
    orig = getattr(cls, meth)
    sig = inspect.signature(orig)

    def w(self, *a, **kw):
        if self.k != K or RESULT.get("done"):
            return orig(self, *a, **kw)
        b = sig.bind(self, *a, **kw)
        b.apply_defaults()
        args = dict(b.arguments)
        args.pop("self")
        n = args["n"]
        s_acq = acq_seed(self)
        base = dict(self.search_cfg)
        kind = args.get("kind") or getattr(self, "acq", None) or meth
        out = dict(arm=self.name, method=meth, kind=str(kind), k=self.k, n=n, n_runs=int(self.data.n_runs),
                   n_stripes=int(len(self.data.get("yend"))), seed=self.seed, acq_seed=s_acq,
                   cfg=dict(base, **getattr(self, "SEARCH_MF", {})))

        def call(cfg, n_):
            self.search_cfg = dict(base, **cfg)
            if cfg and hasattr(type(self), "SEARCH_MF"):    # the multi-fidelity arm's own defaults would win
                self.SEARCH_MF = {}
            if s_acq is not None:
                torch.manual_seed(s_acq)
            n0 = len(self.search_stats)
            c0 = time.process_time()
            U, vals = orig(self, **dict(args, n=n_))
            cpu = time.process_time() - c0
            st = self.search_stats[n0:]
            self.search_cfg = base
            self.__dict__.pop("SEARCH_MF", None)
            return np.asarray(U), st, cpu

        exact = isinstance(self, P.GPArm) and meth == "_search"
        if exact:                                    # the old list on this very model and pending set
            if s_acq is not None:
                torch.manual_seed(s_acq)
            c0 = time.process_time()
            idx, vals = old_list(self, kind, args["Uc"], n, args["Up"])
            out["old"] = dict(values=vals, cpu_s=time.process_time() - c0, rows=idx.tolist())
        U, st, cpu = call({}, n)
        out["new"] = dict(values=[x[2] for x in st], raw_best=[x[3] for x in st], optimized=[x[4] for x in st],
                          nit=[x[5] for x in st], status=[x[6] for x in st], cpu_s=cpu)
        if exact:
            seed_j = 12345 + self.k
            out["joint"] = dict(old=joint_value(self, kind, args["Uc"][out["old"]["rows"]], args["Up"], seed_j),
                                new=joint_value(self, kind, U, args["Up"], seed_j), mc_seed=seed_j)
        sweep = []
        for ns in RESTARTS:
            _, st1, cpu1 = call(dict(n_starts=ns, maxiter=80), 1)
            sweep.append(dict(n_starts=ns, maxiter=80, value=st1[0][2], raw_best=st1[0][3], nit=st1[0][5],
                              status=st1[0][6], cpu_s=cpu1))
        for it in ITERS:
            _, st1, cpu1 = call(dict(n_starts=8, maxiter=it), 1)
            sweep.append(dict(n_starts=8, maxiter=it, value=st1[0][2], raw_best=st1[0][3], nit=st1[0][5],
                              status=st1[0][6], cpu_s=cpu1))
        out["sweep"] = sweep
        RESULT.update(done=True, out=out)
        raise Stop()
    setattr(cls, meth, w)


for cls, meth in ((P.GPArm, "_search"), (P.CostAware, "_search_cost_aware"), (P.HybridArm, "_search_hybrid"),
                  (P.MFQNIPV, "_search_mf"), (P.SparseArm, "_search_sparse")):
    wrap(cls, meth)

with open(OUT, "a") as fh:
    for arm in ARMS:
        for seed in SEEDS:
            RESULT.clear()
            t0 = time.time()
            try:
                PL.run(arm, seed, 7 * (K + 4), batch=7, lab=LAB)
            except Stop:
                pass
            if "out" not in RESULT:
                print(arm, seed, "no search at decision", K, flush=True)
                continue
            o = RESULT["out"]
            o.update(lab=LAB, wall_s=round(time.time() - t0, 1), torch=torch.__version__)
            fh.write(json.dumps(o) + "\n")
            fh.flush()
            first = o["new"]
            print(arm, seed, "pick1 raw", round(first["raw_best"][0], 5), "opt", round(first["values"][0], 5),
                  "cpu new", round(first["cpu_s"], 1), "old", round(o.get("old", {}).get("cpu_s", float("nan")), 1),
                  "joint", o.get("joint"), round(time.time() - t0), "s", flush=True)
