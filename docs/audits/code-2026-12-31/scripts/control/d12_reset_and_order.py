"""D12: (a) the chain model's reset is level-sensitive (interlocks.py:63): with the reset contact stuck closed (or held),
the relay re-arms by itself as soon as a trip clears, and requested heat and flammable gas come back with no new press.
No property or single-fault check covers a stuck reset (the sim only pulses it). (b) check_recipe does not check the
state machine: a recipe that heats between reduce and grow passes, then dies at run time with F20 after H2 has flowed."""
from dcommon import *
from cntctl import interlocks as I

base = dict(estop_ok=True, exhaust_ok=True, gas_ok=True, overtemp_ok=True, supply_ok=True, purge_supply_ok=True,
            tube_pressure_ok=True, endcap_closed=True, cooling_ok=True, doors_closed=True, watchdog_ok=True,
            heat_req=True, flam_req=True, purge_close_req=True)
latched = True
for gas_ok in (True, False, True):
    o = I.chain(dict(base, gas_ok=gas_ok, reset=True, latched=latched))   # reset contact stuck closed throughout
    latched = o["latched_next"]
    print(f"(a) gas_ok={gas_ok!s:5} reset stuck=True -> latched={o['latched_next']} flammable_enable={o['flammable_enable']} heater_enable={o['heater_enable']}")

r = edited(lambda r: r["steps"].insert(4, {"kind": "heat", "setpoint_C": 760, "ramp_C_per_min": 10,
                                          "gases": {"ar_sccm": 500, "h2_sccm": 0, "c2h4_sccm": 0},
                                          "until": {"within_C": 3, "for_s": 30}}))
print("(b) kinds:", [s["kind"] for s in r["steps"]][:7], "| envelope violations:", [str(v) for v in ENV.check_recipe(r, attended_by=PERSON)])
sup = make_sup("d12b")
res = sup.submit(r, attended_by=PERSON)
print(f"    run: exit={res.exit_code} fault={res.fault['code']} {res.fault['name']}: {res.fault['message']}")
