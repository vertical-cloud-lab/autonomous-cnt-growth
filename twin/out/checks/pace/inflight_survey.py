"""How many runs are in flight (asked for, not landed) at each ask of a one-year autonomous-cell campaign: the
pending points an exact-GP arm conditions on. Runs proposed+sobol (cheap; the facility's asking does not depend on
the policy's choices) and logs len(inflight()) and the ask size at every propose."""
import json, sys, time
sys.path.insert(0, sys.argv[1])
from twin import repro as R
R.apply()
from twin import policies as P
from twin import campaign as TC
import numpy as np
out = []
orig = P.Policy.propose
def propose(self, history, budget, rng=None):
    r = orig(self, history, budget, rng)
    if isinstance(budget, dict) and budget.get("t_now_h") is not None:
        out.append((float(budget["t_now_h"]) / 24.0, int(budget.get("n", 0)), len(self.inflight()), len(r)))
    return r
P.Policy.propose = propose
t0 = time.process_time()
from twin import truth as T
from twin.seeding import SeedRecord
pol = P.make("sobol", seed=0, seed_record=SeedRecord(0, arm="proposed+sobol"))
TC.run_one(case="proposed", policy=pol, seed=0, years=float(sys.argv[2]), truth=T.Truth(seed=0), score=False)
a = np.array(out)
print(f"{len(a)} asks, {time.process_time() - t0:.0f} CPU-s")
for lo in range(90, 366, 15):
    m = (a[:, 0] >= lo) & (a[:, 0] < lo + 15)
    if m.sum():
        print(f"days {lo}-{lo + 14}: asks {m.sum()}, in flight at an ask: median {np.median(a[m, 2]):.0f}, "
              f"p90 {np.percentile(a[m, 2], 90):.0f}, max {a[m, 2].max():.0f}; asked n median {np.median(a[m, 1]):.0f}")
json.dump(a.tolist(), open(sys.argv[3], "w"))
