import sys, time
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT)
from twin import econ as E
from twin import supply as S
for arm in ("autonomous", "conventional"):
    t0 = time.time()
    R = E.stock_report(arm, seeds=16, years=5)
    short = {r["item"]: (r["short_days_all_seeds"], r["seeds_with_a_shortage"]) for r in R["items"]}
    print(arm, f"{time.time() - t0:.0f} s; items {len(short)}; days short summed over seeds:",
          {k: v for k, v in short.items() if v[0] > 0} or "none")
# Market: lead draws come from one sequential generator, so the order of orders changes every later draw
it_a, it_b = S.ITEMS["cyl_h2"], S.ITEMS["cyl_ar"]
m1, m2 = S.Market("historical", seed=3), S.Market("historical", seed=3)
x1 = m1.lead_time(it_a, 10.0)[0]; y1 = m1.lead_time(it_b, 10.0)[0]
y2 = m2.lead_time(it_b, 10.0)[0]
print(f"same seed, argon order on day 10: {y1:.2f} d after one hydrogen order, {y2:.2f} d without it")
