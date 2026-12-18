#!/usr/bin/env python3
"""Growth-zone meshes of option C's tube for each candidate growth section (issue 84, tube-section study), in the
form simulation/coupled-cht/options/c_mesh.py writes (same parts, regions, patch names, size fields and domain), so
that c_case.py and c_post.py's methods run on them unchanged.

Sections (params.yaml frame: x along the flow, z up, z = 0 on the axis; mm):
- round_slots: the 50 x 44 mm round tube through the whole domain; the furnace's two viewing slots (24 x 16 mm at
  z = -4) look straight at the curved wall (section 1, external imaging).
- dflat: the round tube with a flat polished window fused into each side over x = -20..20: the wall there is a
  3 mm flat at |y| = 22.5 mm outside and 19.5 mm inside, inside the round tube's own outline (section 2, inset flat
  windows). The flat spans |z| <= 10.2 mm inside (10.9 outside), which takes the camera's field (z = -9.3 to +1.3);
  the slot's lowest 1.1 mm looks at the curved wall. With the outer flat 0.5 mm deeper than the round bore's radius,
  the flat and the round wall overlap where they meet, so no end wall is needed (a flat deeper than 22 mm leaves a
  hole at each end of the window, as the square section's corners did).
- rect: square tubing 50 x 50 x 3 mm with small corner radii (3.5 mm outside, 0.5 mm inside) through the whole
  domain (section 3, fully rectangular).
- rrect: rounded square 50 x 50 x 3 mm with 12 mm outside corner radii (9 mm inside) through the whole domain
  (section 4, rounded rectangle). Its flats span |z| <= 13 mm, which takes the 16 mm slot.
- sq_fused: PR 87's square section, 50 x 50 x 3 mm and 70 mm long, closed at each end by a 3 mm wall with the round
  bore through it (section 5): c_mesh.py's geometry, rebuilt here.
- round_noslot: the round tube with no slots (section 6, the end-on view: nothing cut into the furnace).

In rect and rrect the transitions to round ends lie outside this 500 mm domain (in the real tube they sit in the
furnace's insulated ends, 100 < |x| < 165 mm), so the domain's inlet and outlet are square. The sled, carrier and
coupon are c_mesh.py's, with the runners 1.0 mm above the floor (the round floor, or the flat floor of rect and
rrect, whose inside bottom is at z = -22 mm as the round bore's is).

    python ts_mesh.py --section rrect [--level coarse]     # writes out/mesh/<section>_<level>/{cell.msh, info.json}
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import gmsh

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
OPT = REPO / "simulation" / "coupled-cht" / "options"
sys.path.insert(0, str(OPT))
import c_mesh as CM  # noqa: E402  (its constants: tube, slot, sled, carrier, coupon, bands, size levels)

OUT = HERE / "out" / "mesh"
RO, RI = CM.RO, CM.RI                    # 25, 22
X0, X1 = CM.X0, CM.X1                    # -250, 250
SLOT_X, SLOT_Z, SLOT_ZC = CM.SLOT_X, CM.SLOT_Z, CM.SLOT_ZC
SECTIONS = ("round_slots", "dflat", "rect", "rrect", "sq_fused", "round_noslot")
DFLAT = dict(y_out=22.5, y_in=19.5, half_len=20.0)
RECT = dict(half=25.0, wall=3.0, r_out=3.5)
RRECT = dict(half=25.0, wall=3.0, r_out=12.0)


def split_keep(occ, vols, boxes):
    """Split the glass volumes by the cutting boxes and keep only the glass: the fragments that came from `vols`
    (the boxes' parts in the bore or outside the tube are dropped)."""
    out, omap = occ.fragment([(3, t) for t in vols], [(3, t) for t in boxes])
    keep = sorted({t for m in omap[:len(vols)] for d, t in m})
    drop = [(3, t) for d, t in out if t not in keep]
    if drop:
        occ.remove(drop, recursive=True)
    return keep


def rounded_square_solid(occ, x0, x1, half, r):
    """Prism along x with a rounded-square cross-section (half-width `half`, corner radius r)."""
    L = x1 - x0
    b = occ.addBox(x0, -half, -half, L, 2 * half, 2 * half)
    if r <= 0:
        return b
    # cut the four corners and add quarter cylinders
    cut = []
    for sy in (1, -1):
        for sz in (1, -1):
            yc, zc = sy * (half - r), sz * (half - r)
            corner = occ.addBox(x0 - 1, min(yc, sy * half), min(zc, sz * half), L + 2, r, r)
            cut.append((3, corner))
    out, _ = occ.cut([(3, b)], cut)
    keep = [t for d, t in out]
    cyls = []
    for sy in (1, -1):
        for sz in (1, -1):
            cyls.append((3, occ.addCylinder(x0, sy * (half - r), sz * (half - r), L, 0, 0, r)))
    fused, _ = occ.fuse([(3, keep[0])] + [(3, t) for t in keep[1:]], cyls)
    return [t for d, t in fused]


def build(section: str):
    occ = gmsh.model.occ
    parts: dict[str, list[int]] = {}

    def add(n, tags):
        parts.setdefault(n, []).extend(tags if isinstance(tags, list) else [tags])

    def ring(x0, x1):
        o = occ.addCylinder(x0, 0, 0, x1 - x0, 0, 0, RO)
        i = occ.addCylinder(x0 - 1, 0, 0, x1 - x0 + 2, 0, 0, RI)
        out, _ = occ.cut([(3, o)], [(3, i)])
        return [t for d, t in out]

    def slot_boxes(y_face, depth=3.0, inward=True):
        """Boxes that cut each side wall's slot region into its own volume (outer face at |y| = y_face)."""
        bx = []
        for sy in (1, -1):
            y0 = sy * y_face - (sy * depth if inward else 0.0)
            ya, yb = sorted((sy * y_face, y0))
            bx.append(occ.addBox(-SLOT_X / 2, ya, SLOT_ZC - SLOT_Z / 2, SLOT_X, yb - ya, SLOT_Z))
        return bx

    edges = sorted(set(CM.B_EDGES + [-e for e in CM.B_EDGES]))       # band edges, both sides
    edges = [e for e in edges if X0 < e < X1]
    gas_tags = []
    if section in ("round_slots", "round_noslot", "dflat"):
        cuts = sorted(set([X0, X1] + edges + ([-DFLAT["half_len"], DFLAT["half_len"]] if section == "dflat" else [])))
        cuts = [c for c in cuts if not (section == "dflat" and -DFLAT["half_len"] < c < DFLAT["half_len"])]
        for a, b in zip(cuts[:-1], cuts[1:]):
            if section == "dflat" and a == -DFLAT["half_len"] and b == DFLAT["half_len"]:
                continue
            seg = ring(a, b)
            if section == "round_slots" and a < 0 < b:
                # the slot region of the round wall: the part of the ring inside each slot's x and z extent
                seg = split_keep(occ, seg, slot_boxes(RO + 1.0, depth=RO + 1 - 14.0))
            add("TUBE", seg)
        if section == "dflat":
            h = DFLAT["half_len"]
            o = occ.addCylinder(-h, 0, 0, 2 * h, 0, 0, RO)
            ob = occ.addBox(-h - 1, -DFLAT["y_out"], -RO - 1, 2 * h + 2, 2 * DFLAT["y_out"], 2 * RO + 2)
            o2, _ = occ.intersect([(3, o)], [(3, ob)])
            i = occ.addCylinder(-h - 1, 0, 0, 2 * h + 2, 0, 0, RI)
            ib = occ.addBox(-h - 2, -DFLAT["y_in"], -RI - 1, 2 * h + 4, 2 * DFLAT["y_in"], 2 * RI + 2)
            i2, _ = occ.intersect([(3, i)], [(3, ib)])
            wall, _ = occ.cut(o2, i2)
            wl = [t for d, t in wall]
            add("TUBE", split_keep(occ, wl, slot_boxes(RO + 1.0, depth=RO + 1 - 14.0)))
        # gas: round bore, pinched to the flats over the window for dflat
        if section == "dflat":
            h = DFLAT["half_len"]
            g1 = occ.addCylinder(X0, 0, 0, -h - X0, 0, 0, RI)
            g3 = occ.addCylinder(h, 0, 0, X1 - h, 0, 0, RI)
            i = occ.addCylinder(-h, 0, 0, 2 * h, 0, 0, RI)
            ib = occ.addBox(-h, -DFLAT["y_in"], -RI - 1, 2 * h, 2 * DFLAT["y_in"], 2 * RI + 2)
            g2, _ = occ.intersect([(3, i)], [(3, ib)])
            gas_tags = [g1, g3] + [t for d, t in g2]
        else:
            gas_tags = [occ.addCylinder(X0, 0, 0, X1 - X0, 0, 0, RI)]
    elif section in ("rect", "rrect"):
        P = RECT if section == "rect" else RRECT
        half, wall, ro = P["half"], P["wall"], P["r_out"]
        ri = max(ro - wall, 0.5)
        cuts = sorted(set([X0, X1] + edges + [-CM.SQ_L / 2, CM.SQ_L / 2]))
        for a, b in zip(cuts[:-1], cuts[1:]):
            o = rounded_square_solid(occ, a, b, half, ro)
            i = rounded_square_solid(occ, a - 1, b + 1, half - wall, ri)
            o = o if isinstance(o, list) else [o]
            i = i if isinstance(i, list) else [i]
            out, _ = occ.cut([(3, t) for t in o], [(3, t) for t in i])
            seg = [t for d, t in out]
            if a < 0 < b or (a == -CM.SQ_L / 2):
                if a <= -SLOT_X / 2 and b >= SLOT_X / 2:
                    out, _ = occ.fragment([(3, t) for t in seg], [(3, t) for t in slot_boxes(half, wall)])
                    seg = [t for d, t in out]
            add("TUBE", seg)
        g = rounded_square_solid(occ, X0, X1, half - wall, ri)
        gas_tags = g if isinstance(g, list) else [g]
    elif section == "sq_fused":
        for s in (-1, 1):
            for a, b in zip(CM.B_EDGES[:-1], CM.B_EDGES[1:]):
                x0, x1 = sorted((s * a, s * b))
                add("TUBE", ring(x0, x1))
        SQ_H, SQ_W, SQ_L = CM.SQ_H, CM.SQ_W, CM.SQ_L
        xs0, xs1 = -SQ_L / 2, SQ_L / 2
        outer = occ.addBox(xs0, -SQ_H, -SQ_H, SQ_L, 2 * SQ_H, 2 * SQ_H)
        inner = occ.addBox(xs0 + SQ_W, -(SQ_H - SQ_W), -(SQ_H - SQ_W), SQ_L - 2 * SQ_W, 2 * (SQ_H - SQ_W), 2 * (SQ_H - SQ_W))
        bore = occ.addCylinder(xs0 - 1, 0, 0, SQ_L + 2, 0, 0, RI)
        sq, _ = occ.cut([(3, outer)], [(3, inner), (3, bore)])
        out, _ = occ.fragment([(3, t) for d, t in sq], [(3, t) for t in slot_boxes(SQ_H, SQ_W)])
        add("TUBE", [t for d, t in out])
        g = [occ.addCylinder(X0, 0, 0, xs0 + SQ_W - X0, 0, 0, RI), occ.addCylinder(xs1 - SQ_W, 0, 0, X1 - xs1 + SQ_W, 0, 0, RI),
             occ.addBox(xs0 + SQ_W, -(SQ_H - SQ_W), -(SQ_H - SQ_W), SQ_L - 2 * SQ_W, 2 * (SQ_H - SQ_W), 2 * (SQ_H - SQ_W))]
        gas_tags = g
    else:
        raise SystemExit(f"unknown section {section}")
    # sled, carrier, coupon (c_mesh.py's); the runners stop 1.0 mm above the floor under them
    SLED_L, SLED_W, SLED_T = CM.SLED_L, CM.SLED_W, CM.SLED_T
    RUN_Y, RUN_W = CM.RUN_Y, CM.RUN_W
    CAR, SUB, POCKET, CAR_TOP = CM.CAR, CM.SUB, CM.POCKET, CM.CAR_TOP
    floor_round = -math.sqrt(RI ** 2 - (RUN_Y + RUN_W / 2) ** 2)
    floor = -(RECT["half"] - RECT["wall"]) if section in ("rect", "rrect") else floor_round
    z_run_bot = floor + CM.RUN_GAP
    zp1 = CAR_TOP - CAR[2]
    zp0 = zp1 - SLED_T
    add("SLED", occ.addBox(-SLED_L / 2, -SLED_W / 2, zp0, SLED_L, SLED_W, SLED_T))
    for sy in (1, -1):
        add("SLED", occ.addBox(-SLED_L / 2, sy * RUN_Y - RUN_W / 2, z_run_bot, SLED_L, RUN_W, zp0 - z_run_bot))
    car = occ.addBox(-CAR[0] / 2, -CAR[1] / 2, zp1, CAR[0], CAR[1], CAR[2])
    pk = occ.addBox(-SUB[0] / 2, -SUB[1] / 2, CAR_TOP - POCKET, SUB[0], SUB[1], POCKET + 1.0)
    carc, _ = occ.cut([(3, car)], [(3, pk)])
    add("CARRIER", [t for d, t in carc])
    add("COUPON", occ.addBox(-SUB[0] / 2, -SUB[1] / 2, CAR_TOP - POCKET, SUB[0], SUB[1], SUB[2]))
    occ.synchronize()
    solids = [(3, t) for n in ("TUBE", "SLED", "CARRIER", "COUPON") for t in parts[n]]
    if len(gas_tags) > 1:
        g0, _ = occ.fuse([(3, gas_tags[0])], [(3, t) for t in gas_tags[1:]])
    else:
        g0 = [(3, gas_tags[0])]
    g1, _ = occ.cut(g0, solids, removeObject=True, removeTool=False)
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


def _inside_ring(occ, t) -> bool:
    """Keep fragments of the round ring (drop the parts of the cutting boxes outside the glass): the fragment's
    center of mass lies between the bore and the outside."""
    gmsh.model.occ.synchronize()
    cx, cy, cz = gmsh.model.occ.getCenterOfMass(3, t)
    r = math.hypot(cy, cz)
    return RI - 1e-6 < r < RO + 1e-6


def _inside_dflat(t) -> bool:
    """Keep fragments of the dflat wall (drop the cutting boxes' parts outside the glass)."""
    gmsh.model.occ.synchronize()
    cx, cy, cz = gmsh.model.occ.getCenterOfMass(3, t)
    r = math.hypot(cy, cz)
    inner = (abs(cy) > DFLAT["y_in"] - 1e-6) or (r > RI - 1e-6)
    outer = (abs(cy) < DFLAT["y_out"] + 1e-6) and (r < RO + 1e-6)
    return inner and outer


def make(section: str, level: str):
    L = CM.LEVELS[level]
    name = f"{section}_{level}"
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.model.add(name)
    res = build(section)
    vol_part = {t: n for n, tags in res.items() for t in tags}
    regions: dict[str, list[int]] = {}
    for t, n in vol_part.items():
        regions.setdefault(CM.REGION_OF[n], []).append(t)
    faces: dict[int, list[str]] = {}
    for t, n in vol_part.items():
        for d, s in gmsh.model.getBoundary([(3, t)], oriented=False):
            faces.setdefault(s, []).append(n)
    patches: dict[str, list[int]] = {}
    bands = {}
    eps = 1e-3
    y_slot = {"round_slots": None, "dflat": DFLAT["y_out"], "rect": RECT["half"], "rrect": RRECT["half"],
              "sq_fused": CM.SQ_H, "round_noslot": None}[section]
    for s, ns in faces.items():
        if len(ns) > 1:
            continue
        part = ns[0]
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, s)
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
        # the slot: outside faces of the tube that lie within a slot's x and z extent on either side wall (one face
        # on a flat or round wall; a flat and a curved face on dflat, whose flat ends just above the slot's bottom)
        in_slot_xz = x0 > -SLOT_X / 2 - 0.05 and x1 < SLOT_X / 2 + 0.05 and \
            z0 > SLOT_ZC - SLOT_Z / 2 - 0.05 and z1 < SLOT_ZC + SLOT_Z / 2 + 0.05
        if section != "round_noslot" and in_slot_xz and min(abs(y0), abs(y1)) > 12.0:
            patches.setdefault("slot", []).append(s)
            continue
        nm = CM.band_name(xc) if abs(xc) > CM.HEAT_HALF else "flat_out"
        patches.setdefault(nm, []).append(s)
        if nm != "flat_out":
            bands[nm] = bands.get(nm, []) + [x0, x1]
    if section != "round_noslot" and len(patches.get("slot", [])) < 2:
        raise SystemExit(f"expected slot faces on both sides, got {len(patches.get('slot', []))}")
    for reg, tags in regions.items():
        gmsh.model.addPhysicalGroup(3, tags, name=reg)
    for p, ss in patches.items():
        gmsh.model.addPhysicalGroup(2, ss, name=p)
    band_x = {k: [min(v), max(v)] for k, v in bands.items()}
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

    CAR, CAR_TOP = CM.CAR, CM.CAR_TOP
    const(res["COUPON"], L["h_coupon"])
    const(res["CARRIER"], L["h_carrier"])
    const(res["SLED"], L["h_sled"])
    box(L["h_gas_near"], -CAR[0] / 2 - 6, CAR[0] / 2 + 6, -CAR[1] / 2 - 4, CAR[1] / 2 + 4, CAR_TOP - CAR[2] - 4,
        CM.Z_SUB_TOP + 6, 6.0)
    box(L["h_win"], -CM.SQ_L / 2 - 2, CM.SQ_L / 2 + 2, -26, 26, -26, 26, 4.0)          # the window region
    for sy in (1, -1):
        ya, yb = sorted((sy * 15.0, sy * 26.0))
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
    tets_per_region = {reg: int(sum(len(gmsh.model.mesh.getElements(3, t)[1][0]) for t in tags))
                       for reg, tags in regions.items()}
    ntags, _, _ = gmsh.model.mesh.getNodes()
    gmsh.finalize()
    h = hashlib.sha256((dst / "cell.msh").read_bytes()).hexdigest()[:12]
    info = dict(level=level, name=name, section=section, sizes_mm=L, seconds=round(t_mesh, 1), nodes=len(ntags),
                tets=n_tet, tets_per_region=tets_per_region, mesh_hash=h, regions=sorted(regions),
                patches=sorted(patches), band_x_mm=band_x, gmsh=gmsh.__version__,
                geometry=dict(section=section, tube_od=2 * RO, tube_id=2 * RI, dflat=DFLAT, rect=RECT, rrect=RRECT,
                              square_fused=dict(outer=2 * CM.SQ_H, wall=CM.SQ_W, length=CM.SQ_L),
                              slot=[SLOT_X, SLOT_Z, SLOT_ZC], coupon_top_z=CM.Z_SUB_TOP, domain_x=[X0, X1],
                              half_model=False))
    (dst / "info.json").write_text(json.dumps(info, indent=1) + "\n")
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--section", required=True, choices=SECTIONS)
    ap.add_argument("--level", default="coarse", choices=list(CM.LEVELS))
    a = ap.parse_args()
    info = make(a.section, a.level)
    print(json.dumps({k: info[k] for k in ("name", "nodes", "tets", "seconds", "tets_per_region", "patches")}))
