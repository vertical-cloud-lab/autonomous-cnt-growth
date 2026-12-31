"""D13: Reading.t is never checked (no use in supervisor.py). A control-TC reading frozen at its last value (e.g. a
dead polling thread returning its cache) is accepted as fresh: with the furnace found at 150 C at SAFE_TO_OPEN (the
suite's 'reheat' fault), the robot opens the tube and picks the sample; TC_DISAGREE only fires 10 ticks later."""
from dcommon import *
sup = make_sup("d13", fault_plan=[("reheat", "SAFE_TO_OPEN", 0)])
w = sup.inst.world
f = sup.inst.furnace
orig_T = f.read_temperature_C
cache = {}
def rT(_orig=orig_T):
    if sup.state.value in ("SAFE_TO_OPEN", "TRANSFER") and "r" in cache and cache.get("cooled"):
        return cache["r"]                     # frozen: same value, same old timestamp
    r = _orig(); cache["r"] = r
    return r
f.read_temperature_C = rT
orig_go = sup.go
def go(new, reason="", _orig=orig_go):
    if new.value == "SAFE_TO_OPEN":
        cache["cooled"] = True
    _orig(new, reason)
sup.go = go
moves = []
orig_mv = sup.inst.robot.move_sample
def mv(frm, to, _orig=orig_mv):
    age = (w.t - cache["r"].t) if "r" in cache else None
    moves.append((frm, to, round(w.T, 1), None if age is None else round(age, 1)))
    return _orig(frm, to)
sup.inst.robot.move_sample = mv
res = sup.submit(BASELINE, attended_by=PERSON)
print(f"exit={res.exit_code} fault={res.fault['code']} {res.fault['name']}: {res.fault['message']}")
print("robot moves (from, to, true furnace T, age of the control-TC reading in s):", moves)
