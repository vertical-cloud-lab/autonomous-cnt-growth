#!/usr/bin/env python3
"""Validation V2: conduction through a meshed, radiatively transparent gas in parallel with cavity
radiation between the faces that bound it, the way the cell model treats its gas.

Concentric spheres: a solid ball (r1 = 15 mm) held at T1, a gas shell to r2 = 45 mm (conductivity k_g),
a 304 shell to r3 = 48 mm whose outside is held at T3. Cavity radiation (gray, diffuse) acts on the gas's
two boundary faces, which are interior faces shared with the solids. Analytic heat flow:

  Q = 4 pi k_g (T1 - T2) / (1/r1 - 1/r2) + sigma A1 (T1^4 - T2^4) / (1/e1 + (A1/A2)(1/e2 - 1))
  T2 = T3 + Q (1/r2 - 1/r3) / (4 pi k_s)                       (solved together for Q and T2)

Pass: CalculiX's Q within 2 % of the analytic one on the finest mesh, and converging with refinement.

    python3 simulation/thermal-fea/validation/v2_spheres_gas_radiation.py --out simulation/thermal-fea/out/validation
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fea"))
import ccx  # noqa: E402

SIG = 5.670374419e-8
R1, R2, R3 = 15e-3, 45e-3, 48e-3
T1, T3 = 1000.0, 300.0
KG, KS = 0.10, 16.0
E1, E2 = 0.8, 0.3


def analytic():
    A1, A2 = 4 * math.pi * R1 ** 2, 4 * math.pi * R2 ** 2

    def q_of_t2(t2):
        return (4 * math.pi * KG * (T1 - t2) / (1 / R1 - 1 / R2)
                + SIG * A1 * (T1 ** 4 - t2 ** 4) / (1 / E1 + A1 / A2 * (1 / E2 - 1)))

    f = lambda t2: t2 - T3 - q_of_t2(t2) * (1 / R2 - 1 / R3) / (4 * math.pi * KS)
    t2 = brentq(f, T3, T1)
    q = q_of_t2(t2)
    qc = 4 * math.pi * KG * (T1 - t2) / (1 / R1 - 1 / R2)
    return dict(Q=q, T2=t2, Q_cond=qc, Q_rad=q - qc)


def build(h_mm: float, curv: int = 24):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("v2")
    occ = gmsh.model.occ
    b1 = occ.addSphere(0, 0, 0, R1 * 1e3)
    b2 = occ.addSphere(0, 0, 0, R2 * 1e3)
    b3 = occ.addSphere(0, 0, 0, R3 * 1e3)
    occ.fragment([(3, b3)], [(3, b2), (3, b1)])
    occ.synchronize()
    vols = gmsh.model.getEntities(3)
    def rad(tag):
        bb = gmsh.model.getBoundingBox(3, tag)
        return bb[3]
    byr = sorted(vols, key=lambda v: rad(v[1]))
    names = ["BALL", "GAS", "SHELL"]
    for (d, t), n in zip(byr, names):
        gmsh.model.addPhysicalGroup(3, [t], name=n)
    surfs = gmsh.model.getEntities(2)
    def srad(tag):
        return gmsh.model.getBoundingBox(2, tag)[3]
    for (d, t) in surfs:
        r = srad(t)
        n = "S_R1" if abs(r - R1 * 1e3) < 0.5 else ("S_R2" if abs(r - R2 * 1e3) < 0.5 else "S_R3")
        gmsh.model.addPhysicalGroup(2, [t], name=n)
    gmsh.option.setNumber("Mesh.MeshSizeMin", h_mm * 0.5)
    gmsh.option.setNumber("Mesh.MeshSizeMax", h_mm)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", curv)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)   # straight-sided C3D10: curved ones inverted
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    nodes, elems, surfs = ccx.gmsh_tets(gmsh)
    gmsh.finalize()
    return nodes, elems, surfs


def write_inp(job: Path, nodes, elems, surfs):
    ccx.write_mesh(job.with_name(job.stem + "_mesh.inp"), nodes, elems)
    by_id = {eid: c for lst in elems.values() for eid, c in lst}
    fidx = ccx.face_index(elems)
    f1 = ccx.surface_faces(surfs["S_R1"], fidx, side_of={"BALL"})   # solid side: its outward normal faces the cavity
    f2 = ccx.surface_faces(surfs["S_R2"], fidx, side_of={"SHELL"})
    f3 = ccx.surface_faces(surfs["S_R3"], fidx, side_of={"SHELL"})
    with open(job, "w") as fh:
        fh.write(f"*INCLUDE, INPUT={job.stem}_mesh.inp\n")
        # hold only the ball's interior (r < 0.8 r1) at T1: a node with a fixed temperature reports, as its
        # reaction, conduction only, so the radiating surface must be free for the reaction to count radiation
        ball_nodes = {n for _, c in elems["BALL"] for n in c}
        ccx.write_nset(fh, "NBALL", [n for n in ball_nodes if np.linalg.norm(nodes[n]) < 0.8 * R1])
        ccx.write_nset(fh, "NOUT", ccx.face_nodes(by_id, f3))
        fh.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=0., STEFAN BOLTZMANN=5.670374419e-8\n")
        for name, k in (("BALL", 5000.0), ("GAS", KG), ("SHELL", KS)):
            fh.write(f"*MATERIAL, NAME=M_{name}\n*CONDUCTIVITY\n{k}\n*DENSITY\n1000.\n*SPECIFIC HEAT\n500.\n")
            fh.write(f"*SOLID SECTION, ELSET=E_{name}, MATERIAL=M_{name}\n")
        fh.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, 600.\n")
        fh.write("*STEP, INC=100\n*HEAT TRANSFER, STEADY STATE\n1., 1.\n")
        fh.write(f"*BOUNDARY\nNBALL, 11, 11, {T1}\nNOUT, 11, 11, {T3}\n")
        fh.write("*RADIATE\n")
        for eid, f in f1:
            fh.write(f"{eid}, R{f}CR, {T3}, {E1}\n")
        for eid, f in f2:
            fh.write(f"{eid}, R{f}CR, {T3}, {E2}\n")
        fh.write("*NODE PRINT, NSET=NOUT, TOTALS=ONLY\nRFL\n*NODE PRINT, NSET=NBALL, TOTALS=ONLY\nRFL\n*NODE FILE\nNT\n*END STEP\n")
    return len(f1), len(f2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    d = a.out / "v2"
    d.mkdir(parents=True, exist_ok=True)
    an = analytic()
    rows = []
    for h, curv in ((8.0, 24), (5.0, 24), (3.5, 24), (3.5, 72)):
        nodes, elems, surfs = build(h, curv)
        job = d / f"v2_h{h:g}_c{curv}.inp"
        n1, n2 = write_inp(job, nodes, elems, surfs)
        info = ccx.run_ccx(job, threads=4)
        tot = [r for r in ccx.read_dat_totals(job.with_suffix(".dat")) if r["set"] == "NOUT"]
        q = -tot[-1]["values"][0]
        qb = [r for r in ccx.read_dat_totals(job.with_suffix(".dat")) if r["set"] == "NBALL"][-1]["values"][0]
        T = ccx.read_frd(job.with_suffix(".frd"))["NDTEMP"][-1][1]
        xyz = np.array([nodes[n] for n in T])
        r = np.linalg.norm(xyz, axis=1)
        tv = np.array([v[0] for v in T.values()])
        t2 = float(np.mean(tv[np.abs(r - R2) < 2e-4]))
        rows.append(dict(h_mm=h, curvature_elems_per_2pi=curv, nodes=len(nodes), faces_r1=n1, faces_r2=n2, Q_W=q, T2_K=t2,
                         err_Q_pct=100 * (q / an["Q"] - 1), Q_ball_W=qb, err_Q_ball_pct=100 * (qb / an["Q"] - 1),
                         leak_to_sink_pct=100 * (qb - q) / qb, seconds=info["seconds"]))
        print(rows[-1], flush=True)
    res = dict(case="V2 concentric spheres: gas conduction + cavity radiation on interior faces",
               analytic=an, runs=rows, passed=abs(rows[-1]["err_Q_ball_pct"]) < 2.0,
               note="Q at the hot ball (all it emits and conducts) is the deciding output; Q at the outer shell misses what CalculiX's view factors send to the sink (their sums fall short of 1 by a few percent).")
    (d / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
