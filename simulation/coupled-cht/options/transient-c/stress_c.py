#!/usr/bin/env python3
"""Thermal stress in option C's quartz parts at chosen times of a two-way run: CalculiX static analyses on the same
quadratic-tet mesh as the coupled run's solid side (csolid.py), one part at a time (the tube with its window section,
the sled, the carrier, the coupon), each loaded only by its own temperature field at that time and held by three
nodes in a statically determinate 3-2-1 set, so the stresses come from the temperature differences alone (the
coupon rests loose in the carrier's pocket and the sled on its runners, so the parts do not load each other).

Reported per part and time: the largest maximum principal stress (tension), over the whole part and, for the tube,
over the window flat behind the slot (the camera's view, as PR 87 and PR 89 report it). Fused quartz: E 72 GPa,
nu 0.17, alpha 0.55e-6 /K; design tension 7 MPa (Momentive's 6.8 MPa rounded, as options/README.md), half of it
(3.5 MPa) is PR 89's limit.

    python options/transient-c/stress_c.py tc_load_center --times 0 4 8 20 60
Writes out/stress/<name>.json.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OPT = HERE.parent
ROOT = OPT.parent
for p in (str(HERE), str(ROOT), str(ROOT / "precice"), str(OPT)):
    if p not in sys.path:
        sys.path.insert(0, p)
import ccx  # noqa: E402
import csolid as S  # noqa: E402
import c_mesh as CM  # noqa: E402
from post_c import window_blocks  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
OUT = HERE / "out" / "stress"
T_REF = 295.15


def load_model(level="coarse"):
    z = np.load(RUNS / f"_csolid_{level}" / "model.npz", allow_pickle=True)
    return z["nodes"].item(), z["elems"].item()


def principal_max(s6):
    """Largest principal stress of CalculiX's (sxx, syy, szz, sxy, syz, szx) rows."""
    out = np.empty(len(s6))
    for i, (xx, yy, zz, xy, yz, zx) in enumerate(s6):
        out[i] = np.linalg.eigvalsh(np.array([[xx, xy, zx], [xy, yy, yz], [zx, yz, zz]]))[-1]
    return out


def solve_part(work: Path, part: str, nodes: dict, elems: dict, temps: dict) -> dict:
    work.mkdir(parents=True, exist_ok=True)
    lst = elems[part]
    used = sorted({n for _, c in lst for n in c})
    sub_nodes = {n: nodes[n] for n in used}
    ccx.write_mesh(work / "mesh.msh", sub_nodes, {part: lst})
    xyz = np.array([sub_nodes[n] for n in used])
    # 3-2-1 set: the node nearest the part's centroid fixed in x, y, z; one far along x fixed in y, z; one far along y
    # fixed in z (never in a line with the first two)
    # (b is far along x and near the x line through the centroid; c far along y and near the y line, so the three are
    # never the same node or in a line, and the set stays statically determinate: no reactions, no stress from it)
    c = xyz.mean(axis=0)
    d = np.abs(xyz - c)
    a = used[int(np.argmin(np.linalg.norm(xyz - c, axis=1)))]
    b = used[int(np.argmax(d[:, 0] - 2.0 * (d[:, 1] + d[:, 2])))]
    cc_ = used[int(np.argmax(d[:, 1] - 2.0 * (d[:, 0] + d[:, 2])))]
    assert len({a, b, cc_}) == 3, (a, b, cc_)
    mat = S.MAT[part]
    E, nu, al = S.ELASTIC[mat]
    with open(work / "job.inp", "w") as fh:
        fh.write("*INCLUDE, INPUT=mesh.msh\n")
        fh.write(f"*MATERIAL, NAME=M\n*ELASTIC\n{E:.6g}, {nu}\n*EXPANSION, ZERO={T_REF}\n{al:.6g}\n")
        fh.write(f"*SOLID SECTION, ELSET=E_{part}, MATERIAL=M\n")
        fh.write(f"*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, {T_REF}\n")
        fh.write(f"*BOUNDARY\n{a}, 1, 3\n{b}, 2, 3\n{cc_}, 3, 3\n")
        fh.write("*STEP\n*STATIC\n*TEMPERATURE\n")
        for n in used:
            fh.write(f"{n}, {temps[n]:.4f}\n")
        fh.write("*NODE FILE\nS\n*END STEP\n")
    r = ccx.run_ccx(work / "job.inp", threads=1, timeout=3600)
    res = ccx.read_frd(work / "job.frd", fields=("STRESS",))["STRESS"]
    _, vals = res[-1]
    ids = np.array(sorted(vals))
    s1 = principal_max(np.array([vals[i][:6] for i in ids])) / 1e6
    P = np.array([nodes[i] for i in ids]) * 1e3
    out = dict(part=part, max_principal_MPa=round(float(s1.max()), 3),
               at_mm=[round(float(v), 1) for v in P[int(np.argmax(s1))]], ccx_s=r["seconds"],
               p99_MPa=round(float(np.percentile(s1, 99)), 3), p999_MPa=round(float(np.percentile(s1, 99.9)), 3),
               supports=[int(a), int(b), int(cc_)])
    if part == "TUBE":
        win = (np.abs(P[:, 0]) <= CM.SLOT_X / 2 + 1e-3) & (np.abs(P[:, 2] - CM.SLOT_ZC) <= CM.SLOT_Z / 2 + 1e-3) & \
              (np.abs(P[:, 1]) >= CM.SQ_H - CM.SQ_W - 1e-3)
        out["window_flat_max_principal_MPa"] = round(float(s1[win].max()), 3)
        out["window_flat_at_mm"] = [round(float(v), 1) for v in P[win][int(np.argmax(s1[win]))]]
    return out


