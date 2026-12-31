#!/usr/bin/env python3
"""The campaign-engine grid ("c70") rows in twin/out/bench/runs/: recompute the report's log-EI year
(96 % (88 to 97), 157 % (143 to 180), 7 of 12) from the committed rows with my own code, and measure
(a) how much cell time the 5,854-run "year" is on the engine's own clock (years_5854),
(b) how many first crossings of 95 % happen within one year of cell time, and how many seeds hold 95 % at the end,
(c) the run count at which a decade row's "1y" report is taken."""
import collections
import json
from pathlib import Path

import numpy as np

REPO = __import__("pathlib").Path(str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir())))
D = REPO / "twin/out/bench/runs"


def rows(p):
    out = []
    for line in p.read_text().splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def q(v, p):
    return float(np.quantile(np.asarray(v, float), p))


def nearest_rank(v, p):
    """twin/report/stats.py quantiles(): sorted value at index round(p * (n - 1)) with Python's rounding."""
    s = sorted(v)
    return s[int(round(p * (len(s) - 1)))]


files = collections.defaultdict(list)
for p in sorted(D.glob("*.jsonl")):
    files[p.name.split(".")[0]].append(p)

print("experiments:", {k: len(v) for k, v in files.items()})
for exp in ("initial", "engine_opt_1y", "full"):
    R = [r for p in files[exp] for r in rows(p) if r["cfg"].get("engine") == "campaign70"]
    arms = collections.defaultdict(dict)
    meta = collections.defaultdict(set)
    for r in R:
        key = (r["cfg"]["arm"], r["cfg"]["years"])
        if r["cfg"]["seed"] in arms[key]:
            print("  duplicate", exp, key, r["cfg"]["seed"])
        arms[key][r["cfg"]["seed"]] = r
        meta[key].add((r["code"]["commit"][:7], r["env"]["python"], r["env"]["cpu"]))
    print(f"\n=== {exp}: {len(R)} c70 rows")
    for key in sorted(arms, key=str):
        S = arms[key]
        if len(S) < 3:
            print(f"  {key}: {len(S)} seed(s) {sorted(S)} (skipped)")
            continue
        print(f"  {key}: n={len(S)} seeds {sorted(S)}")
        print("     made by:", sorted(meta[key]))
        rep = [S[s]["reports"]["1y"] for s in sorted(S)]
        nr = sorted({x["n_runs"] for x in rep})
        y58 = [x["years_5854"] for x in rep]
        rec = [100 * x["rec_frac"] for x in rep]
        err_all = [100 * (np.exp(x["rmse_logH"]) - 1) for x in rep]
        print(f"     '1y' report taken at n_runs {nr}; cell time for those runs on the engine's clock: "
              f"median {np.median(y58):.2f} years (min {min(y58):.2f}, max {max(y58):.2f})")
        print(f"     best recipe (recommended), % of max: np.median {np.median(rec):.1f} ({q(rec, .25):.1f} to "
              f"{q(rec, .75):.1f}); nearest rank {nearest_rank(rec, .5):.1f} ({nearest_rank(rec, .25):.1f} to "
              f"{nearest_rank(rec, .75):.1f})")
        print(f"     model error all inputs %: np.median {np.median(err_all):.0f} ({q(err_all, .25):.0f} to "
              f"{q(err_all, .75):.0f}); nearest rank {nearest_rank(err_all, .5):.0f} ({nearest_rank(err_all, .25):.0f} "
              f"to {nearest_rank(err_all, .75):.0f}); cover90 median {100 * np.median([x['cover90'] for x in rep]):.0f} %")
        # first crossing of 95 % on the kept recommendation curve, by run count and by cell-time years
        n_first, n_first_1y_cell, n_first_runs, hold_end, hold_at_report = 0, 0, 0, 0, 0
        detail = []
        for s in sorted(S):
            r = S[s]
            curve = r["result"]["rec_curve"]            # [n_runs, cell minutes, fraction] (decimated after 2,000 runs)
            wy = r["within_years"]["5pct"]
            rep1 = r["reports"]["1y"]
            end_runs = 5854
            c1 = [(n, cm, f) for n, cm, f in curve if n <= end_runs]
            cross = next(((n, cm) for n, cm, f in c1 if f >= 0.95), None)
            last = c1[-1][2]
            ymin_per_year = c1[-1][1] / rep1["years_5854"] if r["cfg"]["years"] == 1.0 else None
            n_first += wy is not None
            if r["cfg"]["years"] == 1.0:
                n_first_1y_cell += (wy is not None and wy <= 1.0)
            n_first_runs += cross is not None
            hold_end += last >= 0.95
            hold_at_report += rep1["rec_frac"] >= 0.95
            detail.append((s, wy, None if cross is None else cross[0], round(100 * last, 1),
                           round(100 * rep1["rec_frac"], 1), round(rep1["years_5854"], 2)))
        print(f"     within 5 %: row's within_years['5pct'] not None in {n_first} of {len(S)} (whole row); first crossing "
              f"at or before 5,854 runs on the kept curve in {n_first_runs}; of the row's crossings, within 1.0 year of "
              f"cell time: {n_first_1y_cell if key[1] == 1.0 else 'n/a'}; recommendation at or above 95 % at the '1y' "
              f"report: {hold_at_report} of {len(S)}")
        print("     seed, first crossing (cell-time years), first crossing (runs), last kept point by 5,854 runs %, "
              "'1y' report %, years_5854:")
        for d in detail:
            print("       ", d)
