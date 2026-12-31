#!/usr/bin/env python3
"""What-if on the twin's hand-run lab (conventional case + child 4's Conventional policy, one year): the same
campaign when the wafer cabinet never runs out of any of the ten default catalyst lots, against the code as it is.
As it is, the cabinet starts with an equal share of ten lots and new cleanroom batches follow the facility's rule
(twin/facility.py _choose_lot, _take_coupon), and the policy moves each request to the nearest lot that happens to be
in the hotel (twin/policies.py snap): when the baseline's lot (Fe 3 nm on 30 nm Al2O3) is out, sweeps run on another
film and _close_sweep, which matches runs to the baseline exactly, drops them.
Usage: q4_twin_conventional_wafers.py <first seed> <last seed>. One thread; nothing written into the repository."""
import os, sys, time, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
sys.path.insert(0, REPO)
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import torch
torch.set_num_threads(1)
from twin import campaign as TC
from twin import policies as P
from twin.facility import Facility
from twin.seeding import SeedRecord
from twin.truth import Truth

ORC = json.load(open(REPO + "/twin/out/bench/oracle_H.json"))["seeds"]
ROWS = {}
import glob
for p in glob.glob(REPO + "/twin/report/out/twin/rows/*.jsonl"):
    if p.endswith(".errors.jsonl"): continue
    for l in open(p).read().splitlines():
        if l.strip():
            r = json.loads(l)
            if r["cfg"]["arm"] == "conventional+conventional":
                ROWS[r["cfg"]["seed"]] = r["reports"]["1y"]


def one(seed, fill, plenty):
    kw = {} if fill else dict(fill_idle=False)
    pol = P.make("conventional", seed=seed, seed_record=SeedRecord(seed, arm="conventional+conventional"), **kw)
    log = []
    orig = pol._close_sweep

    def close():
        sw = pol.sweep
        j = P.NAMES.index(sw["factor"])
        runs, yrun = pol.data.get("runs"), pol.data.get("yrun")
        found = sum(int((np.isclose(runs[:, j], lv) & np.all(np.isclose(np.delete(runs, j, 1), np.delete(sw["base"], j)), 1)
                         & np.isfinite(yrun)).sum()) for lv in sw["levels"])
        before = pol.base.copy()
        orig()
        log.append((found >= sw["n_runs"], bool(np.any(np.abs(pol.base - before) > 1e-12))))
    pol._close_sweep = close
    truth = Truth(seed=seed)
    f = Facility(TC.CASES["conventional"], seed, truth, pol, 365.25)
    if plenty:
        for k in list(f.cabinet):
            f.cabinet[k] = 10 ** 6
    f.run()
    best = TC.best_so_far(f.history, truth)
    ok = [h for h in f.history if h["obs"].get("ok", True) and h["t_result_h"] <= 365.25 * 24]
    iF = P.NAMES.index("Fe")
    off = sum(abs(float(np.asarray(h["request"]["recipe"], float)[iF]) - 3.0) > 1e-6 for h in ok
              if "Fe at level" not in str(h["request"].get("why", "")))
    return dict(grown=len(ok), best=100 * best[-1][1] / ORC[str(seed)]["H_max_um"], last=best[-1][0] / 24, closed=len(log),
                all_found=sum(a for a, _ in log), moved=sum(b for _, b in log), off_film=off)


a, b = int(sys.argv[1]), int(sys.argv[2])
t0 = time.time()
print("seed | as coded, no fill runs (the README table's rows): grown, best %, [row], sweeps closed/all runs found/moved, "
      "runs off the baseline film outside Fe sweeps | cabinet never empty, no fill | cabinet never empty, fill (default)")
out = {}
for s in range(a, b + 1):
    r0, r1, r2 = one(s, False, False), one(s, False, True), one(s, True, True)
    out[s] = (r0, r1, r2)
    row = ROWS.get(s)
    chk = "" if row is None else f"[row {row['forests_grown']}, {100 * row['best_tested_frac']:.1f}]"
    f = lambda r: f"{r['grown']:4d}, {r['best']:5.1f} %, {r['closed']}/{r['all_found']}/{r['moved']}, off-film {r['off_film']:3d}, last day {r['last']:.0f}"
    print(f"s{s:2d} | {f(r0)} {chk} | {f(r1)} | {f(r2)}   [{time.time() - t0:.0f} s]", flush=True)
json.dump({str(k): v for k, v in out.items()}, open(os.path.join(os.environ.get("AUDIT_SCRATCH", "/tmp"), f"q4_twin_conventional_wafers_{a}_{b}.json"), "w"))
