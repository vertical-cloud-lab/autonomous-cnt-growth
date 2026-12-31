#!/usr/bin/env python3
"""twin/POLICIES.md tables recomputed from twin/out/policies/rows_*_140.jsonl with plain numpy (final point of each
row's curve): median and quartiles of the recommended recipe (% of the seed's true maximum), median RMSE of ln H and
90 % coverage, seeds within 5 % (first crossing of rec_frac on the row's curve, and still within 5 % at the end)."""
import collections, json
from pathlib import Path
import numpy as np
REPO = __import__("pathlib").Path(str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir())))
for name in ("rows_truth2_140.jsonl", "rows_virtual_140.jsonl"):
    L = [json.loads(l) for l in (REPO / "twin/out/policies" / name).read_text().splitlines() if l.strip()]
    arms = collections.defaultdict(dict)
    meta = collections.Counter()
    for r in L:
        arms[r["policy"]][r["seed"]] = r
        meta[((r.get("code") or {}).get("commit", "no code key")[:7], (r.get("versions") or {}).get("python"), r["n_runs"], r["batch"], r["lab"])] += 1
    print(f"\n{name}: {len(L)} rows; (commit, python, runs, batch, lab) -> rows: {dict(meta)}")
    print(f"  {'arm':28s} n  seeds        rec % median (np q25-q75) [nanpercentile as the repo]   rmse   cover  "
          f"within5 first/held   decisions   H_max distinct")
    for a, S in sorted(arms.items(), key=lambda kv: -np.median([r['curve'][-1]['rec_frac'] for r in kv[1].values()])):
        fin = [r["curve"][-1] for _, r in sorted(S.items())]
        rec = np.array([100 * f["rec_frac"] for f in fin])
        first = sum(any(c["rec_frac"] >= 0.95 for c in r["curve"]) for r in S.values())
        held = int(np.sum(rec >= 95))
        print(f"  {a:28s} {len(S):2d} {min(S)}-{max(S)} {'':6s} {np.median(rec):5.1f} ({np.quantile(rec, .25):.1f}-"
              f"{np.quantile(rec, .75):.1f})   {np.median([f['rmse'] for f in fin]):.2f}   "
              f"{np.median([f['cover90'] for f in fin]):.2f}   {first}/{held}   "
              f"{np.median([len(r['curve']) for r in S.values()]):.0f}   "
              f"{len({round(r['H_max_um'], 1) for r in S.values()})}")
