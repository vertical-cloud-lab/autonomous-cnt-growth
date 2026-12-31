"""D7(d): furnace found hot (150 C, the suite's 'reheat' fault) when the tube is about to open, and the control TC
reads NaN from TRANSFER on. Whether the robot opens the tube depends only on whether a process record happens to be
due on that tick (every 10 s outside REDUCE/GROW): the record writer's finite check is the only thing that catches NaN."""
from dcommon import *
from cntctl.devices.base import Reading
nan = float("nan")
out = []
for seed in range(10):
    sup = make_sup(f"d7d-{seed}", seed=seed, fault_plan=[("reheat", "SAFE_TO_OPEN", 0)])
    w = sup.inst.world
    f = sup.inst.furnace
    orig_T = f.read_temperature_C
    flag = {"cooled": False}
    orig_go = sup.go
    def go(new, reason="", _orig=orig_go, _flag=flag):
        _orig(new, reason)
        if new.value == "SAFE_TO_OPEN":
            _flag["cooled"] = True
    sup.go = go
    def rT(_orig=orig_T, _sup=sup, _flag=flag):
        r = _orig()
        return Reading(nan, r.sigma, r.t) if (_flag["cooled"] and _sup.state.value == "TRANSFER") else r
    f.read_temperature_C = rT
    moves = []
    orig_mv = sup.inst.robot.move_sample
    def mv(frm, to, _orig=orig_mv, _w=w, _m=moves):
        _m.append((frm, to, round(_w.T, 1)))
        return _orig(frm, to)
    sup.inst.robot.move_sample = mv
    res = sup.submit(BASELINE, attended_by=PERSON)
    opened = [m for m in moves[1:] if m[0] == "furnace-boat"]
    out.append((seed, res.exit_code, res.fault["code"] if res.fault else None, opened))
for o in out:
    print("seed %d: exit=%s fault=%s  tube opened and hot sample picked (from, to, true T): %s" % o)
print("robot opened the 150 C tube in", sum(1 for o in out if o[3]), "of", len(out), "seeds")
