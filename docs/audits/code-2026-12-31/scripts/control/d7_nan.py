"""D7: NaN passes every '<' / '>' comparison. (a) The recipe schema and the envelope check accept NaN numbers
(YAML .nan); a NaN purge volume satisfies the purge-before-flammable rule and a NaN ethylene flow in a heat step is
not counted as flammable. (b) check_setpoint accepts NaN. (c) At run time, a NaN reading passes _check(); the only
backstop is the record writer's finite check (record.py:47-49), which runs only on ticks where a process record is due.
(d) A NaN control-TC reading at the robot's tick passes the open-hot and pick-hot checks."""
import math, yaml
from dcommon import *
from cntctl.devices.base import Reading

nan = float("nan")
# (a) recipe check
r1 = edited(lambda r: (step(r, "purge")["until"].update(tube_volumes=nan)))
r2 = edited(lambda r: (step(r, "purge")["until"].update(tube_volumes=0.01),))
r3 = edited(lambda r: step(r, "heat")["gases"].update(c2h4_sccm=nan))
print("(a) yaml.safe_load('x: .nan') ->", yaml.safe_load("x: .nan"))
print("    purge tube_volumes=NaN : violations =", [str(v) for v in ENV.check_recipe(r1, attended_by=PERSON)])
print("    purge tube_volumes=0.01: violations =", [str(v)[:90] for v in ENV.check_recipe(r2, attended_by=PERSON)])
print("    heat c2h4_sccm=NaN     : violations =", [str(v) for v in ENV.check_recipe(r3, attended_by=PERSON)])
# (b) per-setpoint check
for k in ("furnace.setpoint_C", "gases.c2h4_sccm", "furnace.ramp_C_per_min"):
    print(f"(b) check_setpoint({k!r}, NaN) ->", ENV.check_setpoint(k, nan))

# (c) a pressure gauge that returns NaN (a driver that maps a 4-20 mA loop break to NaN instead of raising)
sup = make_sup("d7c")
p = sup.inst.pressure
orig = p.read_pressure_kPa_gauge
calls = {"n": 0, "nan_ticks": []}
def rp(_orig=orig):
    r = _orig()
    if sup.state.value == "PURGE":
        calls["nan_ticks"].append(round(sup._now(), 1))
        return Reading(nan, r.sigma, r.t)
    return r
p.read_pressure_kPa_gauge = rp
res = sup.submit(BASELINE, attended_by=PERSON)
print(f"(c) NaN tube pressure from PURGE entry: {len(calls['nan_ticks'])} NaN readings accepted by _check before the stop; "
      f"exit={res.exit_code} fault={res.fault['code']} {res.fault['name']}: {res.fault['message'][:90]}")

# (d) the furnace is found hot at SAFE_TO_OPEN (the suite's 'reheat' fault) and the control TC reads NaN from then on
sup = make_sup("d7d", fault_plan=[("reheat", "SAFE_TO_OPEN", 0)])
w = sup.inst.world
f = sup.inst.furnace
orig_T = f.read_temperature_C
def rT(_orig=orig_T):
    r = _orig()
    return Reading(nan, r.sigma, r.t) if sup.state.value in ("SAFE_TO_OPEN", "TRANSFER") else r
f.read_temperature_C = rT
moves = []
orig_mv = sup.inst.robot.move_sample
def mv(frm, to, _orig=orig_mv):
    moves.append((frm, to, round(w.T, 1)))
    return _orig(frm, to)
sup.inst.robot.move_sample = mv
res = sup.submit(BASELINE, attended_by=PERSON)
print(f"(d) exit={res.exit_code} fault={res.fault['code'] if res.fault else None} "
      f"{res.fault['name'] if res.fault else ''}; robot moves after the reheat (from, to, true T): {moves[1:]}")
