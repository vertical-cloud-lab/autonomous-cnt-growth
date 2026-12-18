#!/usr/bin/env python3
"""Uncertainty sweep and bracing design study of the growth bench (Run 4).

    /tmp/sv/bin/python simulation/structural/study.py            # writes out/study.json and out/study.md (about 3 min)

Each configuration is built from bench_model.build() (the growth CAD's geometry and masses), then:
  modes   first 10 frequencies; the first three named by the part with most kinetic energy and their direction
  statics H2: 150 N along +Y at the gate face (hand-off push); C1: 500 N along +Y at the gate face (collision);
          L3: 445 N along +Y at the deck's front edge; S0x/S0y: 1 g sideways (uplift onset and sliding)
Outputs per configuration: f1..f10; the gate face's stiffness along Y; the substrate's motion under H2; the furnace
bore's motion relative to the tube seal under C1 (the quartz tube's clearance); the deck edge's motion under L3;
the lateral acceleration at which the first foot unloads.

Part 1 changes one uncertain input at a time on the bench as designed (low and high bounds from
literature/findings_A.md and findings_B.md, or agent-proposed where marked in bench_model.BenchParams).
Part 2 compares bracing, base and mounting options (design study; parts named in the README).
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
from bench_model import build, BenchParams, MM  # noqa: E402
from modes import analyze  # noqa: E402
import statics  # noqa: E402

H = 30.0          # plate mesh (mm) for the study: within 1.1 % of h = 20 on the first modes (out/modes.md)
D1 = ("diag_back_right", "diag_front_left", "diag_end_left", "diag_end_right")
ISO_K = 9.5 * (2 * np.pi * 10.0) ** 2 / 4      # pump mounts for a 10 Hz vertical mount frequency (isolation kit)

SENS = [
    # (name, overrides, basis)
    ("nominal", {}, "BenchParams() at h = 30"),
    ("joint 0.5 kN m/rad", dict(k_joint=0.5e3), "findings_A 4.2: low end (Kopets' measured brackets back-calculate to 0.15 to 0.64)"),
    ("joint 1 kN m/rad", dict(k_joint=1.0e3), "findings_A 4.2 sweep"),
    ("joint 7 kN m/rad", dict(k_joint=7.0e3), "findings_A 4.2 sweep"),
    ("joint 20 kN m/rad", dict(k_joint=2.0e4), "findings_A 4.2: high end"),
    ("joint rigid", dict(k_joint=1.0e7, k_joint_other=1.0), "bound"),
    ("joint out-of-plane 0.1", dict(k_joint_other=0.1), "agent-proposed bound"),
    ("joint out-of-plane 1.0", dict(k_joint_other=1.0), "agent-proposed bound"),
    ("joint translation 5e6", dict(k_joint_t=5e6), "agent-proposed bound"),
    ("joint translation 1e8", dict(k_joint_t=1e8), "agent-proposed bound"),
    ("pad shear 5e4", dict(k_pad_h=5e4), "natural rubber pad, G 0.3 MPa class (agent-proposed bound)"),
    ("pad shear 1e6", dict(k_pad_h=1e6), "pad slips to steel-on-floor friction contact (agent-proposed bound)"),
    ("pad vertical 1e6", dict(k_pad_v=1e6), "agent-proposed bound"),
    ("pad vertical 2e7", dict(k_pad_v=2e7), "agent-proposed bound"),
    ("swivel locked", dict(swivel="fixed"), "swivel friction-locked (bound)"),
    ("plates composite", dict(conn="composite"), "plates bonded to the rails in shear (bound)"),
    ("bearing 2e7", dict(k_bear=2e7), "agent-proposed bound"),
    ("furnace 18 kg", dict(furnace_scale=18.0 / 35.0), "repo part.yaml (S50-LVT manual) instead of MTI's 35 kg page value"),
    ("pump feet 5e4", dict(k_pump_foot=5e4), "agent-proposed bound"),
    ("pump feet 1e6", dict(k_pump_foot=1e6), "agent-proposed bound"),
    ("post joints 5e2", dict(k_post_joint=5e2), "agent-proposed bound"),
    ("post joints 1e4", dict(k_post_joint=1e4), "agent-proposed bound"),
]

R0 = dict(brace=D1 + ("gas_knee",), base="anchored", stand_rail="30x60")
REC = dict(R0, k_pump_foot=ISO_K, camera_post="pedestal")
DESIGN = [
    ("as designed", {}, "BenchParams()"),
    ("knee braces, top ring", dict(brace=("knee_top",)), "45 deg braces, 150 mm legs, under the deck (not in the back-left bay)"),
    ("knee braces, both rings", dict(brace=("knee_top", "knee_shelf")), "as above, also above the shelf ring"),
    ("diagonals D1", dict(brace=D1), "back-right and front-left bays and both ends, shelf ring to top ring"),
    ("diagonals, all six panels", dict(brace=D1 + ("diag_back_left", "diag_front_right")),
     "bound: the back-left one would hit the controls enclosure's hanger rails"),
    ("anchored feet", dict(base="anchored"), "floor-mount base plates bolted to the slab instead of leveling mounts"),
    ("D1 + anchored", dict(brace=D1, base="anchored"), ""),
    ("D1 + anchored + gas knee", dict(brace=D1 + ("gas_knee",), base="anchored"), "knee braces at the two gas panel posts"),
    ("R0 = D1 + anchored + gas knee + stand rails", R0, "two 30 x 60 class cross rails under the cell stands"),
    ("R0 + knee braces, top ring", dict(R0, brace=R0["brace"] + ("knee_top",)), ""),
    ("R0 + pump isolation kit", dict(R0, k_pump_foot=ISO_K), f"pump on soft mounts, {ISO_K:.0f} N/m per foot (10 Hz vertical)"),
    ("R0 + pump on the floor", dict(R0, pump_on="floor"), "pump off the bench"),
    ("recommended: R0 + pump isolation + pedestal post", REC, "Ø1 in. stainless pedestal post for the camera"),
    ("recommended, camera carried by the cell", dict(REC, camera_mount="cell"), "the post's base on a bracket from the cell stands"),
    ("R0 without anchoring (leveling mounts)", dict(R0, base="leveling"), "if the slab cannot be drilled"),
]


def one(name, kw, basis):
    t0 = time.time()
    p = BenchParams(h=H, **kw)
    m, info = build(p)
    f, Phi, rows, mtot = analyze(m, info, n=12)
    res, _ = statics.run(p, cases=("H2", "C1", "L3", "S0x", "S0y", "D"))
    nodes = info["nodes"]
    out = dict(name=name, overrides={k: (list(v) if isinstance(v, tuple) else v) for k, v in kw.items()}, basis=basis,
               f_hz=[round(float(v), 3) for v in f[:10]],
               modes=[dict(f=round(r["f_hz"], 2), main=r["main"], dir=r["direction"],
                           energy={k: round(v, 2) for k, v in r["energy"].items()}) for r in rows[:6]],
               k_front_N_per_mm=res["k_front_N_per_mm"],
               H2_substrate_dy_mm=res["H2"]["substrate"][1] - res["D"]["substrate"][1],
               H2_gate_dy_mm=res["H2"]["gate_face"][1] - res["D"]["gate_face"][1],
               C1_bore_minus_seal_mm=list(np.asarray(res["C1"]["bore_minus_seal_mm"]) - np.asarray(res["D"]["bore_minus_seal_mm"])),
               C1_rail_stress_MPa=max(v for k, v in res["C1"]["beam_stress_max_MPa"].items() if k not in ("stem", "stand", "ph6", "tr6", "brace", "knee")),
               C1_joint_moment_Nm=res["C1"]["joint_moment_max_Nm"],
               L3_deck_dy_mm=None,
               uplift_g_x=res.get("uplift_at_g_x"), uplift_g_y=res.get("uplift_at_g_y"),
               mass_kg=info["point_mass_total"], nn=info["nn"], braces=len(info.get("braces", [])),
               run_s=round(time.time() - t0, 1))
    out["L3_max_mm"] = res["L3"]["max_deflection_mm"]
    return out


def table(rows, title):
    L = [f"## {title}", "",
         "| Configuration | f1 to f6 (Hz) | First three modes (part, direction) | Gate face along Y (N/mm) | Substrate under 150 N push (mm) | "
         "Furnace bore minus tube seal under 500 N, Y (mm) | First foot unloads at (g), X / Y |",
         "|---|---|---|---|---|---|---|"]
    for r in rows:
        md = "; ".join(f"{q['f']:.1f} {q['main']} {q['dir']}" for q in r["modes"][:3])
        kg = 150.0 / r["H2_gate_dy_mm"] if r["H2_gate_dy_mm"] else float("nan")
        L.append(f"| {r['name']} | {', '.join(f'{v:.1f}' for v in r['f_hz'][:6])} | {md} | {kg:.0f} | "
                 f"{r['H2_substrate_dy_mm']:.3f} | {r['C1_bore_minus_seal_mm'][1]:+.3f} | "
                 f"{r['uplift_g_x']:.2f} / {r['uplift_g_y']:.2f} |")
    return L


def main():
    t0 = time.time()
    sens = [one(*c) for c in SENS]
    print("\n".join(table(sens, "Part 1")), flush=True)
    des = [one(*c) for c in DESIGN]
    print("\n".join(table(des, "Part 2")), flush=True)
    out = HERE / "out"
    meta = dict(script="study.py", mesh_h_mm=H, run_s=round(time.time() - t0, 1), nominal=asdict(BenchParams(h=H)))
    (out / "study.json").write_text(json.dumps(dict(meta=meta, sensitivity=sens, design=des), indent=1, default=float))
    lines = ["# Uncertainty sweep and bracing study (study.py)", "",
             "Simulation, not measured. One input changed at a time (part 1), then design options (part 2). "
             f"Plate mesh h = {H:g} mm. Static responses are increments over the dead load. "
             "Gate face: the carrier seat at the gate valve's face, where the robot hands off.", ""]
    lines += table(sens, "Part 1: uncertain inputs, bench as designed") + [""]
    lines += ["Bases of the bounds:", ""] + [f"- {r['name']}: {r['basis']}" for r in sens] + [""]
    lines += table(des, "Part 2: bracing, base and mounting options") + [""]
    lines += ["What each option is:", ""] + [f"- {r['name']}: {r['basis']}" for r in des if r["basis"]]
    lines += ["", f"Run time {meta['run_s']:.0f} s."]
    (out / "study.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
