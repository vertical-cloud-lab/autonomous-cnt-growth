#!/usr/bin/env python3
"""Code and safety checks on the growth bench (Run 4): seismic anchoring and tipping, SEFA 8 work-surface and shelf
tests, and the quartz tube's clearance in the furnace.

    /tmp/sv/bin/python simulation/structural/checks.py       # writes out/checks.json and out/checks.md (about 1 min)

Bases (literature/findings_A.md unless stated):
- Seismic: ASCE 7-22 chapter 13 at BYU (USGS, Risk Category II, default site): SDS = 1.05 g. Horizontal design
  force Fp/Wp = 0.32 (on grade, rigid: fp >= 16.7 Hz), 0.62 (on grade, flexible), 0.48 (upper floor at mid-height,
  rigid), 1.36 (upper floor, flexible), section 7.3; vertical 0.2 SDS = 0.21 Wp, concurrent. Load combinations for the
  anchors (strength level): (1.2 + 0.2 SDS) D + E and (0.9 - 0.2 SDS) D + E (ASCE 7-22 2.3.6). The linear model's
  1 g lateral cases (statics S0x, S0y) are scaled by Fp/Wp.
- Tipping of the free-standing bench (leveling mounts, as designed): rigid-body overturning about the line of feet,
  a_tip / g = (1 - 0.21) d / h_cg, with d the horizontal distance from the center of gravity to that line and h_cg its
  height above the floor (from the model's mass matrix: every part, rail and plate).
- SEFA 8-M-2026: tables 600 lb (2669 N) evenly distributed, deflection at most span/360 and 1/8 in. (3.175 mm)
  (section 10.2); shelves 40 lb/ft2 up to 200 lb (890 N), at most span/180 and 1/4 in. (6.35 mm) (section 7.2).
  Applied as a uniform pressure on the deck (and, separately, on the shelf) of the bench as designed and as
  recommended; deflection = the largest downward motion of the plate relative to the mean of its six leg tops.
- Quartz tube (MTI TQ25D1000, 25 mm OD x 20.5 mm ID, fused quartz E = 72.5 GPa, Heraeus): it passes through the
  furnace's liner channel (26 mm, cad/library/mti/OTF-1200X-S/part.yaml), so 0.5 mm of radial clearance. If the
  cell (tube seal) moves sideways relative to the furnace by more than that, the tube is bent between the seal and the
  liner's end, L = 119 mm from the seal. With a seal that holds the tube's angle (bound), the bending stress is
  3 E c (delta - 0.5 mm) / L^2; with an O-ring seal that lets it tilt, close to zero. Strength: Momentive's
  recommended design stress 6.8 MPa and design tensile strength 48 MPa; Heraeus tensile strength 50 MPa
  (simulation/validation-data/thermal/materials_fused_quartz.csv, Run 10).
"""
from __future__ import annotations

import json
import math
import sys
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
from bench_model import build, BenchParams, MM  # noqa: E402
import statics  # noqa: E402
import study  # noqa: E402

G0 = 9.81
SDS = 1.05
FP = {"on grade, rigid (0.32)": 0.32, "on grade, flexible (0.62)": 0.62, "upper floor, rigid (0.48)": 0.48,
      "upper floor, flexible (1.36)": 1.36}
E_Q, C_Q, L_Q, CLR = 72.5e9, 0.0125, 0.119, 0.5e-3
S_DESIGN, S_STRENGTH = 6.8, 48.0


def cg(m, info):
    """Center of gravity (mm) and total mass (kg) from the mass matrix (translational DOFs)."""
    M = m.system()["M"]
    X = np.asarray(m.X)
    out = []
    for ax in range(3):
        r = np.zeros(6 * m.nn)
        r[ax::6] = 1.0
        f = (M @ r).reshape(-1, 6)[:, ax]
        out.append(f)
    fz = out[2]
    mt = fz.sum()
    return (X.T @ fz) / mt / MM, mt


def pad_reactions(m, U):
    fv, fh = [], []
    for (n1, n2, k6, R, tag) in m.springs:
        if tag != "pad":
            continue
        u = U[6 * n1:6 * n1 + 3]
        fv.append(-k6[2] * u[2])
        fh.append((k6[0] * u[0], k6[1] * u[1]))
    return np.asarray(fv), np.asarray(fh)


def uniform_load(m, info, tag, total_N):
    """Nodal forces of total_N spread over the shells with `tag` by tributary area (downward)."""
    X = np.asarray(m.X)
    F = np.zeros(6 * m.nn)
    area = 0.0
    contrib = {}
    for (a, b, c, d, mat, t, tg) in m.shells:
        if tg != tag:
            continue
        P = X[[a, b, c, d]]
        A = 0.5 * np.linalg.norm(np.cross(P[2] - P[0], P[3] - P[1]))
        area += A
        for n in (a, b, c, d):
            contrib[n] = contrib.get(n, 0.0) + A / 4
    for n, A in contrib.items():
        F[6 * n + 2] = -total_N * A / area
    return F, area, list(contrib)


