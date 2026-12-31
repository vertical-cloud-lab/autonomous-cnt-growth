#!/usr/bin/env python3
"""'Seeds within 5 % of the maximum': the published count is seeds whose recommendation EVER reached 95 % by the day
(first crossing; compare.time_to, search_fix.within, standin hits). The recommendation is not monotone, so this
counts, from the committed ORC rows, how many of those seeds are within 5 % AT the day, for every arm and for
levels 5 %, 2 %."""
import json
from pathlib import Path
import numpy as np
REPO = __import__("pathlib").Path(str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir())))
D = REPO / "twin/report/out_engine_fix/rows_orc"
arms = {}
for p in sorted(D.glob("*.json")):
    r = json.loads(p.read_text())
    arms.setdefault(p.name.rsplit("_s", 1)[0], {})[r["seed"]] = r

def at(r, day):
    v = 0.0
    for d, f in r["best_curve"]:
        if d <= day + 1e-9: v = f
        else: break
    return v

def ever(r, day, lvl):
    return any(f >= lvl - 1e-12 for d, f in r["best_curve"] if d <= day + 1e-9)

print(f"{'arm':18s} {'year':>4s} | within 5 %: ever / at the day | within 2 %: ever / at the day | median share at the day")
for name, S in arms.items():
    hz = next(iter(S.values()))["horizon_days"]
    for y in (1, 2, 5, 10):
        day = 365.25 * y
        if day > hz + 1: continue
        e5 = sum(ever(r, day, .95) for r in S.values()); h5 = sum(at(r, day) >= .95 for r in S.values())
        e2 = sum(ever(r, day, .98) for r in S.values()); h2 = sum(at(r, day) >= .98 for r in S.values())
        print(f"{name:18s} {y:4d} | {e5:2d} of {len(S)} / {h5:2d} of {len(S)}            | {e2:2d} of {len(S)} / {h2:2d} of {len(S)}"
              f"            | {100 * np.median([at(r, day) for r in S.values()]):.1f} %")
# how far a recommendation falls after its first crossing of 95 %
print("\nlargest fall after the first crossing of 95 % (percentage points of the maximum), by arm: median over the seeds that crossed, and the worst seed")
for name, S in arms.items():
    falls = []
    for r in S.values():
        c = r["best_curve"]
        i = next((i for i, (d, f) in enumerate(c) if f >= .95), None)
        if i is not None:
            falls.append(100 * (0.95 - min(f for d, f in c[i:])))
    if falls:
        print(f"  {name:18s} seeds that crossed {len(falls):2d}: median fall below 95 % {np.median(falls):5.1f} points, worst {max(falls):5.1f}; seeds that never fell back under 95 %: {sum(f <= 0 for f in falls)}")
