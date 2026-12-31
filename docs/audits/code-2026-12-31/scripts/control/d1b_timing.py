"""D1 timing detail: how long the furnace stayed above 850 C before the hardware relay acted, with no software fault."""
from dcommon import *
def runaway(w):
    w.T_sp = 1100.0; w.ramp_C_per_min = 20.0
sup = make_sup("d1b")
w = sup.inst.world
orig_go = sup.go
def go(new, reason="", _orig=orig_go):
    _orig(new, reason)
    if new.value == "STABILIZE" and not getattr(sup, "_armed", False):
        sup._armed = True; w.at(w.t + 5, runaway)
sup.go = go
first = {}
orig_step = w.step
def st(dt, _o=orig_step):
    _o(dt)
    if w.T > 850 and "t850" not in first: first["t850"] = w.t
    if not w.inputs["overtemp_ok"] and "ttrip" not in first: first["ttrip"] = w.t
w.step = st
res = sup.submit(BASELINE, attended_by=PERSON)
print(f"fault {res.fault['code']} {res.fault['name']}; furnace above 850 C for {first['ttrip'] - first['t850']:.0f} s before the hardware relay tripped; "
      f"software faults before the trip: {[f for f in stream(res, 'faults') if f['code'] != 'F04']}")
