"""D1: the supervisor has no software over-temperature limit on the furnace READING. A furnace controller that
runs away (output stuck high) during HEAT/STABILIZE is stopped only by the hardware relay (F04 at 900 C in the
sim), never by software at the envelope's 850 C. In GROW it is caught only indirectly (F13 at setpoint + 5 C)."""
from dcommon import *

def runaway(w):
    # the controller's output sticks high: the world now drives toward 1100 C at 20 C/min, chain still healthy
    w.T_sp = 1100.0
    w.ramp_C_per_min = 20.0

for state, delay in (("STABILIZE", 5), ("GROW", 60)):
    sup = make_sup(f"d1-{state}")
    w = sup.inst.world
    sup.fault_plan = []
    # schedule the runaway when the state is entered (same mechanism as fault_plan)
    orig_go = sup.go
    def go(new, reason="", _orig=orig_go, _state=state, _delay=delay, _sup=sup):
        _orig(new, reason)
        if new.value == _state and not getattr(_sup, "_armed", False):
            _sup._armed = True
            _sup.inst.world.at(_sup.inst.world.t + _delay, runaway)
    sup.go = go
    Tmax = {"v": 0.0}
    orig_step = w.step
    def step_(dt, _orig=orig_step, _w=w):
        _orig(dt); Tmax["v"] = max(Tmax["v"], _w.T)
    w.step = step_
    res = sup.submit(BASELINE, attended_by=PERSON)
    proc = process(res)
    above850 = [d for d in proc if d["furnace_T_C"] > 850.0]
    print(f"[{state}] exit={res.exit_code} fault={res.fault['code'] if res.fault else None} "
          f"{res.fault['name'] if res.fault else ''} | max world T={Tmax['v']:.1f} C | "
          f"process records with T>850 C: {len(above850)} | message: {res.fault['message'] if res.fault else ''}")
