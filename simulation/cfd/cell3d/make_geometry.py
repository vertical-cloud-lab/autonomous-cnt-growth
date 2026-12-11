"""Gas volume of the reaction cell for the 3D CFD, as one closed, labeled STL surface (gmsh OCC), for snappyHexMesh.

Geometry (cell frame, mm; ../geometry.py and design/growth/cad/model.py):
- Lesker C6-0450 six-way cross: six arms of 60.2 mm bore, flange faces 104.775 mm from the center;
- -y: the CF-to-ISO63 nipple to the closed gate valve (109.601 mm more, same bore assumed);
- +z: zero-length reducer and 2.75 in. nipple (34.8 mm bore) to the top blank (probe hole closed);
- -x: the quartz tube (25 mm OD) enters through the flange face and ends at x = -32; its bore is the gas inlet
  (the tube wall's 2.25 mm thickness is drawn as part of the tube's end face);
- -z: the stage: the HeatWave button (25.4 mm diameter, top at z = -12, 8 mm tall, assumed) on a 10 mm stem
  standing for the posts and shields (simplified), the 44 x 32 x 1.6 mm quartz carrier on it and the
  20 x 20 x 0.5 mm Si coupon centered at y = +4 mm;
- +x: exhaust: the Lesker F0450XQF40 CF-to-KF40 adapter (1.5 in. tube, 34.8 mm bore assumed for a 0.065 in. wall,
  49.5 mm long); the outlet is its KF40 end (the KF40 cross and vent line beyond it are not modeled);
- +y: the viewport glass (at the flange face).
Labels (patch names): inlet, tube_wall, flange_in, outlet, window, gate, stage_flange, top_blank, substrate,
carrier, heater, walls. Optionally a purge inlet: a disk of radius 'purge_r' on the window (purge through it).
Optionally a purged sleeve ('sleeve_r' > 0): the last 'sleeve_l' mm of the viewport arm are filled by a plug with a
bore of radius 'sleeve_r' on the axis; the window is the bore's far end and the plug's faces are the patch 'sleeve'.

Usage: python make_geometry.py --out constant/geometry/cell.stl [--size 2.0] [--purge-r 0] [--sleeve-r 0 --sleeve-l 30]
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import gmsh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import geometry as G  # noqa: E402

C = G.CROSS_C2F
R = G.CROSS_ID / 2
Y_GATE = -C - 109.601
TOP_R = 34.8 / 2
Z_TOP = C + 17.272 + 125.197
X_TIP = G.X_TUBE_END
R_TI, R_TO = G.TUBE_ID / 2, G.TUBE_OD / 2
Z_PL = G.Z_PLATEN
OUT_R, X_OUT = 34.8 / 2, C + 1.95 * 25.4      # exhaust adapter bore radius and its KF40 end
BTN_R, BTN_H, STEM_R = G.HEATER_D / 2, 8.0, 5.0
CW, CD, CT = G.CARRIER
SW, SD, ST = G.SUBSTRATE
SY0 = G.SUB_Y0


def build(out: Path, size: float = 2.0, fine: float = 0.5, purge_r: float = 0.0, sleeve_r: float = 0.0,
          sleeve_l: float = 30.0):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("cell")
    occ = gmsh.model.occ
    ax = occ.addCylinder(-C, 0, 0, 2 * C, 0, 0, R)
    ay = occ.addCylinder(0, Y_GATE, 0, 0, C - Y_GATE, 0, R)
    az = occ.addCylinder(0, 0, -C, 0, 0, 2 * C, R)
    top = occ.addCylinder(0, 0, C - 1.0, 0, 0, Z_TOP - C + 1.0, TOP_R)
    exh = occ.addCylinder(C - 1.0, 0, 0, X_OUT - C + 1.0, 0, 0, OUT_R)
    fl, _ = occ.fuse([(3, ax)], [(3, ay), (3, az), (3, top), (3, exh)])
    rod = occ.addCylinder(-C - 5.0, 0, 0, X_TIP + C + 5.0, 0, 0, R_TO)
    btn = occ.addCylinder(0, 0, Z_PL - BTN_H, 0, 0, BTN_H, BTN_R)
    stem = occ.addCylinder(0, 0, -C - 5.0, 0, 0, (Z_PL - BTN_H) + C + 5.0 + 0.5, STEM_R)
    car = occ.addBox(-CW / 2, -CD / 2, Z_PL, CW, CD, CT)
    sub = occ.addBox(-SW / 2, SY0 - SD / 2, Z_PL + CT, SW, SD, ST)
    solids, _ = occ.fuse([(3, btn)], [(3, stem), (3, car), (3, sub)])
    fluid, _ = occ.cut(fl, [(3, rod)] + solids)
    if sleeve_r > 0:
        plug = occ.addCylinder(0, C - sleeve_l, 0, 0, sleeve_l + 1.0, 0, R + 1.0)
        bore = occ.addCylinder(0, C - sleeve_l - 1.0, 0, 0, sleeve_l + 3.0, 0, sleeve_r)
        plug_cut, _ = occ.cut([(3, plug)], [(3, bore)])
        fluid, _ = occ.cut(fluid, plug_cut)
    # split the tube's end face into the bore (inlet) and the wall annulus; optional purge disk on the window
    disk = occ.addDisk(X_TIP, 0, 0, R_TI, R_TI, zAxis=[1, 0, 0])
    tools = [(2, disk)]
    if purge_r > 0:
        tools.append((2, occ.addDisk(0, C, 0, purge_r, purge_r, zAxis=[0, 1, 0])))
    occ.fragment(fluid, tools)
    occ.synchronize()
    vols = gmsh.model.getEntities(3)
    # drop any surface not on a volume boundary (leftover tool pieces)
    bnd = gmsh.model.getBoundary(vols, oriented=False, combined=True)
    groups: dict[str, list[int]] = {}
    for dim, tag in bnd:
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(dim, tag)
        cx, cy, cz = gmsh.model.occ.getCenterOfMass(dim, tag)
        e = 1e-3
        if abs(x0 - X_TIP) < e and abs(x1 - X_TIP) < e:
            lab = "inlet" if max(abs(y0), abs(y1), abs(z0), abs(z1)) <= R_TI + e else "tube_wall"
        elif x1 <= X_TIP + e and max(abs(y0), abs(y1), abs(z0), abs(z1)) <= R_TO + e and x0 < X_TIP - 1:
            lab = "tube_wall"
        elif abs(x0 + C) < e and abs(x1 + C) < e:
            lab = "flange_in"
        elif abs(x0 - X_OUT) < e and abs(x1 - X_OUT) < e:
            lab = "outlet"
        elif abs(y0 - C) < e and abs(y1 - C) < e:
            lab = "purge" if (purge_r > 0 and max(abs(x0), abs(x1), abs(z0), abs(z1)) <= purge_r + e) else "window"
        elif sleeve_r > 0 and abs(y0 - (C - sleeve_l)) < e and abs(y1 - (C - sleeve_l)) < e:
            lab = "sleeve"
        elif (sleeve_r > 0 and y0 >= C - sleeve_l - e and y1 <= C + e
              and max(abs(x0), abs(x1), abs(z0), abs(z1)) <= sleeve_r + e):
            lab = "sleeve"
        elif abs(y0 - Y_GATE) < e and abs(y1 - Y_GATE) < e:
            lab = "gate"
        elif abs(z0 + C) < e and abs(z1 + C) < e:
            lab = "stage_flange"
        elif abs(z0 - Z_TOP) < e and abs(z1 - Z_TOP) < e:
            lab = "top_blank"
        elif (z0 >= Z_PL + CT - e and z1 <= Z_PL + CT + ST + e and x0 >= -SW / 2 - e and x1 <= SW / 2 + e
              and y0 >= SY0 - SD / 2 - e and y1 <= SY0 + SD / 2 + e):
            lab = "substrate"
        elif (z0 >= Z_PL - e and z1 <= Z_PL + CT + e and x0 >= -CW / 2 - e and x1 <= CW / 2 + e
              and y0 >= -CD / 2 - e and y1 <= CD / 2 + e):
            lab = "carrier"
        elif max(abs(x0), abs(x1), abs(y0), abs(y1)) <= BTN_R + e and z1 <= Z_PL + e and z0 >= -C - e:
            lab = "heater"
        else:
            lab = "walls"
        groups.setdefault(lab, []).append(tag)
    for lab, tags in groups.items():
        gmsh.model.addPhysicalGroup(2, tags, name=lab)
    # mesh sizes: fine on the small parts, coarse on the vessel
    gmsh.option.setNumber("Mesh.MeshSizeMax", size)
    gmsh.option.setNumber("Mesh.MeshSizeMin", fine)
    small = [t for k in ("inlet", "tube_wall", "substrate", "carrier", "heater", "purge", "sleeve")
             for t in groups.get(k, [])]
    f = gmsh.model.mesh.field
    dfield = f.add("Distance"); f.setNumbers(dfield, "SurfacesList", small)
    th = f.add("Threshold"); f.setNumber(th, "InField", dfield)
    f.setNumber(th, "SizeMin", fine); f.setNumber(th, "SizeMax", size)
    f.setNumber(th, "DistMin", 0.5); f.setNumber(th, "DistMax", 6.0)
    f.setAsBackgroundMesh(th)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 10)
    gmsh.model.mesh.generate(2)
    gmsh.option.setNumber("Mesh.StlOneSolidPerSurface", 2)
    gmsh.option.setNumber("Mesh.Binary", 0)
    gmsh.option.setNumber("Mesh.SaveAll", 0)
    gmsh.option.setNumber("Mesh.ScalingFactor", 1e-3)   # mm -> m
    out.parent.mkdir(parents=True, exist_ok=True)
    gmsh.write(str(out))
    areas = {lab: sum(gmsh.model.occ.getMass(2, t) for t in tags) for lab, tags in groups.items()}
    vol = sum(gmsh.model.occ.getMass(3, t) for _, t in vols)
    gmsh.finalize()
    return {"areas_mm2": areas, "volume_mm3": vol}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="cell.stl")
    ap.add_argument("--size", type=float, default=2.0)
    ap.add_argument("--fine", type=float, default=0.5)
    ap.add_argument("--purge-r", type=float, default=0.0)
    ap.add_argument("--sleeve-r", type=float, default=0.0)
    ap.add_argument("--sleeve-l", type=float, default=30.0)
    a = ap.parse_args()
    info = build(Path(a.out), a.size, a.fine, a.purge_r, a.sleeve_r, a.sleeve_l)
    print({k: round(v, 1) for k, v in info["areas_mm2"].items()}, "volume L", round(info["volume_mm3"] / 1e6, 4))
