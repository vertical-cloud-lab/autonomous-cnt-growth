"""(a) Ledger.window (facility.py:214-216) sums whole days a..ceil(t1/24)-1, so the '1y' window (t1 = 8766 h) also takes
day 365 (8760-8784 h), while results are cut at t1 exactly. (b) An aborted run takes its full gas out of the cylinder
(facility.py:851-852) but books only the used fraction in the ledger (line 932)."""
import sys
import numpy as np
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT)
from twin.campaign import run_one
from twin.facility import H_YEAR, GAS_KEY

s, f = run_one("proposed", "random", seed=0, years=2, record_events=True)
runs = [e for e in f.events if e["what"] == "run"]
for y in (1, 2):
    t1 = y * H_YEAR
    led = s["windows"][f"{y}y"]["use"]["carrier"]
    exact = sum(1 for e in runs if e["t0_h"] < t1)
    print(f"window {y}y ends at {t1:.0f} h: ledger 'carrier' (runs) {led:.0f}, runs started before {t1:.0f} h {exact}, "
          f"extra {led - exact:.0f} ({100 * (led / exact - 1):+.2f} %); results counted {s['windows'][f'{y}y']['results']}")
# gas: cylinder content removed vs ledger
ab = [e for e in runs if e["fault"]]
full = {g: 0.0 for g in GAS_KEY.values()}
print(f"aborted runs in 2 y: {len(ab)} of {len(runs)}")
used_led = {k: s["windows"]["2y"]["use"].get(f"gas_sL.{k}", 0.0) for k in GAS_KEY.values()}
for g, k in GAS_KEY.items():
    cyl = f.cylinders.get(g, 0.0)
    usable = f.gas[g]["usable_L"]
    print(f"  {g:9s}: ledger {used_led[k]:9.0f} sL = {used_led[k] / usable:5.1f} cylinders' usable gas; cylinders changed {cyl:4.0f}"
          f" (+{f.gas[g]['connected']} connected at the start)")
