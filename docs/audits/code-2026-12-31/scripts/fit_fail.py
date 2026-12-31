"""Does engine.fit_hypers swallow failed fits, and what does it return then?  (engine.py:155-165)"""
from common import *
import botorch.fit as BF
calls = []
orig = BF.fit_gpytorch_mll
def spy(mll, **kw):
    try:
        out = orig(mll, **kw)
        calls.append(("ok", None)); return out
    except Exception as e:
        calls.append(("raised", type(e).__name__ + ": " + str(e)[:80])); raise
BF.fit_gpytorch_mll = spy
import botorch
for seed in range(6):
    for n_runs in (7, 14, 28, 60, 130):
        ds, _ = make_dataset(n_runs, seed)
        U, y = ds.arrays("H")
        rng = np.random.default_rng(seed + 9173)
        idx = rng.choice(len(y), size=min(len(y), E.N_FIT), replace=False)
        n0 = len(calls)
        hyp = E.fit_hypers(U[idx], y[idx], seed + len(y), warm=None)
        st = calls[n0:]
        print(f"seed {seed} runs {n_runs:4d} obs {len(y):5d} fit={st[0][0]:6s} ls min {hyp[0].min():.2e} max {hyp[0].max():.2e} os {hyp[1]:.3g} noise {hyp[2]:.3g} mean {hyp[3]:.3g}" + (f"   <- {st[0][1]}" if st[0][0] != "ok" else ""))
print("swallowed failures:", sum(c[0] != "ok" for c in calls), "of", len(calls))
