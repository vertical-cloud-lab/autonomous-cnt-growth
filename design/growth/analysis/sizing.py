#!/usr/bin/env python3
"""Hand estimates behind the growth module's concept (issue 19). Standard library only.

Each block answers one design question and prints the numbers the README quotes. Every input
carries its source: a published recipe (BYU theses, Robofurnace, MIT cold-wall reactor), a
handbook value, or `agent-proposed` (nobody has chosen it yet). These are order-of-magnitude
estimates to size parts and to pick proof-of-concept tests, not a validated model.

    python design/growth/analysis/sizing.py --md design/growth/analysis/out/sizing.md

Questions answered:
  S1  Do the MFC ranges cover every published BYU, Robofurnace and MIT recipe?
  S2  How long does gas spend in the preheater, and in transit to the substrate?
  S3  How much water does a dilute-O2 line make, against a bubbler?
  S4  How long does purging take after a load: flow purge against pump-and-backfill?
  S5  How much power does the stage heater need, and how much heat must the cell walls reject?
  S6  Joule-heated stainless foil (stage option B): current, voltage and the uniform length.
  S7  Is weighing the forest precise enough for porosity? (open question 3 of the debrief)
  S8  Runs per day, unattended.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

SIGMA = 5.670e-8          # W m^-2 K^-4
T_STD = 273.15            # K; sccm referenced to 0 C and 1 atm here (Alicat's default is 25 C: +9 %)
P_ATM = 101325.0          # Pa

# ---------------------------------------------------------------- published recipes (S1, S2)
RECIPES = {
    # name: (temperature C, {gas: sccm}, source)
    "BYU growth A": (750, {"H2": 500, "C2H4": 700},
                     "Hutchison 2008 BYU senior thesis (R. C. Davis, advisor), sec. 2.3.1: 1-inch quartz "
                     "tube furnace (Lindberg/Blue M EW-33850), 500 sccm H2 ramp, 700 sccm C2H4 at 750 C"),
    "BYU cool-down": (200, {"Ar": 350}, "same thesis: Ar 350 sccm while cooling to 200 C"),
    "BYU growth B": (750, {"H2": 193, "C2H4": 129},
                     "Wood 2011 BYU honors thesis (R. Davis, advisor), sec. 3.5: 6 min at 750 C"),
    "BYU C infiltration": (900, {"Ar": 199.5, "C2H4": 189.9},
                           "Wood 2011, sec. 3.6: amorphous-carbon infiltration at 900 C, 30 or 120 min"),
    "Robofurnace dynamic": (750, {"He": 400, "H2": 100, "C2H4": 100},
                            "Oliver et al. 2013, Rev. Sci. Instrum. 84, 115105 (PMC3838427), Table 5"),
    "MIT cold-wall": (650, {"H2": 302, "C2H4": 121, "Ar": 175},
                      "Giannetto et al. 2023, ACS Nanosci. Au 3, 182: 604 sccm, 50 % H2, 20 % C2H4, "
                      "1 % alkyne (not in this gas set), Ar balance"),
}
# Mass flow controller full scales (agent-proposed; BOM lines G20-G24)
MFC_FS = {"C2H4": 1000, "H2": 1000, "Ar": 2000, "He": 1000, "O2mix": 50}
# Usable range of a thermal MFC: about 2 % to 100 % of full scale for +/-(0.8 % of reading +
# 0.2 % of full scale) class accuracy (Alicat MC-series datasheet class; confirm with the quote).
MFC_MIN_FRAC = 0.02

# ---------------------------------------------------------------- geometry (agent-proposed, cad/model.py)
TUBE_ID_CM = 2.2          # 1 in. OD quartz, 22 mm ID (agent-proposed; confirm with the bought tube)
HEATED_LEN_CM = 30.5      # Mini-Mite heated length, 12 in. (Robofurnace paper: "300 mm heated region")
TRANSIT_LEN_CM = 18.0     # furnace exit to substrate: 10 cm cool gap for the O-ring seal + 8 cm in the cell
CELL_VOLUME_L = 1.2       # 4.5 in. CF 6-way cross with reducers and gate valve, estimated from cad/model.py

# ---------------------------------------------------------------- S3 water
O2_MIX_FRACTION = 0.01    # 1 % O2 in Ar cylinder (agent-proposed; Robofurnace used 0.5 % O2 in He)


def s1_mfc_coverage():
    rows = []
    for name, (t, gases, src) in RECIPES.items():
        for g, q in gases.items():
            fs = MFC_FS.get(g)
            ok = fs is not None and MFC_MIN_FRAC * fs <= q <= fs
            rows.append((name, g, q, fs, ok))
    return rows


def s2_residence(q_sccm: float, t_c: float):
    """Residence in the heated tube and transit time to the substrate, plug flow, 1 atm."""
    area = math.pi / 4 * TUBE_ID_CM ** 2                      # cm^2
    q_hot = q_sccm * (t_c + 273.15) / T_STD / 60.0            # cm^3/s at temperature
    q_warm = q_sccm * (450.0) / T_STD / 60.0                  # cm^3/s at ~450 K in the unheated part
    tau_hot = area * HEATED_LEN_CM / q_hot
    tau_transit = area * TRANSIT_LEN_CM / q_warm
    v_hot = q_hot / area
    return tau_hot, tau_transit, v_hot


def s3_water(q_total_sccm: float, q_mix_sccm: float) -> float:
    """ppm H2O made when the O2 in the mix burns fully with excess H2 in the preheater (2 H2O per O2)."""
    return 2 * O2_MIX_FRACTION * q_mix_sccm / q_total_sccm * 1e6


def bubbler_ppm(q_total: float, q_carrier: float, t_c: float = 20.0) -> float:
    """Saturated carrier at t_c (Magnus/Buck water vapor pressure), diluted into q_total."""
    p_w = 611.21 * math.exp((18.678 - t_c / 234.5) * (t_c / (257.14 + t_c)))
    return p_w / P_ATM * q_carrier / q_total * 1e6, p_w


def s4_purge():
    c0_ppm = 209500.0                                         # O2 in air
    target = 10.0                                             # ppm O2 before H2 (agent-proposed)
    q_ar = 2000.0                                             # sccm Ar flow purge
    q_actual = q_ar * 300 / T_STD                             # cm^3/min at 300 K
    tau = CELL_VOLUME_L * 1000 / q_actual                      # min, well-mixed
    t_flow = tau * math.log(c0_ppm / target)
    # pump-and-backfill: base pressure 1 Torr (dry scroll at the cell, agent-proposed)
    p_base, p_fill = 1.0, 760.0
    cycles = math.ceil(math.log(c0_ppm / target) / math.log(p_fill / p_base))
    s_pump_l_s = 0.8                                          # effective speed at the cell, L/s (IDP-3 class, through KF-25)
    t_pump = CELL_VOLUME_L / s_pump_l_s * math.log(p_fill / p_base)    # s
    t_fill = CELL_VOLUME_L * 1000 / q_actual * 60                         # s at 2 slm Ar
    t_cycles = cycles * (t_pump + t_fill) / 60
    return tau, t_flow, cycles, t_pump, t_fill, t_cycles


def s5_heater(t_c: float, eps_top: float = 0.95, eps_body: float = 0.25, h_gas: float = 40.0):
    """1 in. platen (25 mm) on a heater body ~50 mm dia x 25 mm (agent-proposed envelope).

    eps_top 0.95 once a black forest covers the platen; eps_body for polished Mo/Inconel shields;
    h_gas for natural convection plus conduction in 1 atm H2/Ar (H2 conducts about 7x Ar), agent-proposed.
    """
    t = t_c + 273.15
    t_w = 300.0
    a_top = math.pi / 4 * 0.025 ** 2
    a_body = math.pi * 0.050 * 0.025 + math.pi / 4 * 0.050 ** 2 + (math.pi / 4 * 0.050 ** 2 - a_top)
    rad = SIGMA * (t ** 4 - t_w ** 4) * (eps_top * a_top + eps_body * a_body)
    conv = h_gas * (a_top + a_body) * (t - t_w)
    return rad, conv, rad + conv


def s5_wall(q_w: float, cell_area_m2: float = 0.09, h_air: float = 8.0, water_lpm: float = 1.0):
    dt_uncooled = q_w / (cell_area_m2 * h_air)
    dt_water = q_w / (4186.0 * water_lpm / 60.0)
    return dt_uncooled, dt_water


def s6_foil(t_c=750.0, t_um=25.0, w_mm=10.0, l_mm=40.0, eps=0.35, h_gas=60.0):
    """304 stainless strip heated by its own current. Resistivity 0.72 uOhm m at 20 C rising to about
    1.16 uOhm m at 800 C (handbook values for annealed 304); k about 21 W/m K at 700 C."""
    rho = 0.72e-6 + (1.16e-6 - 0.72e-6) * (t_c - 20) / (800 - 20)
    t = t_c + 273.15
    a = 2 * (w_mm * l_mm) * 1e-6
    p = (eps * SIGMA * (t ** 4 - 300 ** 4) + h_gas * (t - 300)) * a
    r = rho * (l_mm * 1e-3) / (t_um * 1e-6 * w_mm * 1e-3)
    i = math.sqrt(p / r)
    v = i * r
    h_eff = 4 * eps * SIGMA * t ** 3 + h_gas                # linearized loss coefficient
    k = 21.0
    l_heal_mm = math.sqrt(k * t_um * 1e-6 / (2 * h_eff)) * 1e3
    uniform_mm = l_mm - 2 * 3 * l_heal_mm                     # 3 healing lengths lost at each clamp
    # forest on one face: emissivity of that face goes to ~0.98
    p_forest = ((eps + 0.98) / 2 * SIGMA * (t ** 4 - 300 ** 4) + h_gas * (t - 300)) * a
    return dict(rho=rho, p=p, r=r, i=i, v=v, l_heal_mm=l_heal_mm, uniform_mm=uniform_mm, p_forest=p_forest)


def s7_mass(area_cm2=1.0, heights_um=(50, 100, 500, 1000, 2000), densities=(0.01, 0.03, 0.1),
            readability_mg=0.01):
    """Forest mass = density x volume. 0.01 to 0.1 g/cm^3 spans typical as-grown VACNT forests
    (to be confirmed against the science task's bibliography); semi-micro balance readability 0.01 mg."""
    out = []
    for h in heights_um:
        row = []
        for d in densities:
            m_mg = d * area_cm2 * h * 1e-4 * 1000
            row.append((m_mg, readability_mg / m_mg * 100))
        out.append((h, row))
    return out


def s8_throughput():
    steps = [  # minutes, agent-proposed from the recipes above; preheater stays hot all day
        ("robot load, gate valve shut", 2),
        ("pump-and-backfill purge (S4) and water baseline check", 3),
        ("stage ramp to 750 C at 150 C/min in H2/Ar", 5),
        ("anneal in H2 (BYU ramps take 8-10 min in H2)", 5),
        ("growth (BYU: 10 s to 6 min; Robofurnace 10 min)", 10),
        ("cool stage to 150 C in Ar", 8),
        ("vent to Ar, robot unload", 2),
    ]
    total = sum(m for _, m in steps)
    return steps, total, 24 * 60 / total


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args()
    L = ["# Growth module sizing estimates", "",
         "Generated by [`sizing.py`](../sizing.py). Hand estimates to size parts and choose proof-of-concept "
         "tests; every input is sourced in the script or marked agent-proposed. Not a validated model.", ""]

    L += ["## S1. Do the mass flow controller ranges cover the published recipes?", "",
          "Full scales (sccm): " + ", ".join(f"{g} {v}" for g, v in MFC_FS.items()) +
          f". A flow counts as covered between {MFC_MIN_FRAC:.0%} and 100 % of full scale.", "",
          "| Recipe | Gas | sccm | Full scale | Covered |", "|---|---|---|---|---|"]
    rows = s1_mfc_coverage()
    L += [f"| {n} | {g} | {q:g} | {fs} | {'yes' if ok else 'NO'} |" for n, g, q, fs, ok in rows]
    L += ["", "Sources: " + "; ".join(f"**{n}**: {src}" for n, (_, _, src) in RECIPES.items()), ""]

    L += ["## S2. Residence in the preheater and transit to the substrate", "",
          f"1 in. quartz tube, {TUBE_ID_CM * 10:.0f} mm ID, {HEATED_LEN_CM:.1f} cm heated; "
          f"{TRANSIT_LEN_CM:.0f} cm from the furnace exit to the substrate (plug flow, 1 atm).", "",
          "| Total flow (sccm) | Preheat T (C) | Residence in heated zone (s) | Gas speed hot (cm/s) | Transit to substrate (s) |",
          "|---|---|---|---|---|"]
    for q in (322, 600, 1200, 2000):
        for tp in (750, 900, 1000):
            th, tt, v = s2_residence(q, tp)
            L.append(f"| {q} | {tp} | {th:.2f} | {v:.1f} | {tt:.2f} |")
    L += ["", "Reading: at BYU's 1200 sccm the gas spends about 1.5 s at 750 C and reaches the substrate "
          "about 2 s later; at 322 sccm, about 6 s and 8 s. Total flow therefore changes the preheat dose as "
          "well as the supply, which is why the preheater temperature is a separate set point here "
          "(Meshot et al. 2009, decoupled precursor treatment).", ""]

    L += ["## S3. Water: dilute O2 burned in the preheater, against a bubbler", "",
          f"O2 mix: {O2_MIX_FRACTION:.0%} O2 in Ar through a 0-{MFC_FS['O2mix']} sccm MFC; each O2 makes two H2O "
          "with excess H2 at 750 C or above (the Robofurnace method: 0.5 % O2 in He gave 50-10,000 ppm, "
          "Oliver et al. 2013). Usable mix flow 1-50 sccm.", "",
          "| Total flow (sccm) | ppm H2O at 1 sccm mix | at 5 sccm | at 50 sccm |", "|---|---|---|---|"]
    for q in (322, 600, 1200, 2000):
        L.append(f"| {q} | {s3_water(q, 1):.0f} | {s3_water(q, 5):.0f} | {s3_water(q, 50):.0f} |")
    bp, pw = bubbler_ppm(1200, 10)
    L += ["", f"Bubbler for comparison: argon saturated at 20 C carries {pw / P_ATM:.2%} water "
          f"(vapor pressure {pw:.0f} Pa), so 10 sccm of carrier in 1200 sccm gives {bp:.0f} ppm; a 1 K room "
          f"drift changes it by about {(bubbler_ppm(1200, 10, 21)[0] / bp - 1):.1%}. The O2 line has no liquid, "
          "no temperature sensitivity and no condensation risk, so it is the primary; the bubbler is an option "
          "(qty 0) for more than about 3,000 ppm. A dew-point hygrometer on the exhaust measures what "
          "actually arrives (both methods need it).", ""]

    tau, t_flow, cycles, t_pump, t_fill, t_cyc = s4_purge()
    L += ["## S4. Purging after the robot loads a sample", "",
          f"Cell volume about {CELL_VOLUME_L} L. Target: below 10 ppm O2 (agent-proposed) before any H2.", "",
          f"- **Flow purge** with 2 slm Ar, well mixed: time constant {tau:.2f} min, so {t_flow:.1f} min to go "
          "from air to 10 ppm (longer in practice: water desorbs from the walls).",
          f"- **Pump and backfill** to 1 Torr and back to 760 Torr with Ar: {cycles} cycles, each about "
          f"{t_pump:.0f} s pumping and {t_fill:.0f} s filling, {t_cyc:.1f} min in all. It also gives a "
          "rate-of-rise leak check on every run, so the module has a small dry pump (BOM G40).", ""]

    L += ["## S5. Stage heater power and wall heat", "",
          "1 in. platen on a heater body about 50 mm across (agent-proposed envelope, replace with the "
          "vendor's drawing). Gas loss coefficient 40 W/m2K in 1 atm H2/Ar (agent-proposed).", "",
          "| Platen (C) | Radiation (W) | Gas loss (W) | Total (W) | Wall rise, no cooling (K) | Water rise at 1 L/min (K) |",
          "|---|---|---|---|---|---|"]
    for tc in (650, 750, 900, 1000):
        r, c, tot = s5_heater(tc)
        du, dw = s5_wall(tot)
        L.append(f"| {tc} | {r:.0f} | {c:.0f} | {tot:.0f} | {du:.0f} | {dw:.1f} |")
    L += ["", "Reading: a few hundred watts at infiltration temperature, most of it lost to the gas once "
          "H2 is present. Two consequences: (1) the heater's rating must be stated **in 1 atm of 50 % H2**, "
          "not in vacuum, so it is a question in the quote request and part of POC-302; (2) with only "
          "natural convection outside, the cell walls would run several hundred kelvin hot (an "
          "overestimate: it ignores radiation from the outer wall and conduction into the frame), so the "
          "cross carries a water coil, which holds the water rise to a few kelvin at 1 L/min. The "
          "viewports and the gate valve's elastomer seal set the wall limit.", ""]

    f = s6_foil()
    L += ["## S6. Option B: stainless foil heated by its own current", "",
          "25 um x 10 mm x 40 mm 304 strip at 750 C, emissivity 0.35 bare, gas loss 60 W/m2K "
          "(agent-proposed).", "",
          f"- Resistance {f['r'] * 1000:.0f} mOhm, power {f['p']:.0f} W bare and {f['p_forest']:.0f} W once a "
          f"forest blackens one face; current {f['i']:.0f} A at {f['v']:.1f} V. A 10 V, 30 A programmable "
          "supply covers it.",
          f"- Thermal healing length {f['l_heal_mm']:.1f} mm, so only about {3 * f['l_heal_mm']:.0f} mm at each "
          f"clamp runs cold and about {f['uniform_mm']:.0f} mm of the 40 mm strip is near uniform.",
          "- The strip's own resistance is a thermometer (304's resistivity rises about 60 % from 20 to "
          "800 C), and the power needed to hold temperature rises as the forest's emissivity takes over: a "
          "second in-situ signal. Both are POC-303 questions, not claims.", ""]

    L += ["## S7. Is weighing precise enough for porosity? (debrief open question 3)", "",
          "1 cm2 of forest; densities 0.01-0.1 g/cm3 span typical as-grown forests (to be checked against "
          "the science task's bibliography); semi-micro balance, 0.01 mg readability. Cells: forest mass in "
          "mg (readability as % of it).", "",
          "| Height (um) | 0.01 g/cm3 | 0.03 g/cm3 | 0.1 g/cm3 |", "|---|---|---|---|"]
    for h, row in s7_mass():
        L.append(f"| {h} | " + " | ".join(f"{m:.2f} mg ({e:.1f} %)" for m, e in row) + " |")
    L += ["", "Reading: weighing before and after growth resolves density to a few percent for forests "
          "taller than about 0.5 mm on 1 cm2, and is marginal below 100 um. The carrier is fused quartz "
          "(4.7 g, 5.0 g with its two pieces; design/in-situ/analysis/out/bench_balance.md, which also "
          "chooses the bench balance), so a semi-micro balance or a microbalance that takes 6 g or more can "
          "weigh carrier, pieces and forest together. An in-situ mass signal is the in-situ "
          "characterization task's choice (issue 20).", ""]

    steps, total, per_day = s8_throughput()
    L += ["## S8. Runs per day", "", "| Step | Minutes |", "|---|---|"]
    L += [f"| {s} | {m} |" for s, m in steps]
    L += [f"| **Total** | **{total}** |", "",
          f"About {per_day:.0f} runs a day if the robot and the queue keep up, against 16 in 24 h for "
          "Robofurnace (hot-wall, moving furnace) and 2-4 a workday by hand (Oliver et al. 2013). The "
          "preheater stays hot all day; only the small stage cycles. Carbon infiltration (30-120 min at "
          "900 C) adds its own time.", ""]

    text = "\n".join(L) + "\n"
    print(text)
    if a.md:
        a.md.parent.mkdir(parents=True, exist_ok=True)
        a.md.write_text(text)
    bad = [r for r in rows if not r[4]]
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
