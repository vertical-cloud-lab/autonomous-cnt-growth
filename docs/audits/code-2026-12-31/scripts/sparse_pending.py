"""twin/policies.py SparseArm never reads self.inflight() (only GPArm does, line 855): asked again before earlier
requests land (the facility keeps 2 a cell queued, twin/facility.py:309), it re-picks the same recipes."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4]))
import numpy as np, torch
from twin import policy_loop as PL, policies as P, surrogates as S
for name in ("sparse_qnipv", "sparse_ei", "qnipv"):
    L = PL.LABS["virtual"](0)
    pol = P.make(name, 0, fast=True)
    hist = []
    while len(hist) < 140:
        props = pol.propose(hist, 14 if len(hist) >= 7 else 7)
        recs = L.run(np.array([S.from_unit(p["u"][None])[0] for p in props]), indent=np.array([p["indent"] for p in props]))
        for p, r in zip(props, recs):
            hist.append(dict(u=p["u"], rec=r, decision=p["decision"], policy=p["policy"], **({"req_id": p["req_id"]} if "req_id" in p else {})))
    # now three asks of 2 runs each with nothing landing in between (the facility's queue of 2)
    asks = [np.array([p["u"] for p in pol.propose(hist, dict(n=2, t_now_h=1000.0 + i))]) for i in range(3)]
    U = np.vstack(asks)
    d = np.abs(U[:, None, :] - U[None, :, :]).max(-1) + np.eye(len(U)) * 9
    print(f"{name:13s} in flight seen by the arm at the 3rd ask: {len(pol.inflight())} runs; nearest other pick (Chebyshev, unit cube) per pick:",
          np.round(d.min(1), 3).tolist(), flush=True)
