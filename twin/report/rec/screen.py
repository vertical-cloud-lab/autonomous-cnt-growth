#!/usr/bin/env python3
"""The screening table of the rules that spend runs (seeds 0 to 3, a year): recommended and best tested per seed,
confirmation runs, and the paired change against this runner's rerun of the fix as kept (``s30_sweep_rp``).

    python twin/report/rec/screen.py --rows twin/report/out_rec/rows/screen --out twin/report/out_rec/screen.md
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np

WORDS = {"s30_sweep_rp": "the fix as kept (rerun on this runner)",
         "rp_c8_top2": "top-two, pooled noise",
         "rp_c8_kg": "knowledge gradient, pooled noise",
         "rp_c8m_top2": "top-two, the model's noise",
         "rp_c8m16_top2": "top-two, the model's noise, 16 recipes in the pool",
         "rp_c8mw_top2": "top-two, the model's noise, plus the 2 tallest new sweep readings"}
YEAR = 365.25


def at(curve, day=YEAR):
    v = [x for d, x in curve if d <= day + 1e-9]
    return float(v[-1]) if v else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", default="0-3")
    a = ap.parse_args()
    lo, hi = (int(x) for x in a.seeds.split("-"))
    rows = {}
    for p in Path(a.rows).glob("*_y1_s*.json"):
        m = re.match(r"(.*)_y1_s(\d+)\.json$", p.name)
        if m and m.group(1) in WORDS and lo <= int(m.group(2)) <= hi:
            rows.setdefault(m.group(1), {})[int(m.group(2))] = json.loads(p.read_text())
    seeds = list(range(lo, hi + 1))
    base = {s: at(rows["s30_sweep_rp"][s]["best_curve"]) for s in seeds}
    L = ["| Rule | " + " | ".join(f"Seed {s}: recommended / best tested" for s in seeds)
         + " | Mean recommended | Paired change, points (seeds better / worse) | Confirmation runs, median of about "
         "3,000 |", "|---|" + "---|" * len(seeds) + "---|---|---|"]
    out = {}
    for arm in WORDS:
        if arm not in rows or set(rows[arm]) != set(seeds):
            continue
        r = rows[arm]
        rec = np.array([at(r[s]["best_curve"]) for s in seeds])
        bt = np.array([at(r[s]["best_tested_curve"]) for s in seeds])
        d = rec - np.array([base[s] for s in seeds])
        cf = [r[s].get("n_confirm_runs") or 0 for s in seeds]
        out[arm] = dict(rec=rec.round(5).tolist(), best_tested=bt.round(5).tolist(), mean=float(rec.mean()),
                        paired_points=float(100 * d.mean()), confirm_runs=cf)
        pc = "" if arm == "s30_sweep_rp" else f"{100 * d.mean():+.1f} ({int((d > 1e-9).sum())} / {int((d < -1e-9).sum())})"
        L.append(f"| {WORDS[arm]} (`{arm}`) | " + " | ".join(f"{100 * x:.1f} / {100 * y:.1f} %" for x, y in zip(rec, bt))
                 + f" | {100 * rec.mean():.1f} % | {pc} | {int(np.median(cf)):,} |")
    Path(a.out).write_text("\n".join(L) + "\n")
    Path(a.out).with_suffix(".json").write_text(json.dumps(out, indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
