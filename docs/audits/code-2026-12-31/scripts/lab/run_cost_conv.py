"""econ.run_cost for the conventional lab: are the core-facility fees counted in the time cost (cell_minute_cost's
'fixed' lines) and again in the measurement part?"""
import sys
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT)
from twin import econ as E

for arm in ("autonomous", "conventional"):
    a = E.conventional_activity() if arm == "conventional" else E.autonomous_activity("cleanroom")
    L = E.build(a)
    total = L.total()[1]
    fixed_lines = [ln for ln in L.lines if not ln.sub.startswith(E.VARIABLE_SUBS)]
    core = sum(ln.mid for ln in fixed_lines if ln.sub == "core_facility_fees")
    cell_min = a.op_h * 60.0 / a.runs
    print(f"{arm}: runs {a.runs:.1f}, forests {a.forests:.1f}, tested {a.tested:.1f}, steady-year total ${total:,.0f}, "
          f"cell minutes a run {cell_min:.1f}; core-facility fees inside the 'fixed' time cost ${core:,.0f}")
    if arm == "conventional":
        f_t = a.tested / a.forests
        rf = E.run_cost(cell_min=cell_min, fidelity="final", arm="conventional")
        ri = E.run_cost(cell_min=cell_min, fidelity="indent", arm="conventional")
        # what the year's runs cost by run_cost: forests get 'final' or 'indent' in the year's mix
        mix = a.forests * (f_t * ri["total"] + (1 - f_t) * rf["total"])
        print(f"  run_cost(final) ${rf['total']:.2f} (measurement ${rf['parts']['measurement']:.2f}), "
              f"run_cost(indent) ${ri['total']:.2f} (measurement ${ri['parts']['measurement']:.2f})")
        print(f"  forests x run_cost at the year's mix ${mix:,.0f} vs the steady year ${total:,.0f}: "
              f"{100 * (mix / total - 1):+.1f} % (the core fees ${core:,.0f} are {100 * core / total:.1f} % of the year)")
        print(f"  the ECON.md example (68 min): final ${E.run_cost(cell_min=68, fidelity='final', arm='conventional')['total']:.2f},"
              f" indent ${E.run_cost(cell_min=68, fidelity='indent', arm='conventional')['total']:.2f}")
    else:
        r = E.run_cost(cell_min=cell_min, fidelity="indent")
        print(f"  runs x run_cost(indent) ${a.runs * r['total']:,.0f} vs steady year ${total:,.0f}: "
              f"{100 * (a.runs * r['total'] / total - 1):+.2f} %")
