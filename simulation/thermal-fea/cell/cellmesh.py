"""Mesh the cell geometry with gmsh: quadratic tets (C3D10, straight-sided), a size field fine at the stage and the
viewport glass. Meshing runs on one thread so that the same level always gives the same mesh (the view factors
are reused between cases by mesh hash). Called by run.py; no command line of its own.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import gmsh
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fea"))
import ccx  # noqa: E402
import geometry as G  # noqa: E402

LEVELS = {   # element sizes (mm) for C3D10: stage hot parts, shield/plate/clamp, posts/connector, glass, far walls
    "coarse": dict(h_hot=4.0, h_mid=5.5, h_post=8.0, h_glass=6.0, h_far=18.0, grad=0.35),
    "medium": dict(h_hot=3.0, h_mid=4.2, h_post=6.0, h_glass=4.5, h_far=14.0, grad=0.30),
    "fine": dict(h_hot=2.2, h_mid=3.2, h_post=4.5, h_glass=3.4, h_far=10.5, grad=0.25),
}
HOT = ("BUTTON", "ELEMENT", "CARRIER", "SI", "FOREST", "STEM")
MID = ("SHIELD_UP", "CLAMP", "PLATE")
POST = ("POSTS", "CONNECTOR")
GLASS = ("VP_GLASS", "VP_KOVAR", "HEAT_SHIELD")


def make(level: str, with_carrier=True, threads=1, order=2, fill_recess=False, heat_shield=False):
    L = LEVELS[level]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.logger.start()
    gmsh.option.setNumber("General.NumThreads", threads)
    gmsh.model.add("cell")
    res = G.build(with_carrier=with_carrier, fill_recess=fill_recess, heat_shield=heat_shield)
    groups = G.tag_surfaces(res)
    fl = []
    f1 = gmsh.model.mesh.field.add("MathEval")     # grows away from the stage, capped at h_far
    gmsh.model.mesh.field.setString(f1, "F", f"Min({L['h_far']}, {L['h_mid']} + Max(0, Sqrt(x*x + y*y + (z+10)*(z+10)) - 30) * {L['grad']})")
    fl.append(f1)
    for names, h in ((HOT, L["h_hot"]), (MID, L["h_mid"]), (POST, L["h_post"]), (GLASS, L["h_glass"])):
        vols = [t for n in names for t in res.get(n, [])]
        if not vols:
            continue
        f = gmsh.model.mesh.field.add("Constant")
        gmsh.model.mesh.field.setNumbers(f, "VolumesList", vols)
        gmsh.model.mesh.field.setNumber(f, "VIn", h)
        gmsh.model.mesh.field.setNumber(f, "VOut", 1e3)
        gmsh.model.mesh.field.setNumber(f, "IncludeBoundary", 1)
        fl.append(f)
    if heat_shield:          # the disc's 4.7 mm gap to the bore needs the bore wall meshed as fine as the disc
        fb = gmsh.model.mesh.field.add("Box")
        gmsh.model.mesh.field.setNumber(fb, "VIn", L["h_glass"])
        gmsh.model.mesh.field.setNumber(fb, "VOut", 1e3)
        for k, v in (("XMin", -G.RO - 2), ("XMax", G.RO + 2), ("ZMin", -G.RO - 2), ("ZMax", G.RO + 2),
                     ("YMin", G.HS_Y0 - 12), ("YMax", G.HS_Y0 + G.HS_T + 12)):
            gmsh.model.mesh.field.setNumber(fb, k, v)
        fl.append(fb)
    f5 = gmsh.model.mesh.field.add("Min")
    gmsh.model.mesh.field.setNumbers(f5, "FieldsList", fl)
    gmsh.model.mesh.field.setAsBackgroundMesh(f5)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)   # small cylinders (posts, stem, tube) need it
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.3)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)        # Delaunay (HXT failed on the size jumps)
    gmsh.option.setNumber("Mesh.Optimize", 1)
    t0 = time.time()
    try:
        gmsh.model.mesh.generate(3)
    except Exception as e:
        errs = [l for l in gmsh.logger.get() if "rror" in l]
        gmsh.finalize()
        raise RuntimeError(f"gmsh failed: {e}; {errs[-3:]}")
    if order == 2:
        gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
        gmsh.model.mesh.setOrder(2)
    nodes, elems, surfs = ccx.gmsh_tets(gmsh, scale=1e-3)
    gmsh.finalize()
    return nodes, elems, surfs, dict(level=level, seconds=round(time.time() - t0, 1), **L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="medium")
    a = ap.parse_args()
    nodes, elems, surfs, info = make(a.level)
    ne = sum(len(v) for v in elems.values())
    print(info, "nodes", len(nodes), "elements", ne)
    for k in sorted(elems, key=lambda k: -len(elems[k]))[:12]:
        print(f"  {k:14s} {len(elems[k])}")
    rad = sum(len(v) for k, v in surfs.items() if "GAS" in k.split("|"))
    print("gas-interface triangles (radiating faces):", rad)
