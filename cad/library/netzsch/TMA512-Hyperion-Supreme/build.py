#!/usr/bin/env python3
"""NETZSCH TMA 512 Hyperion Supreme (BOM M92): parametric reconstruction from NETZSCH's renders and video.

    python build.py                 # build, run the checks, print the datums
    python build.py --step out/     # also export STEP files (closed and furnace-raised states)

Every number comes from geom.P: NETZSCH's published 600 x 600 x 650 mm (W x D x H) sets the scale, and
fit/fit.py fitted the rest to landmarks in NETZSCH's renders (brochure) and video (cameras solved per
view; part.yaml lists the views, the reprojection errors and the uncertainty of each dimension).
NETZSCH publishes no CAD, so build("vendor") raises and build("auto") returns this reconstruction.

Frame: x to the right seen from the front, y from the front panels toward the back, z up from the bench;
origin on the bench at the body's left-right center, in the plane of the white front panels.
Configuration modeled: Supreme with the double hoist, the SiC furnace over the sample and the steel
furnace parked (S1 p.1), the H2Secure option's gas column at the left rear (S1 p.9; optional).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent


def _load_geom():
    """geom.py under a unique module name, so this part can load next to others that also have a geom.py."""
    import importlib.util
    name = "netzsch_tma512_geom"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE / "geom.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


geom = _load_geom()
P = geom.P

# colors (r, g, b) for renders
WHITE = (0.93, 0.93, 0.92)
GRAYP = (0.80, 0.81, 0.82)      # side panels (slightly darker than the front in every source)
CHARCOAL = (0.20, 0.21, 0.23)
DARK = (0.10, 0.11, 0.12)
STEEL = (0.74, 0.75, 0.77)
GLASS = (0.08, 0.12, 0.16)
TEAL = (0.20, 0.85, 0.80)
GUARD = (0.10, 0.45, 0.42)
GRAYTUBE = (0.62, 0.63, 0.64)
QUARTZ = (0.85, 0.90, 0.92)
SAMPLEG = (0.20, 0.62, 0.55)   # green sample container in the holder (S5 7:50)


class Part:
    def __init__(self, shape: cq.Shape, color, name: str):
        self.shape, self.color, self.name = shape, color, name


def _wp(shape: cq.Shape) -> cq.Workplane:
    return cq.Workplane("XY").add(shape)


def box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_z(d, z0, z1, x=0.0, y=0.0) -> cq.Workplane:
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def cyl_x(d, x0, x1, y, z) -> cq.Workplane:
    return cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0).translate((x0, y, z))


def cyl_y(d, y0, y1, x, z) -> cq.Workplane:
    return cq.Workplane("XZ").circle(d / 2).extrude(-(y1 - y0)).translate((x, y0, z))


# ------------------------------------------------------------------------------------------- body
def body_parts(p: P) -> dict:
    W2 = p.W / 2
    parts = {}
    # white body: rounded vertical edges; three front panels with joints; side panels gray
    shell = box(-W2, W2, 0, p.D, p.z_plinth_top, p.Hb).edges("|Z").fillet(p.corner_r)
    # top cover: the stainless deck plate sits in a 2 mm recess
    shell = shell.cut(box(p.dp_x0, p.dp_x1, p.dp_y0, p.dp_y1, p.Hb - 2.0, p.Hb + 1))
    # front panel joints (1.2 mm wide, 1 mm deep)
    for z in p.seam_z:
        shell = shell.cut(box(-W2 + p.corner_r, W2 - p.corner_r, -0.1, 1.0, z - 0.6, z + 0.6))
    # side panel joint near the front of the left and right sides (S5 13:43.6, 13:45)
    for sx in (-1, 1):
        x = sx * W2
        shell = shell.cut(box(x - 1.0, x + 1.0, 118.0, 119.2, p.z_plinth_top + 4, p.Hb - 4) if sx < 0
                          else box(x - 1.0, x + 1.0, 118.0, 119.2, p.z_plinth_top + 4, p.Hb - 4))
    # recess the light bar into the front top edge, and the pocket the bezel sits in
    shell = shell.cut(box(-W2 + p.corner_r, W2 - p.corner_r, -0.1, 3.0, p.Hb - p.bar_h, p.Hb + 0.1))
    pts = [(-p.bz_w_bot / 2, p.bz_z_bot), (p.bz_w_bot / 2, p.bz_z_bot), (p.bz_w_top / 2, p.bz_z_top + 5),
           (-p.bz_w_top / 2, p.bz_z_top + 5)]
    shell = shell.cut(cq.Workplane("XZ").polyline(pts).close().extrude(-31.0).translate((0, -1.0, 0)))
    parts["body"] = Part(shell.val(), WHITE, "body")
    parts["deck_plate"] = Part(box(p.dp_x0 + 0.5, p.dp_x1 - 0.5, p.dp_y0 + 0.5, p.dp_y1 - 0.5,
                                   p.Hb - 2.0, p.Hb - 0.2).edges("|Z").fillet(4.0).val(), STEEL, "deck_plate")
    # LED light bar (status), left and right of the bezel
    xb = p.bz_w_top / 2
    for nm, (x0, x1) in (("bar_L", (-W2 + p.corner_r + 2, -xb)), ("bar_R", (xb, W2 - p.corner_r - 2))):
        parts[nm] = Part(box(x0, x1, 0.5, 3.0, p.Hb - p.bar_h + 0.4, p.Hb - 0.4).val(), TEAL, nm)
    # plinth (dark band), set back, with a chamfered lower front edge (S5 13:43.6)
    pl = box(-W2 + p.plinth_inset, W2 - p.plinth_inset, p.plinth_inset, p.D - p.plinth_inset,
             p.h_foot, p.z_plinth_top + 0.01)
    pl = pl.edges("|Z").fillet(p.corner_r).faces("<Z").edges("<Y").chamfer(14.0, 8.0)
    parts["plinth"] = Part(pl.val(), CHARCOAL, "plinth")
    # leveling feet
    for nm, (x, y) in {
        "foot_FL": (-W2 + p.foot_dx, p.foot_dy), "foot_FR": (W2 - p.foot_dx, p.foot_dy),
        "foot_BL": (-W2 + p.foot_dx, p.D - p.foot_dy), "foot_BR": (W2 - p.foot_dx, p.D - p.foot_dy),
    }.items():
        f = cyl_z(p.foot_d, 0, 7, x, y).union(cyl_z(14, 7, p.h_foot + 0.5, x, y))
        parts[nm] = Part(f.val(), STEEL, nm)
    # vacuum port on the left side: KF flange with clamp (S5 13:43.6, S6 1:50.5)
    x = -W2
    kf = cyl_x(p.kf_d, x - 16, x, p.kf_y, p.kf_z).union(cyl_x(26, x - 30, x - 16, p.kf_y, p.kf_z))
    kf = kf.union(box(x - 22, x - 10, p.kf_y - 4, p.kf_y + 4, p.kf_z + p.kf_d / 2 - 2, p.kf_z + p.kf_d / 2 + 10))
    parts["kf_port"] = Part(kf.val(), STEEL, "kf_port")
    # two round buttons on the left side near the front corner (S5 13:43.6; function not stated)
    for i, z in enumerate((150.0, 112.0)):
        parts[f"side_button_{i}"] = Part(cyl_x(16, x - 4, x, 26.0, z).val(), STEEL, f"side_button_{i}")
    return parts


def bezel_parts(p: P) -> dict:
    parts = {}
    yb = -p.bz_prot
    depth = p.bz_prot + 30.0
    wt, wb = p.bz_w_top, p.bz_w_bot
    pts = [(-wb / 2, p.bz_z_bot), (wb / 2, p.bz_z_bot), (wt / 2, p.bz_z_top), (-wt / 2, p.bz_z_top)]
    bz = (cq.Workplane("XZ").polyline(pts).close().extrude(-depth).translate((0, yb, 0)))
    bz = bz.edges("|Y and <Z").fillet(p.bz_r)
    # the top of the bezel slopes back into the top cover (the light bar steps up around it)
    cutter = (cq.Workplane("YZ").polyline([(yb - 1, p.bz_z_top + 1), (yb + 14, p.bz_z_top + 1),
                                          (yb - 1, p.bz_z_top - 6)]).close()
              .extrude(wt + 20).translate((-(wt + 20) / 2, 0, 0)))
    bz = bz.cut(cutter)
    # tilted screen recess: a wedge whose back face is the screen plane (leans back scr_tilt)
    TL, TR, BL, BR = geom.screen_corners(p)
    m = 12.0  # recess frame margin around the screen window
    t = math.radians(p.scr_tilt)
    zt, zb = TL[2] + m * math.cos(t), BL[2] - m * math.cos(t)
    yt, ybot = TL[1] + m * math.sin(t), BL[1] - m * math.sin(t)
    wedge = (cq.Workplane("YZ").polyline([(yb - 1, zb), (ybot, zb), (yt, zt), (yb - 1, zt)]).close()
             .extrude(p.scr_w + 2 * m).translate((p.scr_x - p.scr_w / 2 - m, 0, 0)))
    bz = bz.cut(wedge)
    parts["bezel"] = Part(bz.val(), DARK, "bezel")
    # screen (glass) in the tilted plane, 1 mm proud of the recess floor
    scr = (cq.Workplane("XY").box(p.scr_w, 1.2, p.scr_h).rotate((0, 0, 0), (1, 0, 0), -p.scr_tilt)
           .translate(((TL[0] + BR[0]) / 2, (TL[1] + BR[1]) / 2 - 0.8, (TL[2] + BR[2]) / 2)))
    parts["screen"] = Part(scr.val(), GLASS, "screen")
    return parts


# ------------------------------------------------------------------------------------------- furnaces
# Makers' markings (build_parts(markings=True)): the white lettering under the screen, measured on NETZSCH's product
# render TMA_512_Hyperion_Select_Supreme_03 (1600 x 900; part.yaml reconstruction) with the bezel's own edges as the
# scale (407 px for its 292.2 mm, 50.5 px from the recess's bottom edge to the bezel's): x across the bezel face, z up.
# (text, x0, x1, baseline z, cap height, font kind)
BEZEL_TEXT = [("TMA 512", -129.0, -77.3, 147.0, 8.8, "bold"),
              ("Hyperion", -71.5, -26.2, 146.8, 8.7, "italic"),
              ("NETZSCH", 77.3, 133.4, 145.5, 12.3, "bold")]
INK = 0.02


def markings_parts(p: P) -> dict:
    """The bezel's printed lettering (white, INK thick on its face at y = -bz_prot)."""
    std = str(HERE.parents[1] / "standards")
    if std not in sys.path:
        sys.path.insert(0, std)
    import markings as M
    faces = []
    for txt, x0, x1, base, cap, kind in BEZEL_TEXT:
        fam = "DejaVu Sans" if txt == "NETZSCH" else "Liberation Sans"   # NETZSCH's wordmark is a heavy, wide sans
        f = M.text_faces(txt, cap, fam, kind)
        b = cq.Compound.makeCompound(f).BoundingBox()
        f = M.text_faces(txt, cap, fam, kind, width_scale=(x1 - x0) / (b.xmax - b.xmin))
        b = cq.Compound.makeCompound(f).BoundingBox()
        faces += [fc.translate(cq.Vector(x0 - b.xmin, base, 0)) for fc in f]
    ink = M.printed(faces, (0.0, -p.bz_prot, 0.0), (0, -1, 0), (1, 0, 0), INK)
    return {"bezel_lettering": Part(ink, WHITE, "bezel_lettering")}


