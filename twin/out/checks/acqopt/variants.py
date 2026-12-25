"""Each fix alone in the clockless policy loop (issue 72, 2026-12-25).

    OMP_NUM_THREADS=1 python twin/out/checks/acqopt/variants.py LAB NRUNS SEED OUT.json ARM [ARM ...]

Runs every arm in the four modes (both fixes; "~list", the old candidate list; "~recipe", the old pending matching;
"~old", both old paths) through twin/policy_loop.py and hashes each campaign's curve, decisions and seed log. In the
policy loop every result lands before the next decision, so no run is ever in flight at a decision and the pending
fix should change nothing: "~recipe" should equal both fixes and "~old" should equal "~list".
"""
import hashlib
import json
import os
import sys
import warnings

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
warnings.filterwarnings("ignore")
from twin import policy_loop as PL  # noqa: E402

lab, nr, seed, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
res = {}
for arm in sys.argv[5:]:
    res[arm] = {}
    for tag in ("", "~recipe", "~list", "~old"):
        r = PL.run(arm + tag, seed, nr, batch=7, lab=lab)
        body = json.dumps(dict(curve=r["curve"], decisions=r["decisions"], seed_log_head=r["seeds"]["seed_log_head"],
                               seed_log_len=r["seeds"]["seed_log_len"]), sort_keys=True, default=str)
        res[arm][tag or "both"] = dict(sha=hashlib.sha256(body.encode()).hexdigest()[:16], final=r["curve"][-1],
                                      policy_s=round(r["timing"]["policy_s"], 2))
    v = res[arm]
    v["recipe_equals_both"] = v["~recipe"]["sha"] == v["both"]["sha"]
    v["old_equals_list"] = v["~old"]["sha"] == v["~list"]["sha"]
    print(arm, {k: x["sha"] for k, x in v.items() if isinstance(x, dict)}, v["recipe_equals_both"],
          v["old_equals_list"], flush=True)
json.dump(dict(lab=lab, n_runs=nr, seed=seed, arms=res), open(out, "w"), indent=1, default=str)
