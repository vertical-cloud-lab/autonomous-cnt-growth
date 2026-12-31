"""D11: smaller items.
(a) check_single_faults (interlocks.py:160-186) cannot fail on detection: 'safe-detected' is assigned to any element in
    `monitored` (default: all) without modeling feedback, the input loop does not affect the verdict, and a chain that
    never turns the heater off still gets 'safe-detected'. Input-side faults (stuck E-stop contact, welded detector relay,
    shorted channel) are not modeled.
(b) MakerBMfc, 'the driver (what would run against the real device)', reads the time from the fake port's world
    (sim_maker_b.py:92): on any port without `.w` every read raises AttributeError.
(c) stop_now() between runs is discarded: submit() clears _stop_requested (supervisor.py:158).
(d) steering latency uses the policy-supplied measured_at (supervisor.py:619): a future stamp gives negative latency.
(e) watchdog timing in the sim: outputs drop 5.5 s after the last heartbeat (<= 5.0 inclusive with 0.5 s steps).
"""
from dcommon import *
from cntctl import interlocks as I
from cntctl.devices import sim_maker_b as B
from cntctl.steering import SteerCommand

# (a)
orig_chain = I.chain
def never_off(i):
    o = orig_chain(i); o["heater_enable"] = True; o["flammable_enable"] = True; return o
I.chain = never_off
print("(a) chain with heater and gas always on -> single-fault verdicts:", I.check_single_faults())
I.chain = orig_chain

# (b)
class Port:                       # minimal stand-in for a real serial port: answers per the manual, no `.w`
    def __init__(self): self.out = []
    def write(self, line): self.out.append("Q 0.10000 OK" if line.strip() == "Q" else "A")
    def readline(self): return self.out.pop(0)
m = B.MakerBMfc(Port(), "ar", 2.5, serial="X")
m.set_flow_sccm(100.0)
try:
    print("(b) read:", m.read_flow_sccm())
except Exception as e:
    print("(b) MakerBMfc.read_flow_sccm on a port without .w ->", type(e).__name__, e)

# (c)
sup = make_sup("d11c")
r1 = sup.submit(BASELINE, attended_by=PERSON)
sup.stop_now("person:sim-operator")            # a person presses stop while the next campaign iteration is prepared
sup.inst.world.new_substrate("SUB-0002")
r2 = sup.submit(BASELINE, attended_by=PERSON)
print(f"(c) after stop_now between runs, the next run: exit={r2.exit_code} status={r2.status} fault={r2.fault}")

# (d)
class Liar:
    def on_insitu(self, view):
        if view.t - view.step_started > 120 and not getattr(self, "sent", False):
            self.sent = True
            return [SteerCommand("c2h4_sccm", 150.0, "decided on readings from long ago", measured_at=view.t + 1e6)]
        return []
sup = make_sup("d11d", steering=Liar())
r = sup.submit(BASELINE, attended_by=PERSON)
dec = stream(r, "decisions")
print(f"(d) steer decisions: {[(d['key'], d['value'], round(d['latency_s'],1), d['verdict']) for d in dec]}")

# (e)
sup = make_sup("d11e")
w = sup.inst.world
sup.inst.io.request(heat=True, flammable=False, purge_close=True); sup.inst.io.heartbeat(); w.update_chain()
t0 = w.t
w.heartbeats_dropped = True
while w.outputs["heater_enable"]:
    w.step(0.5)
print(f"(e) heater_enable dropped {w.t - t0:.1f} s after the last heartbeat (REQ-802: within 5 s; sim watchdog_s=5.0, step 0.5 s)")
