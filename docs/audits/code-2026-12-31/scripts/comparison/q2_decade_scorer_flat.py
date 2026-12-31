#!/usr/bin/env python3
"""Committed decade twin rows (twin/out/bench/runs/full_twin.*.jsonl): the common scorer's model error at years 1, 2,
5 and 10 against the stripes the arm had landed. If the scorer used an arm's data, a space-filling arm's error would
fall as its stripes grow tenfold; with 3,000 conditioned stripes it cannot."""
import collections, json
from pathlib import Path
import numpy as np
REPO = __import__("pathlib").Path(str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir())))
arms = collections.defaultdict(dict)
bad = collections.Counter()
for p in sorted((REPO / "twin/out/bench/runs").glob("full_twin.*.jsonl")):
    for l in p.read_text().splitlines():
        if not l.strip(): continue
        r = json.loads(l)
        if "reports" not in r:
            bad[(r.get("cfg", {}).get("arm"), r.get("status"))] += 1
            continue
        arms[r["cfg"]["arm"]][r["cfg"]["seed"]] = r
print("rows without reports (failed or other):", dict(bad))
pct = lambda x: 100 * (np.exp(x) - 1)
for a, S in sorted(arms.items()):
    line = []
    for y in ("1y", "2y", "5y", "10y"):
        reps = [r["reports"][y] for r in S.values() if y in r["reports"] and r["reports"][y].get("model_rmse_logH") is not None]
        if not reps: continue
        ns = np.median([x["model_n_stripes"] for x in reps])
        line.append(f"{y}: {ns:7.0f} stripes ({100 * min(1, 3000 / ns):3.0f} % used), error {pct(np.median([x['model_rmse_logH'] for x in reps])):5.0f} %, "
                    f"rec {100 * np.median([x['model_rec_frac'] for x in reps]):4.1f} %, best tested {100 * np.median([x['best_tested_frac'] for x in reps]):4.1f} % (n={len(reps)})")
    print(f"{a}  [{len(S)} seeds, horizon {sorted({r['cfg']['years'] for r in S.values()})}]")
    for l in line: print("     ", l)
