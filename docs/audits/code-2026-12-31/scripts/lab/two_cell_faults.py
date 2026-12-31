"""Two cells: shared fault modes (robot, gas panel, ...) are drawn only on cell 0's runs (facility.py:346), so the
per-transfer and per-run robot faults (F01, F02) scale with half the transfers; and the indenter's calendar-hour
fault (F13) gets its own clock on every cell. Patch both in a copy of the method and compare."""
import sys, time
import numpy as np
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT)
from twin import facility as F
from twin.campaign import run_one

orig = F.Facility._modes

def patched(self, c_):
    out = []
    for m in self.P["faults"]:
        per_use = m["basis"] in ("per_run", "per_transfer")
        if m["stops"] == "indenter":
            if per_use or c_["k"] == 0:          # the shared indenter's clock runs once
                out.append(m)
        elif not self._shared(m) or c_["k"] == 0 or per_use:   # robot faults scale with every cell's transfers
            out.append(m)
    return out

case = sys.argv[1] if len(sys.argv) > 1 else "two_cells_hotel144"
years = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
seeds = range(int(sys.argv[3]) if len(sys.argv) > 3 else 3)
res = {}
for name, fn in (("as coded", orig), ("patched", patched)):
    F.Facility._modes = fn
    rows = []
    for s in seeds:
        t0 = time.time()
        summ, fac = run_one(case, "random", seed=s, years=years)
        flt = summ["faults"]
        rows.append(dict(tested=summ["per_operating_year"]["forests_tested"], F01=flt.get("F01", 0), F02=flt.get("F02", 0),
                         F13=flt.get("F13", 0), F14=flt.get("F14", 0), runs=summ["counts"].get("runs_started", 0),
                         wall=time.time() - t0, shared=summ["cell_state_h"].get("held by a shared fault or task", 0.0)))
    res[name] = rows
    print(name, [(round(r["tested"]), r["F01"], r["F02"], r["F13"], r["runs"], round(r["shared"]), round(r["wall"])) for r in rows], flush=True)
F.Facility._modes = orig
a = np.array([r["tested"] for r in res["as coded"]]); b = np.array([r["tested"] for r in res["patched"]])
print(f"{case}, {years:g} y, seeds {list(seeds)}: tested per operating year as coded {a.mean():.0f}, patched {b.mean():.0f}, "
      f"paired difference {np.mean(b - a):+.0f} ({100 * np.mean(b / a - 1):+.1f} %)")
for k in ("F01", "F02", "F13", "F14"):
    print(f"  {k} faults over {years:g} y: as coded {np.mean([r[k] for r in res['as coded']]):.1f}, patched {np.mean([r[k] for r in res['patched']]):.1f}")
