#!/usr/bin/env python3
"""Finding Q on the published rows it reaches: the one-year tier-2 `proposed+sparse_hybrid` rows at seeds 4 and 8
(`twin/out/bench/runs/fix_child6.slice-twin-fix-chain-37.jsonl` and `-45.jsonl`, ORC, commit 5efdedb), whose model
was flat for their first few hundred runs.

Each seed was rerun for half a year at c0fa957 with the stall study's `twin/report/stall/rerun_twin.py` under the
portable pin, once unchanged and once with `patches/engine-cold-refit-after-collapse.patch` applied (rows in
`out/q_rows/`):

    git worktree add --detach /tmp/wt0 c0fa957 && cd /tmp/wt0
    PYTHONHASHSEED=0 python twin/report/stall/rerun_twin.py proposed+sparse_hybrid 4 --years 0.5 --out unpatched_s4.json
    (then the same in a worktree with the patch applied, and seed 8)

The unchanged rerun shows whether c0fa957 reproduces the published row (so that the change is the patch's); the row's
`best_curve` is the best recipe tested so far, as a share of the tallest. A half-year horizon has no model report
(those come at whole years); seed 8 was also run for the full year with the patch (`patched_s8_1y.json`).

    python q_rows_s4_s8.py > ../out/q_rows_s4_s8.txt
"""
import glob
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ROWS = HERE.parent / "out" / "q_rows"
DAYS = (30, 60, 90, 120, 150, 182.6)


def at(curve, day):
    v = 0.0
    for t, x in curve:
        if t <= day + 1e-9:
            v = x
    return v


pub = {}
for f in sorted(glob.glob(str(ROOT / "twin/out/bench/runs/fix_child6.slice-*.jsonl"))):
    for line in open(f):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("run_id") in ("twin_proposed+sparse_hybrid_s4_1y", "twin_proposed+sparse_hybrid_s8_1y"):
            pub[d["run_id"]] = (Path(f).name, d)

for s in (4, 8):
    fn, p = pub[f"twin_proposed+sparse_hybrid_s{s}_1y"]
    print(f"seed {s}: published {fn} (commit {p['code'].get('commit', '')[:7]}); year-end best tested "
          f"{p['best_curve'][-1][1]:.3f}, recommended {p['reports']['1y']['model_rec_frac']:.3f}")
    print("  best tested by day   " + "  ".join(f"{d:>6}" for d in DAYS) + "   engine fix log (kind, readings)")
    print("  published            " + "  ".join(f"{at(p['best_curve'], d):6.3f}" for d in DAYS))
    for tag, name in (("c0fa957, unchanged", f"unpatched_s{s}_183d.json"), ("c0fa957 + Q patch", f"patched_s{s}_183d.json")):
        q = json.loads((ROWS / name).read_text())
        assert q["env"]["pin"] == "portable" and q["code"]["commit"].startswith("c0fa957"), name
        same = all(at(q["best_curve"], d) == at(p["best_curve"], d) for d in DAYS)
        print(f"  {tag:<20} " + "  ".join(f"{at(q['best_curve'], d):6.3f}" for d in DAYS)
              + f"   {[(k[0], k[1]) for k in q['rerun']['fix_log']]}" + ("   (equal to published)" if same else ""))
    y1 = ROWS / f"patched_s{s}_1y.json"
    if y1.exists():
        q = json.loads(y1.read_text())
        assert q["env"]["pin"] == "portable" and q["code"]["dirty_files"] == ["simulation/campaign/engine.py"]
        r = q["reports"]["1y"]
        print(f"  one year with the Q patch: best tested {q['best_curve'][-1][1]:.3f} (published "
              f"{p['best_curve'][-1][1]:.3f}), recommended {r['model_rec_frac']:.3f} (published "
              f"{p['reports']['1y']['model_rec_frac']:.3f}), model RMSE {r['model_rmse_logH']:.3f} (published "
              f"{p['reports']['1y']['model_rmse_logH']:.3f}), results {r['results']} (published "
              f"{p['reports']['1y']['results']}); fix log {[(k[0], k[1]) for k in q['rerun']['fix_log']]}")
