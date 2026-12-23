"""Rebuild policy_loop's per-campaign JSON files from twin/out/policies/rows_<lab>_140.jsonl.

The JSONL keeps each row with sorted keys. policies_regret.py copies some of a row's dicts (the last curve point,
describe, versions, seeds) into prelim_<lab>_140.json in the row's own key order, so the rebuilt rows take that
order back from the committed aggregate; values are untouched.

    python -I twin/out/checks/memory/policies_rows.py . virtual /tmp/rows_virtual
    python twin/figures/policies_regret.py /tmp/rows_virtual /tmp/policies_out   # then compare with twin/out/policies
"""
import json, sys
from pathlib import Path

repo, lab, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
agg = json.loads((repo / f"twin/out/policies/prelim_{lab}_140.json").read_text())


def reorder(obj, tmpl):
    if isinstance(obj, dict) and isinstance(tmpl, dict):
        keys = [k for k in tmpl if k in obj] + [k for k in obj if k not in tmpl]
        return {k: reorder(obj[k], tmpl.get(k)) for k in keys}
    if isinstance(obj, list) and isinstance(tmpl, list) and len(obj) == len(tmpl):
        return [reorder(o, t) for o, t in zip(obj, tmpl)]
    return obj


out.mkdir(parents=True, exist_ok=True)
n = 0
for line in open(repo / f"twin/out/policies/rows_{lab}_140.jsonl"):
    r = json.loads(line)
    g = agg[r["policy"]]
    fin = next(f for f in g["final"] if f["seed"] == r["seed"])
    tc = {k: v for k, v in fin.items() if k != "seed"}
    r["curve"] = [reorder(c, tc) for c in r["curve"]]
    r["describe"] = reorder(r["describe"], g["describe"])
    r["versions"] = reorder(r["versions"], g["versions"])
    r["seeds"] = reorder(r["seeds"], g["seeds_record"])
    (out / f"{r['policy']}_s{r['seed']}_{r['lab']}_{r['n_runs']}.json").write_text(json.dumps(r))
    n += 1
print(lab, n, "rows rebuilt in", out)
