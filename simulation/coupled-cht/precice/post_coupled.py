#!/usr/bin/env python3
"""Post-process a two-way coupled run (precice/run_coupled.py): the solids' temperature history from solid.frd and
the heater power from solid.dat, with the same definitions as run 1's thermal model (simulation/thermal-fea/cell/run.py
post(), branch claude/simulation-wave, commit f041611), so the two compare line by line.

    python precice/post_coupled.py heatup_h2ar60            writes out/coupled/heatup_h2ar60.json and _history.csv

Definitions (run 1's): substrate center = the coupon's top-surface node nearest (0, 0, z_top); forest area = the top
nodes inside the 16 mm forest footprint; glass = VP_GLASS nodes; seals = the hottest node of each seal's part (KF and
ISO63 centering rings, gate, the coupling's O-ring end, the feedthrough flange, the PEEK connector); CF gasket
joints = the hottest node a flange shares with the cross within r = 41.3 mm of the port axis. Limits are run 1's
(its README section 7 and literature/ratings.csv).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "mesh"))
import ccx  # noqa: E402
import geometry as G  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
OUT = ROOT / "out" / "coupled"

# run 1's limits (simulation/thermal-fea/README.md section 7, commit f041611)
LIMITS = {
    "connector_peek": (143.0, "PEEK glass-transition onset (Victrex 450G); rated 250 C"),
    "feedthrough_flange": (250.0, "Accu-Glass 100800 rating"),
    "inlet_kf_ring": (204.0, "FKM O-ring, continuous (Chemours Viton)"),
    "exhaust_kf_ring": (204.0, "FKM O-ring, continuous (Chemours Viton)"),
    "iso63_ring": (204.0, "FKM O-ring, continuous (Chemours Viton)"),
    "tube_oring": (210.0, "Lesker O-V120 coupling O-ring"),
    "gate": (120.0, "gate valve seat (Lesker manual)"),
    "gasket_joint": (450.0, "CF copper gasket (Lesker)"),
    "glass_max": (250.0, "Kodial (7056) viewport, Accu-Glass; Lesker bakes to 350 C"),
    "glass_ramp_C_per_min": (3.0, "Lesker: 2 to 3 C/min for Kodial viewports (Accu-Glass: 10 C/min)"),
}
# run 1's one-way heat-up at the same recipe (H2/Ar 60/40, 1200 sccm, 950 C, 100 C/min, forest, dt 20 s):
# simulation/thermal-fea/out/cell/coarse/heatup_950_dt20.json, history (commit f041611)
RUN1_HEATUP = {  # t_s: (substrate center C, glass max C, heater W, PEEK C, glass max-min K)
    60: (102.9, 22.1, 30.31, 22.1, 0.1), 120: (195.0, 22.6, 41.32, 22.4, 0.6), 180: (284.7, 23.7, 52.3, 23.1, 1.6),
    240: (370.3, 25.5, 63.75, 24.2, 3.2), 300: (449.9, 28.2, 75.31, 25.9, 5.7), 360: (526.1, 32.1, 90.12, 28.2, 9.3),
    420: (602.1, 37.2, 106.14, 31.0, 14.0), 480: (675.2, 43.8, 124.09, 34.5, 20.0),
    540: (745.7, 51.8, 143.89, 38.7, 27.3), 600: (776.5, 59.9, 130.13, 43.1, 34.7),
    660: (777.8, 65.9, 127.8, 47.1, 40.0), 720: (778.0, 70.2, 127.01, 50.9, 43.8),
    780: (778.1, 73.2, 126.44, 54.4, 46.2), 840: (778.2, 75.4, 126.0, 57.6, 47.9),
    900: (778.2, 76.9, 125.67, 60.4, 49.0), 960: (778.3, 78.1, 125.41, 62.9, 49.7),
    1020: (778.3, 78.9, 125.2, 65.0, 50.1), 1080: (778.4, 79.6, 125.04, 67.0, 50.4),
    1140: (778.4, 80.1, 124.91, 68.7, 50.5), 1200: (778.4, 80.6, 124.81, 70.2, 50.6),
    1260: (778.4, 80.9, 124.73, 71.5, 50.5), 1320: (778.4, 81.2, 124.67, 72.7, 50.4),
    1380: (778.4, 81.5, 124.62, 73.7, 50.3), 1440: (778.5, 81.8, 124.58, 74.7, 50.3),
    1500: (778.5, 82.0, 124.54, 75.6, 50.1), 1560: (778.5, 82.2, 124.51, 76.4, 50.0),
    1620: (778.5, 82.4, 124.49, 77.1, 49.9), 1680: (778.5, 82.6, 124.47, 77.8, 49.7),
    1740: (778.5, 82.8, 124.45, 78.5, 49.6), 1800: (778.5, 83.0, 124.44, 79.1, 49.5)}


def read_mesh(path: Path):
    xyz, parts, sec = {}, defaultdict(set), None
    with open(path) as fh:
        for line in fh:
            if line.startswith("*"):
                u = line.upper()
                sec = "node" if u.startswith("*NODE") else None
                if u.startswith("*ELEMENT"):
                    sec = "elem"
                    part = line.split("ELSET=")[1].strip().removeprefix("E_")
                continue
            if sec == "node":
                v = line.split(",")
                xyz[int(v[0])] = np.array([float(v[1]), float(v[2]), float(v[3])]) * 1e3   # m -> mm
            elif sec == "elem":
                v = [int(x) for x in line.replace(",", " ").split()]
                parts[part].update(v[1:])
    return xyz, {k: sorted(v) for k, v in parts.items()}


def frame_post(T: dict, xyz: dict, parts: dict) -> dict:
    """run 1's post() on one temperature frame (T in K by node)."""
    r = {}
    C = lambda v: v - 273.15  # noqa: E731

    def stats(ns):
        v = np.array([T[n] for n in ns if n in T]) - 273.15
        return dict(max=round(float(v.max()), 1), min=round(float(v.min()), 1), mean=round(float(v.mean()), 1))
    for p, ns in parts.items():
        r[p] = stats(ns)
    ids = np.array(sorted(T))
    pts = np.array([xyz[n] for n in ids])

    def near(p, among=None):
        if among is None:
            return C(T[ids[int(np.argmin(np.linalg.norm(pts - np.array(p), axis=1)))]])
        q = np.array([xyz[n] for n in among])
        return C(T[among[int(np.argmin(np.linalg.norm(q - np.array(p), axis=1)))]])
    zs = G.Z_FACE + G.CARRIER[2] + G.SUB[2]
    si_top = [n for n in parts["SI"] if abs(xyz[n][2] - zs) < 1e-3]
    inner = [n for n in si_top if max(abs(xyz[n][0]), abs(xyz[n][1])) <= G.FOREST[0] / 2 + 1e-3]
    v_in = np.array([T[n] for n in inner]) - 273.15
    v_all = np.array([T[n] for n in si_top]) - 273.15
    r["substrate"] = dict(center=round(near((0, 0, zs), si_top), 1), forest_area_max=round(float(v_in.max()), 1),
                          forest_area_min=round(float(v_in.min()), 1), coupon_min=round(float(v_all.min()), 1),
                          coupon_max=round(float(v_all.max()), 1), top_nodes=len(si_top))
    gl = parts["VP_GLASS"]
    r["glass"] = dict(stats(gl), center_vac=round(near((0, G.C + G.VP_GLASS_Z0, 0), gl), 1),
                      center_air=round(near((0, G.C + G.VP_GLASS_Z0 + G.VP_GLASS_T, 0), gl), 1),
                      rim=round(float(np.mean([T[n] for n in gl if math.hypot(xyz[n][0], xyz[n][2])
                                               > G.VP_GLASS_R - 0.05])) - 273.15, 1))
    r["glass"]["dT_max_min"] = round(r["glass"]["max"] - r["glass"]["min"], 1)
    cross = set(parts["CROSS"])
    joints = {}
    for other, ax in {"VP_FLANGE": 1, "GV_NIPPLE": 1, "TOP_REDUCER": 2, "STAGE_FLANGE": 2, "IN_ADAPTER": 0,
                      "EX_ADAPTER": 0}.items():
        shared = [n for n in parts.get(other, []) if n in cross
                  and math.hypot(*[xyz[n][i] for i in range(3) if i != ax]) <= 41.3]
        joints[other] = round(C(max(T[n] for n in shared)), 1) if shared else None
    r["gasket_joint_max"] = joints
    cpl = [n for n in parts["IN_COUPLING"] if xyz[n][0] < -(G.C + G.AD_L + G.KF_GAP + G.CPL_L) + 10]
    r["seals"] = dict(inlet_kf_ring=r["IN_KFRING"]["max"], exhaust_kf_ring=r["EX_KFRING"]["max"],
                      iso63_ring=r["GV_ISORING"]["max"], gate=r["GV_GATE"]["max"],
                      tube_oring=round(C(max(T[n] for n in cpl)), 1) if cpl else None,
                      feedthrough_flange=r["STAGE_FLANGE"]["max"], connector_peek=r["CONNECTOR"]["max"])
    return r


