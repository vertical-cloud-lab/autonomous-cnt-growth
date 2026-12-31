#!/usr/bin/env python3
"""The hand-run lab in the twin engine at the audited code (child 1's conventional case with child 4's Conventional
policy), one year of one seed: how many sweeps close, how many move the baseline, when the truth-judged best tested
recipe last improves, with the furnace's idle slots filled (the default when the facility has a clock) or not.
Usage: q4_twin_conventional.py <seed> <fill: auto|off> [years]. One thread; nothing written into the repository."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
sys.path.insert(0, REPO)
import warnings
warnings.filterwarnings("ignore")
import json
import numpy as np
import torch
torch.set_num_threads(1)
from twin import campaign as TC
from twin import policies as P
from twin.seeding import SeedRecord
from twin.truth import Truth

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
fill = sys.argv[2] if len(sys.argv) > 2 else "auto"
years = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
hmax = json.load(open(REPO + "/twin/out/bench/oracle_H.json"))["seeds"][str(seed)]["H_max_um"]
kw = {} if fill == "auto" else dict(fill_idle=False)
pol = P.make("conventional", seed=seed, seed_record=SeedRecord(seed, arm="conventional+conventional"), **kw)
log = []
orig = pol._close_sweep

def close():
    sw = pol.sweep
    j = P.NAMES.index(sw["factor"])
    runs, yrun = pol.data.get("runs"), pol.data.get("yrun")
    found = 0
    for lv in sw["levels"]:
        m = np.isclose(runs[:, j], lv) & np.all(np.isclose(np.delete(runs, j, 1), np.delete(sw["base"], j)), 1)
        found += int((m & np.isfinite(yrun)).sum())
    before = pol.base.copy()
    span = pol.SPAN0 / 2 ** pol.round
    orig()
    log.append(dict(factor=sw["factor"], round=pol.round, span=span, planned=sw["n_runs"], found=found,
                    moved=bool(np.any(np.abs(pol.base - before) > 1e-12))))
pol._close_sweep = close
t0 = time.time()
s, f = TC.run_one(case="conventional", policy=pol, seed=seed, years=years, truth=Truth(seed=seed), score=True)
best = s["best_so_far_H_um"]
w = s["windows"][f"{int(years)}y"] if f"{int(years)}y" in s["windows"] else list(s["windows"].values())[-1]
print(f"seed {seed}, fill {fill}, {years:g} year(s): ready day {s['ready_day']}, forests grown {w['forests_grown']}, tested "
      f"{w['forests_tested']}, fill runs proposed {pol.n_fill} [{time.time() - t0:.0f} s]")
print(f"  sweeps closed {len(log)}; sweeps whose runs were all found by _close_sweep: "
      f"{sum(l['found'] >= l['planned'] for l in log)}; none found: {sum(l['found'] == 0 for l in log)}; "
      f"baseline moved in {sum(l['moved'] for l in log)}")
print("  runs found per closed sweep (planned 10):", [l["found"] for l in log])
print("  span of each closed sweep (unit range):", [round(l["span"], 4) for l in log])
print(f"  best tested recipe (truth-judged): {100 * best[-1][1] / hmax:.1f} % of the maximum, last improved on day "
      f"{best[-1][0] / 24:.0f}; improvements: {[(round(t / 24), round(100 * b / hmax, 1)) for t, b in best]}")
