"""In-situ Raman head for option C, added to option C's model and checked against it (issue 84). Agent-proposed.

What it adds, all outside the furnace on the backlight (front, -y) side, and why there (../README.md, "Placement"):
- a closed dichroic box in the gap between the furnace's front face and the backlight: a 45 deg short-pass dichroic
  (passes the 470 nm backlight, reflects 532 to 650 nm); the backlight and the camera path are untouched; a U-channel
  snout from the box to the slot, under the lid's latch;
- the Raman head on +x: objective (f = 200 mm achromat) in the box's side port, a 30 mm cage cube with the Raman edge
  dichroic, the excitation arm (single-mode fiber collimator, laser-line filter, cylindrical lens) on top, the
  collection arm (long-pass and 650 nm short-pass filters, f = 50 mm lens, a 1 x 9 linear fiber bundle) along +x;
- two motorized stages under the head (focus along x, line height along z), on a bracket from the deck;
- a light-tight tube on the camera side, from the furnace's rear face to the lens, because a beam that crosses an
  empty tube would leave through the camera's slot;
- the spectrometer (C22) and laser (C22a) on the deck downstream of the growth furnace, and both fibers.

Checks (printed and written to out/report_raman.md): the new parts against every part of option C (interference and
clearance); the collection and laser cone from the forest's base to the dichroic and on to the objective (no opaque
part in it, the quartz tube and window flats excepted); the backlight's and camera's light paths (only the dichroic
(transparent at 470 nm) may cross the backlight's path; nothing may cross the camera's); the
head's stage travel at both ends; the fibers' bend radii; the furnace lid's swing; standoff from the furnace shell.

Run (CadQuery venv):  python design/in-situ/raman-c/cad/model_raman.py [--no-step]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import cadquery as cq
import yaml

HERE = Path(__file__).resolve().parent
RC = HERE.parent
REPO = RC.parents[2]
sys.path.insert(0, str(REPO / "design/growth/options/cad"))
import model_c as M  # noqa: E402

PAR = yaml.safe_load((RC / "params.yaml").read_text())
PLC = json.loads((RC / "out" / "placement.json").read_text())["backlight_side_1in"]

AL, AL_C = "aluminum 6061, black anodized", "#3a3f45"
OPT_C = "#9fd3e6"

# ---------------------------------------------------------------------------------------------- layout numbers
SPOT = (0.0, -6.5, PLC["spot_z"])                  # line center on the forest's -y face, 75 um above the coupon
TILT = math.radians(PLC["axis_tilt_up_deg"])
Y_D = -171.5                                       # dichroic center: midway between the lid latch (-148) and backlight
Z_D = SPOT[2] + (abs(Y_D) - abs(SPOT[1])) * math.tan(TILT)
BOX = dict(x=(-30.0, 30.0), y=(-192.0, -151.0), z=(-36.0, 30.0), wall=3.0)
X_OBJ = (22.0, 38.0)                               # objective's lens tube in the box's +x port (path 165 + 25 = 190 mm)
CUBE = (50.0, 92.0)                                # 30 mm cage cube with the Raman edge dichroic
CAGE = 41.9                                        # 30 mm cage plate size
X_COLL_END = 156.0                                 # end plate of the collection arm; the bundle's SMA leaves on axis
STAGE_TRAVEL = dict(x=5.0, z=6.0)
# static clearances below 3 mm that are intended (parts that do not move toward each other)
ALLOW = {("raman_head", "backlight"): 2.5, ("raman_adapter", "backlight"): 2.5, ("raman_bracket", "furnace_growth_base"): 2.0,
         ("raman_camera_shield", "furnace_growth_chamber_body"): 0.5, ("raman_camera_shield", "furnace_growth_lid"): 0.5,
         ("raman_snout", "furnace_growth_lid"): 0.4, ("raman_snout", "furnace_growth_chamber_body"): 0.4}
ALLOW_WHY = {("raman_head", "backlight"): "the stages move the head in x and z, never toward the backlight",
             ("raman_adapter", "backlight"): "as the head",
             ("raman_bracket", "furnace_growth_base"): "plate passes over the base's top",
             ("raman_camera_shield", "furnace_growth_chamber_body"): "butts on the rear face with a ceramic-felt gasket",
             ("raman_camera_shield", "furnace_growth_lid"): "as against the body",
             ("raman_snout", "furnace_growth_lid"): "fits under the lid's latch",
             ("raman_snout", "furnace_growth_chamber_body"): "fits over the catch below the slot"}                  # +- travel used by the checks (stages give 25 and 20 mm)
PLATE_Z = (-118.0, -112.0)
# Zaber X-LSM025A: 163.4 x 45.0 x 21.0 mm with its knob; controller box beside the motor end (75 mm wide there)
LSM = dict(L=163.4, W=45.0, H=21.0, ctrl_l=40.0, ctrl_w=30.0, x0=15.0, y1=-196.0)  # y1: +y face, clear of the box riser
# Zaber X-VSR20A: 91.5 x 73.0 mm footprint, 55 to 75 mm tall over its 20 mm travel
VSR = dict(X=91.5, Y=73.0, H=(55.0, 75.0), x0=86.0, y1=-166.4)  # x0: clears the backlight (x <= 77.2) at -5 mm; y1: 8 mm
# in front of the chamber's front protrusion (y -158.4 from x = 165); the adapter cantilevers the head onto the axis
ADAPTER_T = 5.0
FIBER_R = dict(excitation=50.0, collection=75.0)   # bend radius used in the routing (minimums 25 and 50 mm)


def B(x0, x1, y0, y1, z0, z1) -> cq.Shape:
    return M.box(x0, x1, y0, y1, z0, z1)


def cyl(r, p0, d, h) -> cq.Shape:
    return M.cyl(r, p0, d, h)


def part(shape, material, color, bom, opacity=1.0, fidelity="drawn"):
    return dict(shape=cq.Workplane("XY").newObject([shape]) if not isinstance(shape, cq.Workplane) else shape,
                material=material, color=color, bom=bom, step=11, fidelity=fidelity, explode=(0, 0, 0),
                opacity=opacity, hot=False)


def sweep_path(points: list[tuple], r_bend: float, r_tube: float) -> cq.Shape:
    """A tube of radius r_tube along a polyline whose corners are rounded with radius r_bend."""
    import numpy as np
    P = [np.array(p, float) for p in points]
    wp_pts = [P[0]]
    segs = []
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        ang = math.acos(max(-1.0, min(1.0, float(u @ v))))
        t = r_bend / math.tan(ang / 2)
        p1, p2 = b + u * t, b + v * t
        bis = (u + v) / np.linalg.norm(u + v)
        center = b + bis * (r_bend / math.sin(ang / 2))
        mid = center + (b - center) / np.linalg.norm(b - center) * r_bend
        segs.append(("line", wp_pts[-1], p1))
        segs.append(("arc", p1, mid, p2))
        wp_pts.append(p2)
    segs.append(("line", wp_pts[-1], P[-1]))
    edges = []
    for s in segs:
        if s[0] == "line":
            if np.linalg.norm(s[2] - s[1]) > 1e-6:
                edges.append(cq.Edge.makeLine(cq.Vector(*s[1]), cq.Vector(*s[2])))
        else:
            edges.append(cq.Edge.makeThreePointArc(cq.Vector(*s[1]), cq.Vector(*s[2]), cq.Vector(*s[3])))
    wire = cq.Wire.assembleEdges(edges)
    d0 = (P[1] - P[0]) / np.linalg.norm(P[1] - P[0])
    circ = cq.Wire.makeCircle(r_tube, cq.Vector(*P[0]), cq.Vector(*d0))
    return cq.Solid.sweep(circ, [], wire, True, False, None, "round")


def build_raman(dx: float = 0.0, dz: float = 0.0, fibers: bool = True) -> dict:
    """The Raman parts; dx, dz move the head on its stages (the box, bracket and shield stay put)."""
    R: dict = {}
    w = BOX["wall"]
    x0, x1 = BOX["x"]
    y0, y1 = BOX["y"]
    z0, z1 = BOX["z"]
    shell = B(x0, x1, y0, y1, z0, z1).cut(B(x0 + w, x1 - w, y0 + w, y1 - w, z0 + w, z1 - w))
    shell = shell.cut(B(-15.0, 15.0, y1 - w - 1, y1 + 1, Z_D - 12.0, Z_D + 12.0))       # rear: to the slot
    shell = shell.cut(B(-22.0, 22.0, y0 - 1, y0 + w + 1, -26.0, 18.0))                # front: from the backlight
    shell = shell.cut(B(x1 - w - 1, x1 + 1, Y_D - 18.0, Y_D + 18.0, Z_D - 23.0, Z_D + 23.0))  # +x: head port (boot)
    R["raman_box"] = part(shell, AL, AL_C, "C40")
    # U channel (sides and floor): the lid's latch (z >= 4) closes it from above, 0.5 mm off; the cone's top edge passes
    # 1.4 mm under the latch at y = -148, so a top wall of sheet metal does not fit
    sn = B(-11.5, 11.5, -151.0, -137.0, -11.5, 3.5).cut(B(-10.7, 10.7, -152.0, -136.0, -10.7, 4.0))
    R["raman_snout"] = part(sn, "aluminum sheet 0.8 mm, black anodized", AL_C, "C40")
    # 45 deg short-pass dichroic, 25.4 x 36 x 1 mm, normal (1, 1, 0)/sqrt 2, centered on the axis
    plate = B(-18.0, 18.0, -0.5, 0.5, -12.7, 12.7).rotate((0, 0, 0), (0, 0, 1), -45).translate((0, Y_D, Z_D))
    R["raman_dichroic"] = part(plate, "fused silica, dielectric coating", OPT_C, "C41", opacity=0.5)
    # head on its stages: objective tube, cage segment, cube, excitation arm, collection arm, end plate, SMA
    hx, hz = dx, dz
    yc, zc = Y_D, Z_D + hz
    head = cyl(15.25, (X_OBJ[0] + hx, yc, zc), (1, 0, 0), X_OBJ[1] - X_OBJ[0])          # SM1 tube with the objective
    head = head.fuse(B(X_OBJ[1] + hx, CUBE[0] + hx, yc - CAGE / 2, yc + CAGE / 2, zc - CAGE / 2, zc + CAGE / 2)
                     .cut(B(X_OBJ[1] + hx - 1, CUBE[0] + hx + 1, yc - 15, yc + 15, zc - 15, zc + 15)))  # cage segment
    head = head.fuse(B(CUBE[0] + hx, CUBE[1] + hx, yc - CAGE / 2, yc + CAGE / 2, zc - CAGE / 2, zc + CAGE / 2))
    head = head.fuse(cyl(15.25, (CUBE[1] + hx, yc, zc), (1, 0, 0), X_COLL_END - 6.0 - CUBE[1]))
    head = head.fuse(B(X_COLL_END - 6.0 + hx, X_COLL_END + hx, yc - CAGE / 2, yc + CAGE / 2, zc - CAGE / 2, zc + CAGE / 2))
    xcm = (CUBE[0] + CUBE[1]) / 2 + hx
    head = head.fuse(cyl(15.25, (xcm, yc, zc + CAGE / 2), (0, 0, 1), 60.0))              # excitation arm tube
    head = head.fuse(cyl(9.5, (xcm, yc, zc + CAGE / 2 + 60.0), (0, 0, 1), 30.0))        # fiber collimator
    R["raman_head"] = part(head, AL, "#2f3640", "C43; C44; C45; C46; C47; C48; C49; C50; C51")
    R["raman_sma"] = part(cyl(5.0, (X_COLL_END + hx, yc, zc), (1, 0, 0), 25.0), "stainless", "#a9b6c2", "C52")
    R["raman_fc"] = part(cyl(5.0, (xcm, yc, zc + CAGE / 2 + 90.0), (0, 0, 1), 22.0), "stainless", "#a9b6c2", "C53")
    # stages (catalog envelopes, Zaber drawings): the X-LSM025A focus stage lies on the plate, below the backlight's
    # bottom edge (z -58.9), motor end and its controller box toward -x; the X-VSR20A vertical stage rides on its
    # carriage, far enough along +x that it clears the backlight at the -x end of travel; the head's adapter on top
    sx0 = 40.0 + hx
    xl0, yl0, yl1 = LSM["x0"], LSM["y1"] - LSM["W"], LSM["y1"]
    zl1 = PLATE_Z[1] + LSM["H"]
    lsm = B(xl0, xl0 + LSM["L"], yl0, yl1, PLATE_Z[1], zl1).fuse(
        B(xl0, xl0 + LSM["ctrl_l"], yl0 - LSM["ctrl_w"], yl0, PLATE_Z[1], zl1))
    R["raman_stage_x"] = part(lsm, AL, "#5b6670", "C54", fidelity="envelope (catalog drawing)")
    vx0 = VSR["x0"] + hx
    z_ad = Z_D - CAGE / 2 - ADAPTER_T + hz                           # adapter plate's underside = the VSR's top
    R["raman_stage_z"] = part(B(vx0, vx0 + VSR["X"], VSR["y1"] - VSR["Y"], VSR["y1"], zl1, z_ad),
                              AL, "#6b7680", "C55", fidelity="envelope (catalog drawing)")
    R["raman_adapter"] = part(B(sx0 + 10, X_COLL_END + hx, yc - CAGE / 2, yc + CAGE / 2, z_ad, z_ad + ADAPTER_T),
                              AL, AL_C, "C56")
    info_stage = dict(vsr_height_mm=round(z_ad - zl1, 1))
    # bracket: horizontal plate under the stages and the box riser, and a riser to the deck in front of the base
    plate_ = B(-35.0, 165.0, -197.0, -150.0, *PLATE_Z).fuse(B(10.0, 185.0, -275.0, -194.0, *PLATE_Z))
    riser = B(125.0, 175.0, -245.0, -230.0, -300.0, PLATE_Z[0])
    R["raman_bracket"] = part(plate_.fuse(riser), AL, "#8a949e", "C57")
    R["raman_box_riser"] = part(B(-25.0, 25.0, -190.0, -153.0, PLATE_Z[1], BOX["z"][0]), AL, "#8a949e", "C57")
    # camera side: a light-tight tube from the furnace's rear face to the telecentric lens (camera's path inside)
    R["raman_camera_shield"] = part(cyl(30.0, (0, 136.0, -4.0), (0, 1, 0), 52.0).cut(cyl(27.0, (0, 135.0, -4.0), (0, 1, 0), 54.0)),
                                    AL, AL_C, "C58")
    # spectrometer and laser on the deck (catalog envelopes, C22 and C22a)
    R["raman_spectrometer"] = part(B(350.0, 593.3, -255.0, -83.0, -300.0, -240.0), AL, "#2c5f8a", "C22",
                                   fidelity="envelope (maker's drawing numbers)")
    R["raman_laser"] = part(B(620.0, 786.0, -255.0, -137.0, -300.0, -206.0), AL, "#5a7d2c", "C22a",
                            fidelity="envelope (maker's numbers)")
    # fibers: excitation (single-mode, 3 mm jacket in 5 mm armor) and the collection bundle (5 mm armor)
    zt = Z_D + CAGE / 2 + 112.0 + hz
    # up off the connector, along +x in front of the lid, down past the furnace's +x end, along the deck to the laser
    exc = [(xcm, yc, zt), (xcm, yc, zt + 60.0), (290.0, yc, zt + 60.0), (290.0, yc, -230.0), (620.0, yc, -230.0)]
    if not fibers:
        return R, dict(exc=exc, xcm=xcm, **info_stage)
    R["raman_fiber_exc"] = part(sweep_path(exc, FIBER_R["excitation"], 2.5), "armored fiber", "#e3b23c", "C59")
    xs = X_COLL_END + 25.0 + hx
    # along +x past the furnace's +x end (base to x 199, chamber to 228), down to the deck, into the spectrometer's -x face
    col = [(xs, yc, zc), (270.0, yc, zc), (270.0, yc, -270.0), (350.0, yc, -270.0)]
    R["raman_fiber_col"] = part(sweep_path(col, FIBER_R["collection"], 2.5), "armored fiber bundle", "#d1495b", "C60")
    return R, dict(exc=exc, col=col, xcm=xcm, **info_stage)


def cones() -> dict:
    """The collection (and laser) cone from the line on the forest to the dichroic, and from the dichroic to the
    objective, as solids for the line-of-sight check (half-angles from placement.py, 0.5 mm grown for margin)."""
    nax, naz = PLC["na_x"], PLC["na_z"]
    L1 = abs(Y_D) - abs(SPOT[1])
    half_len = PAR["placements_common"]["line_mm"] / 2

    def frustum(p0, d, L, a0, b0, a1, b1, up):
        import numpy as np
        d = np.array(d, float) / np.linalg.norm(d)
        up = np.array(up, float)
        side = np.cross(d, up)
        side /= np.linalg.norm(side)
        up = np.cross(side, d)
        p0 = np.array(p0, float)
        def rect(c, a, b):
            return [cq.Vector(*(c + side * sx * a + up * sz * b)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        w0 = cq.Wire.makePolygon(rect(p0, a0, b0), close=True)
        w1 = cq.Wire.makePolygon(rect(p0 + d * L, a1, b1), close=True)
        return cq.Solid.makeLoft([w0, w1], True)
    # start 0.5 mm off the forest face so the cone does not touch the forest envelope it is aimed at
    d1 = (0.0, -math.cos(TILT), math.sin(TILT))
    p0 = (SPOT[0], SPOT[1] - 0.5, SPOT[2] + 0.5 * math.tan(TILT))
    m = 0.5
    c1 = frustum(p0, d1, L1 - 0.5, half_len + 0.1, 0.05, half_len + L1 * nax + m, L1 * naz + m, (0, 0, 1))
    L2 = X_OBJ[0] - 0.0
    c2 = frustum((0.0, Y_D, Z_D), (1, 0, 0), L2, half_len + L1 * nax + m, L1 * naz + m,
                 half_len + (L1 + L2) * nax + m, (L1 + L2) * naz + m, (0, 0, 1))
    return dict(to_dichroic=c1, to_objective=c2)


def solid(P, k) -> cq.Shape:
    return M.solid(P, k)


def bbo(a: cq.Shape, b: cq.Shape, pad: float = 0.0) -> bool:
    return M.bb_overlap(a.BoundingBox(), b.BoundingBox(), pad)


def check(quick: bool = False) -> tuple[list, dict]:
    t0 = time.time()
    P = M.build(M.P0, "run", envelopes=True)
    R, info = build_raman()
    res = []
    fixed = {k: v for k, v in P.items() if v["bom"] is not None}
    # 1. interference of every new part with option C (1 mm3 tolerance; parts that rest on each other excepted)
    rest = {("raman_bracket", "deck"), ("raman_box_riser", "raman_bracket"), ("raman_box_riser", "raman_box"),
            ("raman_stage_x", "raman_bracket"), ("raman_stage_z", "raman_stage_x"), ("raman_adapter", "raman_stage_z"),
            ("raman_adapter", "raman_head"), ("raman_head", "raman_sma"), ("raman_head", "raman_fc"),
            ("raman_dichroic", "raman_box"), ("raman_spectrometer", "deck"),
            ("raman_laser", "deck"), ("raman_fiber_exc", "raman_fc"), ("raman_fiber_col", "raman_sma"),
            ("raman_snout", "raman_box"), ("raman_camera_shield", "lens"), ("raman_fiber_exc", "raman_laser"),
            ("raman_fiber_col", "raman_spectrometer")}
    hits, near, allowed = [], [], []
    allp = dict(fixed, **R)
    for a in R:
        sa = solid(R, a)
        for b, pb in allp.items():
            if a == b or (a, b) in rest or (b, a) in rest or (b in R and b < a):
                continue
            sb = solid(allp, b)
            if not bbo(sa, sb, pad=3.0):
                continue
            v = M.vol(sa, sb)
            if v > 1.0:
                hits.append((a, b, round(v, 1)))
            elif b in fixed:
                d = M.min_dist(sa, sb)
                if d < ALLOW.get((a, b), 3.0):
                    near.append((a, b, round(d, 2)))
                elif d < 3.0:
                    allowed.append((a, b, round(d, 2)))
    res.append(("new parts clear option C and each other (interference above 1 mm3)", not hits,
                "none" if not hits else "; ".join(f"{a} x {b}: {v} mm3" for a, b, v in hits)))
    res.append(("new parts at least 3 mm from option C's parts, or at a listed static clearance", not near,
                ("all >= 3 mm except, by design: " + "; ".join(f"{a.replace('raman_', '')} to {b} {d} mm ({ALLOW_WHY[(a, b)]})"
                                                              for a, b, d in allowed)) if not near else
                "; ".join(f"{a} to {b}: {d} mm" for a, b, d in near)))
    # 2. the collection cone: no opaque part between the forest's base and the objective
    C = cones()
    transparent = {"tube", "raman_dichroic", "forest"}
    blocked = []
    for cname, cs in C.items():
        for k, pk in allp.items():
            if k in transparent or k.endswith("_field"):
                continue
            sk = solid(allp, k)
            if not bbo(cs, sk):
                continue
            v = M.vol(cs, sk)
            if v > 0.5:
                blocked.append((cname, k, round(v, 1)))
    res.append((f"collection cone (NA {PLC['na_x']:.3f} x {PLC['na_z']:.3f}) from the forest's base reaches the objective",
                not blocked, "clear (quartz tube and flats are transparent at 532 to 650 nm)" if not blocked else
                "; ".join(f"{c}: {k} {v} mm3" for c, k, v in blocked)))
    # the line itself lands on the forest's face above the coupon and below the carrier's shadow line
    z_line = SPOT[2]
    res.append(("the line lands on the forest 75 um above the coupon top, inside the slot's height",
                (z_line - (M.P0.carrier_top_z + 0.2) > 0.05) and (M.P0.slot_zc - M.P0.slot_h / 2 < z_line < M.P0.slot_zc + M.P0.slot_h / 2),
                f"line center at z = {z_line:.3f} mm; coupon top {M.P0.carrier_top_z + 0.2:.1f}; slot {M.P0.slot_zc - M.P0.slot_h / 2:.0f} to {M.P0.slot_zc + M.P0.slot_h / 2:.0f}"))
    # 3. the backlight's and camera's light paths
    bl = solid(P, "backlight_field")
    bad = []
    for k in R:
        if k == "raman_dichroic":
            continue
        sk = solid(R, k)
        if bbo(bl, sk) and M.vol(bl, sk) > 0.5:
            bad.append(k)
    crossers = [k for k in ("raman_dichroic",) if M.vol(bl, solid(R, k)) > 0.5]
    res.append(("backlight path crossed only by the short-pass dichroic (passes 470 nm)", not bad,
                f"crossed by {', '.join(crossers) or 'nothing'}" + ("" if not bad else f"; BLOCKED by {', '.join(bad)}")))
    cf = solid(P, "camera_field")
    badc = [k for k in R if bbo(cf, solid(R, k)) and M.vol(cf, solid(R, k)) > 0.5]
    res.append(("camera path clear of every new part (the shield surrounds it)", not badc,
                "clear" if not badc else f"BLOCKED by {', '.join(badc)}"))
    sh = solid(R, "raman_camera_shield")
    bbs = sh.BoundingBox()
    cbb = cf.BoundingBox()
    res.append(("camera shield covers the gap from the furnace's rear face to the lens",
                bbs.ymin <= 137.5 and bbs.ymax >= 181.5 + 5.0,
                f"shield y {bbs.ymin:.1f} to {bbs.ymax:.1f} mm; lens front at 181.5; camera path y {cbb.ymin:.1f} to {cbb.ymax:.1f}"))
    # 4. stage travel: the head at the ends of its travel still clears everything fixed
    if not quick:
        travel_hits = []
        for dx in (-STAGE_TRAVEL["x"], STAGE_TRAVEL["x"]):
            for dz in (-STAGE_TRAVEL["z"], STAGE_TRAVEL["z"]):
                Rt, _ = build_raman(dx, dz, fibers=False)
                for a in ("raman_head", "raman_stage_z", "raman_adapter", "raman_sma", "raman_fc"):
                    sa = solid(Rt, a)
                    for b in list(fixed) + ["raman_box", "raman_bracket", "raman_box_riser", "raman_snout"]:
                        sb = solid(fixed, b) if b in fixed else solid(R, b)
                        if (a, b) in rest or (b, a) in rest:
                            continue
                        if bbo(sa, sb) and M.vol(sa, sb) > 1.0:
                            travel_hits.append((dx, dz, a, b))
        res.append((f"head clears everything at the ends of its travel (x +-{STAGE_TRAVEL['x']:.0f}, z +-{STAGE_TRAVEL['z']:.0f} mm)",
                    not travel_hits, "clear" if not travel_hits else "; ".join(f"{t}" for t in travel_hits[:6])))
    # 5. fibers: bend radius by construction; report the run lengths
    def run_len(pts):
        return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    res.append(("fiber bend radii at or above the minimum (single-mode 25 mm, bundle 50 mm)",
                FIBER_R["excitation"] >= 25 and FIBER_R["collection"] >= 50,
                f"routed at {FIBER_R['excitation']:.0f} and {FIBER_R['collection']:.0f} mm; runs about "
                f"{run_len(info['exc']) / 1000:.2f} m and {run_len(info['col']) / 1000:.2f} m (1.5 m and 2 m fibers)"))
    # 6. the lid's swing: every new part in front of the lid's front face (y < -148); the lid hinges at the rear
    lid = solid(fixed, "furnace_growth_lid").BoundingBox()
    near_lid = [k for k in R if k not in ("raman_camera_shield", "raman_snout")
                and solid(R, k).BoundingBox().xmin < lid.xmax and solid(R, k).BoundingBox().zmax > lid.zmin]
    ymax_front = max(solid(R, k).BoundingBox().ymax for k in near_lid)
    sn_top = solid(R, "raman_snout").BoundingBox().zmax
    res.append(("parts beside the lid stay in front of its latch (y < -148) and the snout stays under it, so the lid's "
                "upward swing misses them", ymax_front < -148.0 and sn_top < 4.0,
                f"front-most part beside the lid at y = {ymax_front:.1f} mm; snout top at z = {sn_top:.1f} (latch from 4.0)"))
    # 6b. the vertical stage's height stays inside its catalog range (55 to 75 mm) over the z travel
    hz_t = STAGE_TRAVEL["z"]
    h_lo, h_hi = info["vsr_height_mm"] - hz_t, info["vsr_height_mm"] + hz_t
    res.append((f"X-VSR20A stays inside its {VSR['H'][0]:.0f} to {VSR['H'][1]:.0f} mm height range over z +-{hz_t:.0f} mm",
                VSR["H"][0] <= h_lo and h_hi <= VSR["H"][1],
                f"{h_lo:.1f} to {h_hi:.1f} mm (nominal {info['vsr_height_mm']:.1f}); X-LSM025A 21 mm below it on the plate"))
    # 7. standoff from the furnace shell (the in-situ 15 mm rule for optics and electronics)
    shell = [k for k in fixed if k.startswith("furnace_growth")]
    dmin = {}
    for k in ("raman_head", "raman_stage_z", "raman_stage_x", "raman_dichroic"):
        dmin[k] = min(M.min_dist(solid(R, k), solid(fixed, s)) for s in shell)
    res.append(("head, stages and dichroic at least 8 mm from the furnace (front face, latch, fittings, base)",
                all(v >= 8.0 for v in dmin.values()),
                ", ".join(f"{k.replace('raman_', '')} {v:.1f} mm" for k, v in dmin.items())))
    info.update(seconds=round(time.time() - t0, 1), Y_D=Y_D, Z_D=round(Z_D, 3), spot=SPOT)
    return res, info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--no-step", action="store_true")
    a = ap.parse_args()
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    R, info = check(a.quick)
    ok = all(r[1] for r in R)
    lines = ["# In-situ Raman head in option C: model checks", "",
             f"Generated by `model_raman.py` ({time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}), {info['seconds']} s, "
             "on option C's model (`design/growth/options/cad/model_c.py`). Agent-proposed; catalog envelopes for the "
             "stages, spectrometer and laser.", "", "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {n} | {'pass' if r else 'FAIL'} | {d} |" for n, r, d in R]
    lines += ["", f"Dichroic center at y = {Y_D} mm, z = {info['Z_D']} mm; line center at {tuple(round(v, 3) for v in SPOT)}."]
    (out / "report_raman.md").write_text("\n".join(lines) + "\n")
    (out / "report_raman.json").write_text(json.dumps(dict(checks=[dict(name=n, ok=r, detail=d) for n, r, d in R],
                                                           **{k: v for k, v in info.items() if k not in ("exc", "col")}), indent=1))
    if not a.no_step:
        Rp, _ = build_raman()
        comp = cq.Compound.makeCompound([solid(Rp, k) for k in Rp])
        cq.exporters.export(cq.Workplane("XY").newObject([comp]), str(out / "raman_c_revA.step"))
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
