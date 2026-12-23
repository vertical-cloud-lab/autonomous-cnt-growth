"""A checkpoint's size and write time for a late GP state: a qNIPV-w24 policy given a year of results (twin.checkpoint)."""
import pickle, sys, time, zlib, json
sys.path.insert(0, sys.argv[1])
from twin import repro as R
R.apply()
import numpy as np
from twin import checkpoint as CK, decision_cost as DC, policies as P
from twin.seeding import SeedRecord
years, k = float(sys.argv[2]), int(sys.argv[3])
hp = DC.hist_path(years)
d = pickle.loads(hp.read_bytes()) if hp.exists() else DC.make_history(0, years)
hist = d["history"]
k = min(k, len(hist))
pol = P.make("qnipv", seed=0, seed_record=SeedRecord(0, arm="proposed+qnipv"), window_h=24.0, plan_runs=16)
pol.data.sync(hist[:k])
pol.proposed = [np.asarray(u, float) for u in pol.data.get("Uall")] + [np.random.default_rng(1).random(P.D) for _ in range(4000)]
pol.fit()
mu = pol.predict(pol.data.get("Uend")[:500])     # build the prediction caches, as a live row has them
t0 = time.time()
state = CK.dumps_state(({k_: v for k_, v in pol.__dict__.items() if k_ not in CK.WRAPPED}, CK.global_rngs()))
t1 = time.time()
body = zlib.compress(pickle.dumps(dict(state=state, calls=[("propose", b"x" * 32, pickle.dumps([dict(recipe=[0.0] * 10, u=np.zeros(10))]))] * 8000)), 1)
t2 = time.time()
U, y = pol.data.height()
print(json.dumps(dict(results=k, readings=len(y), n_cond=min(len(y), 4000), proposed=len(pol.proposed),
                      state_mb=round(len(state) / 2**20, 2), body_mb_with_8000_calls=round(len(body) / 2**20, 2),
                      pickle_s=round(t1 - t0, 2), compress_s=round(t2 - t1, 2))))
