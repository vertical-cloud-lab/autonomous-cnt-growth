#!/usr/bin/env python3
"""Hand calculations against the bench model (Run 4): does the FE model of the whole bench agree with simple
estimates built from the same inputs?

    /tmp/sv/bin/python simulation/structural/handcalc.py      # writes out/handcalc.json and out/handcalc.md

1. First sway mode (front to back). Each of the six legs is a column between the shelf ring and the top ring
   (H = 587 mm), with a bracket joint (rotational spring k) at both ends and rails taken as rigid. Slope-deflection
   for symmetric sway gives K_leg = (12 EI / H^3) k / (k + 6 EI / H). Bounds: k = the in-plane joint alone, and k plus
   the out-of-plane stiffness of the X-rail joints at the same leg (k_joint_other k per X-rail), each in series with
   the Y-rail's own end stiffness 6 EI / L_rail. In series with the six pads' shear springs. Mass: the first mode's
   effective mass from the FE (out/modes.json), so this checks stiffness, not mass.
2. Pump bounce on its four rubber feet in series with the shelf plate's central stiffness (the 6.35 mm plate spans
   about 600 x 570 mm with no rail under the pump).
3. Camera post stack (TR6 in PH6 on BA2) rocking about its base: two joints of k_post_joint in series, lens and
   camera 0.642 kg at the top (281.5 mm above the camera shelf) plus their own inertia.
4. Deck under the SEFA 600 lb load: the deck plate and the two X-rails as one simply supported beam over the 705 mm
   bay (no composite action), the plate's own panel deflection added (Timoshenko plate table, b/a = 1.24).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
from bench_model import BenchParams, RAIL, AL, GEO  # noqa: E402


def main():
    p = BenchParams()
    E, I = AL.E, RAIL.Iz
    EI = E * I
    G, F = GEO["params"], GEO["frame"]
    zt = G["z_deck"] - G["deck_t"] - F["s"] / 2
    zs = G["shelf_z"] - F["s"] / 2
    H = (zt - zs) * 1e-3
    L_rail = (2 * (G["deck_y"] - F["s"] / 2) - F["s"]) * 1e-3
    k_rail = 6 * EI / L_rail
    modes = json.loads((HERE / "out" / "modes.json").read_text())
    rows = []
    # 1. sway
    m1 = modes["modes"][0]
    f_fe = m1["f_hz"]
    mtot = modes["model"]["mass_kg"]
    m_eff = m1["eff_y"] * mtot
    out = {}
    for label, kj in (("in-plane joints only", p.k_joint),
                      ("plus X-rail joints out of plane (1.33 per leg end)", p.k_joint + 1.33 * p.k_joint * p.k_joint_other)):
        k = 1 / (1 / kj + 1 / k_rail)
        K_leg = 12 * EI / H ** 3 * k / (k + 6 * EI / H)
        K = 1 / (1 / (6 * K_leg) + 1 / (6 * p.k_pad_h))
        f = math.sqrt(K / m_eff) / (2 * math.pi)
        out[label] = dict(k_eff=k, K_N_per_m=K, f_hz=f)
    lo, hi = min(v["f_hz"] for v in out.values()), max(v["f_hz"] for v in out.values())
    rows.append(dict(check="first sway mode (Hz)", hand=f"{lo:.2f} to {hi:.2f}", fe=f"{f_fe:.2f}",
                     agree=bool(lo * 0.9 <= f_fe <= hi * 1.1), detail=out, m_eff_kg=m_eff))
    # 2. pump bounce
    m_p = [q for q in GEO["parts"] if q["name"] == "pump"][0]["mass_kg"]
    # the right shelf plate (6.35 mm, about 600 x 570 mm between rails, no rail under the pump) in series with the
    # feet: central-load stiffness D / (alpha a^2), alpha = 0.0121 for b/a = 1.05 (Timoshenko and Woinowsky-Krieger)
    t_s = F["plate_t_shelf"] * 1e-3
    D_s = E * t_s ** 3 / (12 * (1 - 0.33 ** 2))
    k_plate = D_s / (0.0121 * 0.57 ** 2)
    k_ser = 1 / (1 / (4 * p.k_pump_foot) + 1 / k_plate)
    f_b = math.sqrt(k_ser / m_p) / (2 * math.pi)
    f_b_rigid = math.sqrt(4 * p.k_pump_foot / m_p) / (2 * math.pi)
    fe_pump = [r for r in modes["modes"] if r["main"] == "pump" and r["direction"] == "Z"]
    fe_b = fe_pump[0]["f_hz"] if fe_pump else float("nan")
    rows.append(dict(check="pump bounce on its feet (Hz)", hand=f"{f_b:.1f} (feet in series with the shelf plate; {f_b_rigid:.1f} on a rigid shelf)",
                     fe=f"{fe_b:.1f}", agree=bool(abs(fe_b / f_b - 1) < 0.15)))
    # 3. camera post rocking
    k_r = 1 / (2 / p.k_post_joint)
    h = 0.2815
    J = 0.642 * h ** 2 + 2.2e-3
    f_c = math.sqrt(k_r / J) / (2 * math.pi)
    fe_cam = [r for r in modes["modes"] if r["main"] == "camera"]
    fe_c = fe_cam[0]["f_hz"] if fe_cam else float("nan")
    rows.append(dict(check="camera post rocking (Hz)", hand=f"{f_c:.1f}", fe=f"{fe_c:.1f}", agree=bool(abs(fe_c / f_c - 1) < 0.15)))
    # 4. deck under 600 lb
    q = 2669.0 / ((G["deck_x1"] - G["deck_x0"]) * 2 * G["deck_y"] * 1e-6)
    span, width = 0.705, 2 * G["deck_y"] * 1e-3
    t = G["deck_t"] * 1e-3
    EI_b = E * width * t ** 3 / 12 + 2 * EI
    w = q * width
    d_beam = 5 * w * span ** 4 / (384 * EI_b)
    D = E * t ** 3 / (12 * (1 - 0.33 ** 2))
    d_plate = 0.0059 * q * 0.57 ** 4 / D
    checks = json.loads((HERE / "out" / "checks.json").read_text())
    fe_d = checks["sefa"]["as designed"]["deck"]["max_down_rel_leg_tops_mm"]
    hand = (d_beam + d_plate) * 1e3
    rows.append(dict(check="deck under 600 lb (mm)", hand=f"{hand:.2f} (simple span; continuity over the middle legs lowers it)",
                     fe=f"{fe_d:.2f}", agree=bool(fe_d <= hand * 1.1)))
    (HERE / "out" / "handcalc.json").write_text(json.dumps(rows, indent=1, default=float))
    L = ["# Hand calculations against the bench model (handcalc.py)", "",
         "Same inputs as the FE model (bench_model.BenchParams, geometry.json). Agreement means the hand value brackets "
         "or bounds the FE value as stated.", "", "| Check | Hand calculation | FE model | Agrees |", "|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['check']} | {r['hand']} | {r['fe']} | {'yes' if r['agree'] else 'no'} |")
    L += ["", f"Sway estimate: story height {H * 1e3:.0f} mm, rail EI {EI:.0f} N m2, Y-rail end stiffness {k_rail:.0f} N m/rad, "
          f"effective mass {m_eff:.0f} kg (mode 1)."]
    (HERE / "out" / "handcalc.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
