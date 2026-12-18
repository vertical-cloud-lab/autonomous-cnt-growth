"""Exhaustive check of the hard-wired chain's intended logic, and single faults (instrument-control
skill, section 1). Each check is shown failing on a planted fault first."""
from cntctl import interlocks as I


def test_exhaustive_passes():
    r = I.check_exhaustive()
    assert r.cases == 2 ** len(I.INPUTS)
    assert r.ok, r.violations


def test_planted_logic_bug_is_caught():
    def buggy(i):                       # forgets the exhaust switch for the flammable valves
        o = I.chain(i)
        o["flammable_enable"] = o["flammable_enable"] or (i["latched"] and i["flam_req"] and i["watchdog_ok"]
                                                          and i["estop_ok"] and i["gas_ok"] and i["overtemp_ok"]
                                                          and i["endcap_closed"])
        return o
    assert not I.check_exhaustive(buggy).ok


def test_output_that_never_switches_is_caught():
    def dead(i):
        o = I.chain(i)
        o["heater_enable"] = False      # passes every safety property by never acting
        return o
    r = I.check_exhaustive(dead)
    assert all(v == 0 for v in r.violations.values()) and not r.ok


def test_software_cannot_close_the_chain():
    for heat in (False, True):
        for flam in (False, True):
            o = I.chain(dict(estop_ok=True, exhaust_ok=True, gas_ok=True, overtemp_ok=True, supply_ok=True,
                             purge_supply_ok=True, tube_pressure_ok=True, endcap_closed=True, cooling_ok=True, doors_closed=True,
                             watchdog_ok=True, reset=False, latched=False, heat_req=heat, flam_req=flam,
                             purge_close_req=True))
            assert not o["latched_next"] and not o["heater_enable"] and not o["flammable_enable"]


def test_single_faults_two_in_series_monitored():
    assert set(I.check_single_faults().values()) == {"safe-detected"}


def test_single_contactor_is_unsafe():
    r = I.check_single_faults(elements_heat=("K1",), elements_flam=("V1",))
    assert r == {"heat:K1": "UNSAFE", "flam:V1": "UNSAFE"}


def test_unmonitored_element_is_flagged():
    r = I.check_single_faults(monitored={"K1", "V1", "V2"})
    assert r["heat:K2"] == "safe-undetected"


def test_sim_uses_the_same_logic(make_sup):
    sup = make_sup(reset=False)
    w = sup.inst.world
    sup.inst.io.request(heat=True, flammable=True, purge_close=True)
    assert not w.outputs["heater_enable"]                  # software asked; the chain is not armed
    w.person_presses_reset()
    sup.inst.io.heartbeat()
    w.update_chain()
    assert w.outputs["heater_enable"] and w.outputs["flammable_enable"]


def test_planted_door_bug_is_caught():
    def no_door_trip(i):                 # forgets that an open door during flammable flow is a trip
        o = I.chain(dict(i, doors_closed=True))
        o["heater_enable"] = o["heater_enable"] and i["doors_closed"]
        o["flammable_enable"] = o["flammable_enable"] and i["doors_closed"]
        return o
    assert I.check_exhaustive(no_door_trip).violations[
        "P9 an open door drops heat and gas, and opens the chain if flammable gas is requested"] > 0


def test_planted_cooling_bug_is_caught():
    def no_cooling(i):                   # heater ignores the cooling-water flow switch
        return I.chain(dict(i, cooling_ok=True))
    assert not I.check_exhaustive(no_cooling).ok
