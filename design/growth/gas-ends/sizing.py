#!/usr/bin/env python3
"""Sizing of option C's exhaust end: the pressure ladder, the relief, a blocked outlet, suck-back on cool-down,
dilution below the lower flammability limit (LFL) and the tar trap's load.

Hand estimates to choose and check parts, not a validated model. Every input is in params.yaml with its source or
marked agent-proposed; the outputs are out/sizing.md and out/sizing.json.

The main outlet, in flow order (README.md, P&ID):
  tube -> KF50 tee (GC06) -> KF50-KF40 reducer -> KF40 six-way cross (G22: pressure transducer PT-1, pressure switch
  PS-1, hygrometer G44, pump valve G39) -> KF40 particle trap (Lesker PFI843KF40B) -> flashback arrestor (WITT 85-10
  without non-return valve) -> check valve CV-E1 (Lesker CV0150SVQF, G112, 7 mbar) -> oil bubbler with a float check
  (Chemglass CG-4522-A-01) -> 1/2 in. stainless hose -> open end in the growth enclosure's exhaust collar.
The relief, on its own branch of the cross with no valve in its path (NFPA 45 10.2.4.1, "uninterruptible"):
  six-way cross -> relief valve RV-1 (Generant VRVI-250SS, 0.5 psig) -> its own 1/4 in. line -> the same collar.

    python3 design/growth/gas-ends/sizing.py
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
P = yaml.safe_load((HERE / "params.yaml").read_text())
P_STD_KPA = 101.325             # the repo's sccm and slpm are at 0 C and 1 atm
P_ATM_KPA = P["site"]["p_atm_kPa"]   # local air pressure: the tube and the exhaust sit near it
R = 8.314
T_ROOM = 273.15 + P["site"]["room_C"]
G0 = 9.81
CFM_TO_L = 28.3168              # 1 cfm = 28.3 actual L/min
STD_PER_ACTUAL = (P_ATM_KPA / P_STD_KPA) * (273.15 / T_ROOM)   # standard L per actual L of room air at the site
V_STD_L_MOL = 22.414            # L/mol at 0 C, 1 atm (the repo's sccm convention)


# ------------------------------------------------------------------------------------------------ gas
def mixture(q: dict) -> dict:
    """Mole fractions from flows in sccm or slpm."""
    tot = sum(q.values())
    return {k: v / tot for k, v in q.items() if v > 0}


def props(x: dict) -> tuple[float, float, float]:
    """Density (kg/m3 at room temperature and the site's pressure), viscosity (Pa s, mole-fraction average: a rough mixing rule) and specific
    gravity against air."""
    M = sum(x[k] * P["gas"]["molar_mass"][k] for k in x)
    rho = P_ATM_KPA * 1e3 * M * 1e-3 / (R * T_ROOM)
    mu = sum(x[k] * P["gas"]["viscosity_uPa_s"][k] for k in x) * 1e-6
    return rho, mu, M / P["gas"]["molar_mass"]["air"]


def q_actual_m3s(slpm: float) -> float:
    """Standard L/min (0 C, 1 atm) to actual m3/s at room temperature and the site's pressure."""
    return slpm / 1000.0 / 60.0 / STD_PER_ACTUAL


def dp_pipe_kPa(slpm: float, x: dict, d_mm: float, L_m: float) -> float:
    """Darcy-Weisbach, laminar (64/Re) or Blasius (0.316 Re^-0.25)."""
    rho, mu, _ = props(x)
    A = math.pi * (d_mm / 1000) ** 2 / 4
    v = q_actual_m3s(slpm) / A
    Re = rho * v * (d_mm / 1000) / mu
    f = 64 / Re if Re < 2300 else 0.316 * Re ** -0.25
    return f * L_m / (d_mm / 1000) * rho * v ** 2 / 2 / 1000


def dp_valve_kPa(slpm: float, x: dict, cv: float, p1_kPa_abs: float = P_ATM_KPA + 3.0) -> float:
    """Pressure drop across a valve of flow coefficient cv, from Swagelok's gas sizing equation
    q = N2 Cv p1 (1 - 2 dp/(3 p1)) sqrt(dp / (p1 Gg T1)), N2 = 6950 for std L/min, bar, K (solved by bisection)."""
    _, _, G = props(x)
    p1 = p1_kPa_abs / 100.0
    lo, hi = 0.0, p1 / 2
    for _ in range(80):
        mid = (lo + hi) / 2
        q = 6950 * cv * p1 * (1 - 2 * mid / (3 * p1)) * math.sqrt(mid / (p1 * G * T_ROOM))
        lo, hi = (mid, hi) if q < slpm else (lo, mid)
    return lo * 100.0


def cv_needed(slpm: float, x: dict, dp_kPa: float, p1_kPa_abs: float) -> float:
    _, _, G = props(x)
    p1, dp = p1_kPa_abs / 100.0, dp_kPa / 100.0
    return slpm / (6950 * p1 * (1 - 2 * dp / (3 * p1)) * math.sqrt(dp / (p1 * G * T_ROOM)))


# ------------------------------------------------------------------------------------------------ cases
def cases() -> dict:
    f = P["flows"]
    r = f["recipe_ratio_c2h4_h2"]
    fs = f["mfc_full_scale_sccm"]
    out = {}
    for q in f["window_sccm"]:
        out[f"window, {q} sccm (recipe A's ratio)"] = {"c2h4": q * r / (1 + r) / 1000, "h2": q / (1 + r) / 1000}
    out["every MFC at full scale, plus the purge"] = {"h2": fs["h2"] / 1000, "c2h4": fs["c2h4"] / 1000,
                                                      "ar": (fs["ar"] + fs["o2mix"] + P["flows"]["purge_sccm"]) / 1000,
                                                      "he": fs["he"] / 1000}
    out["purge only (safe state)"] = {"ar": P["flows"]["purge_sccm"] / 1000}
    rfo = f["rfo_release_slpm"]
    out["H2 regulator and MFC failed open (orifice-limited)"] = {"h2": rfo["h2"], "c2h4": 0.0}
    out["C2H4 regulator and MFC failed open (orifice-limited)"] = {"c2h4": rfo["c2h4"], "h2": 0.0}
    out["both failed open at once"] = {"h2": rfo["h2"], "c2h4": rfo["c2h4"]}
    return {k: {g: v for g, v in d.items() if v > 0} for k, d in out.items()}


# ------------------------------------------------------------------------------------------------ outlet path
def path_dp(slpm: float, x: dict) -> dict:
    """Pressure at the cross, kPa gauge, split by part, for the main outlet at `slpm` (slpm)."""
    pr, bub, ln = P["pressure"], P["bubbler"], P["lines"]
    d = {}
    d["KF25/KF40 runs"] = dp_pipe_kPa(slpm, x, ln["kf25_id_mm"], ln["kf25_len_m"])
    # particle trap: clean 5 um element rated 55 cfm (Lesker); agent-assumed 0.1 kPa at 100 slpm, linear
    d["particle trap (clean)"] = pr["trap_dp_kPa_at_100slpm"] * slpm / 100.0
    # flashback arrestor without non-return valve: WITT gives a chart only; agent-assumed 0.5 kPa at 75 slpm air,
    # quadratic (turbulent through the sintered element)
    d["flashback arrestor"] = pr["arrestor_dp_kPa_per_slpm_air"] * slpm * props(x)[1] / (P["gas"]["viscosity_uPa_s"]["air"] * 1e-6)
    d["check valve CV-E1 (7 mbar)"] = ((pr["check_valve_crack"] + dp_valve_kPa(slpm, x, pr["check_valve_cv_assumed"]))
                                       if slpm > 0 else 0.0)
    head = bub["oil_density_kg_m3"] * G0 * bub["immersion_mm"] / 1000 / 1000
    bubble = 2 * bub["oil_surface_tension_N_m"] / (bub["dip_tube_id_mm"] / 2 / 1000) / 1000
    d["bubbler: oil head"] = head if slpm > 0 else 0.0
    d["bubbler: bubble formation"] = bubble if slpm > 0 else 0.0
    # agent-assumed dynamic term: +0.2 kPa at 20 slpm, quadratic (oil is blown up the dip tube and splashes)
    d["bubbler: dynamic"] = pr["bubbler_dynamic_kPa_at_20slpm"] * (slpm / 20.0) ** 2
    d["1/2 in. hose to the collar"] = dp_pipe_kPa(slpm, x, ln["hose_id_mm"], ln["hose_len_m"])
    d["total"] = sum(d.values())
    return d


def relief_cv() -> float:
    """One RV-1's effective flow coefficient, fitted to Generant's rated point (N2 at 110 % of set)."""
    pr = P["pressure"]
    over = 0.10 * pr["relief_crack"]
    return cv_needed(pr["relief_rated_slpm_n2"], {"n2": 1.0}, over, P_ATM_KPA + 1.1 * pr["relief_crack"])


def relief_flow(dp_over_crack_kPa: float, x: dict, cv: float, p_kPa_g: float) -> float:
    """slpm through RV-1 at a tube pressure p (above its crack), from the same Swagelok equation."""
    _, _, G = props(x)
    p1 = (P_ATM_KPA + p_kPa_g) / 100.0
    dp = dp_over_crack_kPa / 100.0
    return 6950 * cv * p1 * (1 - 2 * dp / (3 * p1)) * math.sqrt(dp / (p1 * G * T_ROOM))


def main_flow_at(p_kPa: float, x: dict) -> float:
    """slpm the main outlet passes at a cross pressure p (inverse of path_dp, by bisection)."""
    if path_dp(1e-6, x)["total"] >= p_kPa:
        return 0.0
    lo, hi = 1e-6, 500.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if path_dp(mid, x)["total"] < p_kPa else (lo, mid)
    return lo


def cross_pressure(Q: float, x: dict, main_open: bool = True, relief_open: bool = True) -> float:
    """Cross pressure (kPa gauge) at inflow Q (slpm) with the main outlet and RV-1 sharing it."""
    pr = P["pressure"]

    def out(pk):
        q = main_flow_at(pk, x) if main_open else 0.0
        if relief_open and pk > pr["relief_crack"]:
            q += relief_flow(pk - pr["relief_crack"], x, relief_cv() * pr["relief_count"], pk)
        return q
    lo, hi = 0.0, 200.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if out(mid) < Q else (lo, mid)
    return hi


def tube_volume_L() -> float:
    t = P["tube"]
    return math.pi * (t["id_mm"] / 1000) ** 2 / 4 * t["length_mm"] / 1000 * 1000 + t["tee_cross_volume_L"]


# ------------------------------------------------------------------------------------------------ main
def main() -> None:
    OUT.mkdir(exist_ok=True)
    pr = P["pressure"]
    C = cases()
    res: dict = {"cases": {}, "ladder": pr}
    L = ["# Exhaust end of option C: sizing", "",
         "Generated by [`sizing.py`](../sizing.py) from [`params.yaml`](../params.yaml). Hand estimates, agent-run, "
         "unmeasured; each input's source is in params.yaml. Pressures are kPa gauge at the exhaust cross (the tube's "
         "own pressure is the same within 0.01 kPa at these flows). Flows are at 0 C and 1 atm (the repo's sccm).", ""]

    # S1 pressure ladder and the main outlet
    L += ["## S1. The pressure ladder", "",
          "| Level | kPa gauge | What happens |", "|---|---|---|"]
    w = path_dp(P["flows"]["window_sccm"][1] / 1000, mixture(C[list(C)[1]]))["total"]
    w0 = path_dp(P["flows"]["window_sccm"][0] / 1000, mixture(C[list(C)[0]]))["total"]
    L += [f"| Normal flow, 1,000 to 1,700 sccm | {w0:.2f} to {w:.2f} | the check valve's 0.70, the oil's 0.24 and the "
          "arrestor's sintered element set it |",
          f"| Software limit, F10 OVERPRESSURE | {pr['envelope_max']:.2f} | the supervisor stops flammable gas and heat; "
          "the purge stays on and leaves through RV-1 if the main outlet is blocked |",
          f"| Relief RV-1 opens | {pr['relief_crack']:.2f} (+-10 %) | passive, no power; reseats at about "
          f"{pr['relief_crack'] / 2:.2f} |",
          f"| Hardware switch PS-1 trips | {pr['ps1_trip']:.2f} | safety chain: flammable valves close, heaters off, and "
          "the purge stop valve V6 closes (both outlets must be blocked to get here); a person resets |",
          f"| Quartz tube's limit (MTI) | {pr['quartz_tube_limit']:.1f} | 3 psig |",
          f"| Software limit, F23 UNDERPRESSURE | {pr['envelope_min']:.2f} | the supervisor stops flammable gas and heat "
          "and keeps the purge on |", ""]

    # S2 main outlet path at each case
    L += ["## S2. Pressure at the cross along the main outlet", "",
          "| Case | Flow (slpm) | Lines | Trap | Arrestor | Check valve | Oil head | Bubble | Bubbler, dynamic | Hose | "
          "Main outlet alone (kPa) | With RV-1 open in parallel (kPa) | Below |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, q in C.items():
        Q = sum(q.values())
        x = mixture(q)
        d = path_dp(Q, x)
        pc = cross_pressure(Q, x)
        res["cases"][name] = {"slpm": Q, "x": x, "dp": d, "p_with_relief": pc}
        vs = ("F10" if pc < pr["envelope_max"] else "PS-1" if pc < pr["ps1_trip"] else "the tube's limit only")
        L.append(f"| {name} | {Q:.2f} | {d['KF25/KF40 runs']:.3f} | {d['particle trap (clean)']:.3f} | "
                 f"{d['flashback arrestor']:.3f} | {d['check valve CV-E1 (7 mbar)']:.3f} | {d['bubbler: oil head']:.3f} "
                 f"| {d['bubbler: bubble formation']:.3f} | {d['bubbler: dynamic']:.3f} | {d['1/2 in. hose to the collar']:.3f} "
                 f"| {d['total']:.2f} | **{pc:.2f}** | {vs} |")
    fsq = res["cases"]["every MFC at full scale, plus the purge"]
    pur = res["cases"]["purge only (safe state)"]
    L += ["", f"Reading: at 1,000 to 1,700 sccm the tube sits {w0:.2f} to {w:.2f} kPa above the room: the check valve's "
          "7 mbar, 25 mm of oil and the flashback arrestor's sintered element, whose drop is linear in flow (WITT's "
          "chart). The trap and the lines add less than 0.01 kPa clean. The argon purge alone gives "
          f"{pur['p_with_relief']:.2f} kPa (argon is more viscous). Every MFC at full scale with the purge "
          f"({fsq['slpm']:.1f} slpm) would give {fsq['p_with_relief']:.2f} kPa, above F10: no recipe can ask for it "
          "(the window tops out at 1,700 sccm), so F10 still means a restriction. In the orifice-limited failures "
          "the arrestor chokes the main outlet and RV-1 carries the rest, holding the tube under PS-1 for one gas "
          "and well under the tube's rating for both. The drops of the bubbler at high flow and of the trap are "
          "agent-assumed (params.yaml); above roughly 10 slpm the bubbler throws its oil, so in those failures the "
          "check valve CV-E1, not the oil, is the barrier until a person refills it.", ""]

    # S3 relief sizing
    rv_cv = relief_cv() * pr["relief_count"]
    p_allow = pr["quartz_tube_limit"] / 2
    L += ["## S3. Relief RV-1 with the main outlet blocked", "",
          f"NFPA 45 (2024) 10.2.4.1 asks for an uninterruptible, adequately sized relief where a part (here the quartz "
          f"tube, rated 3 psig) is not rated for the pressure that can develop. RV-1 branches off the cross with no "
          f"valve in its path. Sized here for the bubbler path blocked, at half the tube's rating "
          f"({p_allow:.1f} kPa). RV-1 is {pr['relief_count']} Generant VRVI-250SS-V-.5 valves in parallel, each "
          f"fitted to the data sheet's {pr['relief_rated_slpm_n2']} slpm of nitrogen at 110 % of set (an effective Cv "
          f"of {relief_cv():.3f} each), scaled with the square root of the pressure above the set.", "",
          "| Case | Flow (slpm) | Cv needed at half the tube's rating | RV-1 flow at PS-1 (slpm) | RV-1 flow at half the rating (slpm) | Passes |",
          "|---|---|---|---|---|---|"]
    res["relief"] = {}
    for name, q in C.items():
        Q = sum(q.values())
        x = mixture(q)
        need = cv_needed(Q, x, p_allow - pr["relief_crack"], P_ATM_KPA + p_allow)
        at_ps1 = relief_flow(pr["ps1_trip"] - pr["relief_crack"], x, rv_cv, pr["ps1_trip"])
        at_half = relief_flow(p_allow - pr["relief_crack"], x, rv_cv, p_allow)
        ok = at_half >= Q
        res["relief"][name] = {"cv_needed": need, "at_ps1_slpm": at_ps1, "at_half_rating_slpm": at_half, "ok": ok}
        L.append(f"| {name} | {Q:.2f} | {need:.3f} | {at_ps1:.1f} | {at_half:.1f} | {'yes' if ok else '**no**'} |")
    worst = max(res["relief"].values(), key=lambda r: r["cv_needed"])
    one = relief_flow(pr["ps1_trip"] - pr["relief_crack"], mixture(C["every MFC at full scale, plus the purge"]),
                      relief_cv(), pr["ps1_trip"])
    L += ["", f"Reading: the largest need is a total Cv of {worst['cv_needed']:.2f} (both orifice-limited releases at "
          f"once, a double failure on top of the blocked outlet). Two valves pass every single failure below half the "
          f"tube's rating. One valve alone passes {one:.1f} slpm at PS-1's pressure with every MFC at full scale "
          f"({C and sum(C['every MFC at full scale, plus the purge'].values()):.1f} slpm in): too close, hence two "
          "(about 56 USD each). In every flammable failure PS-1 trips first (S4), so the flow stops within the "
          "valves' 1 s.", ""]

    # S4 blocked outlet: rise time with every outlet blocked
    V = tube_volume_L()
    L += ["## S4. Everything blocked: how fast the pressure rises", "",
          f"Gas volume between the inlet valves and the outlet: {V:.2f} L (the 44 mm bore over 1.01 m plus the tee and "
          "cross). With the bubbler and the relief both blocked (two failures), the pressure climbs at "
          "p_atm x Q / V.", "",
          "| Inflow | slpm | kPa/s | From normal to F10 (s) | To PS-1 (s) | To the tube's limit (s) |", "|---|---|---|---|---|---|"]
    res["blocked"] = {}
    for name, Q in (("window top, 1,700 sccm", P["flows"]["window_sccm"][1] / 1000),
                    ("purge alone", P["flows"]["purge_sccm"] / 1000),
                    ("every MFC at full scale with the purge", sum(C["every MFC at full scale, plus the purge"].values())),
                    ("H2 orifice-limited release", P["flows"]["rfo_release_slpm"]["h2"])):
        rate = P_STD_KPA * (T_ROOM / 273.15) * (Q / 60.0) / V      # molar inflow into a fixed volume
        t10 = (pr["envelope_max"] - w) / rate
        tps = (pr["ps1_trip"] - w) / rate
        tq = (pr["quartz_tube_limit"] - w) / rate
        res["blocked"][name] = {"kPa_per_s": rate, "t_F10_s": t10, "t_PS1_s": tps, "t_limit_s": tq}
        L.append(f"| {name} | {Q:.2f} | {rate:.2f} | {max(t10, 0):.1f} | {tps:.1f} | {tq:.1f} |")
    b17, bpu = res["blocked"]["window top, 1,700 sccm"], res["blocked"]["purge alone"]
    bh2 = res["blocked"]["H2 orifice-limited release"]
    L += ["", f"Reading: with the window's top flow and both outlets blocked, F10 has {b17['t_F10_s']:.1f} s and PS-1 "
          f"{b17['t_PS1_s']:.1f} s; the tube's rating is {b17['t_limit_s']:.0f} s away. So the hardware switch is what "
          "protects a fully blocked tube, and it must stop the purge too: the purge alone would reach the tube's "
          f"rating {bpu['t_limit_s']:.0f} s after the flammable valves close. In the orifice-limited release the "
          f"rating is {bh2['t_limit_s']:.1f} s away, which only open outlets can meet: keep the relief and the "
          "bubbler independent, each to its own open end at the collar, with nothing that can close in either.", ""]

    # S5 suck-back on cool-down
    t = P["tube"]
    v_hot = math.pi * (t["id_mm"] / 1000) ** 2 / 4 * t["hot_length_mm"] / 1000 * 1000      # L
    Th = t["hot_C"] + 273.15
    contraction = v_hot * (Th / T_ROOM - 1.0)                 # L of room-temperature gas needed to refill
    rate0 = v_hot * (P["cooldown"]["furnace_rate_C_per_min"] / Th) * (T_ROOM / Th) * 1000   # mL/min at room T, start
    head_kPa = P["bubbler"]["oil_density_kg_m3"] * G0 * P["bubbler"]["immersion_mm"] / 1e6
    # sealed tube, no inflow: pressure falls as the hot gas cools (constant moles)
    dp_seal = P_ATM_KPA * (v_hot / V) * (1 - T_ROOM / Th)
    res["suckback"] = {"v_hot_L": v_hot, "contraction_L": contraction, "rate0_mL_min": rate0,
                       "sealed_final_kPa": -dp_seal, "oil_head_kPa": head_kPa}
    L += ["## S5. Suck-back on cool-down", "",
          f"- The two heated zones hold {v_hot:.2f} L of gas at {t['hot_C']:.0f} C. Cooling to 20 C, it shrinks by the "
          f"equivalent of {contraction:.2f} L of room-temperature gas, at first about {rate0:.0f} mL/min "
          f"({P['cooldown']['furnace_rate_C_per_min']:.0f} K/min, agent-assumed).",
          f"- **With the purge on** ({P['flows']['purge_sccm']:.0f} sccm, REQ-921) the inflow is "
          f"{P['flows']['purge_sccm'] / rate0:.0f} times the shrinkage, so the tube stays positive and nothing is drawn "
          "back. The tube-furnace SOPs say the same: cool with the gas flowing, and raise the flow if the bubbling "
          "slows (sources.md).",
          f"- **With no inflow** (purge lost as well as power), the oil would need only {head_kPa:.2f} kPa of suction to "
          f"climb the dip tube; a sealed tube would fall to {-dp_seal:.1f} kPa. Three barriers stop oil and air reaching "
          "the hot tube: the bubbler's float closes its outlet under suction (Chemglass CG-4522-A); the check valve "
          "CV-E1 (7 mbar) closes; and the supervisor's F23 at -1.0 kPa calls for purge before the oil could move. The "
          f"oil charge (about {P['bubbler']['oil_charge_mL']:.0f} mL) is far smaller than the "
          f"{contraction * 1000:.0f} mL the tube would draw, so a catch trap alone could not stop air: the check valve "
          "is the barrier that counts.", ""]

    # S6 dilution
    lfl = P["gas"]["lfl_vol_pct"]
    L += ["## S6. Dilution below 25 % of the LFL", "",
          "Le Chatelier's rule for the mixture: the exhaust stays at or below 25 % of the LFL when "
          "q_H2/LFL_H2 + q_C2H4/LFL_C2H4 <= 0.25 x Q_air (LFL 4.0 % H2, 2.7 % C2H4). The air is counted in standard "
          f"liters: one actual cfm at {P_ATM_KPA:.1f} kPa and {T_ROOM - 273.15:.0f} C is "
          f"{CFM_TO_L * STD_PER_ACTUAL:.1f} standard L/min, about a fifth less than at sea level.", "",
          "| Case | Flammable (slpm) | % of LFL in the enclosure branch (150 cfm) | in a 4 ft hood (286 cfm) | "
          "Air needed for 25 % (cfm) |", "|---|---|---|---|---|"]
    res["dilution"] = {}
    for name, q in C.items():
        s = q.get("h2", 0) / (lfl["h2"] / 100) + q.get("c2h4", 0) / (lfl["c2h4"] / 100)
        flam = q.get("h2", 0) + q.get("c2h4", 0)
        if flam == 0:
            continue
        air = lambda cfm: cfm * CFM_TO_L * STD_PER_ACTUAL                  # standard L/min of air in an actual cfm
        pct_e = 100 * s / air(P["dilution"]["enclosure_branch_cfm"])
        pct_h = 100 * s / air(P["dilution"]["fume_hood_cfm"][0])
        need = s / (P["dilution"]["target_pct_lfl"] / 100) / air(1.0)
        res["dilution"][name] = {"flam_slpm": flam, "pct_lfl_enclosure": pct_e, "pct_lfl_hood": pct_h, "cfm_needed": need}
        L.append(f"| {name} | {flam:.2f} | {pct_e:.1f} | {pct_h:.1f} | {need:.1f} |")
    q_tube = tube_volume_L()
    dw = res["dilution"]["window, 1700 sccm (recipe A's ratio)"]
    db = res["dilution"]["both failed open at once"]
    air_for_tube = q_tube / (0.25 * 0.033)
    L += ["", f"Reading: at the window's top the enclosure branch carries {dw['pct_lfl_enclosure']:.1f} % of the LFL, "
          "so dilution is enough and no burn-off (flare) is needed; MTI's hydrogen furnaces burn the outlet with a "
          "hand lighter, which an unattended instrument cannot do. Both orifice-limited releases at once would reach "
          f"{db['pct_lfl_enclosure']:.0f} % of the LFL in 150 cfm: that double failure is why the gas detectors and the "
          "excess-flow checks stop the flow, not the dilution. If the building's exhaust fan stops with the power, "
          f"the normally open purge pushes the tube's {q_tube:.1f} L of process gas out through the bubbler; it "
          f"needs about {air_for_tube:.0f} L of air to fall below 25 % of the LFL (at a mixture LFL of 3.3 %), less "
          "than the enclosure holds (failure-modes check, row 2).", ""]

    # S7 trap load
    tr = P["trap"]
    fs = P["flows"]["window_sccm"][1]
    r = P["flows"]["recipe_ratio_c2h4_h2"]
    c_g_min = 2 * fs * r / (1 + r) / 1000 / V_STD_L_MOL * 12.011          # g of carbon a minute in the ethylene fed
    rows = list(csv.DictReader(open(HERE / "inputs" / "option_c_sweep_1d.csv")))

    def inwin(rw):
        tp = rw["Tp_C"]
        tpv = None if tp in ("off", "", "nan") else float(tp)
        return ((tpv is None or tpv <= 650) and 725 <= float(rw["Tf_C"]) <= 775 and
                1000 <= float(rw["Q_sccm"]) <= 1700 and 1 <= float(rw["r"]) <= 4)
    win = [rw for rw in rows if inwin(rw)]
    shares = sorted(float(rw["trail_cshare_tar"]) for rw in win)
    med, mx = shares[len(shares) // 2], shares[-1]
    naph = max(float(rw["x_C10H8_ppm"]) for rw in win)
    load = {k: c_g_min * s * tr["condensable_share_of_tar"] * 60 for k, s in (("median", med), ("max", mx))}
    hours = {k: tr["capacity_g"] / v for k, v in load.items()}
    res["trap"] = {"carbon_g_min": c_g_min, "tar_share_median": med, "tar_share_max": mx, "load_g_h": load,
                   "hours_to_full": hours, "naphthalene_max_ppm": naph, "n_window_cases": len(win)}
    L += ["## S7. Tar and soot trap", "",
          f"- At 1,700 sccm the ethylene carries {c_g_min:.2f} g of carbon a minute. In DEC-341's window "
          f"({len(win)} of PR 89's 886 1D cases) the tar leaving the growth zone holds {100 * med:.2f} % of it "
          f"(median) to {100 * mx:.2f} % (largest).",
          f"- Most of the model's tar is benzene, which stays a vapor at room temperature; naphthalene reaches "
          f"{naph:.0f} ppm at most, under its room-temperature saturation (about 110 ppm). What the trap catches is "
          "soot and the heavier aromatics the mechanism does not carry, taken here as "
          f"{100 * tr['condensable_share_of_tar']:.0f} % of the tar (agent-assumed).",
          f"- Load: {load['median']:.3f} g/h (median) to {load['max']:.2f} g/h (largest). A {tr['capacity_g']:.0f} g "
          f"element lasts {hours['median']:.0f} h to {hours['max']:.0f} h of growth gas: about "
          f"{hours['median'] / tr['flammable_hours_per_year']:.1f} years to "
          f"{hours['max'] / tr['flammable_hours_per_year'] * 52:.0f} weeks at {tr['flammable_hours_per_year']} h a year. "
          "Change it when the cross's pressure at a set flow has risen 0.3 kPa above its clean value (a check in "
          "the start-up self-test), or every six months.",
          "- The trap element is polyester (5 um) or stainless mesh, never copper wool: ethylene pyrolysis makes "
          "acetylene, which forms explosive copper acetylide on copper (Lesker's metal-wool trap ships with copper).",
          ""]

    (OUT / "sizing.json").write_text(json.dumps(res, indent=1, default=float))
    (OUT / "sizing.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
