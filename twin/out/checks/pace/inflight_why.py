"""Why proposed runs stay 'in flight': compare what a policy proposed with what landed (twin.policies.inflight)."""
import sys
sys.path.insert(0, sys.argv[1])
from twin import repro as R
R.apply()
import numpy as np
from twin import policies as P, campaign as TC, surrogates as S, truth as T
from twin.seeding import SeedRecord
pol = P.make("sobol", seed=0, seed_record=SeedRecord(0, arm="proposed+sobol"))
s, f = TC.run_one(case="proposed", policy=pol, seed=0, years=float(sys.argv[2]), truth=T.Truth(seed=0), score=False)
prop = np.array([S.to_unit(S.from_unit(u[None]))[0] for u in pol.proposed])
d = S.Data().sync(f.history)
land = np.asarray(d.get("Uall"))
print("proposed", len(prop), "landed (Uall)", len(land), "history", len(f.history), "inflight()", len(pol.inflight()))
# nearest proposed design for each landed one: which dimensions differ?
names = [dd[0] for dd in S.DIMS] if hasattr(S, "DIMS") else [str(i) for i in range(prop.shape[1])]
diffs = []
for u in land[-200:]:
    j = np.argmin(np.abs(prop - u).sum(1))
    diffs.append(np.abs(prop[j] - u))
diffs = np.array(diffs)
print("dims:", names)
print("median |landed - nearest proposed| by dim:", np.round(np.median(diffs, 0), 6))
print("share of landed runs with each dim off by > 1e-6:", np.round((diffs > 1e-6).mean(0), 2))
e = f.history[-1]
print("a history entry's keys:", sorted(e)[:30] if isinstance(e, dict) else type(e))
