#!/usr/bin/env python3
"""Why Conventional._close_sweep finds only 2 of a sweep's 10 runs (twin engine, furnace, no fill runs, seed 0):
for a few closed sweeps, the planned unit designs against the recipes the policy has on record when the sweep
closes (surrogates.Data 'runs': recipe_nominal after the facility's snapping to lots)."""
import os, sys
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
from twin.seeding import SeedRecord
from twin.truth import Truth

seed = 0
pol = P.make("conventional", seed=seed, seed_record=SeedRecord(seed, arm="conventional+conventional"), fill_idle=False)
orig_close, orig_plan = pol._close_sweep, pol._plan_sweep
plans, k = {}, [0]

def plan(offset=0):
    orig_plan(offset)
    plans[k[0]] = np.array([u for u, _, _ in pol.pending[-pol.sweep["n_runs"]:]])

def close():
    sw = pol.sweep
    j = P.NAMES.index(sw["factor"])
    runs = pol.data.get("runs")
    n_landed, n_runs_all = len(runs), pol.data.n_runs
    Up = plans[k[0]]
    if k[0] in (0, 3, 10, 11, 12, 13, 20):
        # which planned runs have a recorded twin (every coordinate close)
        hit = [bool(np.any(np.all(np.isclose(runs, u), 1))) for u in Up]
        # nearest recorded run to each planned run, and the coordinates that differ by more than isclose allows
        diffs = []
        for u in Up:
            i = int(np.argmin(np.abs(runs - u).sum(1)))
            bad = [P.NAMES[c] for c in range(len(u)) if not np.isclose(runs[i, c], u[c])]
            diffs.append(",".join(bad) or "-")
        print(f"sweep {k[0] + 1:2d} ({sw['factor']}, round {pol.round + 1}, span {pol.SPAN0 / 2 ** pol.round:.4f}): results on record "
              f"{n_runs_all} (start {sw['start']}, needs {sw['start'] + sw['n_runs']}); planned runs with an exact twin on record: "
              f"{sum(hit)} of {len(Up)}")
        print(f"      inputs where the nearest recorded run differs from each planned run: {diffs}")
        print(f"      baseline in unit terms: Fe {sw['base'][P.NAMES.index('Fe')]:.6f}, AlOx {sw['base'][P.NAMES.index('AlOx')]:.6f}; "
              f"recorded Fe values (unit) so far: {sorted(set(np.round(runs[:, P.NAMES.index('Fe')], 6)))[:8]}")
    if k[0] in (5, 12):
        last = runs[-sw["n_runs"]:]
        print(f"      sweep {k[0] + 1} planned {sw['factor']} levels (unit): {np.round(Up[:, j], 5).tolist()}")
        print(f"      the last {sw['n_runs']} runs on record, {sw['factor']} (unit): {np.round(last[:, j], 5).tolist()}")
        print(f"      physical: planned {np.round(P.S.from_unit(Up)[:, j], 3).tolist()}")
        print(f"      physical: on record {np.round(P.S.from_unit(last)[:, j], 3).tolist()}")
        iF, iA = P.NAMES.index("Fe"), P.NAMES.index("AlOx")
        ph = P.S.from_unit(last)
        print(f"      Fe (nm) on record for those runs: {np.round(ph[:, iF], 2).tolist()}; AlOx (nm): {np.round(ph[:, iA], 1).tolist()}")
        print(f"      planned Fe {P.S.from_unit(Up)[0, iF]:.2f} nm, AlOx {P.S.from_unit(Up)[0, iA]:.1f} nm")
    orig_close()
    k[0] += 1

pol._close_sweep, pol._plan_sweep = close, plan
s, f = TC.run_one(case="conventional", policy=pol, seed=seed, years=1.0, truth=Truth(seed=seed), score=True)

snap = [bool(h.get("snapped")) for h in f.history]
iF, iA = P.NAMES.index("Fe"), P.NAMES.index("AlOx")
fe_nom = np.array([np.asarray(h["recipe_nominal"], float)[iF] if not isinstance(h["recipe_nominal"], dict) else h["recipe_nominal"]["Fe"] for h in f.history])
fe_req = np.array([np.asarray(h["request"]["recipe"], float)[iF] for h in f.history])
al_nom = np.array([np.asarray(h["recipe_nominal"], float)[iA] if not isinstance(h["recipe_nominal"], dict) else h["recipe_nominal"]["AlOx"] for h in f.history])
al_req = np.array([np.asarray(h["request"]["recipe"], float)[iA] for h in f.history])
off = (np.abs(fe_nom - fe_req) > 1e-6) | (np.abs(al_nom - al_req) > 1e-6)
print(f"\nwhole year, {len(f.history)} results: runs flagged snapped {sum(snap)}; runs whose recorded film (Fe or AlOx) differs from the film requested: {int(off.sum())} "
      f"({100 * off.mean():.0f} %); by block of 40 results: {[int(off[i:i + 40].sum()) for i in range(0, len(off), 40)]}")
print("lots in the facility at the end (Fe nm, AlOx nm):", sorted({(round(v['Fe'], 2), round(v['AlOx'], 1)) for v in f.lots.values()}))
print("requested film -> recorded film, the ten most common pairs:")
import collections
c = collections.Counter((round(a, 2), round(b, 1), round(x, 2), round(y, 1)) for a, b, x, y in zip(fe_req, al_req, fe_nom, al_nom))
for kk, v in c.most_common(10): print("   requested Fe %.2f AlOx %.1f -> recorded Fe %.2f AlOx %.1f : %d runs" % (*kk, v))
