"""D2: on F24 TUBE_PRESSURE_TRIP (both tube outlets blocked), the hardware stops the bypass purge (V6), but the
supervisor's safe stop commands the argon MFC to 1000 sccm, feeding the blocked tube. The sim's pressure is a static
offset, so the tube pressure never rises in the sim and no test sees it."""
from dcommon import *

for when in (("PURGE", 30), ("GROW", 30)):
    sup = make_sup(f"d2-{when[0]}", fault_plan=[("outlets_blocked", when[0], when[1])])
    w = sup.inst.world
    res = sup.submit(BASELINE, attended_by=PERSON)
    proc = process(res)
    after = [d for d in proc if d["state"] in ("SAFE_STOP", "STOPPED")]
    last = after[-1] if after else proc[-1]
    cmds = [c for c in stream(res, "commands")]
    print(f"[{when[0]}+{when[1]}] exit={res.exit_code} fault={res.fault['code']} {res.fault['name']}")
    print(f"   after the safe stop: purge_open={w.outputs['purge_open']}  ar MFC setpoint={w.flow_sp['ar']:.0f} sccm  "
          f"ar flow into tube={w.flow['ar']:.0f} sccm  sim tube p={w.pressure_kPa_gauge():.2f} kPa (static)")
    print(f"   last recorded: ar_sccm={last['ar_sccm']:.0f} tube_p_kPa={last['tube_p_kPa']:.2f} state={last['state']}")
# what the fault table itself promises for F24
from cntctl.faults import TABLE, Code
print("faults.py F24 supervisor action:", TABLE[Code.TUBE_PRESSURE_TRIP][1][:160])
