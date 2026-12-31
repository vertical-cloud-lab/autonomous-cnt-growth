"""D9: _check() reads six inputs (supervisor.py:372-376); doors_closed, supply_ok, purge_supply_ok and watchdog_ok are
recorded but never checked, and _robot_move (supervisor.py:523-540) moves the robot without reading doors_closed
(interlocks.md matrix: doors are a robot permissive). Effects: robot moves with an enclosure door open; a lost purge
or flammable supply during transfers and measurement is not flagged; an open door during HEAT is reported as F06
WATCHDOG and a lost supply as F19 CHAIN_OPEN (wrong diagnosis for the person acknowledging)."""
from dcommon import *

def setter(key, val):
    return lambda w: w.inputs.__setitem__(key, val)

cases = [("doors_closed", False, "SAFE_TO_OPEN", 0), ("purge_supply_ok", False, "SAFE_TO_OPEN", 0),
         ("doors_closed", False, "HEAT", 60), ("purge_supply_ok", False, "HEAT", 60), ("supply_ok", False, "GROW", 30)]
for key, val, st, delay in cases:
    sup = make_sup(f"d9-{key}-{st}")
    w = sup.inst.world
    orig_go = sup.go
    def go(new, reason="", _orig=orig_go, _st=st, _d=delay, _k=key, _v=val, _w=w, _flag={"x": False}):
        _orig(new, reason)
        if new.value == _st and not _flag["x"]:
            _flag["x"] = True
            _w.at(_w.t + _d, setter(_k, _v))
    sup.go = go
    moves = []
    orig_mv = sup.inst.robot.move_sample
    def mv(frm, to, _orig=orig_mv, _w=w, _k=key, _m=moves):
        _m.append((frm, to, _w.inputs[_k]))
        return _orig(frm, to)
    sup.inst.robot.move_sample = mv
    res = sup.submit(BASELINE, attended_by=PERSON)
    bad_moves = [m for m in moves if m[2] is False]
    print(f"{key}=False from {st}+{delay}: exit={res.exit_code} fault={res.fault['code']+' '+res.fault['name'] if res.fault else None}; "
          f"robot moves made with {key} false: {len(bad_moves)} {bad_moves[:3]}")
