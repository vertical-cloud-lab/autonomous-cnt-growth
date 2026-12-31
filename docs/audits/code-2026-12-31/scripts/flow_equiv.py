"""Does the branch-by-day patch (patches/standin-branch-by-day.patch) leave the rows of the fixes that act only on
log-EI decisions unchanged?  Runs standin.run_arm from day 0 with the acquisition replaced by "the first candidates"
(so a row takes seconds, and every call's kind, size, scorer options and day are recorded), on the unpatched tree and
on a tree with the patch, and compares the call sequences and the rows' recommendation curves.

    python flow_equiv.py <tree> <years> <out.json>       then      python flow_equiv.py compare <a.json> <b.json>
"""
import hashlib, json, os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
if sys.argv[1] == "compare":
    a, b = json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))
    for v in a:
        same_calls, same_row = a[v]["calls"] == b[v]["calls"], a[v]["row"] == b[v]["row"]
        pre = lambda r: [c for c in r["calls_list"] if c[0] < r["switch"]]
        print(f"{v:14s} calls identical: {same_calls!s:5}  rows identical: {same_row!s:5}  "
              f"decisions {a[v]['n']} / {b[v]['n']}  model options seen before the switch: {a[v]['pre_opts']} / {b[v]['pre_opts']}")
    sys.exit()
tree, years, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
sys.path[:0] = [os.path.join(tree, "twin", "report"), os.path.join(tree, "twin", "report", "stall")]
import numpy as np
import standin as S, run_fix as RF
from pathlib import Path
E = S.E
res = {}
for v in sys.argv[4].split(","):
    stall = None if v == "plain" else ({} if v == "base" else RF.VARIANTS[v])
    sw = float((stall or {}).get("switch_days", S.SWITCH_DAYS))
    calls, state = [], {"opt": None}
    def fake(gp, Ucand, B, kind, **k):
        sc = k.get("scorer") or {}
        calls.append((k["meta"]["day"], kind, int(B), sorted((a, (len(b) if hasattr(b, "__len__") else b)) for a, b in sc.items()), k.get("box") is not None, len(Ucand), state["opt"]))
        return np.asarray(Ucand[:B], float), None
    orig_u = E.Model.update
    def spy(self, U, y, Uend=None, _o=orig_u):
        state["opt"] = str((self.inducing, self.refit_obs, self.fit_subset))
        return _o(self, U, y, Uend=Uend)
    E.pick_batch, E.Model.update = fake, spy
    row = S.run_arm("auto", 0, years, Path("/tmp/audit/planb/flow_rows") / Path(tree).name, anim_seeds=set(), stall=stall, tag=v)
    E.Model.update = orig_u
    ready = row["ready_day"]
    key = json.dumps([row["best_curve"], row["n_runs"], row["quality"], row.get("ei_picks"), row.get("sweep_state"), row.get("rec_local") and row["rec_local"]["calls"]], sort_keys=True, default=str)
    res[v] = dict(n=len(calls), switch=sw, calls=hashlib.sha256(json.dumps(calls).encode()).hexdigest()[:16],
                  row=hashlib.sha256(key.encode()).hexdigest()[:16], calls_list=calls,
                  pre_opts=sorted({str(c[6]) for c in calls if c[0] < sw}))
    print("done", v, len(calls), row["n_runs"], flush=True)
json.dump(res, open(out, "w"))
