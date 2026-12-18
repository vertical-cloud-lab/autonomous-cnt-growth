"""Every fault code ends in a safe stop (DAL's rule: one test per code), and the hardware chain acts
even when the software does not."""
import pytest

from conftest import PERSON, edited, step
from cntctl.dataio import read_documents, streams
from cntctl.faults import TABLE, Code

INJECTED = {
    Code.ESTOP: ("estop", "GROW", 30), Code.EXHAUST_LOST: ("exhaust_lost", "HEAT", 60),
    Code.GAS_ALARM: ("gas_alarm", "GROW", 30), Code.OVERTEMP_TRIP: ("overtemp", "STABILIZE", 5),
    Code.ENDCAP_OPEN: ("endcap_open", "GROW", 10), Code.WATCHDOG: ("supervisor_hang", "GROW", 20),
    Code.TC_FAULT: ("tc_open", "HEAT", 30), Code.TC_DISAGREE: ("tc_disagree", "HEAT", 60),
    Code.MFC_DEVIATION: ("mfc_stuck", "REDUCE", 5), Code.OVERPRESSURE: ("overpressure", "PURGE", 30),
    Code.DEVICE_COMM_LOST: ("comm_lost", "GROW", 30), Code.HEIGHT_SIGNAL_LOST: ("height_lost", "GROW", 30),
    Code.ROBOT_STOP: ("robot_stop", "SAFE_TO_OPEN", 0), Code.INDENTER_OVERLOAD: ("indenter_overload", "MEASURE", 0),
    Code.STEP_TIMEOUT: ("heater_weak", "HEAT", 0), Code.TOO_HOT_TO_OPEN: ("reheat", "SAFE_TO_OPEN", 0),
    Code.COOLING_LOST: ("cooling_lost", "GROW", 30),
    Code.UNDERPRESSURE: ("underpressure", "PURGE", 30), Code.TUBE_PRESSURE_TRIP: ("outlets_blocked", "PURGE", 30),
}


def assert_safe(sup, res, code):
    assert res.exit_code in (1, 3) and res.final_state == "STOPPED", (res.status, res.fault)
    assert res.fault["code"] == code.value, res.fault
    w = sup.inst.world
    assert not w.outputs["flammable_enable"] and not w.outputs["heater_enable"]
    # PS-1 (F24) is the one trip that stops the purge: both outlets are blocked (design/growth/gas-ends)
    assert w.outputs["purge_open"] is (code is not Code.TUBE_PRESSURE_TRIP)
    assert w.flow["h2"] < 1.0 and w.flow["c2h4"] < 1.0
    faults = streams(read_documents(res.run_dir))["faults"][1]
    assert faults[0]["data"]["code"] == code.value
    assert sup.awaiting_ack is not None


@pytest.mark.parametrize("code", list(Code), ids=[c.name for c in Code])
def test_fault(make_sup, recipe, env, code, monkeypatch):
    if code in INJECTED:
        sup = make_sup(fault_plan=[INJECTED[code]])
        res = sup.submit(recipe, attended_by=PERSON)
    elif code is Code.ENVELOPE_SETPOINT:
        # a bug lets a bad recipe past the check: the per-setpoint check still stops it
        sup = make_sup()
        monkeypatch.setattr(env, "check_recipe", lambda r, attended_by=None: [])
        res = sup.submit(edited(recipe, lambda r: step(r, "heat").update(setpoint_C=1100)), attended_by=PERSON)
    elif code is Code.FLAMMABLE_PRECONDITION:
        sup = make_sup()
        monkeypatch.setattr(env, "check_recipe", lambda r, attended_by=None: [])
        res = sup.submit(edited(recipe, lambda r: step(r, "heat").update(setpoint_C=600)), attended_by=PERSON)
    elif code is Code.CHAIN_OPEN:
        sup = make_sup(reset=False)            # nobody pressed reset this morning
        res = sup.submit(recipe, attended_by=PERSON)
    elif code is Code.INTERNAL_ERROR:
        sup = make_sup()
        monkeypatch.setattr(sup.inst.balance, "read_mass_mg", lambda: 1 / 0)
        res = sup.submit(recipe, attended_by=PERSON)
    elif code is Code.WATER_DEVIATION:
        # the saturator's cooler fails during growth with 100 ppm of water asked for
        sup = make_sup(fault_plan=[("cooler_failed", "GROW", 0)])
        wet = edited(recipe, lambda r: (step(r, "reduce").update(water_ppm=100), step(r, "grow").update(water_ppm=100)))
        res = sup.submit(wet, attended_by=PERSON)
    elif code is Code.OPERATOR_STOP:
        sup = make_sup()
        sup.inst.world.at(3600.0, lambda w: sup.stop_now("person:sim-operator"))
        res = sup.submit(recipe, attended_by=PERSON)
    assert_safe(sup, res, code)


def test_a_cracked_tube_is_seen_by_the_lost_back_pressure(make_sup, recipe):
    """Issue 84: the bubbler holds the tube at 0.95 kPa while gas flows; a crack drops it to about 0 (F23)."""
    sup = make_sup(fault_plan=[("tube_cracked", "GROW", 30)])
    res = sup.submit(recipe, attended_by=PERSON)
    assert_safe(sup, res, Code.UNDERPRESSURE)
    assert "crack" in res.fault["message"]


def test_every_code_has_a_table_row():
    assert set(TABLE) == set(Code)


def test_nothing_resumes_until_a_person_acknowledges(make_sup, recipe):
    sup = make_sup(fault_plan=[("gas_alarm", "GROW", 30)])
    assert sup.submit(recipe, attended_by=PERSON).exit_code == 1
    sup.inst.world.new_substrate("SUB-0002")
    assert sup.submit(recipe, attended_by=PERSON).exit_code == 2           # refused: fault not acknowledged
    with pytest.raises(PermissionError):
        sup.acknowledge("agent:claude")                                     # an agent cannot acknowledge
    sup.acknowledge("person:sim-operator", "detector bump-tested; leak found and fixed")
    sup.inst.world.inputs["gas_ok"] = True
    sup.inst.world.T = 25.0                                                 # hours later: the furnace is cold
    r = sup.submit(recipe, attended_by=PERSON)
    assert r.exit_code == 1 and r.fault["code"] == Code.CHAIN_OPEN.value    # hardware still needs its reset
    sup.acknowledge("person:sim-operator", "reset pressed")
    sup.fault_plan = []                                                     # no more injected alarms
    sup.inst.world.person_presses_reset()
    sup.inst.world.new_substrate("SUB-0003")
    sup.inst.world.T = 25.0
    assert sup.submit(recipe, attended_by=PERSON).exit_code == 0


def test_hardware_acts_when_software_does_not(make_sup, recipe):
    """A crashed supervisor that ignores every fault: the gas alarm still closes the flammable valves
    (the hard-wired chain), and the record shows the flow stop while the setpoint stays."""
    sup = make_sup(fault_plan=[("gas_alarm", "GROW", 120)])
    sup.ignore_faults = True
    res = sup.submit(recipe, attended_by=PERSON)
    proc = [e["data"] for e in streams(read_documents(res.run_dir))["process"][1]]
    after = [d for d in proc if d["state"] == "GROW" and not d["gas_ok"]]
    assert after, "no GROW samples after the alarm"
    late = after[10:]
    assert late and all(d["c2h4_sp_sccm"] == 100 and d["c2h4_sccm"] < 3.0 and not d["flammable_enable"] for d in late)
    assert all(not d["heater_enable"] for d in late)
