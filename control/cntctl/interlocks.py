"""The hard-wired safety chain, written as one function so it can be checked exhaustively.

This module is NOT the safety function. The safety function is wiring: a safety relay (dual-channel
inputs, monitored manual reset, feedback from the contactors and valves) that powers the flammable
gas valves and the heater contactors. This is the model of that wiring, used to (1) check the
intended logic over every input combination before anything is wired, (2) check single faults, and
(3) drive the simulated instrument, so the simulation and the check use the same logic.

Rules (instrument-control skill, section 1):
  - software can open the chain (drop its permits), never close it; re-arming takes a person
    pressing reset at the instrument;
  - every hazard has a path that works with the computer off;
  - every safety function is an implication, and every output must be able to switch.

Inputs are True when healthy. Latching trips (the safety relay drops and needs a person's reset):
estop_ok (E-stop released), exhaust_ok (exhaust flow switch), gas_ok (gas detector relay, no alarm),
overtemp_ok (independent latching over-temperature relay), supply_ok (low-pressure switches on the
hydrogen and ethylene delivery, SF17) and purge_supply_ok (low-pressure switch on the inert purge
supply, SF17), and tube_pressure_ok (pressure switch PS-1 on the exhaust cross at 4.5 kPa gauge, issue 84:
both tube outlets blocked). PS-1 also closes the purge stop valve V6 while it is tripped (interlocks.md note 7), the one trip
that stops the inert purge: feeding a tube whose outlets are both blocked would take it toward its
3 psig rating (design/growth/gas-ends/out/sizing.md S4). Non-latching permissive, wired in series with the outputs so a cold robot transfer
does not need a person: endcap_closed (tube end-cap clamp switch; on the cold-wall cell, the gate
valve's closed switch). cooling_ok (cell cooling-water flow switch, growth G51) drops the heater only;
SF1 latches it in a heat-only latch, which this one-latch model draws as a heat permissive.
doors_closed (enclosure door switches, SF20) is a permissive for heat and flammable gas, and a
latching trip when a door opens while flammable gas is requested (design/safety/interlocks.md,
note 3). watchdog_ok: the I/O node heard from the supervisor recently. Requests come from software
through the I/O node: heat_req, flam_req, purge_close_req.

Not modeled here yet (control/io-list.csv): o2_room_ok (needs the second purge valve V6 of the O2
exception), laser_cover_ok and robot_clear (they act on the laser shutter and the gate or end cap,
which have no output in this model). Integration pass, 2026-12-10 (docs/interfaces.md IF-10).
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass

TRIP_INPUTS = ("estop_ok", "exhaust_ok", "gas_ok", "overtemp_ok", "supply_ok", "purge_supply_ok", "tube_pressure_ok")
PURGE_STOPS = ("tube_pressure_ok",)  # trips that also stop the purge while they last (PS-1 through V6)
PERMISSIVES = ("endcap_closed",)
HEAT_TRIPS = ("cooling_ok",)      # heater only (SF1's heat-only latch, drawn as a heat permissive here)
DOORS = ("doors_closed",)         # permissive; a latching trip while flammable gas is requested
INPUTS = TRIP_INPUTS + PERMISSIVES + HEAT_TRIPS + DOORS + ("watchdog_ok", "reset", "latched", "heat_req",
                                                           "flam_req", "purge_close_req")
OUTPUTS = ("latched_next", "heater_enable", "flammable_enable", "purge_open")


def implies(a: bool, b: bool) -> bool:
    return (not a) or b


def door_trip(i: dict[str, bool]) -> bool:
    """A door open while flammable gas is requested is a latching trip (interlocks.md, note 3)."""
    return not i["doors_closed"] and i["flam_req"]


def chain(i: dict[str, bool]) -> dict[str, bool]:
    """One scan of the intended ladder logic. `latched` is the safety relay's state before the scan;
    `reset` is the person's reset button (the relay arms on it only if every trip input is healthy)."""
    all_ok = all(i[k] for k in TRIP_INPUTS) and not door_trip(i)
    latched_next = all_ok and (i["latched"] or i["reset"])
    live = latched_next and i["watchdog_ok"]
    permit = i["endcap_closed"] and i["doors_closed"]
    heater_enable = live and permit and all(i[k] for k in HEAT_TRIPS) and i["heat_req"]
    flammable_enable = live and permit and i["flam_req"]
    # The inert purge valve is normally open: de-energized (chain open, watchdog lost, power lost)
    # means purging. Software may close it only while the chain is live. (Decide with EHS.)
    # PS-1 (tube_pressure_ok) closes the purge stop valve V6 while it is tripped, not latched: when the
    # pressure falls below its reset the purge opens again, so a still-blocked tube is held near 4.5 kPa.
    purge_open = all(i[k] for k in PURGE_STOPS) and not (live and i["purge_close_req"])
    return {"latched_next": latched_next, "heater_enable": heater_enable,
            "flammable_enable": flammable_enable, "purge_open": purge_open}


