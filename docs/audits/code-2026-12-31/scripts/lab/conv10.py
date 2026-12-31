import sys
import numpy as np
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT)
from twin.campaign import run_one
from twin import econ as E
for pol in ("random", "random_mixed"):
    tot, n, grown_runs = [], [], []
    for seed in range(6):
        s, f = run_one("conventional", pol, seed=seed, years=10)
        Y = E.facility_years(s)
        tot.append(sum(Yi.total()[1] for Yi in Y)); n.append(sum(Yi.tested for Yi in Y))
        grown_runs.append(s["windows"]["10y"]["use"]["carrier"])
    print(f"{pol:13s} 6 seeds x 10 y: runs {np.mean(grown_runs):,.0f}, tested {np.mean(n):,.0f}, total ${np.mean(tot):,.0f}, "
          f"per tested ${np.mean(tot) / np.mean(n):,.2f}")
