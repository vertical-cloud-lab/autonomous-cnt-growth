"""The local exact-GP recommendation (standin.LocalRecommend, k=32, n=300, every 4 decisions) and its sticky version
(``keep_last``) replayed through a year on one full data log, with what it saw at each pick: whether the best recipe
tested so far is among its candidates (the 32 highest sparse-GP means and the stripes of the 32 tallest readings),
its local mean there against the pick's, and how many of the 300 readings it fits lie near each (issue 72,
recommendation study, step 2: why the local rules found seed 0's peak and lost it).

    python twin/report/rec/lrec_trace.py /tmp/rec/rebuilt_full/s30_sweep_rp_rebuilt_y1_s0.npz --out trace.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay as R  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--out", required=True)
    ap.add_argument("--every", type=int, default=4)
    ap.add_argument("--from-day", type=float, default=0.0)
    a = ap.parse_args()
    d = R.load(a.log)
    Hmax, seed = float(d["meta"]["Hmax"]), int(d["meta"]["seed"])
    days, htrue = d["d_day"], d["htrue"]
    rows, last = [], {False: None, True: None}
    calls = 0
    for k in range(len(days)):
        if days[k] < a.from_day or days[k] > R.DAYS[-1] + 1e-9:
            continue
        calls += 1
        if (calls - 1) % a.every:
            continue
        n = int(d["d_n_end"][k])
        row = dict(k=k, day=round(float(days[k]), 3), best_tested=round(float(htrue[:n].max() / Hmax), 5),
                   default=round(float(htrue[int(d["d_j_def"][k])] / Hmax), 5))
        for keep in (False, True):
            j, inf = R.rule_lrec(d, k, seed=10_000 * seed + k, last=last[keep] if keep else None)
            last[keep] = j
            row["keep" if keep else "plain"] = dict(frac=round(float(htrue[j] / Hmax), 5), **inf)
        rows.append(row)
        print(row["day"], row["best_tested"], row["default"], row["plain"]["frac"], row["plain"]["best_in_cand"],
              row["keep"]["frac"], row["keep"]["best_in_cand"], row["keep"]["m_best_minus_pick"], flush=True)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(dict(log=Path(a.log).name, seed=seed, every=a.every, rows=rows), indent=1) + "\n")