def sefa(p, label):
    m, info = build(p)
    leg_tops = [info["nodes"][k] for k in info["nodes"] if k.startswith("leg_top_")]
    out = {}
    for tag, total, lim_ratio, lim_abs, span in (("deck", 2669.0, 360.0, 3.175, 735.0), ("shelf", 890.0, 180.0, 6.35, 735.0)):
        F, area, nodes = uniform_load(m, info, tag, total)
        U = m.solve_static(F)
        uz = U[2::6] / MM
        ref = float(np.mean([uz[n] for n in leg_tops]))
        rel = min(uz[n] for n in nodes) - ref
        lim = min(span / lim_ratio, lim_abs)
        out[tag] = dict(load_N=total, area_m2=area, max_down_rel_leg_tops_mm=-rel, limit_mm=lim,
                        basis=f"span {span:g} mm / {lim_ratio:g}, at most {lim_abs} mm", ok=bool(-rel <= lim))
    return out


def seismic(p, label):
    m, info = build(p)
    U_D = m.solve_static(m.gravity((0, 0, -G0)))
    vD, hD = pad_reactions(m, U_D)
    res = dict(label=label, weight_N=float(vD.sum()))
    c, mt = cg(m, info)
    res["cg_mm"] = c.tolist()
    res["mass_kg"] = float(mt)
    feet = np.array([np.asarray(m.X[info["nodes"][k]]) / MM for k in info["nodes"] if k.startswith("foot_")])
    zf = feet[:, 2].min()
    h = c[2] - zf
    dx = min(c[0] - feet[:, 0].min(), feet[:, 0].max() - c[0])
    dy = min(c[1] - feet[:, 1].min(), feet[:, 1].max() - c[1])
    res["cg_height_above_floor_mm"] = float(h)
    res["tip_g_x"] = float((1 - 0.2 * SDS) * dx / h)
    res["tip_g_y"] = float((1 - 0.2 * SDS) * dy / h)
    # rigid-body tipping of the free-standing bench under one horizontal push (robot at the gate face, a person at
    # the deck's front edge): P = W * (CG to the tipping edge) / (push height above the floor); frame flexibility,
    # gas lines and cables ignored. Deck top at z = -300 mm (docs/interfaces.md IF-20)
    zg = float(np.asarray(m.X[info["nodes"]["gate_face"]])[2] / MM)
    W = res["weight_N"]
    push = {}
    for where, zp in (("gate face", zg), ("deck front edge", -300.0)):
        hp = (zp - zf) / 1000.0
        push[f"{where}, +Y (away from the robot)"] = W * (feet[:, 1].max() - c[1]) / 1000.0 / hp
        push[f"{where}, -Y (toward the robot)"] = W * (c[1] - feet[:, 1].min()) / 1000.0 / hp
        push[f"{where}, +X"] = W * (feet[:, 0].max() - c[0]) / 1000.0 / hp
        push[f"{where}, -X"] = W * (c[0] - feet[:, 0].min()) / 1000.0 / hp
    res["push_tip_N"] = push
    res["push_heights_above_floor_mm"] = {"gate face": zg - zf, "deck front edge": -300.0 - zf}
    per = {}
    for ax in (0, 1):
        a = np.zeros(3)
        a[ax] = G0
        U_S = m.solve_static(statics.lateral(m, a))
        vS, hS = pad_reactions(m, U_S)
        for name, fp in FP.items():
            comp = (1.2 + 0.2 * SDS) * vD + fp * np.abs(vS)
            upl = (0.9 - 0.2 * SDS) * vD - fp * np.abs(vS)
            shear = fp * np.hypot(hS[:, 0], hS[:, 1])
            per[f"{'XY'[ax]} | {name}"] = dict(max_tension_N=float(max(0.0, -upl.min())), max_compression_N=float(comp.max()),
                                               max_shear_N=float(shear.max()), total_shear_N=float(fp * res["weight_N"]),
                                               feet_in_tension=int((upl < 0).sum()))
        res[f"first_foot_unloads_g_{'xy'[ax]}"] = float(np.min(np.where(vS < 0, vD / -vS, np.inf)))
    res["anchors"] = per
    return res


def tube(rows):
    out = []
    for (label, key, d) in rows:
        dmm = abs(d)
        over = max(0.0, dmm * MM - CLR)
        s = 3 * E_Q * C_Q * over / L_Q ** 2 / 1e6
        out.append(dict(config=label, case=key, relative_mm=dmm, clearance_mm=CLR / MM, contact=bool(over > 0),
                        stress_if_seal_holds_angle_MPa=s, vs_design_6p8=s / S_DESIGN, vs_strength_48=s / S_STRENGTH))
    return out


