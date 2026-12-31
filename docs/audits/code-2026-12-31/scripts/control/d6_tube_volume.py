"""D6: the purge count (recipe check envelope.py:160/182 and runtime purge_done supervisor.py:438) divides by
tube.volume_L = 1.66 L (envelope.yaml:38, 'placeholder for the old 1 m hot-wall tube'), while option C's gas volume is
1.99 + 0.45 = 2.44 L (design/growth/gas-ends/params.yaml:29-30), the cell's 2.92 L and DEC-983's bound 4.31 L.
The sim's tube is built with the same 1.66 L, so no test can see a mismatch. There is no O2 reading (REQ-905)."""
import math
from dcommon import *

def r_min(r):
    step(r, "purge")["until"]["tube_volumes"] = 5          # the envelope minimum
    step(r, "heat")["gases"]["ar_sccm"] = 0                  # legal: only purge and cool steps need inert flow
viol = ENV.check_recipe(edited(r_min), attended_by=PERSON)
print("recipe (5-volume purge, no argon while heating) passes the envelope check:", not viol, viol[:2])
for V in (1.66, 2.44, 2.92, 4.31):
    sup = make_sup(f"d6-{V}", tube_volume_L=V)
    w = sup.inst.world
    at = {}
    orig_go = sup.go
    def go(new, reason="", _orig=orig_go, _w=w):
        _orig(new, reason)
        if new.value == "REDUCE" and "air" not in at:
            at["air"] = _w.air_fraction; at["purged"] = sup._purged
    sup.go = go
    res = sup.submit(edited(r_min), attended_by=PERSON)
    air = at.get("air", float("nan"))
    print(f"real volume {V:4.2f} L: supervisor counted {at.get('purged', float('nan')):5.2f} 'tube volumes'; air left when H2 starts "
          f"= {100*air:5.2f} % (O2 about {21*air:4.2f} %); e^-5 would be {100*math.exp(-5):.2f} %; run exit={res.exit_code}")
