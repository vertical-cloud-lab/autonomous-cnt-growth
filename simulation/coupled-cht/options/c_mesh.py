#!/usr/bin/env python3
"""Option C (hot-wall tube with in-situ imaging): geometry and conformal multi-region mesh of the growth zone, the
whole tube cross-section (a half model with the y = 0 symmetry plane crashed OpenFOAM's fvDOM: its ray equations get a
zero diagonal at the symmetry plane), x from -250 to +250 mm (params.yaml frame: x along the flow, z up, x = 0 at the
growth furnace's center and the coupon's center).

Parts (design/growth/options/params.yaml option_c, mm):
- TUBE: fused quartz, 50 OD x 44 ID, with a fused-in square section 50 x 50 outside, 3.0 wall, 70 long, centered at
  x = 0 (its bore is 44 x 44); each end of the square section is a 3 mm wall with the 44 mm round bore through it,
  which closes the square bore's corners, which lie outside the round bore (agent-proposed; the junctions are
  sharp). The round tube is cut into rings so that each band of the furnace's axial profile gets its own outside
  patch; the square section's +y and -y walls are cut so that the furnace's two viewing slots (24 mm along x by
  16 mm tall, centered at x = 0, z = -4) are their own patch.
- SLED: fused quartz, 110 x 30 mm plate, 3.0 mm thick (agent-proposed; its top carries the carrier's underside at
  z = -7.6), on two runners 3 mm wide at y = +-6 mm reaching to z = -19.7, i.e. 1.0 mm above the round floor at the
  runner's outer edge (the model leaves a gas gap instead of a line contact: quartz-on-quartz contact conductance is
  small and a tangent contact cannot be meshed).
- CARRIER: fused quartz 44 x 32 x 1.6, top face at z = -6.0, with a 15 x 15 x 0.3 mm pocket at its center.
- COUPON: Si 15 x 15 x 0.5 in the pocket (top at z = -5.8).
- GAS: the bore from x = -250 (inlet) to +250 (outlet), minus the solids.

    python options/c_mesh.py [--level coarse|medium]     # writes options/out/mesh/c_<level>/ (cell.msh gitignored)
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
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "out" / "mesh"
PARAMS = yaml.safe_load((REPO / "design" / "growth" / "options" / "params.yaml").read_text())
OC = PARAMS["option_c"]

RO, RI = OC["tube"]["od"] / 2, OC["tube"]["id"] / 2                 # 25, 22
SQ_H, SQ_W, SQ_L = OC["square_section"]["outer"] / 2, OC["square_section"]["wall"], OC["square_section"]["length"]
X0, X1 = -250.0, 250.0                                               # growth-zone domain
SLOT_X, SLOT_Z, SLOT_ZC = OC["growth_furnace"]["slot_width_x"], OC["growth_furnace"]["slot_height_z"], OC["camera"]["axis_z"]
SLED_L, SLED_W, SLED_T = OC["sled"]["length"], OC["sled"]["width"], 3.0
RUN_Y, RUN_W = OC["sled"]["runner_y"], 3.0
CAR = (PARAMS["carrier"]["wx"], PARAMS["carrier"]["wy"], PARAMS["carrier"]["t"])
CAR_TOP = OC["sled"]["carrier_top_z"]                                # -6.0
SUB = (PARAMS["coupon"]["side"], PARAMS["coupon"]["side"], PARAMS["coupon"]["t"])
POCKET = 0.3
Z_SUB_TOP = CAR_TOP - POCKET + SUB[2]                                # -5.8
RUN_GAP = 1.0                                                        # runner's outer edge to the round floor
Z_RUN_BOT = -math.sqrt(RI ** 2 - (RUN_Y + RUN_W / 2) ** 2) + RUN_GAP  # -19.69
# outside bands of the round tube (x boundaries, mm): the furnace profile is flat to |x| = 100, falls to room
# temperature at the body's end |x| = 220 (10 mm bands), and the tube is in the room beyond
BODY_HALF = OC["growth_furnace"]["body_length"] / 2                  # 220
HEAT_HALF = OC["growth_furnace"]["heated_length"] / 2                # 100
B_EDGES = sorted(set([SQ_L / 2, HEAT_HALF] + [HEAT_HALF + 10.0 * k for k in range(13)] + [X1]))

LEVELS = {
    "coarse": dict(h_coupon=0.8, h_carrier=1.2, h_sled=2.0, h_gas_near=1.5, h_win=2.0, h_slot=1.5, h_tube=3.5,
                   h_far=7.0, grad=0.04),
    "medium": dict(h_coupon=0.6, h_carrier=0.9, h_sled=1.5, h_gas_near=1.1, h_win=1.5, h_slot=1.1, h_tube=2.6,
                   h_far=5.0, grad=0.03),
    "fine": dict(h_coupon=0.45, h_carrier=0.65, h_sled=1.1, h_gas_near=0.8, h_win=1.1, h_slot=0.8, h_tube=1.9,
                 h_far=3.6, grad=0.022),                  # for ORC (options/orc/), about 1.2 million cells
}
REGION_OF = {"GAS": "gas", "TUBE": "tube", "SLED": "sled", "CARRIER": "carrier", "COUPON": "coupon"}
HALF = False                 # True: the y >= 0 half with a symmetry patch (kept for reference; fvDOM fails on it)


def build():
    occ = gmsh.model.occ
    parts: dict[str, list[int]] = {}

    def add(n, tags):
        parts.setdefault(n, []).extend(tags if isinstance(tags, list) else [tags])

    def half(tags):
        """Keep y >= 0 of these volumes (half model only)."""
        if not HALF:
            return tags
        big = occ.addBox(X0 - 10, 0.0, -60, (X1 - X0) + 20, 60, 120)
        out, _ = occ.intersect([(3, t) for t in tags], [(3, big)])
        return [t for d, t in out]

    def ring(x0, x1):
        o = occ.addCylinder(x0, 0, 0, x1 - x0, 0, 0, RO)
        i = occ.addCylinder(x0 - 1, 0, 0, x1 - x0 + 2, 0, 0, RI)
        out, _ = occ.cut([(3, o)], [(3, i)])
        return half([t for d, t in out])

    # round tube rings, both sides of the square section
    for s in (-1, 1):
        for a, b in zip(B_EDGES[:-1], B_EDGES[1:]):
            x0, x1 = sorted((s * a, s * b))
            add("TUBE", ring(x0, x1))
    # square section: outer box minus inner box, closed at each end by a 3 mm end wall with the round bore through it
    # (the corners of the square bore lie outside the round tube); the +y wall cut into the slot block and the rest
    xs0, xs1 = -SQ_L / 2, SQ_L / 2
    outer = occ.addBox(xs0, -SQ_H, -SQ_H, SQ_L, 2 * SQ_H, 2 * SQ_H)
    inner = occ.addBox(xs0 + SQ_W, -(SQ_H - SQ_W), -(SQ_H - SQ_W), SQ_L - 2 * SQ_W, 2 * (SQ_H - SQ_W), 2 * (SQ_H - SQ_W))
    bore = occ.addCylinder(xs0 - 1, 0, 0, SQ_L + 2, 0, 0, RI)
    sq, _ = occ.cut([(3, outer)], [(3, inner), (3, bore)])
    sq = half([t for d, t in sq])
    slots = [occ.addBox(-SLOT_X / 2, SQ_H - SQ_W, SLOT_ZC - SLOT_Z / 2, SLOT_X, SQ_W, SLOT_Z)]
    if not HALF:
        slots.append(occ.addBox(-SLOT_X / 2, -SQ_H, SLOT_ZC - SLOT_Z / 2, SLOT_X, SQ_W, SLOT_Z))
    sqf, _ = occ.fragment([(3, t) for t in sq], [(3, t) for t in slots])
    add("TUBE", [t for d, t in sqf])
    # sled: plate and two runners (half: one runner)
    zp1 = CAR_TOP - CAR[2]
    zp0 = zp1 - SLED_T
    y0 = 0.0 if HALF else -1.0                   # half model: from y = 0; whole: symmetric about y = 0
    wf = 1.0 if HALF else 2.0
    add("SLED", occ.addBox(-SLED_L / 2, y0 * SLED_W / 2, zp0, SLED_L, wf * SLED_W / 2, SLED_T))
    for sy in ((1,) if HALF else (1, -1)):
        add("SLED", occ.addBox(-SLED_L / 2, sy * RUN_Y - RUN_W / 2, Z_RUN_BOT, SLED_L, RUN_W, zp0 - Z_RUN_BOT))
    car = occ.addBox(-CAR[0] / 2, y0 * CAR[1] / 2, zp1, CAR[0], wf * CAR[1] / 2, CAR[2])
    pk = occ.addBox(-SUB[0] / 2, -1.0 if HALF else -SUB[1] / 2, CAR_TOP - POCKET, SUB[0],
                    SUB[1] / 2 + 1.0 if HALF else SUB[1], POCKET + 1.0)
    carc, _ = occ.cut([(3, car)], [(3, pk)])
    add("CARRIER", [t for d, t in carc])
    add("COUPON", occ.addBox(-SUB[0] / 2, y0 * SUB[1] / 2, CAR_TOP - POCKET, SUB[0], wf * SUB[1] / 2, SUB[2]))
    occ.synchronize()
    solids = [(3, t) for v in parts.values() for t in v]
    # gas: round bores and the square bore, minus the solids
    g = [occ.addCylinder(X0, 0, 0, xs0 + SQ_W - X0, 0, 0, RI), occ.addCylinder(xs1 - SQ_W, 0, 0, X1 - xs1 + SQ_W, 0, 0, RI),
         occ.addBox(xs0 + SQ_W, -(SQ_H - SQ_W), -(SQ_H - SQ_W), SQ_L - 2 * SQ_W, 2 * (SQ_H - SQ_W), 2 * (SQ_H - SQ_W))]
    g0, _ = occ.fuse([(3, g[0])], [(3, t) for t in g[1:]])
    g0 = half([t for d, t in g0])
    g1, _ = occ.cut([(3, t) for t in g0], solids, removeObject=True, removeTool=False)
    parts["GAS"] = [t for d, t in g1]
    occ.synchronize()
    names, inputs = [], []
    for n, tags in parts.items():
        for t in tags:
            names.append(n)
            inputs.append((3, t))
    out, omap = occ.fragment(inputs[:1], inputs[1:])
    occ.synchronize()
    owner: dict[int, str] = {}
    prio = list(parts.keys())
    for (d, t), frags in zip(inputs, omap):
        n = names[inputs.index((d, t))]
        for fd, ft in frags:
            if ft not in owner or prio.index(n) < prio.index(owner[ft]):
                owner[ft] = n
    res: dict[str, list[int]] = {}
    for t, n in owner.items():
        res.setdefault(n, []).append(t)
    return res


def band_name(xc):
    """Outside patch of the round tube at |x| = xc: flat zone, a 10 mm taper band, or the room."""
    a = abs(xc)
    if a <= HEAT_HALF:
        return "flat_out"
    if a < BODY_HALF:
        k = int((a - HEAT_HALF) // 10.0)
        return f"tp{'m' if xc < 0 else 'p'}{k:02d}"
    return "room_out"


def make(level: str, name: str):
    L = LEVELS[level]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.model.add(name)
    res = build()
    vol_part = {t: n for n, tags in res.items() for t in tags}
    regions: dict[str, list[int]] = {}
    for t, n in vol_part.items():
        regions.setdefault(REGION_OF[n], []).append(t)
    faces: dict[int, list[str]] = {}
    for t, n in vol_part.items():
        for d, s in gmsh.model.getBoundary([(3, t)], oriented=False):
            faces.setdefault(s, []).append(n)
    patches: dict[str, list[int]] = {}
    bands = {}
    eps = 1e-3
    for s, ns in faces.items():
        if len(ns) > 1:
            continue
        part = ns[0]
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, s)
        if HALF and abs(y0) < eps and abs(y1) < eps:
            patches.setdefault("sym", []).append(s)
            continue
        if part == "GAS":
            if abs(x0 - X0) < eps and abs(x1 - X0) < eps:
                patches.setdefault("inlet", []).append(s)
            elif abs(x0 - X1) < eps and abs(x1 - X1) < eps:
                patches.setdefault("outlet", []).append(s)
            else:
                raise SystemExit(f"gas face {s} on the outside at x {x0:.1f}..{x1:.1f}, y {y0:.1f}..{y1:.1f}")
            continue
        if part != "TUBE":
            raise SystemExit(f"{part} face {s} on the outside: only the tube may be")
        if (abs(x0 - X0) < eps and abs(x1 - X0) < eps) or (abs(x0 - X1) < eps and abs(x1 - X1) < eps):
            patches.setdefault("tube_cut", []).append(s)
            continue
        xc = 0.5 * (x0 + x1)
        if abs(abs(y0) - SQ_H) < eps and abs(y1 - y0) < eps and abs(x0 + SLOT_X / 2) < eps \
                and abs(x1 - SLOT_X / 2) < eps and abs(z0 - (SLOT_ZC - SLOT_Z / 2)) < eps \
                and abs(z1 - (SLOT_ZC + SLOT_Z / 2)) < eps:
            patches.setdefault("slot", []).append(s)
            continue
        if abs(xc) <= SQ_L / 2 + eps:
            patches.setdefault("flat_out", []).append(s)       # the square section's outside, in the flat zone
            continue
        nm = band_name(xc)
        patches.setdefault(nm, []).append(s)
        bands[nm] = bands.get(nm, []) + [x0, x1]
    for reg, tags in regions.items():
        gmsh.model.addPhysicalGroup(3, tags, name=reg)
    for p, ss in patches.items():
        gmsh.model.addPhysicalGroup(2, ss, name=p)
    band_x = {k: [min(v), max(v)] for k, v in bands.items()}
    # ------------------------------------------------------------------ size field
    fl = []
    f1 = gmsh.model.mesh.field.add("MathEval")
    gmsh.model.mesh.field.setString(f1, "F", f"Min({L['h_far']}, {L['h_tube']} + Max(0, Abs(x) - 60) * {L['grad']})")
    fl.append(f1)

    def const(vols, h):
        f = gmsh.model.mesh.field.add("Constant")
        gmsh.model.mesh.field.setNumbers(f, "VolumesList", vols)
        gmsh.model.mesh.field.setNumber(f, "VIn", h)
        gmsh.model.mesh.field.setNumber(f, "VOut", 1e3)
        gmsh.model.mesh.field.setNumber(f, "IncludeBoundary", 1)
        fl.append(f)

    def box(h, x0, x1, y0, y1, z0, z1, thick=0.0):
        f = gmsh.model.mesh.field.add("Box")
        gmsh.model.mesh.field.setNumber(f, "VIn", h)
        gmsh.model.mesh.field.setNumber(f, "VOut", 1e3)
        for k, v in (("XMin", x0), ("XMax", x1), ("YMin", y0), ("YMax", y1), ("ZMin", z0), ("ZMax", z1)):
            gmsh.model.mesh.field.setNumber(f, k, v)
        if thick:
            gmsh.model.mesh.field.setNumber(f, "Thickness", thick)
        fl.append(f)

    const(res["COUPON"], L["h_coupon"])
    const(res["CARRIER"], L["h_carrier"])
    const(res["SLED"], L["h_sled"])
    box(L["h_gas_near"], -CAR[0] / 2 - 6, CAR[0] / 2 + 6, -CAR[1] / 2 - 4, CAR[1] / 2 + 4, CAR_TOP - CAR[2] - 4,
        Z_SUB_TOP + 6, 6.0)
    box(L["h_win"], -SQ_L / 2 - 2, SQ_L / 2 + 2, -SQ_H - 1, SQ_H + 1, -SQ_H - 1, SQ_H + 1, 4.0)  # the square section
    for sy in (1, -1):
        ya, yb = sorted((sy * (SQ_H - SQ_W - 3), sy * (SQ_H + 1)))
        box(L["h_slot"], -SLOT_X / 2 - 6, SLOT_X / 2 + 6, ya, yb, SLOT_ZC - SLOT_Z / 2 - 6, SLOT_ZC + SLOT_Z / 2 + 6, 4.0)
    fmin = gmsh.model.mesh.field.add("Min")
    gmsh.model.mesh.field.setNumbers(fmin, "FieldsList", fl)
    gmsh.model.mesh.field.setAsBackgroundMesh(fmin)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.3)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.option.setNumber("Mesh.Optimize", 1)
    t0 = time.time()
    gmsh.model.mesh.generate(3)
    t_mesh = time.time() - t0
    dst = OUT / name
    dst.mkdir(parents=True, exist_ok=True)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.option.setNumber("Mesh.Binary", 0)
    gmsh.option.setNumber("Mesh.SaveAll", 0)
    gmsh.option.setNumber("Mesh.ScalingFactor", 1e-3)
    gmsh.write(str(dst / "cell.msh"))
    _, etags, _ = gmsh.model.mesh.getElements(3)
    n_tet = int(sum(len(e) for e in etags))
    tets_per_region = {}
    for reg, tags in regions.items():
        tets_per_region[reg] = int(sum(len(gmsh.model.mesh.getElements(3, t)[1][0]) for t in tags))
    ntags, _, _ = gmsh.model.mesh.getNodes()
    gmsh.finalize()
    h = hashlib.sha256((dst / "cell.msh").read_bytes()).hexdigest()[:12]
    info = dict(level=level, name=name, sizes_mm=L, seconds=round(t_mesh, 1), nodes=len(ntags), tets=n_tet,
                tets_per_region=tets_per_region, mesh_hash=h, regions=sorted(regions), patches=sorted(patches),
                band_x_mm=band_x, gmsh=gmsh.__version__,
                geometry=dict(tube_od=2 * RO, tube_id=2 * RI, square_outer=2 * SQ_H, square_wall=SQ_W, square_len=SQ_L,
                              slot=[SLOT_X, SLOT_Z, SLOT_ZC], sled=[SLED_L, SLED_W, SLED_T], runner_y=RUN_Y,
                              runner_w=RUN_W, runner_bottom_z=round(Z_RUN_BOT, 3), carrier=CAR, carrier_top_z=CAR_TOP,
                              coupon=SUB, coupon_top_z=Z_SUB_TOP, domain_x=[X0, X1], half_model=HALF))
    (dst / "info.json").write_text(json.dumps(info, indent=1) + "\n")
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="coarse", choices=list(LEVELS))
    ap.add_argument("--name", default="")
    a = ap.parse_args()
    info = make(a.level, a.name or f"c_{a.level}")
    print(json.dumps({k: info[k] for k in ("name", "nodes", "tets", "seconds", "tets_per_region", "patches")}))