def furnace_sic(p: P, x: float, y: float, dz: float = 0.0, real_cap: str = "") -> dict:
    """SiC furnace (RT to 1500/1600 C): white rings, dark band, finned cap, handle slot at the front. real_cap: the cap
    of the unit in NETZSCH's videos instead of the render's (slotted stainless, no dark lid; geom.vid_cap*): 'f1' the
    SiC furnace's, with a dark knob, or 'f2' the second housing's, narrower and without one. Centered on the housing
    (V9 shows the second housing's cap centered in x to 1.2 +/- 2.4 mm; any offset in y is not seen)."""
    z0, z1, z2, z3, z4 = (v + dz for v in geom.f1_levels(p))
    out = {}
    ring_b = cyl_z(p.f_d_ring, z0, z1, x, y)
    ring_b = ring_b.cut(box(x - 16, x + 16, y - p.f_d_ring / 2 - 1, y - p.f_d_ring / 2 + 6, z0 + 18, z0 + 30))
    ring_b = ring_b.cut(cyl_z(62, z0 - 1, z1 + 1, x + p.mh_dx, y))   # bore for the sample holder, eccentric
    out["f1_ring_bot"] = Part(ring_b.val(), WHITE, "f1_ring_bot")
    # stainless neck under the bore (S5 7:50: Ø28 x 25 below the lower ring, the holder enters it)
    out["f1_stub"] = Part(cyl_z(p.stub_d, z0 - p.stub_h, z0 + 1, x + p.mh_dx, y)
                          .cut(cyl_z(20, z0 - p.stub_h - 1, z0 + 2, x + p.mh_dx, y)).val(), STEEL, "f1_stub")
    out["f1_handle"] = Part(box(x - 15, x + 15, y - p.f_d_ring / 2 + 0.5, y - p.f_d_ring / 2 + 5, z0 + 19, z0 + 29).val(),
                            DARK, "f1_handle")
    out["f1_band"] = Part(cyl_z(p.f_d_band, z1, z2, x, y).cut(cyl_z(62, z1 - 1, z2 - 10, x + p.mh_dx, y)).val(), CHARCOAL, "f1_band")
    out["f1_ring_top"] = Part(cyl_z(p.f_d_ring, z2, z3, x, y).val(), WHITE, "f1_ring_top")
    if real_cap:
        cd, ch = (p.vid_cap1_d, p.vid_cap1_h) if real_cap == "f1" else (p.vid_cap2_d, p.vid_cap2_h)
        cx, top = x, z3 + ch
        cap = cyl_z(cd, z3, top, cx, y)
        for k in range(int((ch - 12) / 6.2)):            # the slots, as grooves
            zz = z3 + 6 + k * 6.2
            cap = cap.cut(cyl_z(cd + 2, zz, zz + 2.6, cx, y).cut(cyl_z(cd - 8, zz - 1, zz + 4, cx, y)))
        out["f1_cap"] = Part(cap.val(), STEEL, "f1_cap")
        if real_cap == "f1":
            out["f1_lid"] = Part(cyl_z(p.vid_knob_d, top, top + p.vid_knob_h, cx, y).val(), DARK, "f1_lid")
            out["f1_label"] = Part(box(cx - 22, cx + 22, y - cd / 2 - 1.5, y - cd / 2 + 2, z3 + 30, z3 + 40).val(),
                                   WHITE, "f1_label")     # "Silicon Carbide" (S5 7:50)
        return out
    cx = x + p.sic_cap_dx
    cap = cyl_z(p.sic_cap_d, z3, z4 - 10, cx, y)
    for k in range(9):                                        # cooling fins (grooves)
        zz = z3 + 8 + k * 6.2
        cap = cap.cut(cyl_z(p.sic_cap_d + 2, zz, zz + 2.6, cx, y).cut(cyl_z(p.sic_cap_d - 8, zz - 1, zz + 4, cx, y)))
    out["f1_cap"] = Part(cap.val(), STEEL, "f1_cap")
    lid = cyl_z(p.sic_cap_d, z4 - 10, z4, cx, y).edges(">Z").fillet(6.0)
    lid = lid.union(cyl_z(14, z4, z4 + 5, cx, y))                    # knob (S1 p.1, S5 7:50)
    out["f1_lid"] = Part(lid.val(), DARK, "f1_lid")
    out["f1_label"] = Part(box(cx - 26, cx + 26, y - p.sic_cap_d / 2 - 1.5, y - p.sic_cap_d / 2 + 2, z3 + 50, z3 + 62).val(),
                           WHITE, "f1_label")
    return out


