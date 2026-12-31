"""D4: the I/O node watchdog is a non-latching permissive in the chain model (interlocks.py:64). When the supervisor
stalls for more than 5 s (here: one blocking write of the run record during GROW), the chain drops heat and
flammable gas and opens the purge, then RESTORES them by itself at the next heartbeat, with no person's reset.
Because _tick() sends the heartbeat before it senses, the supervisor never sees the drop: no F06, the run completes.
REQ-921 asks for the safe state 'until a person resets it on site'."""
from dcommon import *
from cntctl import interlocks as I

# (a) the chain function itself
base = dict(estop_ok=True, exhaust_ok=True, gas_ok=True, overtemp_ok=True, supply_ok=True, purge_supply_ok=True,
            tube_pressure_ok=True, endcap_closed=True, cooling_ok=True, doors_closed=True, reset=False, latched=True,
            heat_req=True, flam_req=True, purge_close_req=True)
for wd in (True, False, True):
    o = I.chain(dict(base, watchdog_ok=wd))
    print(f"chain(latched, no reset, watchdog_ok={wd}) -> heater={o['heater_enable']} flam={o['flammable_enable']} "
          f"purge_open={o['purge_open']} latched_next={o['latched_next']}")

# (b) the simulated instrument with one 7 s stall inside a record write during GROW
sup = make_sup("d4")
w = sup.inst.world
log = []
orig_uc = w.update_chain
def uc(_orig=orig_uc, _w=w):
    before = dict(_w.outputs)
    _orig()
    if before != _w.outputs:
        log.append((round(_w.t, 1), {k: _w.outputs[k] for k in ("heater_enable", "flammable_enable", "purge_open")}))
w.update_chain = uc
state = {"done": False, "grow_t0": None}
orig_go = sup.go
def go(new, reason="", _orig=orig_go):
    _orig(new, reason)
    if new.value == "GROW" and state["grow_t0"] is None:
        state["grow_t0"] = w.t
sup.go = go
orig_submit_rec = None
import cntctl.record as R
orig_event = R.RunRecord.event
def event(self, stream_, data):
    if (stream_ == "process" and not state["done"] and state["grow_t0"] is not None and w.t > state["grow_t0"] + 60):
        state["done"] = True
        sup.inst.clock.sleep(7.0)             # the write blocks for 7 s (slow disk, NFS hiccup, GC pause...)
    return orig_event(self, stream_, data)
R.RunRecord.event = event
res = sup.submit(BASELINE, attended_by=PERSON)
R.RunRecord.event = orig_event
grow_changes = [x for x in log if state["grow_t0"] and state["grow_t0"] < x[0] < state["grow_t0"] + 200]
print(f"run: exit={res.exit_code} status={res.status} fault={res.fault}")
print("chain output changes during GROW (t, outputs):")
for x in grow_changes:
    print("   ", x)
faults = stream(res, "faults")
print("faults stream:", faults)
