"""Run arms through twin/policy_loop.py from a given repo root; print a digest of each row's curve and decisions.
usage: python old_identity.py ROOT OUT.json MODE(old|default) LAB NRUNS ARMS..."""
import sys, json, hashlib, warnings, os
root, out, mode, lab, nr = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
arms = sys.argv[6:]
sys.path.insert(0, root)
warnings.filterwarnings("ignore")
from twin import policy_loop as PL
res = {}
for a in arms:
    kw = dict(pending_match="recipe", acq_search="list") if mode == "old" else {}
    r = PL.run(a, 0, nr, batch=7, lab=lab, policy_kw=kw)
    body = json.dumps(dict(curve=r["curve"], decisions=r["decisions"], seed_log_head=r["seeds"]["seed_log_head"],
                           seed_log_len=r["seeds"]["seed_log_len"]), sort_keys=True, default=str)
    res[a] = dict(sha=hashlib.sha256(body.encode()).hexdigest()[:16], final=r["curve"][-1], policy_s=r["timing"]["policy_s"])
    print(a, res[a]["sha"], flush=True)
json.dump(res, open(out, "w"), indent=1, default=str)
