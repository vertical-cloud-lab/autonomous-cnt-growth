"""Planned tasks that do not block the cell (facility.py:1270-1274) book a person but no part, so their parts never
reach the ledger (parts.<MT id>) that econ.from_facility prices; faults that need no part (F15, F16) book none either."""
import sys
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT)
from twin.campaign import run_one
from twin import econ as E

s, f = run_one("proposed", "random", seed=0, years=2)
P = {k["id"]: k for k in f.P["maintenance"]}
FM = {m["id"]: m for m in f.P["faults"]}
use2 = s["windows"]["2y"]["use"]
use1 = s["windows"]["1y"]["use"]
print("non-blocking tasks with a part price, done vs priced by econ (year 2):")
miss = 0.0
for k, kt in P.items():
    if kt["blocks"] == "none" and sum(kt["parts_usd"]) > 0:
        done = f.maint.get(k, 0)
        led = use2.get(f"parts.{k}", 0.0)
        mid = sum(kt["parts_usd"]) / 2
        print(f"  {k} {kt['task'][:45]:45s} done {done} in 2 y; ledger parts.{k} = {led}; ${mid:.0f} a task")
        miss += mid * done / 2
print(f"  missing from the facility path: about ${miss:,.0f} a year")
for fid in ("F15", "F16"):
    m = FM[fid]
    print(f"  {fid} {m['name'][:40]}: faults {f.faults.get(fid, 0)} in 2 y, needs_part {m['needs_part']}, parts ${m['parts_usd']},"
          f" ledger parts.{fid} = {use2.get('parts.' + fid, 0.0)}, counts fault.{fid} = {s['windows']['2y']['counts'].get('fault.' + fid, 0.0)}")
# what econ prices for year 2 and what the engine itself drew in parts_usd (its own record of the money)
L2 = E.facility_years(s)[1]
econ_parts = sum(ln.mid for ln in L2.lines if ln.sub in ("maintenance_parts", "spares", "calibration", "filters", "orings_gaskets", "quartz") )
print(f"econ year 2: maintenance parts, spares, calibration, filters, gaskets and quartz lines ${econ_parts:,.0f}")
print("engine parts_usd drawn over 2 y (its own tally):", round(sum(f.parts_usd.values())), {k: round(v) for k, v in sorted(f.parts_usd.items()) if v > 0})
