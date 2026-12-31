#!/usr/bin/env python3
"""The sweep-diagnostic rows behind the README's "1,381 % against 530 %" (twin/report/out/twin/diag_sweeps/rows.jsonl):
how many stripes each arm had landed at day 365 against the scorer's 3,000."""
import collections, json
import numpy as np
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
arms = collections.defaultdict(list)
for l in open(REPO + "/twin/report/out/twin/diag_sweeps/rows.jsonl").read().splitlines():
    if l.strip():
        r = json.loads(l)
        if "reports" in r:
            arms[r["cfg"]["arm"]].append(r)
for a, R in arms.items():
    rep = [r["reports"]["1y"] for r in R]
    ns = [x["model_n_stripes"] for x in rep]
    print(f"{a:28s} n={len(R)} stripes at day 365: median {np.median(ns):.0f}; rows over the scorer's 3,000: "
          f"{sum(n > 3000 for n in ns)} of {len(R)}; share the scorer conditions on: {100 * min(1, 3000 / np.median(ns)):.0f} %; "
          f"model error {100 * (np.exp(np.median([x['model_rmse_logH'] for x in rep])) - 1):.0f} %, coverage "
          f"{100 * np.median([x['model_cover90'] for x in rep]):.0f} %")
