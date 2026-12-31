import sys
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT)
from twin.campaign import run_one
from twin.facility import H_YEAR
for seed in (0, 1, 2):
    s, f = run_one("proposed", "random", seed=seed, years=5)
    starts = sorted(h["t_start_h"] for h in f.history)
    for y in (1, 2, 5):
        t1 = y * H_YEAR
        led = s["windows"][f"{y}y"]["use"]["carrier"]
        exact = sum(1 for t in starts if t < t1)
        print(f"seed {seed} window {y}y (ends {t1:.0f} h = day {t1/24:.2f}): ledger runs {led:.0f}, runs started before the end {exact}, extra {led - exact:+.0f}")