def read_initial(inp: Path) -> dict:
    """Node temperatures of the *INITIAL CONDITIONS, TYPE=TEMPERATURE block in a CalculiX deck or include."""
    init, on = {}, False
    for line in inp.read_text().splitlines():
        if line.upper().startswith("*INITIAL CONDITIONS") and "TEMPERATURE" in line.upper():
            on = True
            continue
        if on:
            if line.startswith("*"):
                break
            n, v = line.split(",")[:2]
            init[int(n)] = float(v)
    return init


def main(name: str, times: list[float], parts: list[str]):
    run = RUNS / name
    if name.startswith("unload_"):             # unload_c.py's load-lock cool-down: one CalculiX job, the same node ids
        info = dict(spec=dict(mode="unload", point="center", level="coarse"))
        frd, init_inp = run / "job.frd", run / "job.inp"
    else:
        info = json.loads((run / "run.json").read_text())
        frd, init_inp = run / "solid" / "solid.frd", run / "solid" / "init.inp"
    nodes, elems = load_model(info["spec"].get("level", "coarse"))
    res = ccx.read_frd(frd, fields=("NDTEMP",))["NDTEMP"]
    if not name.startswith("unload_"):         # one block per coupling window, not per implicit iteration (post_c.py)
        keep, _ = window_blocks(run / "solid", [t for t, _ in res], info["spec"]["mode"])
        res = [res[i] for i in keep]
    tt = np.array([t for t, _ in res])
    if info["spec"]["mode"] == "steady":       # each window is a steady solve at step time 1: count windows instead
        tt = np.arange(1, len(res) + 1) * float(info["spec"]["window"])
    out = dict(name=name, mode=info["spec"]["mode"], point=info["spec"]["point"], limit_MPa=dict(design=7.0, pr89=3.5),
               rows=[])
    # t = 0: the initial condition (the include written by coupled.py, or the unload deck's own block), if any
    init = read_initial(init_inp) if init_inp.exists() else {}
    for t in times:
        if t <= 0 and init:
            temps, t_act = init, 0.0
        else:
            i = int(np.argmin(np.abs(tt - t)))
            temps, t_act = {n: v[0] for n, v in res[i][1].items()}, float(tt[i])
        for part in parts:
            r = solve_part(RUNS / name / "stress" / f"{part}_{t_act:g}", part, nodes, elems, temps)
            r["t_s"] = t_act
            out["rows"].append(r)
            print(json.dumps(r), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--times", nargs="+", type=float, default=[0.0])
    ap.add_argument("--parts", nargs="+", default=["TUBE", "SLED", "CARRIER"])
    a = ap.parse_args()
    main(a.name, a.times, a.parts)
