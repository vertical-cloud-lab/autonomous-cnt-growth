"""Rerun a committed row here and list every differing leaf of its stable content (not just the first)."""
import json, sys
sys.path.insert(0, "/home/runner/work/autonomous-cnt-growth/autonomous-cnt-growth")
from twin import repro as R
R.apply()
import warnings; warnings.filterwarnings("ignore")
from twin import bench as B
rid = sys.argv[1]
ref = B.find_row(rid)
got = B.simulate(ref["cfg"])
a, b = R.stable(ref), R.stable(got)
diffs = []
def walk(x, y, p=""):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y)):
            walk(x.get(k), y.get(k), f"{p}.{k}")
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for i, (u, v) in enumerate(zip(x, y)):
            walk(u, v, f"{p}[{i}]")
    elif x != y:
        diffs.append((p, str(x)[:80], str(y)[:80]))
walk(a, b)
tops = {}
for p, _, _ in diffs:
    t = p.split(".")[1].split("[")[0] if p.count(".") else p
    tops[t] = tops.get(t, 0) + 1
print(json.dumps(dict(run_id=rid, ref_cpu=ref["env"].get("cpu"), got_cpu=got["env"].get("cpu"),
                      identical=R.row_hash(ref) == R.row_hash(got), n_diff_leaves=len(diffs),
                      by_top_key=tops, first=diffs[:12]), indent=1))
