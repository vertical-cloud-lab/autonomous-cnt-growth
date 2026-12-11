#!/usr/bin/env python3
"""Bolt loads of the growth bench: bracket-joint screws and brace-end screws (Run 4).

    /tmp/sv/bin/python simulation/structural/bolt_loads.py     # writes out/bolt_loads.{json,md}

Question: do the screws that hold the frame together (one M6 screw and T-nut per gusset leg, McMaster 5537T536 with
its included screw sets, BOM line G70e; two M6 per end on the proposed braces) stay below what a 30 mm profile's
slot can take, under the dead load, the robot's hand-off and collision, leaning, a mobile base bump and the
seismic design force?

Joint screws: each bracket joint is a 6-DOF spring in the FE model (bench_model.py). Its largest moment M (any
axis) is carried by the bracket as a couple between the screw in one leg and the bracket's heel bearing on the
other rail; screw tension T = M / a. The arm a is agent-proposed: 17.5 mm (screw at mid-leg of the 30 mm leg plus
part of the heel), bounded by 15 and 30 mm. One bracket per joint (46 brackets for about 40 joints in the BOM).
Brace screws: the axial force N of each brace (beam elements tagged 'brace' and 'knee') shared by two screws per
end, in shear at the T-nut.
Reference capacity: item's permissible groove pull-out force for its standard Profile 6 30 x 30, 1,750 N
(literature/findings_A.md section 4.1; McMaster's own value was not found). Seismic: dead load plus the lateral
1 g case scaled to ASCE 7-22's 0.32, 0.62 and 1.36 g (vertical acceleration left out of the joint moments).
Simulation, not measured.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
from bench_model import build, BenchParams, MM  # noqa: E402
import statics  # noqa: E402
import study  # noqa: E402

ARM = 0.0175                 # m, agent-proposed (bounds 0.015 and 0.030)
ARM_LO, ARM_HI = 0.015, 0.030
PULL_OUT = 1750.0            # N, item Profile 6 standard, permissible groove pull-out
G0 = 9.81


def joint_moments(m, U):
    out = []
    for (n1, n2, k6, R, tag) in m.springs:
        if not tag.endswith("_joint") or R is None:
            continue
        du = U[6 * n1:6 * n1 + 6] - U[6 * n2:6 * n2 + 6]
        T6 = np.zeros((6, 6))
        T6[:3, :3] = R
        T6[3:, 3:] = R
        fl = k6 * (T6 @ du)
        out.append((float(np.max(np.abs(fl[3:]))), np.asarray(m.X[n1]) / MM, tag))
    return out


def brace_forces(m, U):
    res = []
    for (tag, n1, n2, f, sec) in m.beam_forces(U):
        if tag in ("brace", "knee"):
            res.append((float(abs(f[0])), tag, np.asarray(m.X[n1]) / MM, np.asarray(m.X[n2]) / MM))
    return res


def cases(m, info):
    nodes = info["nodes"]
    D = m.gravity((0, 0, -G0))
    nmid = statics.deck_node(info, m, 0.0, -300.0)
    nfe = statics.deck_node(info, m, -680.0, -300.0)
    U1 = m.solve_static(statics.force(m, nmid, (0, 1.0, 0)))
    F_bump = 0.3 * np.sqrt(1.0 / U1[6 * nmid + 1] * 222.0)
    Sx, Sy = statics.lateral(m, (G0, 0, 0)), statics.lateral(m, (0, G0, 0))
    c = {
        "D: dead load": D,
        "H2: hand-off 150 N along +Y at the gate": D + statics.force(m, nodes["gate_face"], (0, 150.0, 0)),
        "C1: collision 500 N along +Y at the gate": D + statics.force(m, nodes["gate_face"], (0, 500.0, 0)),
        "C2: collision 500 N along +X at the gate": D + statics.force(m, nodes["gate_face"], (500.0, 0, 0)),
        "L1: leaning 890 N down, front edge": D + statics.force(m, nfe, (0, 0, -890.0)),
        "L3: leaning 445 N along +Y, front edge": D + statics.force(m, nfe, (0, 445.0, 0)),
        f"B1: mobile base bump {F_bump:.0f} N along +Y": D + statics.force(m, nmid, (0, F_bump, 0)),
    }
    for a in (0.32, 0.62, 1.36):
        c[f"seismic {a:.2f} g along X, with D"] = D + a * Sx
        c[f"seismic {a:.2f} g along Y, with D"] = D + a * Sy
    return c


def main():
    t0 = time.time()
    out = dict(script="bolt_loads.py", arm_m=ARM, arm_bounds_m=[ARM_LO, ARM_HI], pull_out_N=PULL_OUT, benches=[])
    for bname, kw in (("as designed", {}), ("recommended", study.REC)):
        m, info = build(BenchParams(h=30.0, **kw))
        rows = []
        for cname, F in cases(m, info).items():
            U = m.solve_static(F)
            jm = joint_moments(m, U)
            jmax = max(jm, key=lambda t: t[0])
            n_over = sum(1 for (mm, _, _) in jm if mm / ARM > PULL_OUT)
            bf = brace_forces(m, U)
            bmax = max(bf, key=lambda t: t[0]) if bf else None
            rows.append(dict(case=cname, joint_moment_max_Nm=jmax[0], at_mm=[round(v) for v in jmax[1]], joint=jmax[2],
                             screw_tension_N=jmax[0] / ARM, screw_tension_range_N=[jmax[0] / ARM_HI, jmax[0] / ARM_LO],
                             joints_over_pull_out=n_over, joints=len(jm),
                             brace_axial_max_N=None if not bmax else bmax[0],
                             brace_tag=None if not bmax else bmax[1],
                             brace_screw_shear_N=None if not bmax else bmax[0] / 2))
            r = rows[-1]
            print(bname, cname, f"M {r['joint_moment_max_Nm']:.1f} N m, T {r['screw_tension_N']:.0f} N, over {n_over}, "
                  f"brace {r['brace_axial_max_N'] if r['brace_axial_max_N'] is None else round(r['brace_axial_max_N'])} N", flush=True)
        out["benches"].append(dict(bench=bname, rows=rows))
    out["run_s"] = round(time.time() - t0, 1)
    (HERE / "out" / "bolt_loads.json").write_text(json.dumps(out, indent=1, default=float))
    L = ["# Bolt loads: bracket-joint screws and brace-end screws (bolt_loads.py)", "",
         "Simulation, not measured. Screw tension at the worst bracket joint = its largest moment / 17.5 mm "
         "(agent-proposed arm; the range is for 30 and 15 mm), one M6 screw and T-nut per gusset leg. Reference: "
         f"item's permissible groove pull-out force for a standard 30 x 30 profile, {PULL_OUT:.0f} N (McMaster's own "
         "value not found). Brace screws: the largest brace or knee axial force shared by two screws per end.", ""]
    for b in out["benches"]:
        L += [f"## {b['bench']}", "",
              "| Case | Largest joint moment (N m) | Screw tension (N), range | Joints over 1,750 N | Largest brace force (N) | Per brace screw (N) |",
              "|---|---|---|---|---|---|"]
        for r in b["rows"]:
            lo, hi = r["screw_tension_range_N"]
            bf = "-" if r["brace_axial_max_N"] is None else f"{r['brace_axial_max_N']:.0f} ({r['brace_tag']})"
            bs = "-" if r["brace_screw_shear_N"] is None else f"{r['brace_screw_shear_N']:.0f}"
            L.append(f"| {r['case']} | {r['joint_moment_max_Nm']:.1f} | {r['screw_tension_N']:.0f} ({lo:.0f} to {hi:.0f}) | "
                     f"{r['joints_over_pull_out']} of {r['joints']} | {bf} | {bs} |")
        L.append("")
    L += [f"Run time {out['run_s']} s."]
    (HERE / "out" / "bolt_loads.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