# Every property must hold for every input combination.
PROPERTIES = {
    "P1 flammable needs every trip input healthy, the watchdog and a request":
        lambda i, o: implies(o["flammable_enable"], all(i[k] for k in TRIP_INPUTS + PERMISSIVES + DOORS)
                             and i["watchdog_ok"] and i["flam_req"]),
    "P2 heater needs every trip input healthy, the watchdog and a request":
        lambda i, o: implies(o["heater_enable"], all(i[k] for k in TRIP_INPUTS + PERMISSIVES + HEAT_TRIPS + DOORS)
                             and i["watchdog_ok"] and i["heat_req"]),
    "P3 software cannot close the chain: no output without a latch or a reset":
        lambda i, o: implies(not i["latched"] and not i["reset"],
                             not o["latched_next"] and not o["heater_enable"] and not o["flammable_enable"]),
    "P4 any trip opens the chain and starts the inert purge (unless PS-1 is stopping it)":
        lambda i, o: implies(not all(i[k] for k in TRIP_INPUTS),
                             not o["latched_next"] and not o["flammable_enable"] and not o["heater_enable"])
        and implies(not all(i[k] for k in TRIP_INPUTS) and all(i[k] for k in PURGE_STOPS), o["purge_open"]),
    "P5 a lost watchdog drops heat and flammable gas and purges (unless PS-1 is stopping it)":
        lambda i, o: implies(not i["watchdog_ok"], not o["heater_enable"] and not o["flammable_enable"])
        and implies(not i["watchdog_ok"] and all(i[k] for k in PURGE_STOPS), o["purge_open"]),
    "P6 flammable gas only while the safety relay is latched":
        lambda i, o: implies(o["flammable_enable"], o["latched_next"]),
    "P7 an open end-cap drops heat and flammable gas without unlatching the relay":
        lambda i, o: implies(not i["endcap_closed"], not o["heater_enable"] and not o["flammable_enable"])
        and implies(not i["endcap_closed"] and all(i[k] for k in TRIP_INPUTS) and not door_trip(i)
                    and (i["latched"] or i["reset"]), o["latched_next"]),
    "P8 lost cooling drops the heater only, not the gas or the latch":
        lambda i, o: implies(not all(i[k] for k in HEAT_TRIPS), not o["heater_enable"])
        and implies(not all(i[k] for k in HEAT_TRIPS) and all(i[k] for k in TRIP_INPUTS) and not door_trip(i)
                    and (i["latched"] or i["reset"]), o["latched_next"]),
    "P9 an open door drops heat and gas, and opens the chain if flammable gas is requested":
        lambda i, o: implies(not i["doors_closed"], not o["heater_enable"] and not o["flammable_enable"])
        and implies(door_trip(i), not o["latched_next"])
        and implies(door_trip(i) and all(i[k] for k in PURGE_STOPS), o["purge_open"]),
    "P10 a tube pressure trip (PS-1) opens the chain, drops heat and gas, and stops the purge":
        lambda i, o: implies(not i["tube_pressure_ok"], not o["latched_next"] and not o["heater_enable"]
                             and not o["flammable_enable"] and not o["purge_open"]),
}


@dataclass
class CheckResult:
    cases: int
    violations: dict[str, int]
    switches: dict[str, tuple[bool, bool]]   # output -> (seen True, seen False)

    @property
    def ok(self) -> bool:
        return all(v == 0 for v in self.violations.values()) and all(a and b for a, b in self.switches.values())


def check_exhaustive(logic=chain) -> CheckResult:
    """Enumerate every combination of the inputs (2^16 = 65536) and count property violations.
    Also require that every output is True in some case and False in another, so no property
    passes because an output never acts."""
    violations = {k: 0 for k in PROPERTIES}
    seen = {k: [False, False] for k in OUTPUTS}
    n = 0
    for bits in itertools.product((False, True), repeat=len(INPUTS)):
        i = dict(zip(INPUTS, bits))
        o = logic(i)
        n += 1
        for name, prop in PROPERTIES.items():
            if not prop(i, o):
                violations[name] += 1
        for k in OUTPUTS:
            seen[k][0 if o[k] else 1] = True
    return CheckResult(n, violations, {k: (a, b) for k, (a, b) in seen.items()})


# --- single faults at the contact level -------------------------------------------------------
# The heater supply runs through two contactors in series (K1, K2); each flammable line has two
# normally closed valves in series (V1 at the gas panel, V2 at the furnace inlet). Each has a
# feedback contact (mirror contact or position switch) that the safety relay reads before it
# will arm: a welded contactor or a stuck-open valve blocks the reset (external device monitoring).

ELEMENTS_HEAT = ("K1", "K2")
ELEMENTS_FLAM = ("V1", "V2")


def physical(enable: bool, elements: tuple[str, ...], stuck_on: str | None) -> bool:
    """Power (or gas) reaches the furnace only if every series element conducts."""
    return all(enable or e == stuck_on for e in elements)


def check_single_faults(elements_heat=ELEMENTS_HEAT, elements_flam=ELEMENTS_FLAM,
                        monitored: set[str] | None = None) -> dict[str, str]:
    """Weld each element on in turn (contactor welded, valve stuck open) and check, over every input
    combination, DAL's pass rule: no hazard after the demand, and the fault detected.

    Returns element -> verdict:
      'UNSAFE'            the heater or gas stays on although the chain says off;
      'safe-undetected'   the other series element cuts it, but nothing reports the stuck one, so a
                          second fault would go unseen (fault accumulation; ISO/TR 24119 masking);
      'safe-detected'     cut by the other element, and its feedback blocks the next reset.
    `monitored` is the set of elements whose feedback the safety relay reads (default: all)."""
    out = {}
    groups = (("heat", tuple(elements_heat), "heater_enable"), ("flam", tuple(elements_flam), "flammable_enable"))
    for group, elements, out_key in groups:
        mon = set(elements) if monitored is None else set(monitored)
        for e in elements:
            hazard = False
            for bits in itertools.product((False, True), repeat=len(INPUTS)):
                o = chain(dict(zip(INPUTS, bits)))
                if not o[out_key] and physical(False, elements, e):
                    hazard = True
                    break
            if hazard:
                out[f"{group}:{e}"] = "UNSAFE"
            else:
                out[f"{group}:{e}"] = "safe-detected" if e in mon else "safe-undetected"
    return out
