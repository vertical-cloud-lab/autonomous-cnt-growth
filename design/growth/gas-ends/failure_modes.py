#!/usr/bin/env python3
"""Failure-modes check of option C's gas ends: power loss, a dead duct, instrument-air loss, a lost purge, a cracked
tube, a blocked outlet (one and both), cool-down suck-back, the pump valve opened on a full tube, a cylinder release
and the water line's failures.

Each scenario sets the safety chain's inputs and runs them through the same interlock model the control software
and its tests use (control/cntctl/interlocks.py), then applies the fail-safe valve states (flammable valves normally
closed, purge V7 normally open, purge stop V6 normally closed and held open by the UPS-backed safety relay with
instrument air) and the pressures from out/sizing.json. Four criteria are checked for every row:
  P  the tube stays below half its 3 psig rating (10.35 kPa) after any single failure (it is run under vacuum
     routinely, so pressures below the room's are within its rating);
  A  air cannot meet hot flammable gas, in the tube or at a crack, without a second, independent failure;
  L  flammable gas leaving the tube is diluted below 25 % of the LFL in the enclosure's 150 cfm exhaust (or, with no
     exhaust, in the enclosure's air);
  D  something detects it: a supervisor fault, a hardware trip or a stated periodic check.
Writes out/failure_modes.md and out/failure_modes.json. Agent-run; every assumption is in the table.

    python3 design/growth/gas-ends/failure_modes.py      (after sizing.py)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "control"))
from cntctl import interlocks as I  # noqa: E402
sys.path.insert(0, str(HERE))
import sizing as SZ  # noqa: E402

P = yaml.safe_load((HERE / "params.yaml").read_text())
S = json.loads((HERE / "out" / "sizing.json").read_text())
PR = P["pressure"]
HALF = PR["quartz_tube_limit"] / 2

HEALTHY = {k: True for k in I.TRIP_INPUTS + I.PERMISSIVES + I.HEAT_TRIPS + I.DOORS}
GROWING = dict(HEALTHY, watchdog_ok=True, reset=False, latched=True, heat_req=True, flam_req=True,
               purge_close_req=False)


def chain(**changes) -> dict:
    return I.chain(dict(GROWING, **changes))


def valves(o: dict, power: bool = True, ups: bool = True, air: bool = True) -> dict:
    """Physical valve states from the chain's outputs and the utilities (design/safety/interlocks.md)."""
    flam = o["flammable_enable"] and power and air          # NC, pneumatic, powered through the chain
    v7 = True if not (power and air) else o["purge_open"]   # NO: open without power or air
    v6 = air and ups and o["purge_open"]                    # NC: held open by SF1 (on the UPS) with air
    return {"flammable": flam, "purge": v7 and v6}


def case(name, event, o, v, p_peak, sequence, barriers, detect, checks, residual):
    return {"scenario": name, "event": event, "chain": {k: bool(o[k]) for k in I.OUTPUTS}, "valves": v,
            "p_peak_kPa": p_peak, "sequence": sequence, "barriers": barriers, "detected_by": detect,
            "checks": checks, "residual": residual}


def crack_area_mm2(slpm: float, x: dict, dp_kPa: float, T_C: float) -> float:
    """Open area a crack in the hot zone needs to pass the whole flow at dp (orifice, Cd 0.6)."""
    M = sum(x[k] * P["gas"]["molar_mass"][k] for k in x) * 1e-3
    T = 273.15 + T_C
    p_abs = (P["site"]["p_atm_kPa"] + dp_kPa) * 1e3
    rho = p_abs * M / (8.314 * T)
    q = slpm / 60e3 * (SZ.P_STD_KPA * 1e3 / p_abs) * (T / 273.15)
    return q / (0.6 * (2 * dp_kPa * 1e3 / rho) ** 0.5) * 1e6


