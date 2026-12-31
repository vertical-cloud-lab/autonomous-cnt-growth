#!/usr/bin/env python3
"""The stand-in's random-search arm: its published "best recipe" is the sparse GP's pick among tested stripes
(52 to 59 % of the maximum, and it falls after year 3). The rows do not keep the truth-judged best TESTED recipe, so
this estimates it: the tallest true stripe among N uniform random recipes (x 3 stripes), N = the arm's distinct recipes
by years 1, 5 and 10 (median runs from the ORC rows; after 11,708 runs the schedule grows each recipe 4 times), for
16 independent draws. Nothing is written into the repository."""
import sys
sys.dont_write_bytecode = True
import warnings
warnings.filterwarnings("ignore")
import numpy as np
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
sys.path.insert(0, REPO + "/simulation/campaign")
import virtual_lab as V

tr = V.Truth()
HMAX = 2531.5288281672583
runs = {1: 4184, 5: 26080, 10: 53184}                       # median runs by year (q4_baselines.out)
distinct = {y: (n if n <= 11708 else 11708 + (n - 11708) // 4) for y, n in runs.items()}
print("distinct recipes by year (schedule: 4 replicates of each design after 11,708 runs):", distinct)
out = {y: [] for y in runs}
allr = {y: [] for y in runs}
for s in range(16):
    rng = np.random.default_rng(1000 + s)
    U = rng.random((max(runs.values()), V.D))
    X = V.stripes(V.from_unit(U)).reshape(-1, V.D)
    H = np.asarray(tr.targets(X)["H"], float).reshape(-1, 3).max(1)
    for y in runs:
        out[y].append(H[:distinct[y]].max() / HMAX)
        allr[y].append(H[:runs[y]].max() / HMAX)
for y in runs:
    a, b = np.array(out[y]), np.array(allr[y])
    print(f"year {y:2d}: tallest true stripe among the arm's {distinct[y]:6d} distinct random recipes: median "
          f"{100 * np.median(a):.1f} % ({100 * np.quantile(a, .25):.1f} to {100 * np.quantile(a, .75):.1f}); if every "
          f"run were a new recipe ({runs[y]}): median {100 * np.median(b):.1f} %")
print("published for the arm (the sparse GP's pick among tested stripes): year 1 52 %, year 5 53.0 % (50.0 to 67.5), "
      "year 10 52.7 %")
