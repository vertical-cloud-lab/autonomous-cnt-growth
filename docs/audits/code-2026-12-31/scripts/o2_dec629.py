#!/usr/bin/env python3
"""Finding O2 on DEC-629's rows: the twin check of the chosen fix (issue 72), rerun with the pending-runs patch.

DEC-629 checks the stall fix on child 2's truth: `proposed+sparse_hybrid~s30sweeprp` (the fix) against
`proposed+sparse_hybrid` (unchanged), seeds 0 and 2, one year, under the portable pin. Its numbers are in
`twin/report/out_stall/child2.json`. Here both arms were rerun at c0fa957 with
`patches/policies-sparse-pending.patch` applied (the arm counts the initial-design rows it has handed out and
conditions each decision on the runs still in flight), with the same command the stall study used:

    git worktree add --detach /tmp/wto2 c0fa957 && cd /tmp/wto2 && git apply <abs path>/policies-sparse-pending.patch
    PYTHONHASHSEED=0 python twin/report/stall/rerun_twin.py "proposed+sparse_hybrid~s30sweeprp" 0 --out fix_s0.json
    (and seed 2, and the arm "proposed+sparse_hybrid")

The rows are in `out/o2_rows/`. The recommended recipe is the row's `reports["1y"]["model_rec_frac"]` and the best
tested is `best_curve[-1]`, the fields `child2.json` reports (`rec`, `tested`). An unpatched control rerun of the
fix arm at seed 0 (`out/o2_rows/unpatched_fix_s0.json`, if present) shows whether this runner reproduces the
published row, so that the differences are the patch's.

    python o2_dec629.py [rows dir] > ../out/o2_dec629.txt
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ROWS = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "out" / "o2_rows"
PUB = json.loads((ROOT / "twin/report/out_stall/child2.json").read_text())


def summ(d):
    r = d["reports"]["1y"]
    return dict(rec=r["model_rec_frac"], tested=d["best_curve"][-1][1], rmse=r["model_rmse_logH"],
                cover90=r["model_cover90"], results=r["results"], fits=d["timing"]["n_fits"])


def main():
    print("DEC-629's twin check (child 2's truth, one year) with and without the O2 patch (pending runs)")
    print("arm order in child2.json: [fix (~s30sweeprp), unchanged]\n")
    keys = ("rec", "tested", "rmse", "cover90", "results", "fits")
    lead = {}
    for e in PUB:
        s = e["seed"]
        rows = {}
        for i, (arm, tag) in enumerate((("fix", "~s30sweeprp"), ("base", ""))):
            p = ROWS / f"{arm}_s{s}.json"
            if not p.exists():
                print(f"seed {s}: {p.name} missing")
                continue
            d = json.loads(p.read_text())
            assert d["run_id"] == f"twin_proposed+sparse_hybrid{tag}_s{s}_1y", d["run_id"]
            assert d["env"]["pin"] == "portable" and d["env"]["hash_pinned"], d["env"]
            assert d["code"]["commit"].startswith("c0fa957") and d["code"]["dirty_files"] == ["twin/policies.py"]
            rows[arm] = summ(d)
        print(f"seed {s}")
        print(f"  {'field':<9} {'fix, published':>15} {'fix, O2 patch':>14} {'change':>8}   "
              f"{'unchanged, pub.':>15} {'unchanged, O2':>14} {'change':>8}")
        for k in keys:
            pf, pu = e[k][0], e[k][1]
            nf, nu = rows["fix"][k], rows["base"][k]
            fmt = (lambda v: f"{v:.4f}") if k in ("rec", "tested", "rmse", "cover90") else (lambda v: f"{v:d}")
            dfx = nf - pf
            dun = nu - pu
            dfmt = (lambda v: f"{100 * v:+.1f} pt") if k in ("rec", "tested", "cover90") else (
                (lambda v: f"{v:+.3f}") if k == "rmse" else (lambda v: f"{v:+d}"))
            print(f"  {k:<9} {fmt(pf):>15} {fmt(nf):>14} {dfmt(dfx):>8}   {fmt(pu):>15} {fmt(nu):>14} {dfmt(dun):>8}")
        lead[s] = (100 * (e["rec"][0] - e["rec"][1]), 100 * (rows["fix"]["rec"] - rows["base"]["rec"]),
                   100 * (e["tested"][0] - e["tested"][1]), 100 * (rows["fix"]["tested"] - rows["base"]["tested"]))
        print()
    print("The fix's lead over the unchanged arm (points of the tallest):")
    for s, (rp, ro, tp, to) in lead.items():
        print(f"  seed {s}: recommended {rp:+.1f} published -> {ro:+.1f} with O2;   best tested {tp:+.1f} -> {to:+.1f}")
    ctl = ROWS / "unpatched_fix_s0.json"
    if ctl.exists():
        d = json.loads(ctl.read_text())
        ref = json.loads((ROOT / "twin/report/out_stall/rows/twin/twin_proposed+sparse_hybrid~s30sweeprp_s0_1y.json")
                         .read_text())
        same = {k: d.get(k) == ref.get(k) for k in ("best_curve", "reports", "within_years", "H_max_um")}
        same["n_fits"] = d["timing"]["n_fits"] == ref["timing"]["n_fits"]
        print(f"\nControl: the fix arm at seed 0 rerun at c0fa957 without the patch (dirty={d['code']['dirty']}):"
              f" recommended {summ(d)['rec']:.6f}, best tested {summ(d)['tested']:.6f};"
              f" equal to the published row field by field: {same}")
    else:
        print("\nControl rerun (unpatched fix arm, seed 0) not present.")


if __name__ == "__main__":
    main()