def main():
    t0 = time.time()
    cfgs = {"as designed": BenchParams(h=30.0), "recommended": BenchParams(h=30.0, **study.REC)}
    out = dict(seismic={}, sefa={}, tube=[])
    for k, p in cfgs.items():
        out["seismic"][k] = seismic(p, k)
        out["sefa"][k] = sefa(p, k)
    # quartz tube: relative motions from the static cases (statics.json and statics_recommended.json, h = 20)
    rows = []
    for label, fn in (("as designed", "statics.json"), ("recommended", "statics_recommended.json")):
        r = json.loads((HERE / "out" / fn).read_text())["nominal"]["results"]
        D = np.asarray(r["D"]["bore_minus_seal_mm"])
        for case in ("H2", "C1", "C2"):
            d = np.asarray(r[case]["bore_minus_seal_mm"]) - D
            rows.append((label, case, float(np.hypot(d[1], d[2]))))
        for case, fp in (("S0y x 0.62", 0.62), ("S0y x 1.36", 1.36)):
            d = (np.asarray(r["S0y"]["bore_minus_seal_mm"])) * fp
            rows.append((label, case, float(np.hypot(d[1], d[2]))))
    out["tube"] = tube(rows)
    out["run_s"] = round(time.time() - t0, 1)
    (HERE / "out" / "checks.json").write_text(json.dumps(out, indent=1, default=float))

    L = ["# Seismic, SEFA and quartz-tube checks (checks.py)", "", "Simulation, not measured. Plate mesh h = 30 mm.", "",
         "## Seismic: tipping of the free-standing bench and anchor forces (ASCE 7-22 chapter 13, SDS = 1.05 g)", ""]
    for k, s in out["seismic"].items():
        L += [f"### {k}", "",
              f"- Mass {s['mass_kg']:.0f} kg (weight on the feet {s['weight_N']:.0f} N); center of gravity at x, y = "
              f"{s['cg_mm'][0]:.0f}, {s['cg_mm'][1]:.0f} mm, {s['cg_height_above_floor_mm']:.0f} mm above the floor.",
              f"- Rigid-body tipping of the free-standing bench (with 0.21 g of vertical acceleration acting upward): "
              f"{s['tip_g_x']:.2f} g along X, {s['tip_g_y']:.2f} g along Y. The first foot unloads at "
              f"{s['first_foot_unloads_g_x']:.2f} g (X) and {s['first_foot_unloads_g_y']:.2f} g (Y).", "",
              f"- A single horizontal push that tips the free-standing bench (rigid body; gate face "
              f"{s['push_heights_above_floor_mm']['gate face']:.0f} mm and deck top "
              f"{s['push_heights_above_floor_mm']['deck front edge']:.0f} mm above the floor): "
              + "; ".join(f"{k} {v:.0f} N" for k, v in s["push_tip_N"].items())
              + ". Robot hand-off 150 N, collision case 500 N, a person's push 445 to 890 N.", "",
              "| Direction, design force | Feet in tension | Largest uplift per foot (N) | Largest compression per foot (N) | Largest shear per foot (N) | Total shear (N) |",
              "|---|---|---|---|---|---|"]
        for kk, a in s["anchors"].items():
            L.append(f"| {kk} | {a['feet_in_tension']} | {a['max_tension_N']:.0f} | {a['max_compression_N']:.0f} | "
                     f"{a['max_shear_N']:.0f} | {a['total_shear_N']:.0f} |")
        L.append("")
    L += ["## SEFA 8-M work surface (600 lb on the deck) and shelf (200 lb on the shelf)", "",
          "| Bench | Surface | Load (N) | Deflection relative to the leg tops (mm) | Limit (mm) | Passes |", "|---|---|---|---|---|---|"]
    for k, s in out["sefa"].items():
        for tag, r in s.items():
            L.append(f"| {k} | {tag} | {r['load_N']:.0f} | {r['max_down_rel_leg_tops_mm']:.2f} | {r['limit_mm']:.2f} ({r['basis']}) | "
                     f"{'yes' if r['ok'] else 'no'} |")
    L += ["", "## Quartz tube: cell (tube seal) relative to the furnace bore, sideways and vertical", "",
          "| Bench | Case | Relative motion (mm) | Clearance (mm) | Contact | Bending stress if the seal holds the tube's angle (MPa) | Times the 6.8 MPa design stress |",
          "|---|---|---|---|---|---|---|"]
    for t in out["tube"]:
        L.append(f"| {t['config']} | {t['case']} | {t['relative_mm']:.3f} | {t['clearance_mm']:.1f} | {'yes' if t['contact'] else 'no'} | "
                 f"{t['stress_if_seal_holds_angle_MPa']:.1f} | {t['vs_design_6p8']:.1f} |")
    L += ["", "Cases: H2 150 N hand-off push along +Y at the gate face; C1 500 N collision along +Y there; C2 500 N along +X; "
          "S0y the 1 g sideways case scaled to 0.62 g (on grade) and 1.36 g (upper floor). Increments over the dead load "
          "(the dead-load offset is shimmed at installation).", "", f"Run time {out['run_s']:.0f} s."]
    (HERE / "out" / "checks.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
