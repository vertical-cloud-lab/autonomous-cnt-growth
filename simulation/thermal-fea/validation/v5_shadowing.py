#!/usr/bin/env python3
"""Validation V5: does CalculiX's cavity radiation account for blocking (shadowing) by other radiating faces?

Hot square A (40 x 40 mm, 1000 K) faces cold square C (40 x 40 mm, 300 K) 40 mm away. Between them, a
120 x 120 mm plate B held at 300 K. With shadowing, A cannot see C, so the radiation C receives is zero
(B is at C's temperature). Without shadowing, C receives A's radiation through B: about
F_AC sigma (T_A^4 - T_C^4) A_A, with F_AC for coaxial squares (Incropera Table 13.2, aligned parallel
rectangles). A second run without B gives the unblocked number for comparison.

    python3 simulation/thermal-fea/validation/v5_shadowing.py --out simulation/thermal-fea/out/validation
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fea"))
import ccx  # noqa: E402

SIG = 5.670374419e-8


def f_parallel_squares(a, b, L):
    """View factor between coaxial parallel rectangles a x b at distance L (Incropera Table 13.2)."""
    X, Y = a / L, b / L
    t1 = math.log(math.sqrt((1 + X * X) * (1 + Y * Y) / (1 + X * X + Y * Y)))
    t2 = X * math.sqrt(1 + Y * Y) * math.atan(X / math.sqrt(1 + Y * Y))
    t3 = Y * math.sqrt(1 + X * X) * math.atan(Y / math.sqrt(1 + X * X))
    return 2 / (math.pi * X * Y) * (t1 + t2 + t3 - X * math.atan(X) - Y * math.atan(Y))


def run(out: Path, with_b: bool, h: float = 4.0):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("v5")
    occ = gmsh.model.occ
    a = occ.addBox(-20, -20, -5, 40, 40, 5)       # top face at z = 0
    c = occ.addBox(-20, -20, 40, 40, 40, 5)       # bottom face at z = 40
    vols = {"A": a, "C": c}
    if with_b:
        vols["B"] = occ.addBox(-60, -60, 19, 120, 120, 2)
    occ.synchronize()
    for n, t in vols.items():
        gmsh.model.addPhysicalGroup(3, [t], name=n)
    for d, t in gmsh.model.getEntities(2):
        bb = gmsh.model.getBoundingBox(2, t)
        if abs(bb[2] - bb[5]) < 1e-3:                       # OCC boxes carry a small tolerance
            gmsh.model.addPhysicalGroup(2, [t], name=f"Z{round(0.5 * (bb[2] + bb[5])):d}_{t}")
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    nodes, elems, surfs = ccx.gmsh_tets(gmsh)
    gmsh.finalize()
    by_id = {e: cc for lst in elems.values() for e, cc in lst}
    fidx = ccx.face_index(elems)
    rad = []
    for name, tris in surfs.items():
        z = int(name[1:].split("_")[0])
        if z == 0:                             # A's top
            rad += ccx.surface_faces(tris, fidx, side_of={"A"})
        elif z == 40:                          # C's bottom
            rad += ccx.surface_faces(tris, fidx, side_of={"C"})
        elif with_b and z in (19, 21):         # B's two faces
            rad += ccx.surface_faces(tris, fidx, side_of={"B"})
    job = out / f"v5_{'blocked' if with_b else 'open'}.inp"
    ccx.write_mesh(job.with_name(job.stem + "_mesh.inp"), nodes, elems)
    with open(job, "w") as fh:
        fh.write(f"*INCLUDE, INPUT={job.stem}_mesh.inp\n")
        # fixed temperatures on faces that do not radiate (a fixed node's reaction is conduction only, see V2):
        # A's bottom, C's top, B's rim; B conducts so well (k 1e4) that it stays at 300 K
        na = {n for _, cc in elems["A"] for n in cc if abs(nodes[n][2] + 5e-3) < 1e-9}
        nc = {n for _, cc in elems["C"] for n in cc if abs(nodes[n][2] - 45e-3) < 1e-9}
        ccx.write_nset(fh, "NA", na)
        ccx.write_nset(fh, "NC", nc)
        if with_b:
            ccx.write_nset(fh, "NB", [n for _, cc in elems["B"] for n in cc
                                      if max(abs(nodes[n][0]), abs(nodes[n][1])) > 59.9e-3])
        fh.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=0., STEFAN BOLTZMANN=5.670374419e-8\n")
        fh.write("*MATERIAL, NAME=M\n*CONDUCTIVITY\n10000.\n*DENSITY\n1000.\n*SPECIFIC HEAT\n500.\n")
        for n in vols:
            fh.write(f"*SOLID SECTION, ELSET=E_{n}, MATERIAL=M\n")
        fh.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, 300.\n")
        fh.write("*STEP, INC=100\n*HEAT TRANSFER, STEADY STATE\n1., 1.\n*BOUNDARY\nNA, 11, 11, 1000.\nNC, 11, 11, 300.\n")
        if with_b:
            fh.write("NB, 11, 11, 300.\n")
        fh.write("*RADIATE\n")
        for e, f in rad:
            fh.write(f"{e}, R{f}CR, 300., 1.0\n")
        fh.write("*NODE PRINT, NSET=NC, TOTALS=ONLY\nRFL\n*NODE FILE\nNT\n*END STEP\n")
    ccx.run_ccx(job, threads=4)
    # the reaction at C's fixed top face is the radiation C's bottom face absorbs
    tot = [r for r in ccx.read_dat_totals(job.with_suffix(".dat")) if r["set"] == "NC"][-1]["values"][0]
    return dict(with_blocker=with_b, faces=len(rad), Q_into_C_W=-tot)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    d = a.out / "v5"
    d.mkdir(parents=True, exist_ok=True)
    F = f_parallel_squares(0.04, 0.04, 0.04)
    q_direct = F * SIG * (1000 ** 4 - 300 ** 4) * 0.04 ** 2
    r_open = run(d, False)
    r_block = run(d, True)
    res = dict(case="V5 shadowing by a radiating plate", F_AC=F, Q_direct_analytic_W=q_direct, open=r_open,
               blocked=r_block)
    res["shadowing_handled"] = bool(abs(r_block["Q_into_C_W"]) < 0.05 * abs(r_open["Q_into_C_W"]))
    (d / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
