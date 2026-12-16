#!/usr/bin/env python3
"""Does today's water source (DEC-303: 1 % O2 in Ar, burned with the excess H2) still make water in option C?

DEC-303 chose a dilute-O2 line "burned in the preheater" (design/growth/analysis/sizing.py S3, after Oliver et al.
2013's Robofurnace). PR 89's operating window for option C (DEC-341, agent-proposed) keeps the preheat furnace off,
or at most 650 C, so the O2 must now burn in the growth furnace itself, on the way to the coupon. This script asks the
gas-phase chemistry how much of the O2 reaches the coupon as water, and how much goes to CO, CO2 or oxygenates instead
(ethylene competes with hydrogen for the oxygen).

Method: the same Lagrangian plug flow as simulation/coupled-cht/options/c_chem1d.py. The gas parcel steps through the
5 mm rings of option C's 1D thermal history (inputs/option_c_gas_histories.json, PR 89's coupled 1D tube model at
1c382bb), each ring an isothermal constant-pressure batch reactor at the ring's gas temperature for the ring's
residence time, with the CRECK C1-C3 HT mechanism (114 species, 1999 reactions; the repo's choice,
simulation/coupled-cht/chem/mechanisms.py). Gas phase only: no wall or catalyst reactions.

Feeds, at each case's recipe (C2H4:H2 ratio, dilution):
  - "O2 line": the 1 % O2 in Ar mix at the flow that makes the target water if every O2 gave two H2O;
  - "water line": the target water added as H2O directly (a saturator, permeation or vapor source), as a control.
Targets 50, 100 and 200 ppm of water.

    /tmp/chemvenv/bin/python design/growth/gas-ends/o2_water_check.py
    (needs simulation/coupled-cht/chem/mech-cache/creck.yaml: python simulation/coupled-cht/chem/mechanisms.py creck)

Writes out/o2_water.json and out/o2_water.md.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MECH = REPO / "simulation" / "coupled-cht" / "chem" / "mech-cache" / "creck.yaml"
HIST = HERE / "inputs" / "option_c_gas_histories.json"
OUT = HERE / "out"
P_ATM = 101325.0
O2_MIX = 0.01                 # DEC-303's cylinder: 1.0 % O2 in Ar (growth BOM G62)
TARGETS_PPM = (50.0, 100.0, 200.0)
OXY = ("H2O", "O2", "CO", "CO2", "CH2O", "CH2CO", "CH3CHO", "OH", "H2O2", "HO2", "CH3OH")


def parse(label: str) -> dict:
    """Tf750_Q1200_r1.4_d0.00none_w0_poff -> dict."""
    p = label.split("_")
    d = {"Tf_C": float(p[0][2:]), "Q_sccm": float(p[1][1:]), "r": float(p[2][1:])}
    dil = p[3][1:]
    d["dil"] = float(dil[:4])
    d["inert"] = dil[4:]
    d["preheat"] = p[5][1:]
    return d


def feed(c: dict, target_ppm: float, mode: str) -> dict:
    """Mole fractions entering the tube. The recipe's C2H4 and H2 at ratio r share (1 - dil); an inert takes dil.
    mode 'o2': the O2 mix is added on top, as its own MFC would (total flow rises by the mix flow);
    mode 'h2o': water is added on top."""
    X = {"C2H4": (1 - c["dil"]) * c["r"] / (1 + c["r"]), "H2": (1 - c["dil"]) / (1 + c["r"])}
    if c["dil"] > 0:
        X[c["inert"].upper()] = c["dil"]
    if mode == "o2":
        x_o2 = target_ppm / 2.0 * 1e-6                 # two H2O per O2 at full conversion
        f_mix = x_o2 / O2_MIX                          # share of the final flow that is the 1 % mix
        X = {k: v * (1 - f_mix) for k, v in X.items()}
        X["O2"] = x_o2
        X["AR"] = X.get("AR", 0.0) + f_mix * (1 - O2_MIX)
    elif mode == "h2o":
        w = target_ppm * 1e-6
        X = {k: v * (1 - w) for k, v in X.items()}
        X["H2O"] = w
    return X


def march(g, X0: dict, T_C: np.ndarray, t_s: np.ndarray):
    import cantera as ct
    dt = np.diff(np.concatenate([[0.0], t_s]))
    g.TPX = 300.0, P_ATM, X0
    Y = g.Y.copy()
    io2 = g.species_index("O2")
    x_o2_0 = g.X[io2]
    t90 = None
    for i, (T, d) in enumerate(zip(T_C + 273.15, dt)):
        g.TPY = float(T), P_ATM, Y
        if T > 500.0:
            r = ct.IdealGasConstPressureReactor(g, energy="off")
            net = ct.ReactorNet([r])
            net.advance(float(d))
            Y = r.thermo.Y.copy()
        if x_o2_0 > 0 and t90 is None:
            g.TPY = 300.0, P_ATM, Y
            if g.X[io2] < 0.1 * x_o2_0:
                t90 = i
    g.TPY = 300.0, P_ATM, Y
    out = {s: float(g.X[g.species_index(s)] * 1e6) for s in OXY if s in g.species_names}
    for s in ("C2H4", "C2H2", "H2", "CH4", "C6H6"):
        out[s] = float(g.X[g.species_index(s)] * 1e6)
    return out, t90


def main():
    import cantera as ct
    g = ct.Solution(str(MECH))
    H = json.loads(HIST.read_text())["cases"]
    res = []
    t0 = time.time()
    for label, h in H.items():
        c = parse(label)
        x = np.array(h["x_mm"])
        T = np.array(h["gas_C"])
        t = np.array(h["t_s"])
        k = int(np.argmin(np.abs(x)))         # coupon center
        for target in TARGETS_PPM:
            for mode in ("o2", "h2o"):
                X0 = feed(c, target, mode)
                o, i90 = march(g, X0, T[: k + 1], t[: k + 1])
                o_in = 2 * X0.get("O2", 0.0) * 1e6 + X0.get("H2O", 0.0) * 1e6     # O atoms fed, ppm of the flow
                row = dict(case=label, **c, target_ppm=target, mode=mode,
                           O_fed_ppm=o_in, H2O_ppm=o["H2O"], O2_left_ppm=o["O2"], CO_ppm=o["CO"], CO2_ppm=o["CO2"],
                           CH2O_ppm=o.get("CH2O", 0.0), CH2CO_ppm=o.get("CH2CO", 0.0),
                           CH3CHO_ppm=o.get("CH3CHO", 0.0),
                           water_yield=o["H2O"] / target,
                           x90_mm=(float(x[i90]) if i90 is not None else None),
                           T90_C=(float(T[i90]) if i90 is not None else None),
                           t_coupon_s=float(t[k]), T_coupon_C=float(T[k]))
                res.append(row)
        print(f"{label}: done ({time.time() - t0:.0f} s)", flush=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "o2_water.json").write_text(json.dumps(dict(
        method="Lagrangian plug flow through option C's 1D thermal histories; CRECK C1-C3 HT, gas phase only",
        histories=str(HIST.relative_to(REPO)), mechanism="CRECK C1-C3 HT 114 species (simulation/coupled-cht/chem)",
        cantera=ct.__version__, rows=res), indent=1))
    write_md(res)


def o_atoms(r: dict) -> float:
    """Oxygen atoms at the coupon, ppm of the gas (each species' ppm times its O count)."""
    return (r["H2O_ppm"] + 2 * r["O2_left_ppm"] + r["CO_ppm"] + 2 * r["CO2_ppm"] + r["CH2O_ppm"] + r["CH2CO_ppm"]
            + r["CH3CHO_ppm"])


def write_md(res):
    # Fractions of the oxygen atoms at the coupon (ratios at one point, so the change in the number of moles as
    # ethylene cracks or polymerizes cancels; mole-fraction "yields" over the feed would not)
    for r in res:
        o = o_atoms(r)
        r["f_water"] = r["H2O_ppm"] / o
        r["f_o2"] = 2 * r["O2_left_ppm"] / o
        r["f_co"] = (r["CO_ppm"] + 2 * r["CO2_ppm"]) / o
        r["f_oxy"] = (r["CH2O_ppm"] + r["CH2CO_ppm"] + r["CH3CHO_ppm"]) / o
    L = ["# Does the dilute-O2 water line still make water in option C?", "",
         "Generated by [`o2_water_check.py`](../o2_water_check.py). Gas-phase chemistry only (CRECK C1-C3 HT), along "
         "option C's 1D thermal histories from PR 89's sweep (inputs/option_c_gas_histories.json). Simulated, "
         "agent-run, unmeasured.", "",
         "Each row feeds either the 1 % O2 in Ar mix at the flow that would make the target water if every O2 "
         "gave two H2O (O2 line, DEC-303), or the same water directly (water line). The columns split the oxygen atoms "
         "that reach the coupon's center among water, unreacted O2, CO and CO2, and oxygenates (formaldehyde, ketene, "
         "acetaldehyde). These are ratios at one point, so they do not depend on how much the gas's mole count changes "
         "as ethylene cracks. 'O2 90 % gone by' is where 90 % of the O2 has reacted (x = 0 is the coupon's center; the "
         "growth furnace's heated zone is x = -100 to +100 mm).", "",
         "| Case (growth furnace, flow, C2H4:H2, dilution, preheat) | Target water (ppm) | Feed | Oxygen as water | "
         "as O2 | as CO and CO2 | as oxygenates | O2 90 % gone by (x mm, gas C) |",
         "|---|---|---|---|---|---|---|---|"]
    for r in res:
        if r["target_ppm"] != 100.0 and not (r["case"].startswith("Tf750_Q1200_r1.4_d0.00none") and r["mode"] == "o2"):
            continue
        name = f"{r['Tf_C']:.0f} C, {r['Q_sccm']:.0f} sccm, {r['r']:g}, " + \
               (f"{r['dil']:.0%} {r['inert']}" if r['dil'] > 0 else "none") + f", {r['preheat']}"
        o90 = f"{r['x90_mm']:.0f} mm, {r['T90_C']:.0f} C" if r["x90_mm"] is not None else \
            ("-" if r["mode"] == "h2o" else "not by the coupon")
        L.append(f"| {name} | {r['target_ppm']:.0f} | {'O2 line' if r['mode'] == 'o2' else 'water line'} | "
                 f"{r['f_water']:.0%} | {r['f_o2']:.0%} | {r['f_co']:.0%} | {r['f_oxy']:.0%} | {o90} |")
    o2 = [r for r in res if r["mode"] == "o2"]
    w = [r for r in res if r["mode"] == "h2o"]
    o2_off = [r for r in o2 if r["preheat"] == "off"]
    L += ["", "## Summary", "",
          f"- **O2 line (DEC-303), all {len(o2)} rows:** {min(r['f_water'] for r in o2):.0%} to "
          f"{max(r['f_water'] for r in o2):.0%} of the oxygen reaches the coupon as water; "
          f"{min(r['f_co'] for r in o2):.0%} to {max(r['f_co'] for r in o2):.0%} as CO and CO2; up to "
          f"{max(r['f_o2'] for r in o2):.0%} still as O2.",
          f"- **With the preheat off** (DEC-341's window), {len(o2_off)} rows: water {min(r['f_water'] for r in o2_off):.0%} "
          f"to {max(r['f_water'] for r in o2_off):.0%}, unreacted O2 up to {max(r['f_o2'] for r in o2_off):.0%}.",
          f"- **Water line, all {len(w)} rows:** {min(r['f_water'] for r in w):.1%} to {max(r['f_water'] for r in w):.1%} "
          "of the oxygen is still water at the coupon (the rest is CO).",
          "- Ethylene takes the oxygen before hydrogen does: most of the O2 that reacts ends as CO, so the "
          "O2 line cannot set the water at the catalyst unless the O2 burns with hydrogen alone, before the "
          "ethylene joins (a room-temperature palladium recombiner in the H2 line), or the water is added directly."]
    (OUT / "o2_water.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    import sys
    if "--md-only" in sys.argv:          # rewrite the table from out/o2_water.json without rerunning the chemistry
        write_md(json.loads((OUT / "o2_water.json").read_text())["rows"])
    else:
        main()