def main() -> None:
    c = S["cases"]
    win = "window, 1700 sccm (recipe A's ratio)"
    p_win, x_win = c[win]["p_with_relief"], c[win]["x"]
    p_purge = c["purge only (safe state)"]["p_with_relief"]
    b17, bpu = S["blocked"]["window top, 1,700 sccm"], S["blocked"]["purge alone"]
    sb, dil = S["suckback"], S["dilution"]
    tube_L, purge = P["tube"]["gas_volume_L"], P["flows"]["purge_sccm"] / 1000
    lfl = P["gas"]["lfl_vol_pct"]
    lfl_mix = 1 / sum(x_win[k] / lfl[k] for k in x_win)               # Le Chatelier, % by volume
    air_m3 = tube_L / (0.25 * lfl_mix / 100) / 1000
    flushes = purge * 30 / (tube_L * SZ.STD_PER_ACTUAL)
    ar_flam = SZ.mixture({"h2": 1700 / 2.4, "c2h4": 1700 * 1.4 / 2.4, "ar": 1000})
    p_main_blocked = SZ.cross_pressure(2.7, ar_flam, main_open=False)
    p_main_blocked_purge = SZ.cross_pressure(purge, {"ar": 1.0}, main_open=False)
    lim = P["pressure"]
    a_crack = {q: crack_area_mm2(q / 1000, x_win, 0.5, P["tube"]["hot_C"]) for q in (1000, 1700)}
    h2 = dil["H2 regulator and MFC failed open (orifice-limited)"]
    et = dil["C2H4 regulator and MFC failed open (orifice-limited)"]
    p_h2 = c["H2 regulator and MFC failed open (orifice-limited)"]["p_with_relief"]
    p_et = c["C2H4 regulator and MFC failed open (orifice-limited)"]["p_with_relief"]
    rows = []

    o = chain(watchdog_ok=False, heat_req=False, flam_req=False)
    rows.append(case(
        "1. Mains power lost during growth", "the building's power fails; the UPS (SF12) keeps SF1, the detectors and "
        "the horn alive for 30 min; instrument air holds", o, valves(o, power=False), p_purge,
        "heaters and flammable valves drop at once; V7 opens and V6 stays held by SF1, so the argon purge flows through "
        f"the bubbler at {p_purge:.2f} kPa and replaces the tube's {tube_L:.1f} L about {flushes:.0f} times in the "
        "UPS's 30 min. When the UPS runs out V6 closes and the tube, by then argon, cools sealed below the room",
        "NC flammable valves; NO purge on the UPS; CV-E1 and the bubbler's float hold air out while it cools",
        "chain outputs drop with the watchdog; the record ends",
        {"P": True, "A": True, "L": True, "D": True},
        f"after a long outage the tube sits up to {-sb['sealed_final_kPa']:.0f} kPa below the room: the next start "
        "purges first (flammable_requires: purge_done)"))

    rows.append(case(
        "2. Power lost with the building's exhaust fan", "as row 1, and the fan stops, so the collar draws nothing",
        o, valves(o, power=False), p_purge,
        f"the purge pushes the tube's {tube_L:.1f} L of process gas out of the open end in about 2 min. At recipe A's "
        f"ratio the mixture's LFL is {lfl_mix:.1f} %, so it is under 25 % of the LFL once mixed into "
        f"{air_m3:.2f} m3 of air, a small part of the enclosure",
        "air-gap discharge, so the still duct cannot seal or suck on the outlet (REQ-373); NC flammable valves",
        "exhaust flow switch (REQ-909) if the fan stops alone; gas detectors on the UPS at 25 % LFL",
        {"P": True, "A": True, "L": True, "D": True},
        "the plume at the hose's end is above the LFL for a minute or two: nothing that can ignite it belongs inside "
        "the collar (IF-24)"))

    o = chain()
    rows.append(case(
        "3. Instrument air lost during growth", "the building's compressed air fails; power holds", o,
        {"flammable": False, "purge": False}, p_win,
        "every pneumatic valve springs to its unpowered state: flammable valves close and V7 opens, but V6 (normally "
        "closed, held open by SF1 with air) closes too, so the purge stops. The tube keeps its last process gas and "
        "cools sealed; the flows fall to zero against their set points and the pressure falls below -1.0 kPa",
        "CV-E1 and the bubbler's float keep air out while it cools; the tube holds no oxygen to burn",
        "F09 MFC_DEVIATION after 10 s; F23 as it cools",
        {"P": True, "A": True, "L": True, "D": True},
        "**finding**: the purge-on-loss-of-everything rule (interlocks.md note 1) fails on air loss alone. A check "
        "valve and a small air reservoir on V6's actuator would hold it open through an outage (a held diaphragm "
        "actuator uses almost no air). For the safety task; until then the restart purges first"))

    o = chain(purge_supply_ok=False)
    rows.append(case(
        "4. Purge supply runs out while the tube is hot", "the argon cylinder empties during growth", o,
        {"flammable": False, "purge": False}, sb["sealed_final_kPa"],
        f"purge_supply_ok trips the chain (flammable gas and heat off). With no inflow the tube cools sealed toward "
        f"{sb['sealed_final_kPa']:.1f} kPa; the oil needs only {sb['oil_head_kPa']:.2f} kPa to climb its dip tube, so "
        "the float check and CV-E1 hold it",
        "CV-E1 and the bubbler's float (two passive barriers)", "purge_supply_ok (SF17); F23 at -1.0 kPa",
        {"P": True, "A": True, "L": True, "D": True},
        "air or oil enters only if both barriers leak"))

    stop = chain(heat_req=False, flam_req=False)   # the supervisor's safe stop: chain latched, requests dropped
    rows.append(case(
        "5. Cracked tube during growth", "the quartz cracks in a hot zone (thermal shock, RISK-376)", stop,
        {"flammable": False, "purge": True}, 0.0,
        "gas leaves through the crack into the furnace, where air meets it hot and it burns at the crack. A crack "
        f"open more than {a_crack[1000]:.1f} mm2 at 1,000 sccm ({a_crack[1700]:.1f} mm2 at 1,700) takes the whole "
        "flow below 0.5 kPa, since the outlet passes nothing under its 0.94 kPa threshold: F23 stops flammable gas "
        "and heat within 10 s and the purge keeps flushing the tube through the crack",
        "F23's lost-back-pressure check; gas detectors at 25 % LFL; the arrestor keeps a flame in the tube from the oil",
        "F23 (10 s) for cracks above that size; gas_ok",
        {"P": True, "A": False, "L": True, "D": True},
        f"the one row where air meets hot flammable gas after a single failure: the tube's {tube_L:.1f} L and 10 s of "
        "flow burn at the crack, not in a closed volume. A smaller crack leaves the pressure above 0.5 kPa and is "
        "found by the rate-of-rise leak check through G39 before the next run (REQ-306). EHS to accept"))

    rows.append(case(
        "6. Main outlet blocked", "the trap clogs, the oil gels or the line is crushed", stop,
        {"flammable": False, "purge": True}, max(p_main_blocked, p_main_blocked_purge),
        f"the pressure climbs from {p_win:.2f} kPa past F10 (2.5) to the reliefs' {lim['relief_crack']:.2f} kPa; F10 "
        f"stops flammable gas and heat. The reliefs hold {p_main_blocked:.2f} kPa with the window's flow and the purge, "
        f"then {p_main_blocked_purge:.2f} kPa with the purge alone, under PS-1's {lim['ps1_trip']:.1f}",
        "two passive reliefs on their own line (REQ-372)", "F10 OVERPRESSURE",
        {"P": True, "A": True, "L": True, "D": True},
        "the start-up check (cross pressure 0.3 kPa above clean) catches a loading trap before it blocks"))

    o7 = chain(tube_pressure_ok=False)
    rows.append(case(
        "7. Both outlets blocked", "row 6 and both reliefs stuck shut (two more failures)", o7, valves(o7),
        lim["ps1_trip"] + b17["kPa_per_s"] * 1.0,
        f"at 1,700 sccm the pressure rises {b17['kPa_per_s']:.2f} kPa/s: F10 at {b17['t_F10_s']:.1f} s, PS-1 at "
        f"{b17['t_PS1_s']:.1f} s. PS-1 opens the chain and closes V6, so nothing feeds the tube; it peaks about 1 s of "
        "flow above 4.5 kPa and falls as the tube cools. PS-1 lets the purge back in below its reset, so a "
        "still-blocked tube is held near 4.5 kPa",
        "PS-1 in the safety chain with V6 (P10 in the interlock model)", "F24 TUBE_PRESSURE_TRIP (hardware)",
        {"P": True, "A": True, "L": True, "D": True},
        f"without PS-1 closing V6 the purge alone would reach 3 psig {bpu['t_limit_s']:.0f} s after the flammable "
        "valves close"))

    o8 = chain(heat_req=False, flam_req=False)
    rows.append(case(
        "8. Normal cool-down", "growth ends; heaters off; argon purge on", o8, valves(o8), p_purge,
        f"the hot zones' gas shrinks by about {sb['rate0_mL_min']:.1f} mL/min at first; the purge's "
        f"{purge * 1000:.0f} sccm is {purge * 1000 / sb['rate0_mL_min']:.0f} times that, so the tube stays at the "
        "bubbler's pressure and nothing is drawn back",
        "purge sized far above the contraction (REQ-374)", "the cross pressure is logged; F23 if it falls",
        {"P": True, "A": True, "L": True, "D": True}, "rows 3 and 4 cover the purge being lost"))

    rows.append(case(
        "9. Pump valve G39 opened on a full tube", "a software error or a manual override opens the leak-check "
        "valve during growth", stop, {"flammable": False, "purge": True}, -P["site"]["p_atm_kPa"],
        "the pump pulls the tube down: F23 at -1.0 kPa stops flammable gas and heat within a scan; the float and "
        "CV-E1 close, so the pump draws the tube's gas and the purge into its own exhaust line until G39 closes",
        "F23; the pump's exhaust ends at the collar too (IF-24)", "F23; G39's position switch (IO-43)",
        {"P": True, "A": True, "L": True, "D": True},
        "open item: the supervisor should refuse to open G39 while the tube holds flammable gas or is hot"))

    rows.append(case(
        "10. A regulator and its MFC fail open", "the cylinder orifices limit the release to "
        f"{h2['flam_slpm']:.1f} slpm of hydrogen or {et['flam_slpm']:.1f} slpm of ethylene (design/safety)", stop,
        {"flammable": False, "purge": True}, max(p_h2, p_et),
        f"the arrestor chokes the main outlet and the reliefs carry the rest, so the tube holds {p_h2:.2f} kPa "
        f"(hydrogen) or {p_et:.2f} kPa (ethylene), under PS-1. The cross passes F10's 2.5 kPa within about a second "
        "and F10 closes the flammable valves (F09 after 10 s and the detectors back it up). Until then the collar's "
        f"150 cfm carries {h2['pct_lfl_enclosure']:.0f} % (hydrogen) or {et['pct_lfl_enclosure']:.0f} % (ethylene) "
        "of the LFL",
        "cylinder orifices; F10; F09; gas detectors", "F10 within a second; F09 at 10 s",
        {"P": True, "A": True, "L": max(h2["pct_lfl_enclosure"], et["pct_lfl_enclosure"]) < 25, "D": True},
        f"about 2 s above 25 % of the LFL in the exhaust (well mixed; {h2['pct_lfl_hood']:.0f} % if it went to the "
        "hood's flow): excess-flow valves do not suit flows this small (design/safety), so the orifices, F10 and "
        "the detectors are the controls (RISK-372)"))

    rows.append(case(
        "11. Water line fails", "the saturator's cooler stops, MFC-W sticks open, the saturator runs dry, or it is "
        "overfilled", stop, {"flammable": False, "purge": True}, p_win,
        "a warm saturator gives up to 1.9 times the water; MFC-W stuck open gives up to about 680 ppm; a dry one gives "
        "none. F25 closes VW1 and VW2 and ends growth when the saturator is 1 C off or the hygrometer disagrees "
        "by a factor of two",
        "F25; 2 um filter, check valve CV-W, saturator below the mixing tee, fill limit (REQ-378)",
        "F25 (the saturator's temperature at once; the hygrometer after the walls settle)",
        {"P": True, "A": True, "L": True, "D": True},
        "a run with wrong water is lost, not dangerous; liquid on hot quartz is the hazard the layout prevents"))

    for r in rows:
        r["checks"]["P"] = r["checks"]["P"] and r["p_peak_kPa"] < HALF
    yes = lambda b: "pass" if b else "**no**"
    L = ["# Failure modes of option C's gas ends", "",
         "Generated by [`failure_modes.py`](../failure_modes.py) from the interlock model "
         "([`control/cntctl/interlocks.py`](../../../../control/cntctl/interlocks.py)) and "
         "[`sizing.json`](sizing.json). Agent-run; EHS reviews it before any hardware.", "",
         f"Criteria: **P** the tube stays under half its 3 psig rating ({HALF:.2f} kPa) after one failure (it is run "
         "under vacuum routinely, so negative pressures are within its rating); **A** air cannot meet hot flammable "
         "gas, in the tube or at a crack, without a second failure; **L** flammable gas leaving the tube is under 25 % "
         "of the LFL once mixed into the enclosure's 150 cfm exhaust (or its air, with no exhaust); **D** something "
         "detects it.", "",
         "| Scenario | What happens | Peak tube pressure (kPa) | Barriers | Detected by | P | A | L | D | Residual |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        ck = r["checks"]
        L.append(f"| {r['scenario']}: {r['event']} | {r['sequence']} | {r['p_peak_kPa']:.1f} | {r['barriers']} | "
                 f"{r['detected_by']} | {yes(ck['P'])} | {yes(ck['A'])} | {yes(ck['L'])} | {yes(ck['D'])} | "
                 f"{r['residual']} |")
    fails = [(r["scenario"].split(".")[0], k) for r in rows for k, v in r["checks"].items() if not v]
    n = sum(len(r["checks"]) for r in rows)
    L += ["", f"**{len(rows)} scenarios, {n} checks, {len(fails)} not met** (" +
          "; ".join(f"row {s}, {k}" for s, k in fails) + "). Both are single failures the design limits but cannot "
          "remove: a crack lets air meet the hot gas at the crack (row 5, RISK-376 and RISK-371), and a regulator "
          "failing open takes the exhaust past 25 % of the LFL for about 2 s (row 10, RISK-372). Row 3 passes but "
          "shows that the purge stops when instrument air is lost; the fix belongs to the safety task.", ""]
    (HERE / "out" / "failure_modes.json").write_text(json.dumps(rows, indent=1) + "\n")
    (HERE / "out" / "failure_modes.md").write_text("\n".join(L) + "\n")
    print(L[-2])


if __name__ == "__main__":
    main()
