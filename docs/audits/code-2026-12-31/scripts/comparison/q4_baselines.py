#!/usr/bin/env python3
"""Question 4 (baselines), from the committed ORC stand-in rows and the stand-in truth:
(a) each arm's runs by year, ready day, and median best recipe (the recommendation, % of the true maximum) over time;
(b) the true height of BYU's baseline recipe (where every one-factor-at-a-time arm starts) against the recipes the
    optimizer and random arms start from (scrambled Sobol), on the stand-in truth: how big a head start it is;
(c) the day each cell arm's recommendation first passes the baseline's true height.
Nothing is written into the repository."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np

REPO = __import__("pathlib").Path(str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir())))
D = REPO / "twin/report/out_engine_fix/rows_orc"
arms = {}
for p in sorted(D.glob("*.json")):
    r = json.loads(p.read_text())
    name = p.name.rsplit("_s", 1)[0]
    arms.setdefault(name, {})[r["seed"]] = r


def at(r, day):
    v = 0.0
    for d, f in r["best_curve"]:
        if d <= day + 1e-9:
            v = f
        else:
            break
    return v


Y = 365.25
print("(a) arm: seeds, median ready day, median runs by the end, decisions; median recommendation (% of the global "
      "maximum) at year 0.25, 0.5, 1, 2, 3, 5, 10")
for name, S in arms.items():
    hz = next(iter(S.values()))["horizon_days"]
    line = []
    for y in (0.25, 0.5, 1, 2, 3, 5, 10):
        if y * Y <= hz + 1:
            line.append(f"y{y}: {100 * np.median([at(r, y * Y) for r in S.values()]):.1f}")
    print(f"  {name:18s} n={len(S)} ready {np.median([r['ready_day'] for r in S.values()]):5.1f} runs "
          f"{np.median([r['n_runs'] for r in S.values()]):7.0f} lost {np.median([r['n_fault'] for r in S.values()]):5.0f} "
          f"decisions {np.median([r['n_decisions'] for r in S.values()]):5.0f} | " + "  ".join(line))
    q = next(iter(S.values()))["quality"]
    by = {}
    for r in S.values():
        for qq in r["quality"]:
            by.setdefault(qq["day"], []).append(qq["n_runs"])
    print("      median runs by day:", {d: int(np.median(v)) for d, v in sorted(by.items()) if d in (365, 730, 1096, 1826, 3652)})

sys.path.insert(0, str(REPO / "simulation/campaign"))
import warnings
warnings.filterwarnings("ignore")
from scipy.stats import qmc
import virtual_lab as V

tr = V.Truth()
Hmax = next(iter(arms["auto_y10"].values()))["H_max_um"]
xb = V.byu_baseline()
Hb = float(np.asarray(tr.targets(xb)["H"], float)[0])
print(f"\n(b) BYU baseline recipe: true height {Hb:.1f} um = {100 * Hb / Hmax:.1f} % of the global maximum {Hmax:.1f} um")
# its three stripes (the cell's wedge), middle one is the recipe itself
Xs = V.stripes(xb)[0]
Hs = np.asarray(tr.targets(Xs)["H"], float)
print("    its three stripes in the cell (Fe / 1.5, Fe, Fe x 1.5):", [f"{100 * h / Hmax:.1f} %" for h in Hs])
U = qmc.Sobol(V.D, scramble=True, seed=123).random(16384)
H = np.asarray(tr.targets(V.from_unit(U))["H"], float)
print(f"    16,384 scrambled-Sobol recipes over the cell's box: median {100 * np.median(H) / Hmax:.2f} %, 90th pct "
      f"{100 * np.quantile(H, .9) / Hmax:.1f} %, 99th {100 * np.quantile(H, .99) / Hmax:.1f} %, best "
      f"{100 * H.max() / Hmax:.1f} %; share of random recipes taller than the baseline: {100 * np.mean(H > Hb):.2f} %")
best7 = []
for s in range(16):
    init = qmc.Sobol(V.D, scramble=True, seed=99_000 + s).random(8)[:7]
    Xi = V.stripes(V.from_unit(init)).reshape(-1, V.D)
    best7.append(float(np.max(np.asarray(tr.targets(Xi)["H"], float))) / Hmax)
print(f"    the optimizer arms' first batch (7 Sobol recipes, seed 99,000 + s; best true stripe): median "
      f"{100 * np.median(best7):.1f} % (min {100 * min(best7):.1f}, max {100 * max(best7):.1f}); seeds whose first "
      f"batch holds a stripe taller than the baseline: {sum(b > Hb / Hmax for b in best7)} of 16")

print("\n(c) first day the recommendation passes the BYU baseline's true height, and days after the lab's ready day:")
for name in ("auto_y10", "auto~list_y10", "auto_random_y10", "auto_ofat_y5"):
    S = arms[name]
    first, rel = [], []
    for r in S.values():
        d = next((d for d, f in r["best_curve"] if f > Hb / Hmax), None)
        first.append(np.inf if d is None else d)
        rel.append(np.inf if d is None else d - r["ready_day"])
    print(f"  {name:18s} median day {np.median(first):7.1f} ({np.median(rel):6.1f} days after ready); never: "
          f"{sum(np.isinf(first))} of {len(S)}; first curve point (median): "
          f"{100 * np.median([r['best_curve'][0][1] for r in S.values()]):.1f} % at day "
          f"{np.median([r['best_curve'][0][0] for r in S.values()]):.1f}")
