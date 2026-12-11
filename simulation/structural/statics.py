#!/usr/bin/env python3
"""Static load cases on the growth bench (Run 4): deflections, stresses, joint and foot loads.

    /tmp/sv/bin/python simulation/structural/statics.py            # nominal; writes out/statics.json and .md
    /tmp/sv/bin/python simulation/structural/statics.py --sweep    # also the parameter bounds (uncertainty)

Load cases (each with its basis; numbers that have no source yet are marked agent-proposed and are
replaced from literature/findings_*.md at the integration pass):
  D    dead load: gravity on every part (geometry.json masses).
  H1   robot hand-off, vertical: 150 N down on the carrier seat at the gate face (UR force-limit class value;
       the place force cannot exceed the arm's protective-stop force limit), with D.
  H2   robot hand-off, horizontal: 150 N along +Y (into the bench) at the gate face, with D.
  C1   robot collision, transient: 500 N along +Y at the gate valve's bonnet top (2 x a 250 N force limit,
       the ISO/TS 15066 transient-to-quasi-static ratio), with D.
  C2   robot collision, transient: 500 N along +X at the gate valve's bonnet top, with D.
  B1   mobile base bump at the deck's front edge, +Y: F = v sqrt(k m) for a 222 kg mobile cobot at 0.3 m/s
       (MiR250 94 kg + top module and arm; agent-proposed speed), k the bench's stiffness at that point, with D.
  L1   leaning, vertical: 890 N (200 lbf, the building-code concentrated load on guards) at the deck's front
       edge, mid-span of the left bay, with D.
  L2   leaning, vertical: 890 N at the deck's front right corner (overhang past the leg), with D.
  L3   leaning, horizontal: 445 N (100 lbf, agent-proposed) along +Y at the deck's front edge, with D.
  S1x, S1y  lateral acceleration of 1 g on every mass along X or Y (linear: scale by the design coefficient
       a_h from ASCE 7 chapter 13); used for overturning and anchor loads.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
import core  # noqa: E402
from bench_model import build, BenchParams, MM  # noqa: E402

G0 = 9.81
POINTS = ("substrate", "lens_front", "gate_face", "top_port", "tube_seal", "furnace_bore_cell_end", "viewport")


def deck_node(info, m, x, y):
    best, bd = None, 1e9
    for side in ("L", "R"):
        for k, n in info["deck_nodes"][side].items():
            gx, gy = map(float, k.split(","))
            d = math.hypot(gx - x, gy - y)
            if d < bd:
                best, bd = n, d
    return best


def force(m, n, f):
    F = np.zeros(6 * m.nn)
    F[6 * n:6 * n + 3] = f
    return F


def lateral(m, a):
    """Inertial load of an acceleration a (m/s2, 3-vector) on every mass (beams, shells, points)."""
    M = m.system()["M"]
    r = np.zeros(6 * m.nn)
    for n in range(m.nn):
        r[6 * n:6 * n + 3] = a
    return M @ r


def results(m, info, U, p):
    X = np.asarray(m.X)
    out = {}
    nodes = info["nodes"]
    for k in POINTS:
        if k in nodes:
            out[k] = (U[6 * nodes[k]:6 * nodes[k] + 3] / MM).tolist()      # mm
    if "lens_front" in nodes:
        out["lens_minus_substrate_mm"] = (np.asarray(out["lens_front"]) - np.asarray(out["substrate"])).tolist()
    out["bore_minus_seal_mm"] = (np.asarray(out["furnace_bore_cell_end"]) - np.asarray(out["tube_seal"])).tolist()
    # beams
    bs = core.beam_stress(m.beam_forces(U))
    by = {}
    for (tag, n1, n2, s, f) in bs:
        by[tag] = max(by.get(tag, 0.0), s / 1e6)
    out["beam_stress_max_MPa"] = by
    ss = core.shell_stresses(m, U)
    sh = {}
    for (tag, k, c0, vm) in ss:
        sh[tag] = max(sh.get(tag, 0.0), vm / 1e6)
    out["shell_vm_max_MPa"] = sh
    # joint springs: moment about the in-plane axis (local rz) and the out-of-plane ones
    jm, jf = 0.0, 0.0
    for (n1, n2, k6, R, tag) in m.springs:
        if not tag.endswith("_joint") or R is None:
            continue
        du = U[6 * n1:6 * n1 + 6] - U[6 * n2:6 * n2 + 6]
        T6 = np.zeros((6, 6))
        T6[:3, :3] = R
        T6[3:, 3:] = R
        fl = k6 * (T6 @ du)
        jm = max(jm, abs(fl[5]), abs(fl[4]), abs(fl[3]))
        jf = max(jf, float(np.linalg.norm(fl[:3])))
    out["joint_moment_max_Nm"] = jm
    out["joint_force_max_N"] = jf
    # feet: pad spring reactions (positive = compression)
    fv, fh = [], []
    for (n1, n2, k6, R, tag) in m.springs:
        if tag != "pad":
            continue
        u = U[6 * n1:6 * n1 + 3]
        fv.append(-k6[2] * u[2])
        fh.append(math.hypot(k6[0] * u[0], k6[1] * u[1]))
    out["foot_vertical_N"] = [round(v, 1) for v in fv]
    out["foot_horizontal_N"] = [round(v, 1) for v in fh]
    out["max_deflection_mm"] = float(np.max(np.linalg.norm(U.reshape(-1, 6)[:, :3], axis=1)) / MM)
    return out


def run(p: BenchParams, cases=None):
    m, info = build(p)
    nodes = info["nodes"]
    D = m.gravity((0, 0, -G0))
    gate_top = None
    # bonnet top of the gate valve (geometry.json bbox z max 360.3, y -248): a point rigidly on the cell
    from bench_model import GEO
    gv = [q for q in GEO["parts"] if q["name"] == "gate_valve"][0]["bbox_mm"]
    # stiffness at the deck front edge for the base bump (unit load along +Y)
    nfe = deck_node(info, m, -680.0, -300.0)
    nfc = deck_node(info, m, 420.0, -300.0)
    nfl = deck_node(info, m, -1050.0, -300.0)
    nmid = deck_node(info, m, 0.0, -300.0)
    U1 = m.solve_static(force(m, nmid, (0, 1.0, 0)))
    k_front = 1.0 / U1[6 * nmid + 1]
    m_base, v_base = 222.0, 0.3
    F_bump = v_base * math.sqrt(k_front * m_base)
    defs = {
        "D": ("dead load", [D]),
        "H1": ("robot hand-off, 150 N down at the gate face", [D, force(m, nodes["gate_face"], (0, 0, -150.0))]),
        "H2": ("robot hand-off, 150 N along +Y at the gate face", [D, force(m, nodes["gate_face"], (0, 150.0, 0))]),
        "C1": ("robot collision, 500 N along +Y at the gate face", [D, force(m, nodes["gate_face"], (0, 500.0, 0))]),
        "C2": ("robot collision, 500 N along +X at the gate face", [D, force(m, nodes["gate_face"], (500.0, 0, 0))]),
        "B1": (f"mobile base bump, {F_bump:.0f} N along +Y at the deck's front edge (x = 0)", [D, force(m, nmid, (0, F_bump, 0))]),
        "L1": ("leaning, 890 N down at the front edge, left bay mid-span", [D, force(m, nfe, (0, 0, -890.0))]),
        "L2": ("leaning, 890 N down at the front right corner", [D, force(m, nfc, (0, 0, -890.0))]),
        "L3": ("leaning, 445 N along +Y at the front edge, left bay", [D, force(m, nfe, (0, 445.0, 0))]),
        "S1x": ("1 g along X on every mass (scale by a_h), with D", [D, lateral(m, (G0, 0, 0))]),
        "S1y": ("1 g along Y on every mass (scale by a_h), with D", [D, lateral(m, (0, G0, 0))]),
        "S0x": ("1 g along X alone (for scaling)", [lateral(m, (G0, 0, 0))]),
        "S0y": ("1 g along Y alone (for scaling)", [lateral(m, (0, G0, 0))]),
    }
    res = dict(k_front_N_per_mm=k_front * MM, F_bump_N=F_bump)
    for key, (desc, Fs) in defs.items():
        if cases and key not in cases:
            continue
        U = m.solve_static(sum(Fs))
        r = results(m, info, U, p)
        r["description"] = desc
        res[key] = r
    # overturning: the lateral acceleration at which the most-unloaded foot reaches zero (linear superposition)
    for ax in ("x", "y"):
        if f"S0{ax}" in res and "D" in res:
            d = np.asarray(res["D"]["foot_vertical_N"])
            s = np.asarray(res[f"S0{ax}"]["foot_vertical_N"])
            with np.errstate(divide="ignore", invalid="ignore"):
                ratio = np.where(s < 0, d / -s, np.inf)
            res[f"uplift_at_g_{ax}"] = float(np.min(ratio))
            res[f"sliding_mu_needed_per_g_{ax}"] = float(np.sum(res[f"S0{ax}"]["foot_horizontal_N"]) / np.sum(d))
    res["total_weight_N"] = float(np.sum(res["D"]["foot_vertical_N"])) if "D" in res else None
    return res, info


def table(res):
    L = ["| Case | Max deflection (mm) | Substrate dx, dy, dz (mm) | Lens front minus substrate (mm) | Furnace bore minus tube seal (mm) | "
         "Rail stress max (MPa) | Plate stress max (MPa) | Joint moment max (N m) | Foot load min / max (N) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for k, r in res.items():
        if not isinstance(r, dict) or "description" not in r:
            continue
        rail = max(v for kk, v in r["beam_stress_max_MPa"].items() if kk in ("leg", "top_x", "top_y", "shelf_x", "shelf_y", "hanger", "gas_post"))
        plate = max(r["shell_vm_max_MPa"].values())
        fmt = lambda v: ", ".join(f"{x:+.3f}" for x in v)
        L.append(f"| {k}: {r['description']} | {r['max_deflection_mm']:.3f} | {fmt(r['substrate'])} | "
                 f"{fmt(r.get('lens_minus_substrate_mm', [0, 0, 0]))} | {fmt(r['bore_minus_seal_mm'])} | {rail:.1f} | {plate:.1f} | "
                 f"{r['joint_moment_max_Nm']:.1f} | {min(r['foot_vertical_N']):.0f} / {max(r['foot_vertical_N']):.0f} |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--recommended", action="store_true", help="the braced, anchored bench (study.REC); writes statics_recommended.*")
    a = ap.parse_args()
    t0 = time.time()
    if a.recommended:
        import study
        p = BenchParams(h=20.0, **study.REC)
        stem, label = "statics_recommended", "the recommended bench (study.REC: diagonals D1, anchored feet, gas panel knee braces, 30 x 60 stand rails, pump isolation, pedestal post)"
    else:
        p = BenchParams(h=20.0)
        stem, label = "statics", "nominal parameters (`BenchParams(h=20)`), bench as designed"
    res, info = run(p)
    out = HERE / "out"
    allres = dict(nominal=dict(params=asdict(p), results=res))
    lines = [f"# Static load cases on the growth bench (statics.py): {label}", "",
             "Simulation, not measured. Displacements in mm (growth coordinates: +X along the gas flow, +Y away from the "
             "robot, +Z up). Every case includes the dead load except S0x and S0y.", ""]
    lines += table(res)
    lines += ["", f"- Bench stiffness at the deck's front edge (x = 0), along +Y: {res['k_front_N_per_mm']:.1f} N/mm; "
                  f"the base bump at 0.3 m/s then gives {res['F_bump_N']:.0f} N.",
              f"- Weight on the feet: {res['total_weight_N']:.0f} N. The first foot unloads at a lateral acceleration of "
              f"{res.get('uplift_at_g_x', float('nan')):.2f} g along X and {res.get('uplift_at_g_y', float('nan')):.2f} g along Y "
              f"(the bench starts to tip). Friction needed against sliding: {res.get('sliding_mu_needed_per_g_x', 0):.2f} per g "
              f"(X), {res.get('sliding_mu_needed_per_g_y', 0):.2f} per g (Y)."]
    if a.sweep:
        sweeps = {
            "k_joint low (1e3)": dict(k_joint=1e3), "k_joint high (3e4)": dict(k_joint=3e4),
            "pads stiff (2e7 / 1e6)": dict(k_pad_v=2e7, k_pad_h=1e6), "pads soft (2e6 / 1e5)": dict(k_pad_v=2e6, k_pad_h=1e5),
            "swivel fixed": dict(swivel="fixed"), "plates composite": dict(conn="composite"),
        }
        lines += ["", "## Parameter bounds (the same cases, one input changed at a time)", ""]
        for name, kw in sweeps.items():
            r2, _ = run(replace(p, **kw), cases=("D", "H2", "C1", "L1", "S0x", "S0y"))
            allres[name] = dict(params=kw, results=r2)
            lines += ["", f"### {name}", ""] + table(r2)
    allres["run_s"] = round(time.time() - t0, 1)
    (out / f"{stem}.json").write_text(json.dumps(allres, indent=1, default=float))
    (out / f"{stem}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
