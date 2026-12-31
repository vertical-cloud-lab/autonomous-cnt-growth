"""econ_campaign.py runs the conventional case with policy 'random' (every forest asks for a test); the throughput
grid and the docs use 'random_mixed' (half). Show what that does to tested counts and the cost per tested forest."""
import sys, time
import numpy as np
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT)
from twin.campaign import run_one
from twin import econ as E

for pol in ("random", "random_mixed"):
    rows = []
    for seed in range(4):
        t0 = time.time()
        s, f = run_one("conventional", pol, seed=seed, years=5)
        Y = E.facility_years(s)
        grown = [round(Yi.forests) for Yi in Y]
        tested = [round(Yi.tested) for Yi in Y]
        per = [Yi.total()[1] / max(Yi.tested, 1e-9) for Yi in Y]
        backlog = len(f.waiting_test)
        rows.append((seed, grown, tested, per, backlog, time.time() - t0))
    print(f"policy {pol}:")
    for seed, g, t, per, b, w in rows:
        print(f"  seed {seed}: grown/yr {g}  tested/yr {t}  per tested ${[round(x) for x in per]}  untested backlog at 5 y {b}  ({w:.0f} s)")
    print(f"  mean per tested, years 2-5: ${np.mean([np.mean(r[3][1:]) for r in rows]):.1f}")
