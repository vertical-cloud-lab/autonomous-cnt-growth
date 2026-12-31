#!/usr/bin/env python3
"""Finding Q on DEC-629's seed-2 rows: under the pin the cold-refit patch acts once there, at 123 readings
(`out/twin_first_fit_patched_pin.txt`), so both arms of DEC-629's twin check at seed 2 change.

Both arms rerun for a year at c0fa957 with `patches/engine-cold-refit-after-collapse.patch` applied (and nothing
else), with the stall study's `twin/report/stall/rerun_twin.py` under the portable pin (rows in `out/q_rows/`):

    PYTHONHASHSEED=0 python twin/report/stall/rerun_twin.py "proposed+sparse_hybrid~s30sweeprp" 2 --out dec629_fix_s2.json
    PYTHONHASHSEED=0 python twin/report/stall/rerun_twin.py "proposed+sparse_hybrid" 2 --out dec629_base_s2.json

Compared with `twin/report/out_stall/child2.json` (recommended recipe `reports["1y"]["model_rec_frac"]`, best
tested `best_curve[-1]`). At seed 0 the patch doesn't act in the first 450 runs (`out/twin_first_fit_patched_pin.txt`).

    python q_dec629_s2.py > ../out/q_dec629_s2.txt
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ROWS = HERE.parent / "out" / "q_rows"
pub = {e["seed"]: e for e in json.loads((ROOT / "twin/report/out_stall/child2.json").read_text())}[2]
out = {}
for arm, tag in (("fix", "~s30sweeprp"), ("base", "")):
    d = json.loads((ROWS / f"dec629_{arm}_s2.json").read_text())
    assert d["run_id"] == f"twin_proposed+sparse_hybrid{tag}_s2_1y" and d["env"]["pin"] == "portable"
    assert d["code"]["commit"].startswith("c0fa957") and d["code"]["dirty_files"] == ["simulation/campaign/engine.py"]
    r = d["reports"]["1y"]
    out[arm] = dict(rec=r["model_rec_frac"], tested=d["best_curve"][-1][1], rmse=r["model_rmse_logH"],
                    cover90=r["model_cover90"], results=r["results"], fits=d["timing"]["n_fits"],
                    fix_log=[(k[0], k[1]) for k in d["rerun"]["fix_log"]])
print("DEC-629, seed 2, one year: published (c0fa957 = 4f03218's code tree) and with the cold-refit patch only")
print(f"  {'field':<8} {'fix, published':>15} {'fix, Q patch':>13}   {'unchanged, pub.':>15} {'unchanged, Q':>13}")
for i, k in enumerate(("rec", "tested", "rmse", "cover90", "results", "fits")):
    f = (lambda v: f"{v:.4f}") if k in ("rec", "tested", "rmse", "cover90") else (lambda v: f"{v:d}")
    print(f"  {k:<8} {f(pub[k][0]):>15} {f(out['fix'][k]):>13}   {f(pub[k][1]):>15} {f(out['base'][k]):>13}")
print(f"  engine fix log: fix {out['fix']['fix_log']}, unchanged {out['base']['fix_log']}")
lp = 100 * (pub["rec"][0] - pub["rec"][1])
lq = 100 * (out["fix"]["rec"] - out["base"]["rec"])
print(f"The fix's lead in the recommended recipe: {lp:+.1f} points published, {lq:+.1f} with the cold-refit patch")
