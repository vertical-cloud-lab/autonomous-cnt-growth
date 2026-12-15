#!/usr/bin/env python3
"""Conformal multi-region mesh of the reaction cell for the coupled model (gas and every solid in one tet mesh).

Built from run 1's defeatured geometry (mesh/geometry.py, copied from simulation/thermal-fea/cell/geometry.py) with
the quartz tube's bore open as the inlet and the exhaust tee open as the outlet. One mesh serves three models:

* OpenFOAM chtMultiRegion(Simple)Foam: gmshToFoam, then splitMeshRegions -cellZones (one region per material);
* the preCICE pair: OpenFOAM's gas region against CalculiX's solids (the same faces on both sides);
* CalculiX thermal stress (C3D10 from the same corner nodes).

Writes, per level and variant, into out/mesh/<name>/:
  cell.msh        gmsh 2.2 ASCII; physical volumes = OpenFOAM regions, physical surfaces = outside patches
  cells.npz       part id of every tet in file order (= OpenFOAM cell order after gmshToFoam), names, regions
  info.json       sizes, counts, the mesh hash, the region of each part

    python3 simulation/coupled-cht/mesh/make_mesh.py --level coarse [--bare] [--variant name]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from pathlib import Path

import gmsh
import numpy as np

import geometry as G

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "mesh"

# OpenFOAM regions: one per material (run 1's PART_MAT, simulation/thermal-fea/cell/run.py). The heater layer is its
# own region so a constraint can hold it at the set point.
REGION_OF = {
    "GAS": "gas", "GAP": "gap",
    "CROSS": "steel", "VP_FLANGE": "steel", "GV_NIPPLE": "steel", "TOP_REDUCER": "steel", "TOP_NIPPLE": "steel",
    "TOP_BLANK": "steel", "IN_ADAPTER": "steel", "EX_ADAPTER": "steel", "IN_COUPLING": "steel", "EX_TEE": "steel",
    "EX_CAP": "steel", "STAGE_FLANGE": "steel", "POSTS": "steel", "PLATE": "steel", "CLAMP": "steel",
    "GV_ISORING": "alu", "GV_BODY": "alu", "GV_GATE": "alu", "IN_KFRING": "alu", "EX_KFRING": "alu",
    "VP_GLASS": "glass", "VP_KOVAR": "kovar",
    "QUARTZ_TUBE": "quartz", "TUBE_PLUG": "quartz", "CARRIER": "carrier",
    "STEM": "alumina", "BUTTON": "alumina", "ELEMENT": "element",
    "SHIELD_UP": "moly", "CONNECTOR": "peek", "SI": "coupon", "FOREST": "forest", "HEAT_SHIELD": "quartz",
    # options-B (geometry.build(top_heater=...)): the top stage; its heater layer is its own region so that it can
    # hold its own set point
    "TOP_FLANGE": "steel", "BUTTON_T": "alumina", "STEM_T": "alumina", "ELEMENT_T": "element_top",
    "SHIELD_T": "moly", "CLAMP_T": "steel", "PLATE_T": "steel", "POSTS_T": "steel", "CONNECTOR_T": "peek",
}

# element sizes in mm (linear tets): stage hot parts, gas at the stage, the jet, the plume, glass, mid parts, posts, far
LEVELS = {
    "xcoarse": dict(h_hot=1.7, h_stage_gas=2.25, h_jet=3.4, h_plume=5.0, h_glass=5.6, h_mid=4.2, h_post=7.0, h_far=11.0,
                    h_bore=3.1, grad=0.30),
    "coarse": dict(h_hot=1.2, h_stage_gas=1.6, h_jet=2.4, h_plume=3.6, h_glass=4.0, h_mid=3.0, h_post=5.0, h_far=8.0,
                   h_bore=2.2, grad=0.25),
    "medium": dict(h_hot=0.85, h_stage_gas=1.15, h_jet=1.7, h_plume=2.6, h_glass=3.0, h_mid=2.2, h_post=3.6, h_far=6.0,
                   h_bore=1.6, grad=0.20),
    "fine": dict(h_hot=0.6, h_stage_gas=0.8, h_jet=1.2, h_plume=1.85, h_glass=2.2, h_mid=1.6, h_post=2.6, h_far=4.4,
                 h_bore=1.15, grad=0.16),
}
HOT = ("BUTTON", "ELEMENT", "CARRIER", "SI", "FOREST", "STEM", "BUTTON_T", "ELEMENT_T", "STEM_T")
MID = ("SHIELD_UP", "CLAMP", "PLATE", "SHIELD_T", "CLAMP_T", "PLATE_T")
POST = ("POSTS", "CONNECTOR", "POSTS_T", "CONNECTOR_T")
GLASS = ("VP_GLASS", "VP_KOVAR", "HEAT_SHIELD")


def _box_field(vin, x0, x1, y0, y1, z0, z1, thick=0.0):
    f = gmsh.model.mesh.field.add("Box")
    gmsh.model.mesh.field.setNumber(f, "VIn", vin)
    gmsh.model.mesh.field.setNumber(f, "VOut", 1e3)
    for k, v in (("XMin", x0), ("XMax", x1), ("YMin", y0), ("YMax", y1), ("ZMin", z0), ("ZMax", z1)):
        gmsh.model.mesh.field.setNumber(f, k, v)
    if thick:
        gmsh.model.mesh.field.setNumber(f, "Thickness", thick)
    return f


def make(level: str, bare: bool, variant: dict, name: str):
    L = LEVELS[level]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.model.add(name)
    geo_kw = dict(inlet_open=True, outlet_open=True, with_forest=not bare)
    geo_kw.update({k: v for k, v in variant.items() if k in ("sub", "sub_dy", "btn_r", "rec_r", "carrier", "elem_r",
                                                               "top_heater")})
    res = G.build(**geo_kw)
    occ = gmsh.model.occ
    # the button's recess under the carrier is a sealed gas pocket (1.35 mm): no flow can develop in it (Ra about
    # 0.1), so it becomes its own conducting region with the gas's conductivity plus the radiation across it
    rec_r = variant.get("rec_r") or (G.REC_R if not variant.get("btn_r") else G.REC_R * variant["btn_r"] / G.BTN_R)
    gas_main, gap = [], []
    for t in res["GAS"]:
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(3, t)
        if z0 >= G.Z_FACE - G.REC_D - 1e-3 and z1 <= G.Z_FACE + 1e-3 and max(x1, -x0, y1, -y0) <= rec_r + 0.1:
            gap.append(t)
        else:
            gas_main.append(t)
    res["GAS"] = gas_main
    if gap:
        res["GAP"] = gap
    # ------------------------------------------------------------------ physical groups
    vol_part = {t: n for n, tags in res.items() for t in tags}
    regions: dict[str, list[int]] = {}
    for t, n in vol_part.items():
        regions.setdefault(REGION_OF[n], []).append(t)
    faces: dict[int, list[str]] = {}
    for t, n in vol_part.items():
        for d, s in gmsh.model.getBoundary([(3, t)], oriented=False):
            faces.setdefault(s, []).append(n)
    xc1 = -(G.C + G.AD_L + G.KF_GAP + G.CPL_L)
    xt1 = G.C + G.AD_L + G.KF_GAP + G.TEE_L
    patches: dict[str, list[int]] = {}
    for s, ns in faces.items():
        if len(ns) > 1:
            continue                                   # internal: becomes a region interface or stays internal
        part = ns[0]
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, s)
        if part == "GAS":
            if abs(x0 - xc1) < 1e-3 and abs(x1 - xc1) < 1e-3:
                patches.setdefault("inlet", []).append(s)
            elif abs(x0 - xt1) < 1e-3 and abs(x1 - xt1) < 1e-3:
                patches.setdefault("outlet", []).append(s)
            else:
                raise SystemExit(f"gas face {s} on the outside at {x0:.1f}..{x1:.1f}: the gas region must be closed")
            continue
        reg = REGION_OF[part]
        if part in ("QUARTZ_TUBE",) and abs(x0 - xc1) < 1e-3 and abs(x1 - xc1) < 1e-3:
            patches.setdefault("quartz_cut", []).append(s)      # artificial cut of the tube: adiabatic (run 1)
            continue
        patches.setdefault(f"{reg}_out", []).append(s)
    for reg, tags in regions.items():
        gmsh.model.addPhysicalGroup(3, tags, name=reg)
    for p, ss in patches.items():
        gmsh.model.addPhysicalGroup(2, ss, name=p)
    # ------------------------------------------------------------------ size field
    fl = []
    f1 = gmsh.model.mesh.field.add("MathEval")         # grows away from the stage, capped at h_far
    gmsh.model.mesh.field.setString(
        f1, "F", f"Min({L['h_far']}, {L['h_mid']} + Max(0, Sqrt(x*x + y*y + (z+10)*(z+10)) - 30) * {L['grad']})")
    fl.append(f1)
    for names, h in ((HOT, L["h_hot"]), (MID, L["h_mid"]), (POST, L["h_post"]), (GLASS, L["h_glass"])):
        vols = [t for n in names for t in res.get(n, [])]
        if vols:
            f = gmsh.model.mesh.field.add("Constant")
            gmsh.model.mesh.field.setNumbers(f, "VolumesList", vols)
            gmsh.model.mesh.field.setNumber(f, "VIn", h)
            gmsh.model.mesh.field.setNumber(f, "VOut", 1e3)
            gmsh.model.mesh.field.setNumber(f, "IncludeBoundary", 1)
            fl.append(f)
    car = variant.get("carrier", G.CARRIER)
    hx, hy = car[0] / 2 + 6, car[1] / 2 + 6
    z_sg = G.Z_FACE + car[2] + 8.0
    if variant.get("top_heater"):            # options-B: the stage gas reaches the top button's back
        sub_t = (variant.get("sub") or G.SUB)[2]
        z_sg = G.Z_FACE + car[2] + sub_t + float(variant["top_heater"].get("gap", 8.0)) + G.BTN_T
    fl.append(_box_field(L["h_stage_gas"], -hx, hx, -hy, hy, -22.0, z_sg, thick=6.0))                      # stage gas
    fl.append(_box_field(L["h_jet"], -G.C - G.AD_L, 25.0, -16.0, 16.0, -14.0, 16.0, thick=6.0))            # jet, tube tip
    fl.append(_box_field(L["h_plume"], -40.0, 40.0, -40.0, 40.0, -14.0, G.C, thick=10.0))                  # plume
    fl.append(_box_field(L["h_bore"], xc1 - 1, -G.C, -G.TUBE_RO - 1, G.TUBE_RO + 1,
                         -G.TUBE_RO - 1, G.TUBE_RO + 1))                                                    # tube bore
    fmin = gmsh.model.mesh.field.add("Min")
    gmsh.model.mesh.field.setNumbers(fmin, "FieldsList", fl)
    gmsh.model.mesh.field.setAsBackgroundMesh(fmin)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.25)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.option.setNumber("Mesh.Optimize", 1)
    gmsh.option.setNumber("Mesh.OptimizeNetgen", 0)
    t0 = time.time()
    gmsh.model.mesh.generate(3)
    t_mesh = time.time() - t0
    dst = OUT / name
    dst.mkdir(parents=True, exist_ok=True)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.option.setNumber("Mesh.Binary", 0)
    gmsh.option.setNumber("Mesh.SaveAll", 0)
    gmsh.option.setNumber("Mesh.ScalingFactor", 1e-3)            # mm -> m for OpenFOAM and CalculiX
    gmsh.write(str(dst / "cell.msh"))
    # quality and counts
    _, etags, _ = gmsh.model.mesh.getElements(3)
    n_tet = int(sum(len(e) for e in etags))
    ntags, _, _ = gmsh.model.mesh.getNodes()
    gmsh.finalize()
    # part of every tet, in file order (gmshToFoam keeps the order of the 3-D elements)
    names = sorted(set(vol_part.values()))
    pid_of_entity = {t: names.index(n) for t, n in vol_part.items()}
    part_ids = []
    with open(dst / "cell.msh") as fh:
        for line in fh:
            if line.startswith("$Elements"):
                break
        n = int(next(fh))
        for _ in range(n):
            w = next(fh).split()
            if w[1] == "4":                                     # 4-node tet: tags = phys, entity
                part_ids.append(pid_of_entity[int(w[4])])
    part_ids = np.array(part_ids, dtype=np.int16)
    np.savez_compressed(dst / "cells.npz", part_id=part_ids, names=np.array(names),
                        region=np.array([REGION_OF[n] for n in names]))
    h = hashlib.sha256((dst / "cell.msh").read_bytes()).hexdigest()[:12]
    info = dict(level=level, name=name, bare=bare, variant=variant, sizes_mm=L, seconds=round(t_mesh, 1),
                nodes=len(ntags), tets=n_tet, mesh_hash=h,
                tets_per_part={n: int((part_ids == i).sum()) for i, n in enumerate(names)},
                regions=sorted(regions), patches=sorted(patches),
                region_of_part={n: REGION_OF[n] for n in names}, gmsh=gmsh.__version__)
    (dst / "info.json").write_text(json.dumps(info, indent=1) + "\n")
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="coarse", choices=list(LEVELS))
    ap.add_argument("--bare", action="store_true", help="no forest (a bare coupon, start of growth)")
    ap.add_argument("--variant", default="", help="JSON dict of geometry options (sub, sub_dy, btn_r, rec_r, elem_r, carrier)")
    ap.add_argument("--name", default="")
    a = ap.parse_args()
    var = json.loads(a.variant) if a.variant else {}
    nm = a.name or f"{a.level}{'_bare' if a.bare else ''}"
    info = make(a.level, a.bare, var, nm)
    print(json.dumps({k: info[k] for k in ("name", "nodes", "tets", "seconds", "mesh_hash", "regions", "patches")}))
    big = sorted(info["tets_per_part"].items(), key=lambda kv: -kv[1])[:8]
    print("largest parts:", big)
