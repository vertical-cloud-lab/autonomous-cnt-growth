import sys
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT)
from twin import econ as E
for route in ("cleanroom", "cleanroom, 15 mm", "evaporator", "bought"):
    a = E.autonomous_activity("evaporator" if route == "evaporator" else "cleanroom")
    a.route = "cleanroom" if route.startswith("cleanroom") else route
    if route == "cleanroom, 15 mm":
        k = 48.0 / (4 * E.CLEANROOM_15MM_PER_WAFER)
        a.substrate = dict(wafers=a.runs / E.CLEANROOM_15MM_PER_WAFER, evap_h=a.runs / 48.0 * 3.0 * k)
        a.labor = [(i, r, t, h * k if t == "substrate_prep" else h) for i, r, t, h in a.labor]
    L = E.build(a)
    subs = sum(ln.mid for ln in L.lines if ln.sub in ("substrates_bought", "substrates_made", "catalyst_sources"))
    lab = sum(ln.mid for ln in L.lines if ln.category == "labor" and ln.task == "substrate_prep")
    cap = sum(ln.mid for ln in L.lines if ln.category == "capital" and ln.sub == "evaporator")
    print(f"{route:18s} per coupon: consumables {subs / a.runs:5.2f} + labor {lab / a.runs:4.2f} + evaporator capital {cap / a.runs:4.2f}"
          f" = {(subs + lab + cap) / a.runs:5.2f}")
