#!/usr/bin/env python3
"""Safety numbers for the CNT growth instrument (issue 25), each with its inputs and source.

Run:   python design/safety/safety_calcs.py            # writes design/safety/out/safety_calcs.{md,json}
       python design/safety/safety_calcs.py --plant-fault   # a deliberately bad design; must exit 1

Every input is tagged: PUB (published; source in SOURCES), REPO (this repo or a sibling lab repo),
or AP (agent-proposed: a first guess for Rob, Sterling and BYU EHS to set). The script checks the
design margins listed in MARGINS and exits 1 if any fails, so check_all-style loops can run it.
Screening estimates only: ideal-gas choked flow with a compressibility correction, well-mixed
dilution, no credit for buoyancy or stratification (which make local concentrations worse, not
better). BYU EHS and the gas supplier decide the final values.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
R_U = 8.314462618  # J/(mol K)
P_ATM = 101_325.0  # Pa
T_NTP = 293.15  # K (NTP as the IFC uses it: 70 F, 1 atm)
FT3 = 0.0283168  # m3
CFM = FT3 / 60  # m3/s
PSI = 6894.757  # Pa
INCH = 0.0254  # m

SOURCES = {
    "pubchem": "PubChem compound records 6325 (ethylene) and 783 (hydrogen), 'Flammable Limits' and "
               "'Autoignition Temperature' (HSDB/USCG), read 2026-12-09",
    "ifc2024": "International Fire Code 2024 as adopted by Utah (UpCodes viewer, read 2026-12-09): "
               "Table 5003.1.1(1) flammable gas 1A/1B 1,000 cu ft NTP per control area, notes d and e "
               "(+100 % sprinklers, +100 % gas cabinets); 105.5.9 permit above 200 cu ft NTP",
    "nfpa45": "NFPA 45 (2024), 10.1.2, 10.1.6.4, 11.3.3.4 (public copy at law.resource.org, read 2026-12-09)",
    "airgas_h2": "Airgas size 300 hydrogen product pages: ~261 cu ft, DOT 3AA-2400, 49 L water volume "
                 "(search extract, 2026-12-09)",
    "byu2009": "S. Black, 'Maximizing Carbon Nanotube Forest Growth with 99.5% Pure Ethylene', BYU "
               "Physics 492R capstone report, 31 July 2009 (advisors R. Davis and R. Vanfleet): H2 "
               "190-378 sccm, C2H4 59-174 sccm, 10 min growth; https://physics.byu.edu/docs/thesis/170",
    "hart2012": "D. Copic et al., JoVE 65 (2012) e3980, doi:10.3791/3980: H2 100, He 400, C2H4 100 sccm "
                "at 775 C",
    "z136": "ANSI Z136.1 MPE for 400-700 nm, t = 0.25 s: 1.8 t^0.75 mJ/cm2 (as reproduced in university "
            "laser manuals, e.g. NIU 2023); NOHD and OD formulas from the same",
}

GASES = {  # LFL, UFL vol%; AIT C; molar mass g/mol; gamma; density relative to air
    "hydrogen": dict(lfl=4.0, ufl=75.0, ait_c=500, M=2.016, gamma=1.405, rel_density=0.07, src="pubchem"),
    "ethylene": dict(lfl=2.7, ufl=36.0, ait_c=450, M=28.05, gamma=1.24, rel_density=0.97, src="pubchem"),
}

# ---- design inputs (AP unless tagged) -------------------------------------------------------
BASE = {
    "growth_temp_c": (775, "AP; BYU 2009 and Hart 2012 recipes run at 750-775 C"),
    "mfc_full_scale_slpm": ({"hydrogen": 1.0, "ethylene": 0.5, "argon": 2.0, "helium": 2.0},
                            "AP; covers BYU 2009 (378 sccm H2, 174 sccm C2H4) with margin"),
    "mfc_fail_open_factor": (2.0, "AP; an MFC whose valve fails open passes more than full scale"),
    "recipe_sccm": ({"hydrogen": 378, "ethylene": 174}, "PUB byu2009 (highest flows tested)"),
    "run_minutes": ({"hydrogen": 30, "ethylene": 10}, "AP; anneal + growth + cool under H2; 10 min growth (byu2009)"),
    "runs_per_day": (10, "AP; autonomous campaign"),
    "cyl_h2_ft3": (261, "PUB airgas_h2 (size 300)"),
    "cyl_h2_small_ft3": (60, "AP; a small (size 80 class) cylinder, to confirm with the supplier"),
    "cyl_h2_psig": (2400, "PUB airgas_h2 (DOT 3AA-2400 service pressure)"),
    "cyl_c2h4_psig": (1200, "AP; typical ethylene fill, to confirm with the supplier"),
    "cyl_water_l": (49.0, "PUB airgas_h2 (size 300 water volume)"),
    "z_h2_full": (1.10, "AP; hydrogen compressibility near 165 bar, 20 C"),
    "z_c2h4_full": (0.33, "AP; ethylene near its critical point at 84 bar, 20 C (Tr 1.04, Pr 1.65)"),
    "rfo_in": ({"hydrogen": 0.004, "ethylene": 0.006}, "AP; restrictive flow orifice in the cylinder valve. Round 1 used 0.006 in. for hydrogen and failed the cabinet margin (32 % LFL); round 2 uses 0.004 in."),
    "orifice_cd": (0.85, "AP; discharge coefficient of a sharp RFO"),
    "cabinet_exhaust_cfm": (300, "AP; REQ-902's floor, kept as the conservative screening value. The chosen Matheson "
                                 "1179F needs 450 scfm through its 8 in. stack (cad/library/matheson/1179F/part.yaml; "
                                 "fidelity task 7), so REQ-931 totals 750 cfm and the real margin is larger"),
    "enclosure_exhaust_cfm": (150, "AP; exhausted instrument enclosure"),
    "room_m": ((7.0, 6.0, 3.0), "AP; candidate room 7 m x 6 m x 3 m (42 m2), not yet chosen"),
    "room_ach": (6.0, "AP; typical occupied lab air changes per hour (ANSI/ASSP Z9.5 practice)"),
    "alarm_lel_frac": ((0.10, 0.25), "AP; detector warn and trip as fractions of LFL"),
    # Purge volume (IF-12, integration pass 2026-12-10). The growth module is a CF cross, not one tube, so these two
    # keys describe an equivalent cylinder at the cross bore whose volume covers the module's free gas volume, and
    # design/integrated/check_interfaces.py (IF-12) reads them as they are. Hand estimate from growth Params, liters:
    # cross 1.48 + preheat tube 0.25 + gate valve and adapter 0.60 + top nipple 0.12 (IF-12's own sum, 2.62 with the
    # old KF40 tee) + KF40 6-way exhaust cross with its adapter and branches about 0.6 (replaces the tee's 0.20) +
    # KF40 inlet adapters about 0.1 + pump line (angle valve, 24 in. KF25 bellows, reducer) about 0.4 when the pump
    # valve is open = about 3.6 L. Rounded up to 4.0 L: 60.2 mm x 1.41 m = 4.01 L. Lines stay in line_dead_volume_l.
    "tube_id_mm": (60.2, "REPO; equivalent cylinder at the 2.5 in. CF cross bore (Lesker C6-0450 63.5 mm OD; 1.65 mm "
                         "wall as in growth Params), for the growth module's free gas volume. Was 47 mm, a 2 in. quartz tube"),
    "tube_len_m": (1.41, "AP; equivalent length: 60.2 mm x 1.41 m = 4.0 L, rounded up from the growth module's "
                         "hand estimate of about 3.6 L (cross, preheat tube, gate, nipple, 6-way exhaust, inlet, "
                         "pump line). Was 1.2 m"),
    "line_dead_volume_l": (0.3, "AP; tubing, MFCs and fittings between the purge valve and the tube"),
    "purge_slpm": (1.0, "AP; inert purge flow"),
    "purge_o2_target_pct": (1.0, "AP; O2 at the exhaust before any flammable gas opens"),
    "cyl_inert_ft3": ({"argon_size300": 336, "helium_size300": 291},
                      "PUB; typical size 300 contents in supplier cylinder tables (argon 336 ft3, helium 291 ft3); confirm with the supplier"),
    "o2_monitor_fitted": (True, "AP; BOM line SF16 (round 3). Set False to see the margin fail"),
    "laser_raman": ({"wavelength_nm": 532, "power_mw": 100, "beam_mm": 1.0, "div_mrad": 1.0},
                    "AP; a representative in-situ Raman laser (task 4 chooses)"),
    "laser_triangulation": ({"wavelength_nm": 405, "power_mw": 0.9, "beam_mm": 1.0, "div_mrad": 1.5},
                            "AP; a Class 2 blue triangulation sensor (under 1 mW; the Class 2 limit is the 0.25 s MPE through a 7 mm pupil, about 0.98 mW). Task 4 chooses"),
}


def v(key, cfg):
    return cfg[key][0]


def choked_flow_slpm(gas: str, p_gauge_psi: float, d_in: float, cd: float, z: float, t=T_NTP) -> float:
    """Choked (sonic) flow of an ideal gas through an orifice, corrected by 1/sqrt(Z) for real-gas
    density, in standard L/min at NTP. Upstream at cylinder pressure, downstream at atmosphere."""
    g = GASES[gas]
    gam, M = g["gamma"], g["M"] / 1000
    p0 = p_gauge_psi * PSI + P_ATM
    area = math.pi * (d_in * INCH) ** 2 / 4
    crit = (2 / (gam + 1)) ** ((gam + 1) / (2 * (gam - 1)))
    mdot = cd * area * p0 * math.sqrt(gam * M / (R_U * t)) * crit / math.sqrt(z)  # kg/s
    rho_ntp = P_ATM * M / (R_U * T_NTP)
    return mdot / rho_ntp * 1000 * 60


def cylinder_contents_ft3(gas, psig, water_l, z):
    p = psig * PSI + P_ATM
    n = p * water_l / 1000 / (z * R_U * T_NTP)
    return n * R_U * T_NTP / P_ATM / FT3


def nohd_m(power_mw, beam_mm, div_mrad, mpe_mw_cm2):
    """Nominal ocular hazard distance. The beam is averaged over the eye's 7 mm limiting aperture
    (Z136.1, 400-1400 nm), so a beam whose power through 7 mm is below the MPE has no NOHD."""
    a = beam_mm / 10  # cm
    d_mpe = math.sqrt(4 * power_mw / (math.pi * mpe_mw_cm2))  # beam diameter (cm) at which E = MPE
    if d_mpe <= 0.7:
        return 0.0
    return max(0.0, (d_mpe - a) / (div_mrad / 1000) / 100)


def od_needed(power_mw, beam_mm, mpe_mw_cm2):
    """Eyewear optical density for intrabeam viewing at the exit, averaged over max(beam, 7 mm)."""
    ap = max(beam_mm, 7.0) / 10
    e = power_mw / (math.pi * ap ** 2 / 4)
    return max(0.0, math.log10(e / mpe_mw_cm2))


def compute(cfg) -> dict:
    out: dict = {"inputs": {k: {"value": val, "basis": basis} for k, (val, basis) in cfg.items()}}
    t_growth = v("growth_temp_c", cfg)
    out["above_autoignition"] = {g: {"ait_c": GASES[g]["ait_c"], "growth_c": t_growth,
                                     "above": t_growth > GASES[g]["ait_c"]} for g in GASES}

    # 1. Consumption and cylinder life
    sccm, mins, runs = v("recipe_sccm", cfg), v("run_minutes", cfg), v("runs_per_day", cfg)
    use = {g: sccm[g] * mins[g] / 1000 * runs for g in sccm}  # standard L per day
    c2h4_full = cylinder_contents_ft3("ethylene", v("cyl_c2h4_psig", cfg), v("cyl_water_l", cfg), v("z_c2h4_full", cfg))
    cyl = {"hydrogen_size300_ft3": v("cyl_h2_ft3", cfg), "hydrogen_small_ft3": v("cyl_h2_small_ft3", cfg),
           "ethylene_size300_ft3_est": round(c2h4_full, 0)}
    out["consumption"] = {
        "std_l_per_day": {g: round(x, 1) for g, x in use.items()},
        "cylinder_ft3": cyl,
        "days_per_cylinder": {
            "hydrogen_size300": round(cyl["hydrogen_size300_ft3"] * FT3 * 1000 / use["hydrogen"], 0),
            "hydrogen_small": round(cyl["hydrogen_small_ft3"] * FT3 * 1000 / use["hydrogen"], 0),
            "ethylene_size300": round(c2h4_full * FT3 * 1000 / use["ethylene"], 0),
        },
    }

    # 2. Inventory against code limits (flammable gases add up)
    maq = 1000
    inv_options = {
        "A: H2 size 300 + C2H4 size 300": cyl["hydrogen_size300_ft3"] + c2h4_full,
        "B: H2 small + C2H4 small (1/4 of size 300)": cyl["hydrogen_small_ft3"] + c2h4_full / 4,
        "C: H2 generator + C2H4 small": c2h4_full / 4,
    }
    out["inventory_vs_code"] = {
        name: {"flammable_ft3": round(x, 0), "fraction_of_base_MAQ": round(x / maq, 2),
               "needs_IFC_operational_permit_over_200_ft3": x > 200}
        for name, x in inv_options.items()}

    # 3. Worst-case release rates through the restrictive flow orifice
    cd = v("orifice_cd", cfg)
    rfo = v("rfo_in", cfg)
    rel = {
        "hydrogen": choked_flow_slpm("hydrogen", v("cyl_h2_psig", cfg), rfo["hydrogen"], cd, v("z_h2_full", cfg)),
        "ethylene": choked_flow_slpm("ethylene", v("cyl_c2h4_psig", cfg), rfo["ethylene"], cd, v("z_c2h4_full", cfg)),
    }
    table = {}
    for gas, p, z in (("hydrogen", v("cyl_h2_psig", cfg), v("z_h2_full", cfg)),
                      ("ethylene", v("cyl_c2h4_psig", cfg), v("z_c2h4_full", cfg))):
        for d in (0.004, 0.006, 0.010, 0.014):
            q = choked_flow_slpm(gas, p, d, cd, z)
            need = q / 1000 / 60 / (0.25 * GASES[gas]["lfl"] / 100) / CFM
            table[f"{gas} {d:.3f} in."] = {"release_slpm": round(q, 1), "exhaust_cfm_for_25pct_LFL": round(need, 0)}
    out["rfo_release_table"] = table
    cab = v("cabinet_exhaust_cfm", cfg) * CFM * 1000 * 60  # slpm
    out["cabinet"] = {g: {"release_slpm": round(q, 1),
                          "pct_of_LFL_in_cabinet_exhaust": round(100 * (q / (cab + q)) / (GASES[g]["lfl"] / 100), 1)}
                      for g, q in rel.items()}

    # 4. The same release into the room (no cabinet), steady state, well mixed
    lx, ly, lz = v("room_m", cfg)
    vol = lx * ly * lz
    vent = vol * v("room_ach", cfg) / 60 * 1000  # slpm
    out["room"] = {"volume_m3": vol, "ventilation_slpm": round(vent, 0), "rfo_release_pct_LFL": {
        g: round(100 * (q / (vent + q)) / (GASES[g]["lfl"] / 100), 1) for g, q in rel.items()},
        "whole_cylinder_no_ventilation_pct_LFL": {
            "hydrogen_size300": round(100 * (cyl["hydrogen_size300_ft3"] * FT3 / vol) / 0.04, 0),
            "ethylene_size300": round(100 * (c2h4_full * FT3 / vol) / 0.027, 0),
            "hydrogen_small": round(100 * (cyl["hydrogen_small_ft3"] * FT3 / vol) / 0.04, 0)}}

    # 5. Process exhaust dilution (MFCs failed open, everything into the enclosure exhaust)
    fs, k = v("mfc_full_scale_slpm", cfg), v("mfc_fail_open_factor", cfg)
    flam = {"hydrogen": fs["hydrogen"] * k, "ethylene": fs["ethylene"] * k}
    enc = v("enclosure_exhaust_cfm", cfg) * CFM * 1000 * 60
    frac_lfl = sum(flam[g] / (enc + sum(flam.values())) / (GASES[g]["lfl"] / 100) for g in flam)  # Le Chatelier
    need_cfm = sum(flam[g] / (GASES[g]["lfl"] / 100) for g in flam) / 0.25 / 1000 / 60 / CFM
    out["process_exhaust"] = {"flammable_slpm_fail_open": flam, "enclosure_exhaust_slpm": round(enc, 0),
                              "pct_LFL_mixture": round(100 * frac_lfl, 1),
                              "min_exhaust_cfm_for_25pct_LFL": round(need_cfm, 1)}

    # 6. Smallest leak a detector in the exhaust stream can see
    warn, trip = v("alarm_lel_frac", cfg)
    out["detectable_leak_slpm_at_enclosure_exhaust"] = {
        g: {"warn": round(warn * GASES[g]["lfl"] / 100 * enc, 1), "trip": round(trip * GASES[g]["lfl"] / 100 * enc, 1)}
        for g in GASES}

    # 7. Purge before flammable gas
    tube_l = math.pi * (v("tube_id_mm", cfg) / 2000) ** 2 * v("tube_len_m", cfg) * 1000 + v("line_dead_volume_l", cfg)
    n_changes = math.log(20.9 / v("purge_o2_target_pct", cfg))
    n_safe = n_changes * 1.5  # factor for imperfect mixing (AP)
    out["purge"] = {"volume_l": round(tube_l, 2), "volume_changes_ideal": round(n_changes, 2),
                    "volume_changes_with_1.5x_mixing_factor": round(n_safe, 2),
                    "minutes_at_purge_flow": round(n_safe * tube_l / v("purge_slpm", cfg), 1)}

    # 8. Lasers (screening; the LSO decides with Z136.1)
    mpe_025 = 1.8 * 0.25 ** 0.75 / 0.25  # mW/cm2 for 400-700 nm, 0.25 s aversion
    mpe_10 = 1.8 * 10 ** 0.75 / 10  # mW/cm2, 10 s (thermal limit; the photochemical limit is higher at 532 nm)
    lasers = {}
    for name in ("laser_raman", "laser_triangulation"):
        L = v(name, cfg)
        lasers[name] = {"mpe_mw_cm2_0.25s": round(mpe_025, 2), "mpe_mw_cm2_10s": round(mpe_10, 2),
                        "nohd_m": round(nohd_m(L["power_mw"], L["beam_mm"], L["div_mrad"], mpe_025), 1),
                        "od_needed_0.25s": round(od_needed(L["power_mw"], L["beam_mm"], mpe_025), 1),
                        "od_needed_10s": round(od_needed(L["power_mw"], L["beam_mm"], mpe_10), 1),
                        "class_hint": "3B" if L["power_mw"] > 5 else ("3R" if L["power_mw"] > 1 else "2")}
    out["lasers"] = lasers

    # 9. Inert gas (argon, helium) displacing air: a whole cylinder into the room, no ventilation
    inert = {}
    for k, ft3 in v("cyl_inert_ft3", cfg).items():
        g = ft3 * FT3
        inert[k] = {"released_m3": round(g, 2),
                    "o2_pct_displacement": round(20.9 * math.exp(-g / vol), 2),  # room vents to the corridor
                    "o2_pct_mixed_no_outflow": round(20.9 * vol / (vol + g), 2)}
    out["inert"] = {"room_m3": vol, "cylinders": inert,
                    "min_o2_pct": min(min(x["o2_pct_displacement"], x["o2_pct_mixed_no_outflow"]) for x in inert.values()),
                    "osha_limit_pct": 19.5, "o2_monitor_fitted": v("o2_monitor_fitted", cfg)}
    return out


MARGINS = [
    ("growth runs above both autoignition temperatures, so a leak in the hot zone is a fire, not a cloud",
     lambda o: all(x["above"] for x in o["above_autoignition"].values()), "informational: must be True to justify hot-zone controls"),
    ("cabinet exhaust keeps a full RFO release below 25 % LFL",
     lambda o: all(x["pct_of_LFL_in_cabinet_exhaust"] <= 25 for x in o["cabinet"].values()), ""),
    ("process exhaust stays below 25 % LFL with both MFCs failed open",
     lambda o: o["process_exhaust"]["pct_LFL_mixture"] <= 25, ""),
    ("baseline inventory stays under the base MAQ (no sprinkler or cabinet credit)",
     lambda o: o["inventory_vs_code"]["A: H2 size 300 + C2H4 size 300"]["fraction_of_base_MAQ"] <= 1.0, ""),
    ("purge time is under 30 min at the purge flow",
     lambda o: o["purge"]["minutes_at_purge_flow"] <= 30, ""),
    ("a whole inert cylinder in the unventilated room keeps O2 at or above 19.5 %, or an O2 monitor is fitted",
     lambda o: o["inert"]["min_o2_pct"] >= 19.5 or o["inert"]["o2_monitor_fitted"], "REQ-922"),
]


def check(o):
    res = []
    for name, fn, note in MARGINS:
        ok = bool(fn(o))
        res.append({"margin": name, "pass": ok, "note": note})
    return res


def to_md(o, res) -> str:
    L = ["# Safety calculations (generated by `safety_calcs.py`; do not edit by hand)", "",
         "Screening estimates for BYU EHS review. Inputs and their basis are at the end. "
         "PUB = published, AP = agent-proposed.", "", "## Margins", "", "| Margin | Result |", "|---|---|"]
    L += [f"| {r['margin']} | {'pass' if r['pass'] else '**FAIL**'} |" for r in res]
    L += ["", "## Growth temperature against autoignition", "", "| Gas | AIT (C) | Growth (C) | Above |", "|---|---|---|---|"]
    L += [f"| {g} | {x['ait_c']} | {x['growth_c']} | {x['above']} |" for g, x in o["above_autoignition"].items()]
    c = o["consumption"]
    L += ["", "## Consumption and cylinder life (10 runs a day, highest BYU 2009 flows)", "",
          f"- Standard liters per day: hydrogen {c['std_l_per_day']['hydrogen']}, ethylene {c['std_l_per_day']['ethylene']}",
          f"- Cylinder contents (ft3 at NTP): {c['cylinder_ft3']}",
          f"- Days per cylinder: {c['days_per_cylinder']}"]
    L += ["", "## Flammable gas inventory against the IFC 2024 (Utah)", "",
          "| Option | Flammable ft3 | Fraction of base MAQ (1,000 ft3) | Operational permit (> 200 ft3) |", "|---|---|---|---|"]
    L += [f"| {k} | {x['flammable_ft3']:.0f} | {x['fraction_of_base_MAQ']} | {'yes' if x['needs_IFC_operational_permit_over_200_ft3'] else 'no'} |"
          for k, x in o["inventory_vs_code"].items()]
    L += ["", "## Worst-case release through the cylinder's restrictive flow orifice (RFO)", "",
          "| Gas and RFO | Release (slpm) | Exhaust for 25 % LFL (cfm) |", "|---|---|---|"]
    L += [f"| {k} | {x['release_slpm']} | {x['exhaust_cfm_for_25pct_LFL']:.0f} |" for k, x in o["rfo_release_table"].items()]
    L += ["", f"Chosen RFOs in the cabinet: {json.dumps(o['cabinet'])}", "",
          "## The same release into the room, without a cabinet", "",
          f"- Room volume {o['room']['volume_m3']:.0f} m3, ventilation {o['room']['ventilation_slpm']:.0f} slpm; steady state % of LFL: {o['room']['rfo_release_pct_LFL']}",
          f"- Whole cylinder, no ventilation, well mixed, % of LFL: {o['room']['whole_cylinder_no_ventilation_pct_LFL']}",
          "", "## Process exhaust with both MFCs failed open", "", f"- {json.dumps(o['process_exhaust'])}",
          "", "## Smallest leak an exhaust-stream detector sees (slpm)", "", f"- {json.dumps(o['detectable_leak_slpm_at_enclosure_exhaust'])}",
          "", "## Inert purge before any flammable gas", "", f"- {json.dumps(o['purge'])}",
          "", "## In-situ lasers (screening)", ""]
    L += [f"- {k}: {json.dumps(x)}" for k, x in o["lasers"].items()]
    L += ["", "## Inert gas displacing air (whole size 300 cylinder, unventilated room)", "",
          f"- Room {o['inert']['room_m3']:.0f} m3; lowest O2 {o['inert']['min_o2_pct']} % against OSHA's 19.5 %; "
          f"O2 monitor fitted: {o['inert']['o2_monitor_fitted']}"]
    L += [f"- {k}: {json.dumps(x)}" for k, x in o["inert"]["cylinders"].items()]
    L += ["", "## Inputs", "", "| Input | Value | Basis |", "|---|---|---|"]
    L += [f"| {k} | `{json.dumps(x['value'])}` | {x['basis']} |" for k, x in o["inputs"].items()]
    L += ["", "## Sources", ""] + [f"- `{k}`: {s}" for k, s in SOURCES.items()]
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--plant-fault", action="store_true",
                    help="use a 0.014 in. hydrogen RFO and a 100 cfm cabinet; the check must fail")
    a = ap.parse_args()
    cfg = dict(BASE)
    if a.plant_fault:
        cfg["rfo_in"] = ({"hydrogen": 0.014, "ethylene": 0.006}, "PLANTED FAULT")
        cfg["cabinet_exhaust_cfm"] = (100, "PLANTED FAULT")
        cfg["o2_monitor_fitted"] = (False, "PLANTED FAULT")
    o = compute(cfg)
    res = check(o)
    if not a.plant_fault:
        a.out.mkdir(parents=True, exist_ok=True)
        (a.out / "safety_calcs.json").write_text(json.dumps({"results": o, "margins": res}, indent=2) + "\n")
        (a.out / "safety_calcs.md").write_text(to_md(o, res))
    for r in res:
        print(("PASS " if r["pass"] else "FAIL ") + r["margin"])
    return 0 if all(r["pass"] for r in res) else 1


if __name__ == "__main__":
    raise SystemExit(main())