def furnace_steel(p: P, x: float, y: float, dz: float = 0.0) -> dict:
    """Steel furnace (-150 to 1000 C) parked: white rings, dark band, flat lid, top valve and outlet."""
    z0, z1, z2, z3 = (v + dz for v in geom.f2_levels(p))
    out = {}
    out["f2_ring_bot"] = Part(cyl_z(p.f2_d_ring, z0, z1, x, y).cut(cyl_z(60, z0 - 1, z1 + 1, x, y)).val(), WHITE, "f2_ring_bot")
    # neck under the bore, hanging clear of the deck when parked (S1 p.1, S5 7:50, 13:43.6); hollow for the holder
    out["f2_stub"] = Part(cyl_z(26, z0 - 24, z0 + 1, x, y).union(cyl_z(32, z0 - 24, z0 - 14, x, y))
                          .cut(cyl_z(20, z0 - 25, z0 + 2, x, y)).val(), STEEL, "f2_stub")
    out["f2_band"] = Part(cyl_z(p.f2_d_band, z1, z2, x, y).cut(cyl_z(60, z1 - 1, z2 + 1, x, y)).val(), CHARCOAL, "f2_band")
    out["f2_ring_top"] = Part(cyl_z(p.f2_d_ring, z2, z3, x, y).edges(">Z").fillet(4.0).cut(cyl_z(60, z2 - 1, z2 + 25, x, y)).val(),
                              WHITE, "f2_ring_top")
    # gas outlet: ball valve with lever and a vertical outlet tube (S1 p.1)
    xv = x - 25                                                     # valve body left of the axis (S1 p.1)
    v = cyl_z(10, z3, z3 + 30, xv, y).union(box(xv - 11, xv + 11, y - 9, y + 9, z3 + 28, z3 + 50))
    v = v.union(cyl_x(9, xv - 36, xv + 36, y, z3 + 39))               # pipe through the valve, with nuts
    for xn in (xv - 30, xv + 22):
        v = v.union(cyl_x(14, xn, xn + 8, y, z3 + 39))
    v = v.union(box(xv - 2, xv + 2, y - 2, y + 2, z3 + 50, z3 + 58)).union(box(xv - 25, xv + 25, y - 3, y + 3, z3 + 58, z3 + 63))
    v = v.union(cyl_z(11, z3, z3 + 75, x + 6, y))                     # vertical outlet tube
    out["f2_valve"] = Part(v.val(), STEEL, "f2_valve")
    return out


def sample_axis(p: P):
    """The sample (bore) axis: the measuring head and the SiC furnace's cap sit 9.3 and 9.5 (+/- 1.3) mm right of
    the furnace housing's axis (fitted separately in S1 p.1), so the housing is eccentric to its bore."""
    return p.xs + p.mh_dx, p.ys


def column_parts(p: P, dz: float = 0.0, parked: bool = True) -> dict:
    """Measuring head on the deck, the furnace flange above it, the sample holder (support tube) and the
    parked furnace's stub."""
    out = {}
    z0 = p.Hb
    # dark measuring head housing up to the furnace's underside (S1 p.1: Ø fitted from its limbs), stainless
    # flange in front of it and above (S1 p.1, S5 13:43.6), the furnace's bore closes over the flange
    xa, ya = sample_axis(p)
    recess = cyl_z(34, p.f_z_bot - p.stub_h - 2, p.f_z_bot + 10, xa, ya)   # the furnace necks sit in it when closed
    out["meas_head"] = Part(cyl_z(p.mh_d, z0 - 2, p.f_z_bot - 2, xa, ya).cut(recess).val(), DARK, "meas_head")
    out["flange"] = Part(cyl_z(56, p.f_z_bot - 2, p.f_z_bot + 4, xa, ya).cut(recess)
                         .union(cyl_z(80, z0 + p.mh_h - 30, z0 + p.mh_h - 16, xa, ya - 22)).val(), STEEL, "flange")
    # sample holder (S5 7:50): fused-silica tube with the green sample container at its top and the pushrod's dark
    # tip above the rim; its rim sits sh_below_raised under the raised furnace, so it is inside the bore when closed
    z_rim = p.f_z_bot + p.hoist_travel - p.sh_below_raised
    z_hb = p.f_z_bot - p.stub_h - 2
    out["support_tube"] = Part(cyl_z(p.sh_d, z_hb, z_rim, xa, ya).cut(cyl_z(p.sh_d - 3, z_rim - 30, z_rim + 1, xa, ya)).val(),
                               QUARTZ, "support_tube")
    out["sample_container"] = Part(cyl_z(p.sh_d - 6, z_rim - 26, z_rim - 12, xa, ya).val(), SAMPLEG, "sample_container")
    out["pushrod"] = Part(cyl_z(4, z_rim - 30, z_rim - 4, xa, ya).union(cyl_z(7, z_rim - 4, z_rim + p.pr_tip, xa, ya)).val(),
                          DARK, "pushrod")
    return out


def guard(p: P) -> Part:
    """Teal wire guard: an arc around the front of the active furnace's lower ring, legs to the deck."""
    r = p.gd_d / 2
    a0, a1 = math.radians(200), math.radians(340)    # arc around the front (y < ys)
    n = 14
    pts = [(p.xs + r * math.cos(a0 + (a1 - a0) * i / n), p.ys + r * math.sin(a0 + (a1 - a0) * i / n), p.gd_z)
           for i in range(n + 1)]
    path = cq.Workplane("XY").spline([cq.Vector(*q) for q in pts])
    prof = cq.Workplane(cq.Plane(origin=pts[0], xDir=(0, 0, 1), normal=(
        pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], 0))).circle(p.gd_wire / 2)
    arc = prof.sweep(path)
    legs = [cyl_z(p.gd_wire, p.Hb, p.gd_z, q[0], q[1]) for q in (pts[0], pts[-1])]
    g = arc
    for leg in legs:
        g = g.union(leg)
    for q in (pts[0], pts[-1]):
        g = g.union(cyl_z(12, p.Hb, p.Hb + 5, q[0], q[1]))
    return Part(g.val(), GUARD, "guard")


