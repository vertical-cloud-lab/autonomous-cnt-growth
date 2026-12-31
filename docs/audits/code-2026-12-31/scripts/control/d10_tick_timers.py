"""D10: persistence timers (_tc_timer, _dev_timer, _lowp_timer, _water_timer, _since_set) and the purge integral add
TICK_S = 1 s per tick (supervisor.py:357-358, 386, 401, 415, 424, 429) instead of measured elapsed time. In the sim
every device read is instantaneous, so a tick is exactly 1 s. With realistic read latency (here 0.3 s per read, about
9 reads per tick) a '10 s' fault window becomes several times longer in real time."""
from dcommon import *

def slow(inst, per_read_s):
    def wrap(obj, name):
        f = getattr(obj, name)
        def g(*a, _f=f, **k):
            inst.clock.sleep(per_read_s)
            return _f(*a, **k)
        setattr(obj, name, g)
    wrap(inst.furnace, "read_temperature_C"); wrap(inst.furnace, "read_monitor_temperature_C")
    wrap(inst.pressure, "read_pressure_kPa_gauge")
    for m in inst.mfcs.values(): wrap(m, "read_flow_sccm")
    wrap(inst.io, "read_inputs"); wrap(inst.io, "read_outputs"); wrap(inst.water, "read")

for code, fault, st, d in (("F08", "tc_disagree", "HEAT", 60), ("F09", "mfc_stuck", "REDUCE", 5)):
    for lat in (0.0, 0.1, 0.3):
        sup = make_sup(f"d10-{code}-{lat}", fault_plan=[(fault, st, d)])
        if lat: slow(sup.inst, lat)
        t_inj = {}
        orig_go = sup.go
        def go(new, reason="", _orig=orig_go, _st=st, _d=d, _t=t_inj, _sup=sup):
            _orig(new, reason)
            if new.value == ("GROW" if fault == "mfc_stuck" else _st) and "t" not in _t:
                _t["t"] = _sup._now() + (0 if fault == "mfc_stuck" else _d)
        sup.go = go
        res = sup.submit(BASELINE, attended_by=PERSON)
        if "t" not in t_inj:
            print(f"{fault} with {lat:.1f} s per device read: never reached the injection point: {res.fault['code']} {res.fault['message']}")
            continue
        print(f"{fault} with {lat:.1f} s per device read: fault={res.fault['code']} at t={res.fault and sup.history[-2][0]:.0f}; "
              f"time from {'setpoint change' if fault=='mfc_stuck' else 'injection'} to fault = "
              f"{[h for h in sup.history if h[2]=='SAFE_STOP'][0][0] - t_inj['t']:.0f} s")
