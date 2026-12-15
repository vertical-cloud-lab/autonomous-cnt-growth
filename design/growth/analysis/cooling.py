#!/usr/bin/env python3
"""Cooling-water sizing for the reaction cell (v4 note 2:15, issue 84): heat load, flow, pressure drop through the
coil and its fittings, the chiller's margin, and the flow switch's trip point.

Questions:
  C1  How much heat does the water carry away, at the growth set points (REQ-301: 550 to 950 C)?
  C2  Does the chiller's pump push 1 L/min through the circuit (coil, fittings, flow switch, hoses)?
  C3  Is the chiller big enough, and what would make it too small?
  C4  Where should the flow switch trip?

Inputs and their sources are in the INPUTS dict. Run: python design/growth/analysis/cooling.py
Writes out/cooling.md and out/cooling.json. Every number is a hand calculation (agent-proposed) unless sourced.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "cad" / "groups"))
import water  # noqa: E402  the coil's route (its length) comes from the model, not from here

INPUTS = {
    # C1 heat load
    "cht_heater_W_750": (120.6, "simulation/coupled-cht/README.md: heater power, run 1 (750 C set point)"),
    "inlet_coupling_W": (44.0, "simulation/coupled-cht/README.md, RISK-312: heat into the inlet O-ring coupling"),
    "s5_W": ({650: 290.0, 750: 369.0, 900: 521.0, 1000: 648.0},
             "design/growth/analysis/out/sizing.md, S5: hand estimate, platen radiation + gas loss (an upper bound: "
             "it puts every watt into the walls and none into the gas leaving the cell)"),
    # C2 hydraulics
    "flow_Lpm": (1.0, "agent-proposed; the NRC400's pump gives 1 L/min at 0.88 bar (manual rev 02, section 5)"),
    "pump_bar_at_1Lpm": (0.88, "Laird NRC400-T0-00-PC2 user manual rev 02, section 5"),
    "pump_bar_max": (0.91, "same: maximum available pressure"),
    "tube_id_mm": (water.TUBE_ID, "McMaster 5174K21: 1/4 in. OD x 0.030 in. wall (0.19 in. ID)"),
    "coil_bend_mm": (2 * water.R, "groups/water.py: coil diameter on the arms"),
    "hose_id_mm": (9.53, "3/8 in. ID PVC hose (G50e), to match the chiller's 3/8 in. couplings"),
    "hose_len_m": (4.5, "groups/water.py: the two hoses, 2.25 and 2.23 m, barbs to the chiller on the floor"),
    "K_fittings": ({"90 deg bends, R/d = 3 (8)": 8 * 0.3, "compression adapters (4)": 4 * 0.5,
                    "hose barbs, entry and exit (4)": 4 * 1.0, "chiller couplings (2)": 2 * 1.5},
                   "loss coefficients for small fittings (Idelchik, Crane TP-410 orders of magnitude; agent-proposed)"),
    "switch_bar": ((0.03, 0.14), "piston flow switch at 0.26 gpm: 0.5 to 2 psi (agent-proposed range; confirm on Gems "
                                 "FS-380's pressure-drop chart before ordering)"),
    # C3 chiller
    "chiller_W": (400.0, "NRC400: 400 W at a 20 C set point and 20 C ambient (manual rev 02, section 5)"),
    # water at 20 C
    "rho": (998.0, "water, 20 C"), "mu": (1.0e-3, "water, 20 C"), "cp": (4182.0, "water, 20 C"),
}


def v(k):
    return INPUTS[k][0]


def c1():
    s5 = v("s5_W")
    s5_950 = s5[900] + (s5[1000] - s5[900]) * 0.5
    ratio = s5_950 / s5[750]
    cht_950 = v("cht_heater_W_750") * ratio
    rows = [("750 C, coupled heat-flow model", v("cht_heater_W_750") + v("inlet_coupling_W")),
            ("950 C, the model scaled by S5's 750-to-950 ratio", cht_950 + v("inlet_coupling_W")),
            ("750 C, S5 upper bound", s5[750] + v("inlet_coupling_W")),
            ("950 C, S5 upper bound", s5_950 + v("inlet_coupling_W"))]
    return rows, ratio


def c2(L_coil_m):
    Q = v("flow_Lpm") / 60e3
    d = v("tube_id_mm") / 1e3
    A = math.pi * d * d / 4
    vel = Q / A
    rho, mu = v("rho"), v("mu")
    Re = rho * vel * d / mu
    f = 0.316 * Re ** -0.25                                   # Blasius, smooth tube, 4e3 < Re < 1e5
    De_ratio = d / (v("coil_bend_mm") / 1e3)
    coil_factor = 1 + 0.075 * Re ** 0.25 * De_ratio ** 0.5    # Ito's turbulent coil correction (about 1.15)
    dyn = rho * vel ** 2 / 2
    dp_tube = f * (L_coil_m / d) * dyn * coil_factor
    K = sum(v("K_fittings").values())
    dp_fit = K * dyn
    dh = v("hose_id_mm") / 1e3
    vh = Q / (math.pi * dh * dh / 4)
    Reh = rho * vh * dh / mu
    fh = 64 / Reh if Reh < 2300 else 0.316 * Reh ** -0.25
    dp_hose = fh * (v("hose_len_m") / dh) * rho * vh ** 2 / 2
    lo, hi = v("switch_bar")
    total = (dp_tube + dp_fit + dp_hose) / 1e5
    return dict(velocity_m_s=vel, Re=Re, f=f, coil_factor=coil_factor, dp_tube_bar=dp_tube / 1e5,
                dp_fittings_bar=dp_fit / 1e5, dp_hoses_bar=dp_hose / 1e5, dp_total_bar=(total + lo, total + hi),
                margin_bar=(v("pump_bar_at_1Lpm") - total - hi, v("pump_bar_at_1Lpm") - total - lo))


def main():
    pieces, _ = water.coil_route()
    L = water.length(pieces) / 1000.0
    rows, ratio = c1()
    h = c2(L)
    mdot = v("flow_Lpm") / 60e3 * v("rho")
    design_W = rows[1][1]
    upper_W = rows[3][1]
    rise = [(n, W, W / (mdot * v("cp"))) for n, W in rows]
    checks = [
        ("C2 the pump moves 1 L/min through the circuit with pressure to spare", h["margin_bar"][0] > 0,
         f"circuit {h['dp_total_bar'][0]:.2f} to {h['dp_total_bar'][1]:.2f} bar at 1 L/min; pump 0.88 bar; "
         f"margin {h['margin_bar'][0]:.2f} to {h['margin_bar'][1]:.2f} bar"),
        ("C3 the chiller covers the design load (950 C, coupled model) with a factor of 1.5", v("chiller_W") >= 1.5 * design_W,
         f"{design_W:.0f} W x 1.5 = {1.5 * design_W:.0f} W against 400 W"),
        ("C3 the S5 upper bound at 950 C exceeds the chiller (stated, not hidden)", upper_W > v("chiller_W"),
         f"{upper_W:.0f} W > 400 W: if POC-302 measures more than 300 W into the water, change to building water or "
         f"a larger chiller (NRC1200: 1.2 kW)"),
    ]
    trip_Lpm = 0.15 * 3.785                                       # Gems FS-380, 0.15 gpm actuation
    res = dict(coil_length_m=L, heat_rows=rows, s5_ratio_750_950=ratio, hydraulics=h, water_rise_K=rise,
               flow_switch_trip_Lpm=trip_Lpm, checks=[(c, ok, m) for c, ok, m in checks],
               inputs={k: [val if not isinstance(val, dict) else {str(a): b for a, b in val.items()}, src]
                       for k, (val, src) in INPUTS.items()})
    OUT.mkdir(exist_ok=True)
    (OUT / "cooling.json").write_text(json.dumps(res, indent=1, default=float))
    md = ["# Cooling water for the reaction cell", "",
          "Made by `design/growth/analysis/cooling.py` (v4 note 2:15, issue 84). Hand calculations; inputs and sources "
          "are in the script's `INPUTS`.", "",
          "## C1. Heat into the water", "",
          "| Case | Heat (W) | Water rise at 1 L/min (K) |", "|---|---|---|"]
    md += [f"| {n} | {W:.0f} | {r:.1f} |" for n, W, r in rise]
    md += ["", f"The design load is the coupled heat-flow model scaled to 950 C: **{design_W:.0f} W**. The S5 hand "
           f"estimate is an upper bound ({upper_W:.0f} W at 950 C), because it puts every watt into the walls.", "",
           "## C2. Pressure drop at 1 L/min", "",
           f"- Coil: {L:.2f} m of 1/4 in. copper (4.83 mm bore) from the model's route; velocity "
           f"{h['velocity_m_s']:.2f} m/s, Re {h['Re']:.0f} (turbulent), coil correction x{h['coil_factor']:.2f}: "
           f"**{h['dp_tube_bar']:.3f} bar**.",
           f"- Bends, compression adapters, barbs and couplings (sum of K = {sum(v('K_fittings').values()):.1f}): "
           f"{h['dp_fittings_bar']:.3f} bar.",
           f"- Hoses, 3/8 in. ID, {v('hose_len_m')} m: {h['dp_hoses_bar']:.4f} bar.",
           f"- Flow switch: {v('switch_bar')[0]} to {v('switch_bar')[1]} bar (to confirm on the maker's chart).",
           f"- Total: **{h['dp_total_bar'][0]:.2f} to {h['dp_total_bar'][1]:.2f} bar**, against the NRC400 pump's "
           f"0.88 bar at 1 L/min, so the flow will settle above 1 L/min.", "",
           "## C3. Chiller", "",
           "Laird Thermal Systems NRC400 (thermoelectric, 400 W at a 20 C set point and 20 C ambient, 1 L/min at "
           "0.88 bar, 100 to 230 V, 4.85 A, RS-232; 413 x 274 x 400 mm, 24 kg). Air enters its front and leaves its back, "
           "and its manual asks for 0.4 m clear in front and behind and 0.25 m at the sides (section 9, fig. 6), so it "
           "stands on the floor beside the growth enclosure, not on the bench's shelf (groups/water.py; in Rob's lab "
           "plan the gap between the enclosure and the fume hood leaves 201 mm at each side, an open item). It covers "
           "the design load with a factor of "
           f"{v('chiller_W') / design_W:.1f}. If the S5 bound were real, the loop would run warmer than its set point, "
           "not fail: the coil's job is to keep the CF seals, the viewport and the gate valve's O-ring cool. The flow "
           "switch cuts the heater in hardware (design/safety/interlocks.md); the chiller's temperature and alarms are "
           "read over its RS-232 port by the supervisor, which is logging, not a safety function. "
           "Trigger to change: POC-302 measures more than 300 W into the water (outlet minus inlet temperature times "
           "flow).", "",
           "## C4. Flow switch", "",
           f"Gems FS-380, brass, 0.15 gpm actuation ({trip_Lpm:.2f} L/min falling): trips at about half the normal "
           "flow, far enough below it not to chatter, and well above zero so a kinked hose trips it.", "",
           "## Checks", "", "| Check | Result | Detail |", "|---|---|---|"]
    md += [f"| {c} | {'pass' if ok else 'FAIL'} | {m} |" for c, ok, m in checks]
    md += ["", "Hot-wall note: a hot-wall tube (child 1's option C) needs water only at its end flanges; the same "
           "chiller and flow switch serve it with two short coils instead of one on a cross.", ""]
    (OUT / "cooling.md").write_text("\n".join(md))
    for c, ok, m in checks:
        print(("pass " if ok else "FAIL ") + c + ": " + m)
    return 0 if all(ok for _, ok, _ in checks) else 1


def figure() -> Path:
    """out/cooling_load.png (1920 x 1080, for the v5 re-cut): heat into the water against the chiller's capacity."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = json.loads((OUT / "cooling.json").read_text())
    cap = res["inputs"]["chiller_W"][0]
    deg = "\u00b0C"
    names = [f"750 {deg}: coupled heat-flow model", f"950 {deg}: design load", f"750 {deg}: hand upper bound",
             f"950 {deg}: hand upper bound"]
    rows = [(nm, w) for nm, (_, w) in zip(names, res["heat_rows"])]
    design = rows[1][1]
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
    fig.subplots_adjust(left=0.03, right=0.97, top=0.84, bottom=0.17)
    y = [3.0, 2.0, 1.0, 0.0]
    col = ["#9aa6b2", "#2f6db5", "#c9d0d7", "#c9d0d7"]
    box = dict(facecolor="white", edgecolor="none", pad=1.5)
    ax.axvline(cap, color="#222", lw=4, zorder=1)
    ax.axvline(300, color="#555", lw=3, ls=(0, (6, 4)), zorder=1)
    for yy, (name, w), c in zip(y, rows, col):
        ax.barh(yy, w, height=0.42, color=c, zorder=2)
        ax.text(4, yy + 0.26, name, fontsize=34, va="bottom", ha="left", color="#222", bbox=box, zorder=3)
        ax.text(w + 8, yy, f"{w:.0f} W", fontsize=34, va="center", ha="left", color="#222", bbox=box, zorder=3)
    ax.text(cap + 8, 3.78, f"chiller: {cap:.0f} W", fontsize=34, va="bottom", ha="left", color="#222")
    ax.text(296, 3.78, "POC-302 trigger: 300 W", fontsize=34, va="bottom", ha="right", color="#555")
    ax.set_xlim(0, 760)
    ax.set_xticks(range(0, 701, 100))
    ax.set_ylim(-0.45, 4.3)
    ax.set_yticks([])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="x", labelsize=34)
    ax.set_xlabel("heat into the cooling water (W)", fontsize=34)
    fig.text(0.03, 0.935, f"The chiller covers the design load {cap / design:.1f} times over",
             fontsize=44, fontweight="bold", va="center", color="#111")
    fig.text(0.03, 0.025, f"SIMULATED  \u00b7  cooling.py: 750 {deg} from the coupled heat-flow model, 950 {deg} scaled "
             "by the hand estimate's ratio", fontsize=24, color="#888")
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W_, H_ = fig.bbox.width, fig.bbox.height
    for t in fig.findobj(plt.Text):
        if not t.get_text() or not t.get_visible():
            continue
        b = t.get_window_extent(r)
        assert b.x0 >= -0.5 and b.x1 <= W_ + 0.5 and b.y0 >= -0.5 and b.y1 <= H_ + 0.5, f"clipped: {t.get_text()!r}"
    out = OUT / "cooling_load.png"
    fig.savefig(out)
    plt.close(fig)
    return out


if __name__ == "__main__":
    rc = main()
    if "--figure" in sys.argv:
        print("wrote", figure())
    sys.exit(rc)
