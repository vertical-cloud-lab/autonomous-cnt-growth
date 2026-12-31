"""D3: the open-hot / pick-hot check before a robot move uses only the CONTROL thermocouple, on a single fresh
reading; the monitor thermocouple is not consulted and TC_DISAGREE needs 10 s of persistence. A furnace left hot
(e.g. right after an acknowledged fault) with a control TC reading low lets the robot open the tube and load the
sample into it. The fault arrives only afterwards, during PURGE."""
from dcommon import *

for label, T_hot, offset in (("control TC ok (baseline behavior)", 400.0, 0.0),
                             ("control TC reads low", 400.0, -380.0)):
    sup = make_sup("d3-" + ("ok" if offset == 0 else "low"))
    w = sup.inst.world
    w.T = T_hot; w.sp_eff = T_hot           # furnace still hot from an earlier (faulted, acknowledged) run
    w.tc_offset_C = offset                  # control thermocouple shorted outside the hot zone / slipped out
    loc_log = []
    orig = sup.inst.robot.move_sample
    def mv(frm, to, _orig=orig, _w=w):
        d = _orig(frm, to)
        loc_log.append((round(_w.t, 1), frm, to, round(_w.T, 1)))
        return d
    sup.inst.robot.move_sample = mv
    res = sup.submit(BASELINE, attended_by=PERSON)
    robot = stream(res, "robot")
    print(f"[{label}] exit={res.exit_code} fault={res.fault['code']} {res.fault['name']}: {res.fault['message']}")
    print(f"    robot moves executed (t, from, to, true furnace T): {loc_log}")
    print(f"    sample location now: {w.sample.location}, sample temperature {w.sample.temperature_C:.0f} C;"
          f" handling.open_below_C={ENV.v('handling.open_below_C')}, robot_pick_below_C={ENV.v('handling.robot_pick_below_C')}")
