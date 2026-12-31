"""D5: MFC deviation is checked only when the setpoint is > 0 (supervisor.py:423). A flammable MFC that keeps
flowing after its setpoint goes to 0 is never flagged; the purge-out counter (_purged_since_flam, supervisor.py:357-361)
adds that flammable flow as 'purge'; and the robot's flammable check before opening the tube looks at SETPOINTS
(supervisor.py:530), not readbacks. Caveat: the sim's stuck MFC also bypasses the closed shutoff valves (sim.py:213-216),
which real valves would not; on hardware this needs a stuck MFC plus a leaking/stuck shutoff valve, or (case b) occurs
with one fault while the shared flammable enable is on."""
from dcommon import *

# (a) ethylene MFC sticks at its growth flow 60 s into GROW; the run continues to the robot unload
sup = make_sup("d5a", fault_plan=[("mfc_stuck", "GROW", 60)])
w = sup.inst.world
seen = []
orig = sup.inst.robot.move_sample
def mv(frm, to, _orig=orig):
    seen.append((frm, to, round(w.flow["c2h4"], 1), round(w.T, 1)))
    return _orig(frm, to)
sup.inst.robot.move_sample = mv
res = sup.submit(BASELINE, attended_by=PERSON)
proc = process(res)
cool = [d for d in proc if d["state"] == "COOL_PURGE"]
print(f"(a) exit={res.exit_code} status={res.status} fault={res.fault}")
print(f"    during COOL_PURGE: c2h4_sp_sccm={cool[-1]['c2h4_sp_sccm']}, c2h4_sccm readback={cool[-1]['c2h4_sccm']:.1f}")
print(f"    robot moves (from, to, c2h4 flow sccm at the move, furnace T): {seen}")

# (b) with H2 flowing in REDUCE (shared flammable enable on), the ethylene MFC leaks 40 sccm at setpoint 0
def leak(wd):
    wd.flow["c2h4"] = 40.0
    wd.mfc_stuck.add("c2h4")
def unstick(wd):
    wd.mfc_stuck.discard("c2h4")
sup = make_sup("d5b")
w = sup.inst.world
orig_go = sup.go
def go(new, reason="", _orig=orig_go):
    _orig(new, reason)
    if new.value == "REDUCE":
        w.at(w.t + 5, leak)
    if new.value == "GROW":
        w.at(w.t + 0.1, unstick)
sup.go = go
res = sup.submit(BASELINE, attended_by=PERSON)
red = [d for d in process(res) if d["state"] == "REDUCE"]
print(f"(b) exit={res.exit_code} status={res.status} fault={res.fault}; REDUCE records with c2h4_sp=0 and readback>30 sccm: "
      f"{sum(1 for d in red if d['c2h4_sp_sccm'] == 0 and d['c2h4_sccm'] > 30)} of {len(red)}")
print(f"    final height {res.results.get('final_height_um')} um (ethylene during reduction went unflagged)")