def bar_xy(a, b, w, z0, z1) -> cq.Workplane:
    """Horizontal bar of width w from point a to point b (x, y), between heights z0 and z1."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay)
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    return (cq.Workplane("XY").box(L, w, z1 - z0, centered=(False, True, False))
            .rotate((0, 0, 0), (0, 0, 1), ang).translate((ax, ay, z0)))


def swap_target(p: P, config: str = "supreme"):
    """Where the swap puts the second furnace's housing axis. Render ('supreme'): the steel furnace's bore is
    concentric, so its axis goes onto the sample axis. 'video' (the unit in S5 and S10): the second housing is of
    the SiC type with the same eccentric bore, mounted alike, so it goes where the first housing sits closed."""
    return (p.xs, p.ys) if config == "video" else sample_axis(p)


def swivel_axis(p: P, config: str = "supreme"):
    """Swivel (lift column) axis. S5 7:45: "I just have to move up the furnace and then swivel it to the right and
    then we have the silicon carbide furnace which becomes active". The turn must bring the second furnace's axis
    from its parking spot onto its measuring place (swap_target), so the axis lies on the perpendicular bisector
    of the two; where on it comes from S5 0:09 (raised and swapped): the lift column's x under the carrier and the
    parked SiC furnace's position, fitted in fit/v9_hoist.py to (piv_x, piv_y). This snaps that point onto the
    bisector."""
    sx, sy = swap_target(p, config)
    bx, by = p.xs + p.f2_dx, p.ys + p.f2_dy
    mx, my = (sx + bx) / 2, (sy + by) / 2
    dx, dy = -(sy - by), sx - bx
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    t = (p.piv_x - mx) * dx + (p.piv_y - my) * dy
    return mx + t * dx, my + t * dy


def swivel_geometry(p: P, config: str = "supreme") -> dict:
    """Radii, the turn between the two furnace positions, and the swapped (second furnace active) layout."""
    ax, ay = swivel_axis(p, config)
    sx, sy = swap_target(p, config)
    ang = lambda x, y: math.degrees(math.atan2(y - ay, x - ax))
    a1 = ang(p.xs, p.ys)                                  # SiC furnace (active) housing axis
    a2 = ang(p.xs + p.f2_dx, p.ys + p.f2_dy)              # steel furnace parked
    swap = a2 - ang(sx, sy)                               # carrier turns by -swap: steel furnace onto the sample
    r1 = math.hypot(p.xs - ax, p.ys - ay)
    r2 = math.hypot(p.xs + p.f2_dx - ax, p.ys + p.f2_dy - ay)
    a_left = math.radians(a1 - swap)                      # the SiC furnace's parking spot after the swap
    return {"axis": (ax, ay), "radius": max(r1, r2), "r_sic": r1, "r_steel": r2, "angle_active": a1,
            "angle_parked": a2, "swap_deg": swap, "parked_left": (ax + r1 * math.cos(a_left), ay + r1 * math.sin(a_left))}


def hoist_parts(p: P, dz: float = 0.0, config: str = "supreme") -> dict:
    """Furnace hoist (S5 7:45-7:54): white carrier tower at the left rear of the active furnace with a dark cap,
    on a dark base block on the deck; the carrier rises on a dark lift column (exposed when raised, S5 7:48)
    and swivels about it. Select: the dark cap continues forward as an arm over the furnace's finned cap
    (S1 p.9, S6 1:50.5). Supreme: both furnaces hang from the carrier (the brackets are not visible in any
    source; modeled as bars under the top rings)."""
    x0, x1, y0, y1, z_b, z_wt, z_top = geom.tower_box(p)
    out = {}
    out["tower_base"] = Part(box(x0, x1 + p.tb_ext, y0, y1, p.Hb, z_b).edges("|Z").fillet(6.0).val(), CHARCOAL,
                             "tower_base")
    sx, sy = swivel_axis(p, config)
    t = box(x0, x1, y0, y1, z_b + dz, z_wt + dz).edges("|Z").fillet(8.0)
    t = t.cut(box(x0 + 12, x1 - 12, y0 - 1, y0 + 4, z_b + dz + 8, z_b + dz + 40))      # carriage slot (S5 13:43.6)
    out["tower"] = Part(t.val(), WHITE, "tower")
    if config == "select":
        cap = box(x0, x1, p.ys + p.arm_dy0, y1, z_wt + dz, z_top + dz).edges("|Z").fillet(6.0)
    else:
        cap = box(x0, x1, y0, y1, z_wt + dz, z_top + dz).edges("|Z").fillet(8.0)
    out["tower_cap"] = Part(cap.val(), DARK, "tower_cap")
    if config in TWO_FURNACE:
        z2 = geom.f1_levels(p)[2] + dz
        d2 = p.f_d_ring if config == "video" else p.f2_d_ring
        targets = {"bracket_f1": (p.xs, p.ys, p.f_d_ring), "bracket_f2": (p.xs + p.f2_dx, p.ys + p.f2_dy, d2)}
        for nm, (fx, fy, fd) in targets.items():
            d = math.hypot(fx - sx, fy - sy)
            ux, uy = (fx - sx) / d, (fy - sy) / d
            a = (sx + ux * (p.tw_d / 2 - 5), sy + uy * (p.tw_d / 2 - 5))
            b = (fx - ux * (fd / 2 - 1), fy - uy * (fd / 2 - 1))
            if nm == "bracket_f1":
                zz = z2 + 12
            elif config == "video":
                zz = z2 + p.f2_z_bot - p.f_z_bot + 12
            else:
                zz = geom.f2_levels(p)[2] + dz + 12
            out[nm] = Part(bar_xy(a, b, 30, zz, zz + 26).val(), STEEL, nm)
    return out


def h2_column(p: P) -> dict:
    """H2Secure option: gray gas-line column at the left rear with dark end blocks (S1 p.9)."""
    cx, cy = p.xs + p.col_dx, p.ys + p.col_dy
    zt = p.Hb + p.tw_h_above_deck - 4
    out = {}
    out["h2_column"] = Part(cyl_z(p.col_d, p.Hb + 40, zt - 22, cx, cy).val(), GRAYTUBE, "h2_column")
    out["h2_column_base"] = Part(box(cx - p.col_d / 2 - 3, cx + p.col_d / 2 + 3, cy - p.col_d / 2 - 3, cy + p.col_d / 2 + 3,
                                     p.Hb, p.Hb + 40).edges("|Z").fillet(6).val(), DARK, "h2_column_base")
    out["h2_column_top"] = Part(box(cx - p.col_d / 2 - 3, cx + p.col_d / 2 + 3, cy - p.col_d / 2 - 3, cy + p.col_d / 2 + 3,
                                    zt - 22, zt).edges("|Z").fillet(6).val(), DARK, "h2_column_top")
    return out


def yaw_box(x0, y0, yaw_deg, lx0, lx1, ly0, ly1, z0, z1, fillet_y: float = 0.0) -> cq.Workplane:
    """Box given in a local frame whose origin is (x0, y0) and whose x axis is turned yaw_deg about z; fillet_y rounds
    the edges along the local y axis."""
    b = box(lx0, lx1, ly0, ly1, z0, z1)
    if fillet_y:
        b = b.edges("|Y").fillet(fillet_y)
    return b.rotate((0, 0, 0), (0, 0, 1), yaw_deg).translate((x0, y0, 0))


def local_pt(x0, y0, yaw_deg, lx, ly, z):
    c, s = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    return (x0 + c * lx - s * ly, y0 + s * lx + c * ly, z)


def h2_box(p: P) -> dict:
    """H2Secure Box (S1 p.9, fit/v2_h2box.py): the controller with its touch screen on four feet, the ZIROX H2/O2
    sensor box on top, and the tube from the sensor box to the left-side port, whose exhaust it monitors."""
    out = {}
    x0, y0, yw, w, d = p.h2b_x0, p.h2b_y0, p.h2b_yaw, p.h2b_w, p.h2b_d
    zf, zt = p.h2b_feet, p.h2b_feet + p.h2b_h
    out["h2box_housing"] = Part(yaw_box(x0, y0, yw, 0, w, 0, d, zf, zt, fillet_y=4).val(), GRAYTUBE, "h2box_housing")
    out["h2box_front"] = Part(yaw_box(x0, y0, yw, 6, w - 6, -2, 0.5, zf + 6, zt - 6).val(), DARK, "h2box_front")
    sw, sh_top, sh_bot = 162.0, 46.0, 142.0     # touch screen: 162 x 96 mm, from the render's proportions
    out["h2box_screen"] = Part(yaw_box(x0, y0, yw, (w - sw) / 2, (w + sw) / 2, -3, -1.5, zt - sh_bot, zt - sh_top).val(),
                               GLASS, "h2box_screen")
    feet = None
    for lx, ly in ((25, 25), (w - 25, 25), (25, d - 25), (w - 25, d - 25)):
        fx, fy, _ = local_pt(x0, y0, yw, lx, ly, 0)
        c = cyl_z(20, 0, zf, fx, fy)
        feet = c if feet is None else feet.union(c)
    out["h2box_feet"] = Part(feet.val(), DARK, "h2box_feet")
    zx0, zy0, zyw = p.zx_x0, p.zx_y0, p.zx_yaw
    out["h2sensor_housing"] = Part(yaw_box(zx0, zy0, zyw, 0, p.zx_w, 0, p.zx_d, zt, zt + p.zx_h, fillet_y=3).val(),
                                   GRAYP, "h2sensor_housing")
    out["h2sensor_front"] = Part(yaw_box(zx0, zy0, zyw, 6, p.zx_w - 6, -1.5, 0.5, zt + 6, zt + p.zx_h - 6).val(),
                                 CHARCOAL, "h2sensor_front")
    a = cq.Vector(*local_pt(zx0, zy0, zyw, p.zx_w, 40.0, zt + p.zx_h - 25.0))
    e = cq.Vector(-p.W / 2 - 30.0, p.kf_y, p.kf_z)          # end of the port's stub (kf_port in body_parts)
    pts = [a, a + cq.Vector(40, 25, 5), cq.Vector(0.5 * (a.x + e.x) + 10, 0.5 * (a.y + e.y) + 20, 0.5 * (a.z + e.z) + 15),
           e - cq.Vector(35, 0, 0), e]
    path = cq.Workplane("XY").spline(pts, tangents=[cq.Vector(1, 0, 0), cq.Vector(1, 0, 0)], includeCurrent=False)
    prof = cq.Workplane(cq.Plane(origin=a, xDir=cq.Vector(0, 1, 0), normal=cq.Vector(1, 0, 0))).circle(4.0)
    out["h2_tube"] = Part(prof.sweep(path).val(), WHITE, "h2_tube")
    return out


# ------------------------------------------------------------------------------------------- assembly
CONFIGS = ("supreme", "select", "video")
TWO_FURNACE = ("supreme", "video")   # both furnaces hang from the swivel carrier
CARRIER = ("f1_", "f2_", "tower", "tower_cap", "bracket_")   # parts that lift with the hoist
SWIVEL = ("f1_", "f2_", "bracket_")   # parts that also turn: the tower lifts without turning (S5 0:09, fit/v9_silhouette.py)
STATES = {"closed": (0.0, 0.0), "raised": (1.0, 0.0), "raised_swapped": (1.0, -1.0), "swapped": (0.0, -1.0)}


def furnace_second_sic(p: P, sw: dict) -> dict:
    """Second furnace of the unit in the videos (S5 0:09, S10 27:04): a housing of the SiC type (fit/v9_furnace.py:
    its heights and diameters match the SiC housing, not the render's steel furnace), mounted on the carrier like
    the first, so the swap puts it where the first sits closed, its eccentric bore on the sample axis. Built as the
    first furnace's parts turned by the swap about the swivel axis, at the parked furnace's height (f2_z_bot). The
    furnace inside is not known (the render's second furnace is the steel one, -150 to 1000 C)."""
    ax, ay = sw["axis"]
    out = {}
    for k, v in furnace_sic(p, p.xs, p.ys, p.f2_z_bot - p.f_z_bot, real_cap="f2").items():
        nk = "f2_" + k[3:]
        out[nk] = Part(v.shape.rotate(cq.Vector(ax, ay, 0), cq.Vector(ax, ay, 1), sw["swap_deg"]), v.color, nk)
    return out


def build_parts(p: P = P(), state: str = "closed", h2: bool = False, config: str = "supreme",
                lift: float | None = None, swivel: float | None = None, markings: bool = False) -> dict:
    """state: 'closed' (SiC furnace down over the sample), 'raised' (lifted by p.hoist_travel), 'raised_swapped'
    and 'swapped' (carrier turned so the parked furnace is over the sample; Supreme). lift (mm) and swivel (deg,
    about swivel_axis) override the state, for animation.
    config: 'supreme' (double hoist: SiC furnace over the sample, steel furnace parked; S1 p.1), 'select' (one
    SiC furnace; S1 p.9, S6) or 'video' (the Supreme in NETZSCH's videos S5 and S10: the second furnace is a
    second SiC-type housing mounted like the first; fit/v9_furnace.py, fit/v9_silhouette.py). h2: the H2Secure
    option: its box (controller, sensor, tube to the left-side port) and, on the Select, the gas-path column."""
    if config not in CONFIGS:
        raise ValueError(config)
    fl, fs = STATES[state]
    sw = swivel_geometry(p, config)
    lift = fl * p.hoist_travel if lift is None else lift
    swivel = fs * sw["swap_deg"] if swivel is None else swivel
    parts = {}
    parts.update(body_parts(p))
    parts.update(bezel_parts(p))
    if markings:   # TMA 512 Hyperion and NETZSCH under the screen (markings_parts)
        parts.update(markings_parts(p))
    parts.update(column_parts(geom.for_config(p, config), 0.0, parked=(config in TWO_FURNACE)))
    parts.update(furnace_sic(geom.for_config(p, config), p.xs, p.ys, 0.0, real_cap="f1" if config == "video" else ""))
    if config == "supreme":
        parts.update(furnace_steel(p, p.xs + p.f2_dx, p.ys + p.f2_dy, 0.0))
    elif config == "video":
        parts.update(furnace_second_sic(p, sw))
    parts["guard"] = guard(p)
    parts.update(hoist_parts(p, 0.0, config))
    sx, sy = sw["axis"]
    if lift or swivel:
        for k, v in parts.items():
            if k.startswith(CARRIER):
                sh = v.shape
                if swivel and k.startswith(SWIVEL):
                    sh = sh.rotate(cq.Vector(sx, sy, 0), cq.Vector(sx, sy, 1), swivel)
                if lift:
                    sh = sh.translate(cq.Vector(0, 0, lift))
                v.shape = sh
    if lift > 0:   # the lift column shows under the raised carrier (S5 0:09, 7:48-7:54); Ø from S5 0:09
        x0, x1, y0, y1, z_b, *_ = geom.tower_box(p)
        parts["lift_column"] = Part(cyl_z(p.lc_d, z_b - 1, z_b + lift + 1, sx, sy).val(), STEEL, "lift_column")
    if h2:
        parts.update(h2_box(p))
        if config == "select":      # the gas-path column: shown only on the Select (S1 p.9, S6 0:21)
            parts.update(h2_column(p))
    return parts


def bbox(parts: dict):
    bb = cq.Compound.makeCompound([v.shape for v in parts.values()]).BoundingBox()
    return bb


_CORRIDOR = {}


def loading_corridor(p: P = P(), z_span: float = 250.0, n: int = 10, config: str = "supreme") -> dict:
    """Vertical corridor over the sample holder at the lift seen at S5 0:09: the clear radius about the sample
    axis, from the holder's rim up z_span, against everything that moves, for carrier turns from 0 to the full
    swap. At either end a furnace hangs over the holder; part way the axis opens. A robot loading the sample
    would come down this corridor (REQ-510). Scans n steps, then refines around the best. config: 'supreme' (the
    render's layout) or 'video' (two SiC-type housings, the unit in NETZSCH's videos)."""
    key = tuple(sorted(asdict(p).items())) + (z_span, n, config)
    if key in _CORRIDOR:
        return _CORRIDOR[key]
    sw = swivel_geometry(p, config)
    sx, sy = sample_axis(p)
    z_rim = p.f_z_bot + p.hoist_travel - p.sh_below_raised
    axis = cq.Edge.makeLine(cq.Vector(sx, sy, z_rim), cq.Vector(sx, sy, z_rim + z_span))

    def clear(turn):
        parts = build_parts(p, "raised", swivel=-turn, config=config)
        return min(axis.distance(v.shape) for k, v in parts.items() if k.startswith(CARRIER))

    step = sw["swap_deg"] / n
    rows = [(round(i * step, 1), round(clear(i * step), 1)) for i in range(n + 1)]
    best = max(rows, key=lambda t: t[1])
    fine = [(round(t, 1), round(clear(t), 1)) for t in (best[0] + step * (j - 2) / 4 for j in range(5))]
    best = max(fine + [best], key=lambda t: t[1])
    open_ = [t for t, r in sorted(rows + fine) if r >= 10.0]
    out = {"axis": [round(sx, 1), round(sy, 1)], "z": [round(z_rim, 1), round(z_rim + z_span, 1)],
           "best_turn_deg": best[0], "clear_radius": best[1],
           "turns_with_10mm_clear_deg": [min(open_), max(open_)] if open_ else None,
           "scan": rows}
    _CORRIDOR[key] = out
    return out


def datums(p: P = P()) -> dict:
    z = geom.f1_levels(p)
    sw = swivel_geometry(p)
    return {
        "feet_plane": {"z": 0.0},
        "footprint": {"x": [-p.W / 2, p.W / 2], "y": [0.0, p.D], "note": "white body; KF port, bezel and rear connectors stick out"},
        "front_face": {"y": 0.0, "normal": [0, -1, 0]},
        "deck": {"z": round(p.Hb, 1), "note": "top cover and stainless deck plate (plate 2 mm lower)"},
        "sample_axis": {"point": [round(sample_axis(p)[0], 1), round(p.ys, 1), round(p.Hb, 1)], "dir": [0, 0, 1],
                        "note": "bore axis; the furnace housing's axis is 9.3 mm to the left (x = %.1f)" % p.xs},
        "furnace_closed_underside": {"z": round(z[0], 1)},
        "furnace_closed_top_sic": {"z": round(z[4], 1)},
        "furnace_raised_underside": {"z": round(z[0] + p.hoist_travel, 1),
                                     "note": "lift %.1f +/- 3.2 mm with the carrier turned (S5 0:09); the full travel is at "
                                             "least %.0f +/- 10 mm (S5 13:47.9-13:56.3, still rising at the cut)"
                                             % (p.hoist_travel, p.travel_min_full)},
        "overhead_clearance": {"z": round(geom.f1_levels(p)[4] + 5.0 + p.travel_plan, 1),
                               "note": "highest point with a %.0f mm travel (the TMA 402's figure, S4): plan for this until "
                                       "NETZSCH's site sheet gives the TMA 512's" % p.travel_plan},
        "sample_holder": {"point": [round(sample_axis(p)[0], 1), round(p.ys, 1),
                                    round(p.f_z_bot + p.hoist_travel - p.sh_below_raised, 1)],
                          "d": p.sh_d, "pushrod_tip_z": round(p.f_z_bot + p.hoist_travel - p.sh_below_raised + p.pr_tip, 1),
                          "note": "rim of the holder tube, 40 mm under the raised furnace's underside (S5 7:50); the "
                                  "raised furnace's neck hangs %.1f mm above the pushrod tip"
                                  % (z[0] + p.hoist_travel - p.stub_h - (p.f_z_bot + p.hoist_travel - p.sh_below_raised + p.pr_tip))},
        "loading_corridor": dict(loading_corridor(p), note=(
            "with the carrier lifted %.1f mm and turned part way, a vertical corridor over the holder clears both "
            "furnaces; robot loading needs the hoist to stop there (not confirmed by NETZSCH)" % p.hoist_travel)),
        "loading_corridor_video": dict(loading_corridor(p, config="video"), note=(
            "the same for the unit in NETZSCH's videos (config 'video': two SiC-type housings, swap %.1f deg)"
            % swivel_geometry(p, "video")["swap_deg"])),
        "parked_furnace_axis": {"point": [round(p.xs + p.f2_dx, 1), round(p.ys + p.f2_dy, 1)]},
        "swivel_axis": {"point": [round(sw["axis"][0], 1), round(sw["axis"][1], 1)], "dir": [0, 0, 1],
                        "radius": round(sw["radius"], 1), "swap_deg": round(sw["swap_deg"], 1),
                        "lift_column_d": round(p.lc_d, 1),
                        "note": "fitted (S5 0:09): lift column x and the parked SiC furnace, on the bisector that "
                                "lands the steel furnace on the sample axis; +/- 9 mm in x, 11 mm in y"},
        "swapped_parking_axis": {"point": [round(sw["parked_left"][0], 1), round(sw["parked_left"][1], 1)],
                                 "note": "where the SiC furnace hangs when the other furnace is active"},
        "swing_envelope": {"center": [round(sw["axis"][0], 1), round(sw["axis"][1], 1)],
                           "r_outer": round(sw["radius"] + max(p.f_d_ring, p.f2_d_ring) / 2, 1),
                           "angles_deg": [round(sw["angle_active"] - sw["swap_deg"], 1), round(sw["angle_parked"], 1)],
                           "z": [round(z[0], 1), round(z[4] + p.hoist_travel, 1)],
                           "note": "keep clear: furnaces swing through this sector at full lift"},
        "tower_footprint": {"x": [round(geom.tower_box(p)[0], 1), round(geom.tower_box(p)[1], 1)],
                            "y": [round(geom.tower_box(p)[2], 1), round(geom.tower_box(p)[3], 1)],
                            "z_top": round(p.Hb + p.tw_h_above_deck, 1)},
        "tower_top": {"z": round(p.Hb + p.tw_h_above_deck, 1)},
        "kf_port": {"point": [-p.W / 2 - 16.0, round(p.kf_y, 1), round(p.kf_z, 1)], "dir": [-1, 0, 0],
                    "size": "KF25 (clamp ring %.1f mm, V7; blanked on the video unit)" % p.kf_d,
                    "note": "left-side port; in the H2Secure set-up (S1 p.9) a tube runs from it to the H2/O2 sensor, so it "
                            "is most likely the gas outlet (S1 p.9: the TMA's exhaust is monitored for H2 and O2)"},
        "h2_inlet": {"where": "rear panel, position not shown in any source",
                     "note": "S1 p.9: hydrogen from an H2 generator or cylinder \"is connected to the special H2 gas inlet on "
                             "the rear of the TMA with integrated safety valves\"; the Supreme has one MFC, upgradable to "
                             "four gases (S1 p.5)"},
        "h2secure_box": {"size": [round(p.h2b_w, 1), round(p.h2b_d, 1), round(p.h2b_feet + p.h2b_h, 1)],
                         "height_with_sensor": round(p.h2b_feet + p.h2b_h + p.zx_h, 1),
                         "as_placed_in_S1_p9": {"front_left_corner": [round(p.h2b_x0, 1), round(p.h2b_y0, 1)],
                                                "yaw_deg": round(p.h2b_yaw, 1)},
                         "tube_to": "kf_port",
                         "note": "W x D x H (incl. 12 mm feet) of the controller with its touch screen; the ZIROX H2/O2 "
                                 "sensor box (158 x 276 x 121) sits on it. The render puts it 123 mm left of the body; "
                                 "the tube's length is not known (fit/v2_h2box.py)"},
        "screen_center": {"point": [round(p.scr_x, 1),
                                    round((geom.screen_corners(p)[0][1] + geom.screen_corners(p)[2][1]) / 2, 1),
                                    round((geom.screen_corners(p)[0][2] + geom.screen_corners(p)[2][2]) / 2, 1)],
                          "tilt_deg": round(p.scr_tilt, 1)},
    }


def run_checks(p: P = P(), verbose: bool = True):
    rows = []
    ok = True

    def check(name, cond, detail):
        nonlocal ok
        ok &= bool(cond)
        rows.append({"check": name, "pass": bool(cond), "detail": detail})
        if verbose:
            print(("PASS " if cond else "FAIL ") + name + ": " + detail)

    parts = build_parts(p, "closed")
    bb = bbox(parts)
    body = parts["body"].shape.BoundingBox()
    check("body width = published 600 mm", abs(body.xlen - 600.0) < 0.5, f"{body.xlen:.1f} mm")
    check("body depth = published 600 mm", abs(body.ylen - 600.0) < 0.5, f"{body.ylen:.1f} mm")
    top_fixed = p.Hb + p.tw_h_above_deck
    z = geom.f1_levels(p)
    # S3 gives H 650 mm without saying to what; at the published 600 mm width nothing modeled tops out at 650
    # (README, "Height conflict"). Consistency bound only: 650 must lie between the furnace's top ring and the top.
    check("published 650 mm height lies between the furnace top ring and the highest point", z[3] <= 650.0 <= bb.zmax,
          f"top ring {z[3]:.1f}, hoist cap {top_fixed:.1f}, SiC cap {z[4]:.1f} mm; highest {bb.zmax:.1f} mm "
          f"= {100 * (bb.zmax / 650 - 1):+.1f} % vs 650")
    check("overall height with the SiC furnace closed under 700 mm", bb.zmax < 700, f"{bb.zmax:.1f} mm")
    # furnaces must not touch each other or the tower
    f1 = cq.Compound.makeCompound([parts[k].shape for k in ("f1_ring_bot", "f1_band", "f1_ring_top")])
    f2 = cq.Compound.makeCompound([parts[k].shape for k in ("f2_ring_bot", "f2_band", "f2_ring_top")])
    tw = parts["tower"].shape
    v12 = f1.intersect(f2).Volume()
    v1t = f1.intersect(tw).Volume()
    gap12 = math.hypot(p.f2_dx, p.f2_dy) - p.f_d_ring / 2 - p.f2_d_ring / 2
    check("active and parked furnaces clear", v12 < 1.0 and gap12 > 0, f"overlap {v12:.1f} mm3, gap {gap12:.1f} mm")
    check("active furnace clears the tower", v1t < 1.0, f"overlap {v1t:.1f} mm3")
    f2t = parts["tower"].shape
    v2t = f2.intersect(f2t).Volume()
    check("parked furnace clears the tower", v2t < 1.0, f"overlap {v2t:.1f} mm3")
    sw = swivel_geometry(p)
    sx, sy = sw["axis"]
    x0, x1, y0, y1, *_ = geom.tower_box(p)
    check("swivel axis lies inside the carrier tower's footprint", x0 < sx < x1 and y0 < sy < y1,
          f"axis ({sx:.1f}, {sy:.1f}), radius {sw['radius']:.1f} mm, swap {sw['swap_deg']:.1f} deg; tower x {x0:.1f}..{x1:.1f}, "
          f"y {y0:.1f}..{y1:.1f}")
    sp = build_parts(p, "swapped")
    bb2 = cq.Compound.makeCompound([sp[k].shape for k in ("f2_ring_bot",)]).BoundingBox()
    xa, ya = sample_axis(p)
    off = math.hypot(bb2.center.x - xa, bb2.center.y - ya)
    check("swapped: the steel furnace lands on the sample axis", off < 0.5, f"{off:.2f} mm off")
    body = parts["body"].shape
    fl = cq.Compound.makeCompound([sp[k].shape for k in ("f1_ring_bot", "f1_band", "f1_ring_top", "f1_cap")])
    v_fb = fl.intersect(body).Volume()
    check("swapped: the SiC furnace parked over the left side clears the body", v_fb < 1.0,
          f"overlap {v_fb:.1f} mm3; it overhangs the left side to x = {fl.BoundingBox().xmin:.1f} mm")
    # swing at full lift: furnaces clear the guard, the base block and the measuring head in 11 steps
    fixed = cq.Compound.makeCompound([parts[k].shape for k in ("guard", "tower_base", "meas_head", "flange", "support_tube",
                                                                 "pushrod")])
    worst = 0.0
    for k in range(11):
        mid = build_parts(p, lift=p.hoist_travel, swivel=sw["swap_deg"] * -k / 10)
        moving = cq.Compound.makeCompound([mid[n].shape for n in mid if n.startswith(("f1_", "f2_"))])
        lifted = cq.Compound.makeCompound([fixed] + [mid[n].shape for n in ("tower", "tower_cap", "lift_column")])
        worst = max(worst, moving.intersect(lifted).Volume())
    check("swing at full lift clears the guard, base block, measuring head, holder, lifted tower and column", worst < 1.0,
          f"worst overlap {worst:.1f} mm3 over 11 steps of {sw['swap_deg']:.1f} deg")
    check("guard clears the furnace ring", p.gd_d / 2 - p.gd_wire / 2 > p.f_d_ring / 2,
          f"radial clearance {p.gd_d / 2 - p.gd_wire / 2 - p.f_d_ring / 2:.1f} mm")
    xa, ya = sample_axis(p)
    check("sample axis inside the deck plate", p.dp_x0 + 60 < xa < p.dp_x1 - 60 and p.dp_y0 + 60 < ya < p.dp_y1 - 60,
          f"({xa:.1f}, {ya:.1f})")
    hole = math.hypot(xa - p.xs, 0) + p.sh_d / 2 < 31
    check("sample holder (Ø%.0f) fits the eccentric furnace bore (Ø62)" % p.sh_d, hole, f"bore offset {xa - p.xs:.1f} mm")
    closed_hit = cq.Compound.makeCompound([parts[k].shape for k in parts if k.startswith(("f1_",))]).intersect(
        cq.Compound.makeCompound([parts[k].shape for k in ("support_tube", "pushrod", "sample_container", "meas_head", "flange")])).Volume()
    check("closed: the holder, the measuring head and the flange clear the SiC furnace and its neck", closed_hit < 1.0,
          f"overlap {closed_hit:.1f} mm3")
    sw_parts = build_parts(p, "swapped")
    sw_hit = cq.Compound.makeCompound([sw_parts[k].shape for k in sw_parts if k.startswith("f2_")]).intersect(
        cq.Compound.makeCompound([sw_parts[k].shape for k in ("support_tube", "pushrod", "sample_container", "meas_head", "flange")])).Volume()
    check("swapped: the steel furnace closes over the holder", sw_hit < 1.0, f"overlap {sw_hit:.1f} mm3")
    raised = build_parts(p, "raised")
    sup_top = p.f_z_bot + p.hoist_travel - p.sh_below_raised + p.pr_tip
    under = geom.f1_levels(p)[0] + p.hoist_travel - p.stub_h
    check("raised: the furnace necks clear the pushrod tip", under > sup_top + 5,
          f"neck bottom {under:.1f} mm, pushrod tip {sup_top:.1f} mm (S5 7:50 shows the same small gap)")
    lc = loading_corridor(p)
    check("loading: lifted and turned part way, a Ø50 vertical corridor over the holder clears both furnaces",
          lc["clear_radius"] >= 25.0,
          f"clear radius {lc['clear_radius']:.1f} mm at a {lc['best_turn_deg']:.1f} deg turn; at least 10 mm from "
          f"{lc['turns_with_10mm_clear_deg'][0]:.0f} to {lc['turns_with_10mm_clear_deg'][1]:.0f} deg")
    h2_hits = []
    for st in ("closed", "swapped"):
        hp = build_parts(p, st, h2=True)
        hk = [k for k in hp if k.startswith(("h2box", "h2sensor", "h2_tube"))]
        h2_hits.append(cq.Compound.makeCompound([hp[k].shape for k in hk]).intersect(
            cq.Compound.makeCompound([hp[k].shape for k in hp if k not in hk])).Volume())
    tube_end = hp["h2_tube"].shape.BoundingBox().xmax
    check("H2Secure: the box and its sensor, placed as in S1 p.9, clear the instrument closed and swapped; the tube "
          "ends at the left-side port", max(h2_hits) < 1.0 and abs(tube_end - (-p.W / 2 - 30.0)) < 0.5,
          f"overlap {max(h2_hits):.1f} mm3; tube end x {tube_end:.1f} (port stub end {-p.W / 2 - 30.0:.1f})")
    # the unit in the videos: second SiC-type housing mounted like the first (fit/v9_furnace.py, fit/v9_silhouette.py)
    vw = swivel_geometry(p, "video")
    vx, vy = vw["axis"]
    t = math.radians(-vw["swap_deg"])
    hx, hy = p.xs + p.f2_dx - vx, p.ys + p.f2_dy - vy
    land = math.hypot(vx + hx * math.cos(t) - hy * math.sin(t) - p.xs, vy + hx * math.sin(t) + hy * math.cos(t) - p.ys)
    v_hits = []
    for st in ("closed", "raised_swapped", "swapped"):
        vp = build_parts(p, st, config="video")
        a_ = cq.Compound.makeCompound([vp[k].shape for k in ("f1_ring_bot", "f1_band", "f1_ring_top", "f1_cap")])
        b_ = cq.Compound.makeCompound([vp[k].shape for k in ("f2_ring_bot", "f2_band", "f2_ring_top", "f2_cap")])
        rest = cq.Compound.makeCompound([vp[k].shape for k in ("tower", "body", "support_tube", "pushrod",
                                                                "sample_container", "meas_head", "flange")])
        v_hits.append(a_.intersect(b_).Volume() + a_.intersect(rest).Volume() + b_.intersect(rest).Volume())
    for k in range(11):      # the swing at full lift, as for the render layout
        mid = build_parts(p, lift=p.hoist_travel, swivel=vw["swap_deg"] * -k / 10, config="video")
        moving = cq.Compound.makeCompound([mid[n].shape for n in mid if n.startswith(("f1_", "f2_"))])
        lifted = cq.Compound.makeCompound([fixed] + [mid[n].shape for n in ("tower", "tower_cap", "lift_column")])
        v_hits.append(moving.intersect(lifted).Volume())
    lcv = loading_corridor(p, config="video")
    check("video unit (two SiC-type housings): the swap puts the second housing where the first sits closed, and "
          "the furnaces clear each other, the tower, the body and the holder closed, raised and swapped, and the "
          "swing at full lift; a Ø50 loading corridor opens part way",
          land < 0.5 and max(v_hits) < 1.0 and lcv["clear_radius"] >= 25.0,
          f"landing {land:.2f} mm off; worst overlap {max(v_hits):.1f} mm3; axis ({vx:.1f}, {vy:.1f}), swap "
          f"{vw['swap_deg']:.1f} deg (render layout {sw['swap_deg']:.1f}); corridor radius {lcv['clear_radius']:.1f} mm "
          f"at {lcv['best_turn_deg']:.1f} deg")
    return ok, rows


def build(source: str = "auto", p: P = P(), state: str = "closed", config: str = "supreme", h2: bool = False,
          markings: bool = False):
    """(cadquery.Workplane of the instrument, source used), as libcad.part() expects. markings=True adds the
    bezel's lettering."""
    if source == "vendor":
        raise FileNotFoundError("NETZSCH publishes no CAD for the TMA 512; only the reconstruction exists")
    if source not in ("auto", "drawing"):
        raise ValueError(source)
    parts = build_parts(p, state, h2=h2, config=config, markings=markings)
    comp = cq.Compound.makeCompound([v.shape for v in parts.values()])
    return cq.Workplane("XY").add(comp), "drawing"


DATUMS = datums(P())


def export_step(p: P, out: Path) -> list:
    """One STEP per state, one named, colored solid per part (cq.Assembly)."""
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for state, cfg, h2 in (("closed", "supreme", False), ("raised", "supreme", False), ("swapped", "supreme", False),
                           ("closed", "supreme", True), ("closed", "select", True), ("raised_swapped", "video", False)):
        parts = build_parts(p, state, h2=h2, config=cfg)
        assy = cq.Assembly(name=f"TMA512_{cfg}_{state}")
        for k, v in parts.items():
            assy.add(v.shape, name=k, color=cq.Color(*v.color))
        tag = f"{cfg}_{state}" + ("_h2" if h2 else "")
        f = out / f"TMA512_{tag}_recon_revA.step"
        assy.save(str(f), exportType="STEP")
        files.append(f)
    return files


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--step", type=Path, default=None)
    ap.add_argument("--json", type=Path, default=None)
    a = ap.parse_args(argv)
    p = P()
    ok, rows = run_checks(p)
    print(json.dumps(datums(p), indent=1))
    if a.json:
        a.json.write_text(json.dumps({"ok": ok, "rows": rows, "params": asdict(p), "datums": datums(p)}, indent=1))
    if a.step:
        for f in export_step(p, a.step):
            print("wrote", f)
    print("ALL CHECKS PASS" if ok else "CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
