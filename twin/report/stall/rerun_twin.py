#!/usr/bin/env python3
"""Rerun one twin bench row on this checkout under the portable pin and keep the whole row (issue 72, 2026-12-31).

    PYTHONHASHSEED=0 python twin/report/stall/rerun_twin.py conventional+sparse_hybrid 15 --out /tmp/rows/c15.json \
        [--ref twin/out/bench/runs/fix_child6.slice-twin-fix-chain-60.jsonl]

``twin/bench.py`` ``simulate`` (engine "twin", one year unless ``--years``), the row written as JSON. With ``--ref``
(a committed slice file holding the same run id) it also says whether the row matches the committed one: the best
recipe tested along the year, the run counts and the number of model fits, field by field. Used to check that the
sparse GP's Cholesky fix (simulation/campaign/engine.py ``build_sparse``) leaves rows that never failed as they were,
and to finish the four tier-2 rows that failed. The row's ``fix_log`` lists every time the fix acted (``engine.FIX_LOG``).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import twin.repro as R  # noqa: E402

R.apply()
from twin import bench as B  # noqa: E402


def compare(row, ref):
    out = {}
    for k in ("best_curve", "within_years", "H_max_um"):
        out[k] = row.get(k) == ref.get(k)
    rr, fr = row.get("result") or {}, ref.get("result") or {}
    for k in ("best_so_far_H_um", "counts", "utilization"):
        out["result." + k] = rr.get(k) == fr.get(k)
    out["reports"] = row.get("reports") == ref.get("reports")
    out["n_fits"] = (row.get("timing") or {}).get("n_fits") == (ref.get("timing") or {}).get("n_fits")
    out["n_decisions"] = (row.get("timing") or {}).get("n_decisions") == (ref.get("timing") or {}).get("n_decisions")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arm")
    ap.add_argument("seed", type=int)
    ap.add_argument("--years", type=float, default=1.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref", default=None)
    a = ap.parse_args()
    c = B.cfg("twin", a.arm, a.seed, a.years)
    t0 = time.time()
    r = B.simulate(c)
    r = dict(run_id=B.run_id(c), cfg=c, **{k: v for k, v in r.items() if k not in ("run_id", "cfg")})
    import engine as E   # loaded by the bench (simulation/campaign on the path)
    r["rerun"] = dict(wall_s=round(time.time() - t0, 1), code=R.code(), pin=R.STATE.get("pin"),
                      fix_log=list(getattr(E, "FIX_LOG", ["no FIX_LOG: old engine"])))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(r, default=str) + "\n")
    msg = dict(run_id=r["run_id"], wall_s=r["rerun"]["wall_s"], best_end=(r.get("best_curve") or [[None, None]])[-1],
               fix_log=r["rerun"]["fix_log"])
    if a.ref:
        for line in Path(a.ref).read_text().splitlines():
            ref = json.loads(line)
            if ref.get("run_id") == r["run_id"]:
                msg["matches_ref"] = compare(r, ref)
                break
    print(json.dumps(msg, default=str))


if __name__ == "__main__":
    main()
