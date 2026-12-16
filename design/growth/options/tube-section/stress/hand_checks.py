#!/usr/bin/env python3
"""Hand checks beside the CalculiX runs: flat walls under one atmosphere, and heat-up and cool-down gradients.

1. Flats under vacuum: a long plate of span b and thickness t with its long edges held by the corners (clamped)
   carries q b^2 / (2 t^2) at the edges (Roark, fixed-fixed strip); simply supported, 3 q b^2 / (4 t^2) at mid-span.
2. Ramps: a 3 mm wall heated or cooled from one face at rate beta lags by dT = beta t^2 / (2 alpha) through its
   thickness; held in the hoop direction, that gives at most E a dT / (1 - nu).

    python hand_checks.py      # out/hand_checks.json
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P_ATM = 0.101325            # MPa
E, NU, CTE = 72.7e3, 0.17, 0.55e-6       # fused quartz (MPa, -, 1/K)
K, RHO, CP = 1.4, 2200.0, 1000.0          # W/m K (1.4 at room temperature, rising to about 2 at 700 C), kg/m3, J/kg K
ALPHA = K / (RHO * CP)                    # m2/s
DESIGN, STRENGTH = 6.8, 48.0              # MPa: Momentive design tensile stress (1,000 psi) and short-term strength

FLATS = {   # section: flat span between its supports (mm), wall (mm)
    "rect (44 mm flats, sharp corners)": (44.0, 3.0),
    "sq_fused (PR 87's 44 mm flats)": (44.0, 3.0),
    "sq_fused with 5 mm walls": (40.0, 5.0),
    "rrect (26 mm flats between R12 corners)": (26.0, 3.0),
    "dflat (inset window, 20.4 to 21.8 mm between its chords)": (21.8, 3.0),
}


def main() -> int:
    out = {"flats_vacuum": {}, "ramps": {}, "inputs": dict(P_atm_MPa=P_ATM, E_MPa=E, nu=NU, cte_per_K=CTE,
                                                          alpha_m2_s=ALPHA, design_MPa=DESIGN, strength_MPa=STRENGTH)}
    for name, (b, t) in FLATS.items():
        clamped = P_ATM * b * b / (2 * t * t)
        simple = 3 * P_ATM * b * b / (4 * t * t)
        out["flats_vacuum"][name] = dict(span_mm=b, wall_mm=t, clamped_edge_MPa=round(clamped, 2),
                                         simply_supported_mid_MPa=round(simple, 2),
                                         margin_on_design_clamped=round(DESIGN / clamped, 2))
    for label, beta_K_min in (("MTI furnace maximum ramp, 10 K/min", 10.0), ("furnace opened to cool, about 100 K/min", 100.0)):
        beta = beta_K_min / 60.0
        dT = beta * (3e-3) ** 2 / (2 * ALPHA)
        out["ramps"][label] = dict(through_wall_K=round(dT, 2), stress_bound_MPa=round(E * CTE * dT / (1 - NU), 3))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "hand_checks.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