def post(name: str, run_dir: Path | None = None) -> dict:
    run = run_dir or RUNS / name
    sd = run / "solid"
    xyz, parts = read_mesh(sd / "all.msh")
    frames = ccx.read_frd(sd / "solid.frd")["NDTEMP"]
    heat = {round(d["time"], 3): abs(d["values"][0]) for d in ccx.read_dat_totals(sd / "solid.dat")
            if d["set"].upper() == "NELEM"}
    hist = []
    for t, vals in frames:
        T = {n: v[0] for n, v in vals.items()}
        r = frame_post(T, xyz, parts)
        r["t_s"] = t
        r["heater_W"] = round(heat.get(round(t, 3), float("nan")), 2)
        hist.append(r)
    # the glass's ramp rate between frames (C/min), as run 1 reports it
    for a, b in zip(hist, hist[1:]):
        dt = (b["t_s"] - a["t_s"]) / 60.0
        b["glass_ramp_C_per_min"] = round((b["glass"]["mean"] - a["glass"]["mean"]) / dt, 2) if dt > 0 else None
        b["glass_center_ramp_C_per_min"] = (round((b["glass"]["center_vac"] - a["glass"]["center_vac"]) / dt, 2)
                                            if dt > 0 else None)
    info = json.loads((run / "run.json").read_text()) if (run / "run.json").exists() else {}
    last = hist[-1] if hist else {}
    worst = {}
    for k, (lim, src) in LIMITS.items():
        if k in ("glass_max", "glass_ramp_C_per_min", "gasket_joint"):
            continue
        v = max((h["seals"][k] for h in hist if h["seals"].get(k) is not None), default=None)
        worst[k] = dict(max_C=v, limit_C=lim, margin_K=None if v is None else round(lim - v, 1), source=src)
    gj = max((v for h in hist for v in h["gasket_joint_max"].values() if v is not None), default=None)
    worst["gasket_joint"] = dict(max_C=gj, limit_C=450.0, margin_K=None if gj is None else round(450.0 - gj, 1),
                                 source=LIMITS["gasket_joint"][1])
    gmax = max(h["glass"]["max"] for h in hist) if hist else None
    worst["glass_max"] = dict(max_C=gmax, limit_C=250.0, margin_K=None if gmax is None else round(250.0 - gmax, 1),
                              source=LIMITS["glass_max"][1])
    ramp = max((h.get("glass_ramp_C_per_min") or 0) for h in hist) if hist else None
    worst["glass_ramp_C_per_min"] = dict(max=ramp, limit=3.0, source=LIMITS["glass_ramp_C_per_min"][1])
    cr = max((h.get("glass_center_ramp_C_per_min") or 0) for h in hist) if hist else None
    worst["glass_center_ramp_C_per_min"] = dict(max=cr, limit=3.0, run1_max=8.0, source=LIMITS["glass_ramp_C_per_min"][1]
                                                + "; run 1's 8.0 is the same measure (vacuum-face center)")
    cmp = []
    for h in hist:
        t = int(round(h["t_s"]))
        if t in RUN1_HEATUP:
            s, g, q, pk, gdt = RUN1_HEATUP[t]
            cmp.append(dict(t_s=t, substrate_C=(h["substrate"]["center"], s), glass_max_C=(h["glass"]["max"], g),
                            glass_dT_K=(round(h["glass"]["max"] - h["glass"]["min"], 1), gdt),
                            heater_W=(h["heater_W"], q), peek_C=(h["seals"]["connector_peek"], pk)))
    res = dict(name=name, spec=info.get("spec"), solid=info.get("solid"), launch=info.get("launch"),
               frames=len(hist), t_end_s=last.get("t_s"), last=last, worst=worst, vs_run1=cmp,
               history=[{k: h[k] for k in ("t_s", "heater_W", "substrate", "glass", "seals", "gasket_joint_max")}
                        | {"glass_ramp_C_per_min": h.get("glass_ramp_C_per_min"),
                           "glass_center_ramp_C_per_min": h.get("glass_center_ramp_C_per_min")} for h in hist],
               notes="two-way: OpenFOAM gas (buoyantSimpleFoam per window) <-> CalculiX solids with cavity radiation "
                     "(exact view factors), preCICE serial-implicit; run 1 (one-way) used assumed convection on the "
                     "gas-wetted faces and the same CalculiX solid model")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    with open(OUT / f"{name}_history.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t_s", "heater_W", "substrate_center_C", "forest_area_min_C", "forest_area_max_C", "glass_max_C",
                    "glass_mean_C", "glass_ramp_C_per_min", "peek_C", "feedthrough_flange_C", "tube_oring_C",
                    "kf_ring_max_C", "gate_C"])
        for h in hist:
            s = h["seals"]
            w.writerow([h["t_s"], h["heater_W"], h["substrate"]["center"], h["substrate"]["forest_area_min"],
                        h["substrate"]["forest_area_max"], h["glass"]["max"], h["glass"]["mean"],
                        h.get("glass_ramp_C_per_min"), s["connector_peek"], s["feedthrough_flange"], s["tube_oring"],
                        max(s["inlet_kf_ring"], s["exhaust_kf_ring"]), s["gate"]])
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    a = ap.parse_args()
    r = post(a.name)
    print(json.dumps(dict(frames=r["frames"], t_end_s=r["t_end_s"], vs_run1=r["vs_run1"],
                          worst={k: v.get("max_C", v.get("max")) for k, v in r["worst"].items()}), indent=1))
