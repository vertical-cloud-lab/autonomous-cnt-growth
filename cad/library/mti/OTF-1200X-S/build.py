#!/usr/bin/env python3
"""MTI Corporation OTF-1200X-S compact split tube furnace, 1 in. tube, 110 V (SKU OTF1200XS25V110; G1).

A reconstruction: MTI publishes no CAD. Every dimension below names its source and a confidence in
SRC (and in part.yaml): MTI's product page (overall size closed and open, heated zone, tube), MTI's
heating-module page (dimensioned drawing of the chamber and of the liner), a pinhole-camera fit to
MTI's 5712 x 3808 front product photo (chamber height, split, chamfer, base width and heights), the
rear photo on the module page (hinges, power inlet, vents), the open-lid photos (liner, hinge side)
and the OTF-1200X-S50-LVT operational manual (flange and tube installation).

Frame (mm): origin on the tube axis at the center of the heated zone. +X along the tube, left to right
seen from the control panel; +Y from the front (control panel, -Y) to the rear (hinges, +Y); +Z up.
The furnace stands on its feet at z = -AXIS_Z.

    build(source="auto", open_deg=0) -> (cadquery.Workplane, "drawing")   # cad/library/libcad.py convention
    assembly(open_deg=0)    -> cadquery.Workplane, one compound of every part
    build_parts(open_deg)   -> {name: {"shape", "color", "material", "group"}} for renders and checks
    DATUMS / datums()       -> named mating datums (tube axis, tube ports, heated zone, feet, hinge axis ...)

    python build.py --render render.png --step /tmp/otf.step      # CadQuery 2.8 on Python 3.12
"""
from __future__ import annotations

import argparse
import math
from dataclasses import dataclass, asdict, replace
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class P:
    # ---- overall (MTI product page, DIMENSION tab, read 2026-12-10)
    overall_closed: tuple = (350.0, 390.0, 400.0)   # L x W x H, lid closed
    overall_open: tuple = (350.0, 440.0, 560.0)     # lid open
    # ---- heating chamber (the "heating module", O1200SMD / OTF1200X-S-H)
    ch_L: float = 330.0        # along the tube: MTI module drawing (330 mm)
    ch_D: float = 270.0        # front to back: MTI module drawing (270 mm)
    ch_H: float = 216.4        # photo fit (rms 4.2 px); MTI's older module drawing says 230
    ch_split: float = 99.2     # split plane (= tube axis) above the chamber bottom: photo fit
    ch_chamfer: float = 20.8   # 45 deg bevel, top front edge of the lid: photo fit
    ch_bot_chamfer: float = 5.0  # bottom front edge bevel: photo (crop), low confidence
    endcap_t: float = 35.0     # blue end cap thickness along X: front photo (206 of 1920 px)
    endcap_bore_d: float = 50.0  # end cap bore: MTI module drawing ("I.D 50 mm")
    wall: float = 1.5          # sheet-metal skin (agent-proposed, typical)
    split_plate_t: float = 1.0     # stainless plates on the split faces (open-lid photo; thickness agent-proposed)
    split_plate_edge: float = 12.0 # beige shell edge left outside each plate (open-lid photo, low)
    # ---- liner (fibrous alumina), MTI module drawing "OTF-1200X-S Module Dimension"
    liner_L: float = 280.0
    liner_D: float = 190.0
    cavity_d: float = 85.0     # heating cavity width (drawing) -> modeled as an 85 mm bore
    heated_L: float = 200.0    # heating zone 8 in. (200 mm): MTI product page
    uniform_L: float = 60.0    # uniform zone 60 mm (+/-2 C) at 600 C: MTI product page
    liner_channel_d: float = 26.0  # tube channel through the liner ends: drawing labels 25 mm for the
                                   # 1 in. option; 26 so a 25.5 mm (max OD) tube clears (agent-proposed)
    # ---- base (controller box)
    base_W: float = 347.7      # photo fit (rms 4.2 px); MTI's L is 350
    base_D: float = 390.0      # MTI closed W 390, from the base's lower front edge to its rear
    ch_setback: float = 50.0   # chamber front face behind the base's lower front edge: MTI open W 440
                               # with the hinge axis 5 mm behind the chamber and the lid 117 mm tall
    front_incline_top: float = 24.0   # the control panel face leans back: top edge 24 mm behind the
                                      # bottom edge (photo fit; 11 deg)
    foot_h: float = 23.5       # photo fit: the base's lower front edge at 23.7 mm; feet set back, partly hidden
    foot_d: float = 30.0       # photo, low confidence
    foot_inset: float = 32.0   # foot center from the front, rear and side faces (photo, low)
    plate_top: float = 162.1   # top of the base's blue top plate above the floor: photo fit
    plate_t: float = 1.5
    plate_lip: float = 16.3    # front lip of the top plate, down to the panel face's top edge (145.8): fit
    standoff_h: float = 21.5   # chamber bottom above the plate: 400 - 216.4 - 162.1 (cooling-air gap)
    standoff_d: float = 12.0
    # ---- front panel (front photo, positions from the base's left edge; low to medium confidence)
    panel_inset_x: float = 21.5
    panel_top_below: float = 19.0   # below the top of the beige front
    panel_h: float = 76.0
    panel_depth: float = 4.0
    ctrl_w: float = 96.0       # 1/8 DIN 96 x 48 controller, bezel drawn 100 x 52 (photo aspect)
    ctrl_h: float = 48.0
    # ---- hardware
    hinge_x: float = 80.0      # hinge centers at +/-80 mm: module rear photo
    hinge_w: float = 56.0
    hinge_leaf_h: float = 34.0
    hinge_axis_back: float = 5.0   # knuckle axis behind the chamber's rear face
    latch_w: float = 33.0      # draw latch: front photo, 190 px wide, 39 mm above and 28 mm below the split
    latch_up: float = 39.0
    latch_down: float = 28.0
    latch_proud: float = 13.0
    tbox: tuple = (22.9, 52.6, 66.3)   # terminal box on the +X end cap (x, y, z): ray-cast fit, low
    tbox_front_y: float = -158.4       # its front face (chamber front is -135): ray-cast fit, low
    tbox_bottom_z: float = -45.6       # its bottom, relative to the tube axis: ray-cast fit, low
    conduit_d: float = 16.0
    estop_d: float = 40.0
    # ---- tube shipped with the 1 in. option (spare in this design)
    tube_od: float = 25.0
    tube_id: float = 20.5
    tube_L: float = 450.0      # MTI page: 25 OD x 20.5 ID x 450 L


SRC = {   # dimension -> (source, confidence)
    "overall_closed": ("MTI product page, DIMENSION tab: 350 x 390 x 400 mm (L x W x H), lid closed", "high"),
    "overall_open": ("MTI product page, DIMENSION tab: 350 x 440 x 560 mm, lid open", "high"),
    "ch_L": ("MTI heating-module page, drawing OTF1200_ModuleSize.jpg: 330 mm", "high"),
    "ch_D": ("MTI heating-module page, drawing: 270 mm", "high"),
    "ch_H": ("pinhole-camera fit to MTI's front photo (12 points, rms 4.2 px = 0.9 mm, max 6.9 px = 1.5 mm): 216.4 mm; MTI's older module drawing says 230 (fits at 15 px rms)", "medium"),
    "ch_split": ("camera fit: 99.2 mm, giving the tube axis 282.8 mm above the floor (282.7 to 282.8 for setbacks of 40 to 60 mm); cross-checks: MTI open height 560 - 270 depth - 5 hinge = 285; flange silhouettes in the same photo put the tube 3.0 to 4.2 mm higher (286)", "medium"),
    "ch_chamfer": ("camera fit: 20.8 mm (the bright bevel band)", "medium"),
    "ch_bot_chamfer": ("front photo crop, bottom edge band", "low"),
    "endcap_t": ("front photo: end cap 206 px of 1920 px across the chamber", "medium"),
    "endcap_bore_d": ("MTI module drawing: I.D 50 mm (2 in. standard module; the 1 in. module's end-cap bore is not shown)", "medium"),
    "liner_L": ("MTI module page drawing OTF-1200X--S-dimension1.jpg: 280 mm", "high"),
    "liner_D": ("same drawing: 190 mm", "high"),
    "cavity_d": ("same drawing: 85 mm", "high"),
    "heated_L": ("MTI product page: heating zone 8 in. (200 mm), single zone", "high"),
    "uniform_L": ("MTI product page: uniform temp zone 2.3 in. (60 mm) (+/-2 C) at 600 C", "high"),
    "liner_channel_d": ("drawing labels 25 mm (1 in. option); 26 mm modeled for the tube's 25.5 mm max OD", "medium"),
    "base_W": ("camera fit with the inclined panel face: 347.7 mm (342.9 to 352.4 for setbacks of 60 to 40 mm); MTI L 350", "medium"),
    "base_D": ("MTI closed W 390 mm less 5 mm of front protrusions (bezel, lip): agent split of MTI's number", "medium"),
    "ch_setback": ("MTI open W 440 = setback + 270 + 5 (hinge) + 117 (lid at 90 deg) -> 48; photo shows the plate's top in front of the chamber", "medium"),
    "foot_h": ("front photo: feet set back and partly hidden below the base; camera fit puts the base front's lower edge at 23.7 mm", "low"),
    "plate_top": ("camera fit: 162.1 mm; panel face 23.7 to 145.8 mm, leaning back 24 mm (11 deg)", "medium"),
    "plate_lip": ("camera fit: lip from the plate top (162.1) down to the panel face's top edge (145.8)", "medium"),
    "standoff_h": ("closed height 400 - chamber 216.4 - plate 162.1 = 21.5; standoffs visible in the front photo", "medium"),
    "front_incline_top": ("camera fit: the control-panel face leans back 24.0 mm over its height (11.1 deg); rms fell from 6.5 to 4.2 px when added", "medium"),
    "tc_connector": ("older MTI photo of the module: yellow thermocouple connector on the -X end cap of the lid, rear half; not visible in the current front photo", "low"),
    "front_panel": ("front photo, positions scaled from the base width; controller 96 x 48 by aspect", "low"),
    "hinge": ("MTI module rear photo OTF1200_ModuleB.jpg: two butt hinges, 4 screws each, at about +/-80 mm, 56 x 68 mm", "medium"),
    "latch": ("front and open photos: chrome draw latch, lever on the lid, keeper on the lower half", "medium"),
    "terminal_box": ("front photo: blue box on the +X end cap, corrugated conduit to the base's +X side", "low"),
    "estop": ("front photo: red mushroom button on the base's +X side face", "low"),
    "power_inlet": ("MTI module rear photo: IEC inlet with fuse on the base's rear, +X side", "low"),
    "split_plates": ("MTI's open-lid photo (dimension tab): a stainless plate with two staggered rows of slots in front of and behind the liner, in both halves", "low"),
    "vents": ("photos: 3 rows x 10 slots on the lid top; vertical slots on the base's rear", "low"),
    "tube": ("MTI product page: 1 in. option, 25 mm OD x 20.5 mm ID x 450 mm L quartz tube", "high"),
}

C = {"blue": "#5f8fc4", "beige": "#ddd2b4", "liner": "#f4f1ea", "chrome": "#c9ced3", "dark": "#2f3337",
     "rubber": "#26282a", "panel": "#3a3f45", "red": "#c8262b", "green": "#2e9a46", "yellow": "#f0c419",
     "quartz": "#cfe8f3", "steel": "#9aa3ab"}

AXIS_Z_DEFAULT = None   # computed in geometry()


def geometry(p: P = P()) -> dict:
    """Derived positions in the furnace frame."""
    ch_bot = -p.ch_split
    ch_top = p.ch_H - p.ch_split
    axis_z = p.plate_top + p.standoff_h + p.ch_split          # tube axis above the floor
    ch_front, ch_rear = -p.ch_D / 2, p.ch_D / 2                # bore assumed centered front to back
    base_front = ch_front - p.ch_setback
    return {"ch_bot": ch_bot, "ch_top": ch_top, "axis_z": axis_z, "floor": -axis_z,
            "ch_front": ch_front, "ch_rear": ch_rear, "base_front": base_front,
            "base_rear": base_front + p.base_D, "plate_top": p.plate_top - axis_z,
            "hinge_y": ch_rear + p.hinge_axis_back, "hinge_z": 0.0}


# ------------------------------------------------------------------ primitive helpers
def box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(r, p0, d, h) -> cq.Workplane:
    return cq.Workplane(cq.Solid.makeCylinder(r, h, cq.Vector(*p0), cq.Vector(*d)))


def chamfer_prism_x(x0, x1, y0, y1, z0, z1, top_front=0.0, bot_front=0.0) -> cq.Workplane:
    """Box along X whose front (-Y) top and bottom edges are 45 deg bevels; profile drawn in YZ."""
    pts = [(y0, z0 + bot_front), (y0 + bot_front, z0), (y1, z0), (y1, z1), (y0 + top_front, z1), (y0, z1 - top_front)]
    pts = [q for i, q in enumerate(pts) if i == 0 or q != pts[i - 1]]
    wp = cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(pts).close().extrude(x1 - x0)
    return wp


# ------------------------------------------------------------------ parts
def _chamber_half(p: P, g: dict, upper: bool) -> dict:
    """One half of the split chamber: shell, two end caps, liner; cut by the bore and the cavity."""
    out = {}
    z0, z1 = (0.0, g["ch_top"]) if upper else (g["ch_bot"], 0.0)
    tf = p.ch_chamfer if upper else 0.0
    bf = 0.0 if upper else p.ch_bot_chamfer
    y0, y1 = g["ch_front"], g["ch_rear"]
    xe = p.ch_L / 2
    # pocket for the liner and its steel can: the casing is a skin around a hollow
    inner = box(-p.liner_L / 2, p.liner_L / 2, -p.liner_D / 2, p.liner_D / 2,
                (z0 if not upper else 0.0) + (p.wall if not upper else 0.0) - (0.0 if not upper else 0.0),
                z1 - (p.wall if upper else 0.0))
    bore = cyl(p.endcap_bore_d / 2, (-xe - 1, 0, 0), (1, 0, 0), p.ch_L + 2)
    for side, (xa, xb) in (("L", (-xe, -xe + p.endcap_t)), ("R", (xe - p.endcap_t, xe))):
        cap = chamfer_prism_x(xa, xb, y0, y1, z0, z1, tf, bf).cut(bore)
        cap = cap.cut(inner)
        out[f"endcap_{side}_{'lid' if upper else 'body'}"] = (cap, "blue", "painted steel")
    shell = chamfer_prism_x(-xe + p.endcap_t, xe - p.endcap_t, y0, y1, z0, z1, tf, bf)
    shell = shell.cut(inner).cut(bore)
    if upper:   # vent slots, 3 rows x 10, on the lid's top (photos), angled 25 deg
        slots = None
        for row, yy in enumerate((25.0, 60.0, 95.0)):
            for k in range(10):
                xx = -99.0 + k * 22.0 + (row - 1) * 4.0
                s = (cq.Workplane("XY").slot2D(16.0, 4.0, angle=90 - 25).extrude(p.wall + 2)
                     .translate((xx, yy, g["ch_top"] - p.wall - 1)))
                slots = s if slots is None else slots.union(s)
        shell = shell.cut(slots)
    # stainless plates on the split face, in front of and behind the liner, each with two staggered rows
    # of slots (MTI's open-lid photo); 1 mm thick, set flush into the shell's split face
    zs0, zs1 = (0.0, p.split_plate_t) if upper else (-p.split_plate_t, 0.0)
    xa, xb = -xe + p.endcap_t, xe - p.endcap_t
    plates = None
    for ya, yb in ((y0 + p.split_plate_edge, -p.liner_D / 2), (p.liner_D / 2, y1 - p.split_plate_edge)):
        plate = box(xa, xb, ya, yb, zs0, zs1)
        shell = shell.cut(box(xa, xb, ya, yb, zs0, zs1))
        for row, ym in enumerate((ya + (yb - ya) / 3, ya + 2 * (yb - ya) / 3)):
            for k in range(11):
                xx = -110.0 + 22.0 * k + (11.0 if row else 0.0)
                if abs(xx) < 118.0:
                    plate = plate.cut(box(xx - 8.0, xx + 8.0, ym - 1.5, ym + 1.5, zs0 - 1, zs1 + 1))
        plates = plate if plates is None else plates.union(plate)
    out["split_plates_lid" if upper else "split_plates_body"] = (plates, "steel", "stainless steel")
    out["shell_lid" if upper else "shell_body"] = (shell, "beige", "painted steel")
    # liner: fibrous alumina block, heated cavity (85 mm, 200 mm long) and the tube channels at its ends
    lz0, lz1 = (0.0, z1 - p.wall) if upper else (z0 + p.wall, 0.0)
    liner = box(-p.liner_L / 2, p.liner_L / 2, -p.liner_D / 2, p.liner_D / 2, lz0, lz1)
    liner = liner.cut(cyl(p.cavity_d / 2, (-p.heated_L / 2, 0, 0), (1, 0, 0), p.heated_L))
    liner = liner.cut(cyl(p.liner_channel_d / 2, (-p.liner_L / 2 - 1, 0, 0), (1, 0, 0), p.liner_L + 2))
    # element grooves: four per half, along X in the cavity wall (open-lid photos show coils in grooves)
    for ang in (35, 70, 110, 145):
        a = math.radians(ang if upper else -ang)
        cy_, cz_ = (p.cavity_d / 2 + 2.0) * math.cos(a), (p.cavity_d / 2 + 2.0) * math.sin(a)
        liner = liner.cut(cyl(3.5, (-p.heated_L / 2 + 6, cy_, cz_), (1, 0, 0), p.heated_L - 12))
    out["liner_lid" if upper else "liner_body"] = (liner, "liner", "fibrous alumina")
    return out


def _hinges(p: P, g: dict) -> dict:
    out = {}
    yh = g["hinge_y"]
    for side, xc in (("L", -p.hinge_x), ("R", p.hinge_x)):
        x0, x1 = xc - p.hinge_w / 2, xc + p.hinge_w / 2
        leaf_b = box(x0, x1, g["ch_rear"], g["ch_rear"] + 2.0, -p.hinge_leaf_h, -1.0)
        leaf_t = box(x0, x1, g["ch_rear"], g["ch_rear"] + 2.0, 1.0, p.hinge_leaf_h)
        knuckle = cyl(4.0, (x0, yh, 0.0), (1, 0, 0), p.hinge_w)
        for zz in (-p.hinge_leaf_h + 9, p.hinge_leaf_h - 9):    # 4 screw heads per hinge (rear photo)
            for dx in (-p.hinge_w / 2 + 11, p.hinge_w / 2 - 11):
                head = cyl(3.5, (xc + dx, g["ch_rear"] + 2.0, zz), (0, 1, 0), 2.5)
                if zz < 0:
                    leaf_b = leaf_b.union(head)
                else:
                    leaf_t = leaf_t.union(head)
        # the knuckle is split at the hinge center with a 0.5 mm gap: the body leaf carries the -X half,
        # the lid leaf the +X half; each leaf is relieved 0.5 mm around the other leaf's knuckle
        k_body = knuckle.intersect(box(x0, xc - 0.25, yh - 5, yh + 5, -5, 5))
        k_lid = knuckle.intersect(box(xc + 0.25, x1, yh - 5, yh + 5, -5, 5))
        leaf_b = leaf_b.cut(cyl(4.5, (xc - 0.25, yh, 0.0), (1, 0, 0), p.hinge_w / 2 + 0.25))
        leaf_t = leaf_t.cut(cyl(4.5, (x0, yh, 0.0), (1, 0, 0), p.hinge_w / 2 + 0.25))
        out[f"hinge_{side}_body"] = (leaf_b.union(k_body), "chrome", "steel")
        out[f"hinge_{side}_lid"] = (leaf_t.union(k_lid), "chrome", "steel")
    return out


def _latch(p: P, g: dict) -> dict:
    y0 = g["ch_front"]
    w = p.latch_w
    lever = (box(-w / 2, w / 2, y0 - p.latch_proud, y0, 4.0, p.latch_up)
             .edges("|Y").fillet(3.0)
             .union(box(-w / 2 + 6, w / 2 - 6, y0 - p.latch_proud + 2, y0 - 2, -p.latch_down + 9.0, 6.0)))
    # the strap's lower end bears on the keeper's top face (the draw latch pulls the lid down on it)
    keeper = box(-w / 2 + 4, w / 2 - 4, y0 - 6.0, y0, -p.latch_down, -p.latch_down + 9.0)
    return {"latch_lever": (lever, "chrome", "stainless steel"), "latch_keeper": (keeper, "chrome", "stainless steel")}


def _base(p: P, g: dict) -> dict:
    """Controller box: sheet-metal body whose front (control panel) face leans back 11 deg, blue top
    plate with a front lip, feet, front-panel devices on the inclined face, E-stop, rear inlet and vents."""
    out = {}
    fl = g["floor"]
    x0, x1 = -p.base_W / 2, p.base_W / 2
    yf, yr = g["base_front"], g["base_rear"]
    zb0, zt = fl + p.foot_h, g["plate_top"]
    zft = zt - p.plate_lip                      # top edge of the inclined front face
    dy = p.front_incline_top
    incl = math.atan2(dy, zft - zb0)            # lean-back angle of the panel face
    prof = [(yf, zb0), (yr, zb0), (yr, zt - p.plate_t), (yf + dy, zt - p.plate_t), (yf + dy, zft)]
    body = cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(prof).close().extrude(p.base_W)

    def on_face(shape, s_up, depth=0.0):
        """Place a shape built in a local frame (x across, -y out of the face, z up the face) on the
        inclined face, s_up mm up the face from its lower edge."""
        return (shape.rotate((0, 0, 0), (1, 0, 0), -math.degrees(incl))
                .translate((0, yf + math.sin(incl) * s_up + depth, zb0 + math.cos(incl) * s_up)))

    face_len = math.hypot(dy, zft - zb0)
    s_top = face_len - p.panel_top_below
    s_bot = s_top - p.panel_h
    px0, px1 = x0 + p.panel_inset_x, x1 - p.panel_inset_x
    recess = on_face(box(px0, px1, -1.0, p.panel_depth, s_bot, s_top).edges("|Y").fillet(8.0), 0.0)
    body = body.cut(recess)
    for zc in (zb0 + 40.0, zb0 + 92.0):         # rear vent slots, two rows of 12 (module rear photo)
        for k in range(12):
            xx = x0 + 62.0 + k * 14.0
            body = body.cut(box(xx - 2.5, xx + 2.5, yr - 2, yr + 1, zc - 18, zc + 18))
    out["base_body"] = (body, "beige", "painted steel")
    out["base_panel"] = (on_face(box(px0, px1, p.panel_depth - 1.0, p.panel_depth, s_bot, s_top).edges("|Y").fillet(8.0), 0.0),
                         "panel", "printed overlay")
    plate = box(x0 - 1.0, x1 + 1.0, yf + dy - 3.0, yr, zt - p.plate_t, zt)
    plate = plate.union(box(x0 - 1.0, x1 + 1.0, yf + dy - 3.0, yf + dy - 1.5, zft, zt))
    out["base_top_plate"] = (plate, "blue", "painted steel")
    feet = None
    for fx in (x0 + p.foot_inset, x1 - p.foot_inset):
        for fy in (yf + p.foot_inset, yr - p.foot_inset):
            f = cyl(p.foot_d / 2, (fx, fy, fl), (0, 0, 1), p.foot_h)
            feet = f if feet is None else feet.union(f)
    out["feet"] = (feet, "rubber", "rubber")
    # front-panel devices (front photo; positions from the base's left edge, scaled to its width)
    k = p.base_W / 341.0
    sc = s_bot + p.panel_h * 0.46
    yv = p.panel_depth - 1.0                    # panel surface in the local frame
    cx = x0 + (23.6 + 50.0) * k
    out["controller"] = (on_face(box(cx - 50.0, cx + 50.0, yv - 6.0, yv, sc - 26.0, sc + 26.0), 0.0),
                         "dark", "96 x 48 controller")
    out["db9"] = (on_face(box(x0 + 128.0 * k, x0 + 128.0 * k + 12.0, yv - 5.0, yv, sc - 15.5, sc + 15.5), 0.0),
                  "steel", "DE-9 shell")
    for name, xm, col in (("button_heat_off", 180.5, "red"), ("button_heat_ready", 215.8, "green"),
                          ("lamp_power", 254.5, "red")):
        b = cyl(14.0, (x0 + xm * k, yv, sc - 3.0), (0, -1, 0), 4.0).union(
            cyl(11.0, (x0 + xm * k, yv - 4.0, sc - 3.0), (0, -1, 0), 8.0))
        out[name] = (on_face(b, 0.0), col, "22 mm pilot device")
    out["main_switch"] = (on_face(box(x0 + 281.0 * k, x0 + 304.0 * k, yv - 9.0, yv, sc - 15.0, sc + 15.0), 0.0),
                          "red", "rocker switch")
    ey, ez = yf + 48.3, fl + 87.3                 # E-stop on the +X side face: ray-cast fit, low
    out["estop"] = (cyl(p.estop_d / 2, (x1 + 12.0, ey, ez), (1, 0, 0), 12.0), "red", "E-stop mushroom head")
    out["estop_collar"] = (cyl(16.0, (x1, ey, ez), (1, 0, 0), 12.0), "yellow", "E-stop collar")
    out["power_inlet"] = (box(x1 - 95.0, x1 - 65.0, yr, yr + 3.0, zb0 + 30.0, zb0 + 75.0), "dark", "IEC C14 inlet")
    return out


def _chamber_extras(p: P, g: dict) -> dict:
    """Terminal box, conduit, standoffs and the thermocouple connector. Positions solved by casting
    rays through the camera fitted to MTI's front photo (low confidence: one view)."""
    out = {}
    xe = p.ch_L / 2
    tx, ty, tz = p.tbox
    by0, bz0 = p.tbox_front_y, p.tbox_bottom_z
    # the box is outboard of the end caps (x > 165), so it may straddle the split and the lid still opens
    tb = box(xe, xe + tx, by0, by0 + ty, bz0, bz0 + tz).edges("|X").fillet(2.0)
    tb = tb.union(cyl(4.0, (xe + tx, by0 + 10.0, bz0 + tz - 12.0), (1, 0, 0), 5.0))     # two cover screws
    tb = tb.union(cyl(4.0, (xe + tx, by0 + 25.0, bz0 + tz - 22.0), (1, 0, 0), 5.0))
    out["terminal_box"] = (tb, "blue", "painted steel")
    gl1 = cyl(9.0, (xe + 12.0, by0 + 22.0, bz0), (0, 0, -1), 16.0)                      # gland under the box
    x_side = p.base_W / 2
    gl2 = cyl(10.0, (x_side, g["base_front"] + 40.0, g["floor"] + 133.6), (1, 0, 0), 14.0)  # gland on the base side
    out["conduit_glands"] = (gl1.union(gl2), "rubber", "nylon cable gland")
    pts = [(xe + 12.0, by0 + 22.0, bz0 - 16.0), (xe + 20.0, by0 + 32.0, bz0 - 52.0),
           (x_side + 45.0, -103.0, -144.0), (x_side + 30.0, g["base_front"] + 40.0, g["floor"] + 133.6),
           (x_side + 14.0, g["base_front"] + 40.0, g["floor"] + 133.6)]
    path = cq.Workplane("XY").spline(pts, tangents=[(0, 0, -1), (-1, 0, 0)], includeCurrent=False)
    v0 = cq.Vector(*pts[0])
    prof = cq.Workplane(cq.Plane(origin=v0, xDir=cq.Vector(1, 0, 0), normal=cq.Vector(0, 0, -1))).circle(p.conduit_d / 2)
    try:
        conduit = prof.sweep(path, transition="round")
        assert conduit.val().isValid()
    except Exception:
        conduit = cyl(p.conduit_d / 2, pts[0], (0, 0, -1), 40.0)
    out["conduit"] = (conduit, "rubber", "corrugated conduit, drawn smooth")
    st = None
    for sx in (-103.0, 103.0):       # standoffs under the chamber (front photo), cooling-air gap
        for sy in (g["ch_front"] + 35.0, g["ch_rear"] - 35.0):
            sd = cyl(p.standoff_d / 2, (sx, sy, g["plate_top"]), (0, 0, 1), p.standoff_h)
            st = sd if st is None else st.union(sd)
    out["standoffs"] = (st, "steel", "steel")
    # yellow mini thermocouple connector on the lid's -X end cap, rear half (MTI's closed 3/4 photo only)
    out["tc_connector"] = (box(-xe - 14.0, -xe, 20.0, 45.0, 38.0, 56.0), "yellow", "mini TC connector")
    return out


def _lid_parts(p: P, g: dict) -> dict:
    out = {}
    out.update({k: v for k, v in _chamber_half(p, g, upper=True).items()})
    out.update({k: v for k, v in _latch(p, g).items() if k == "latch_lever"})
    out.update({k: v for k, v in _hinges(p, g).items() if k.endswith("_lid")})
    out["tc_connector"] = _chamber_extras(p, g)["tc_connector"]
    return out


def tube_part(p: P = P(), length: float | None = None) -> cq.Workplane:
    L = p.tube_L if length is None else length
    return (cq.Workplane("YZ").circle(p.tube_od / 2).circle(p.tube_id / 2).extrude(L).translate((-L / 2, 0, 0)))


def build_parts(open_deg: float = 0.0, p: P = P(), include_tube: bool = False) -> dict:
    """Every part as {"shape", "color", "material", "group"}; the lid group turns open_deg about the hinge axis."""
    g = geometry(p)
    parts = {}

    def add(d, group):
        for k, (s, col, mat) in d.items():
            parts[k] = {"shape": s, "color": C[col], "material": mat, "group": group}

    add(_base(p, g), "base")
    body = _chamber_half(p, g, upper=False)
    add(body, "chamber_body")
    add({k: v for k, v in _latch(p, g).items() if k == "latch_keeper"}, "chamber_body")
    add({k: v for k, v in _hinges(p, g).items() if k.endswith("_body")}, "chamber_body")
    ex = _chamber_extras(p, g)
    add({k: v for k, v in ex.items() if k != "tc_connector"}, "chamber_body")
    lid = _lid_parts(p, g)
    if open_deg:
        # opening turns the lid's front up and back about the hinge axis (parallel to X)
        for k, v in lid.items():
            s, col, mat = v
            lid[k] = (s.rotate((0, g["hinge_y"], g["hinge_z"]), (1, g["hinge_y"], g["hinge_z"]), -open_deg), col, mat)
    add(lid, "lid")
    if include_tube:
        parts["tube"] = {"shape": tube_part(p), "color": C["quartz"], "material": "fused quartz", "group": "tube"}
    return parts


def build(source: str = "auto", open_deg: float = 0.0, p: P = P(), include_tube: bool = False):
    """(workplane, source used), as cad/library/libcad.py expects. MTI publishes no CAD for this furnace,
    so the source is always this reconstruction ("drawing")."""
    if source not in ("auto", "vendor", "drawing"):
        raise ValueError(source)
    if source == "vendor":
        raise FileNotFoundError("MTI publishes no CAD for the OTF-1200X-S; use the reconstruction")
    return assembly(open_deg, p, include_tube), "drawing"


def assembly(open_deg: float = 0.0, p: P = P(), include_tube: bool = False) -> cq.Workplane:
    """One compound of every part (closed by default)."""
    parts = build_parts(open_deg, p, include_tube)
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([v["shape"].val() for v in parts.values()])])


def datums(p: P = P()) -> dict:
    """Named mating datums in the furnace frame (mm)."""
    g = geometry(p)
    xe = p.ch_L / 2
    feet = [(sx * (p.base_W / 2 - p.foot_inset), y, g["floor"])
            for sx in (-1, 1) for y in (g["base_front"] + p.foot_inset, g["base_rear"] - p.foot_inset)]
    return {
        "tube_axis": {"point": (0.0, 0.0, 0.0), "direction": (1.0, 0.0, 0.0), "height_above_floor": round(g["axis_z"], 1)},
        "heated_zone": {"x": (-p.heated_L / 2, p.heated_L / 2), "center": (0.0, 0.0, 0.0)},
        "uniform_zone_600C": {"x": (-p.uniform_L / 2, p.uniform_L / 2)},
        "tube_port_left": {"point": (-xe, 0.0, 0.0), "normal": (-1.0, 0.0, 0.0), "bore_d": p.endcap_bore_d,
                           "liner_channel_d": p.liner_channel_d},
        "tube_port_right": {"point": (xe, 0.0, 0.0), "normal": (1.0, 0.0, 0.0), "bore_d": p.endcap_bore_d,
                            "liner_channel_d": p.liner_channel_d},
        "shipped_tube_ends": {"x": (-p.tube_L / 2, p.tube_L / 2), "note": "450 mm tube centered (MTI); spare here"},
        "feet": feet,
        "foot_d": p.foot_d,
        "floor_plane_z": g["floor"],
        "base_footprint": {"x": (-p.base_W / 2, p.base_W / 2), "y": (g["base_front"], g["base_rear"])},
        "base_front_face_y": g["base_front"],
        "chamber_box": {"x": (-xe, xe), "y": (g["ch_front"], g["ch_rear"]), "z": (g["ch_bot"], g["ch_top"])},
        "split_plane_z": 0.0,
        "hinge_axis": {"point": (0.0, g["hinge_y"], g["hinge_z"]), "direction": (1.0, 0.0, 0.0),
                       "open_angle_max_deg": 90.0},
        "latch": {"point": (0.0, g["ch_front"] - p.latch_proud, 0.0)},
        "power_inlet": {"point": (p.base_W / 2 - 80.0, g["base_rear"], g["floor"] + p.foot_h + 52.0), "type": "IEC C14"},
        "conduit_entry_base": {"point": (p.base_W / 2, g["base_front"] + 40.0, g["floor"] + 133.6)},
        "terminal_box": {"x": (xe, xe + p.tbox[0]), "y": (p.tbox_front_y, p.tbox_front_y + p.tbox[1]),
                         "z": (p.tbox_bottom_z, p.tbox_bottom_z + p.tbox[2])},
    }


def check_interference(angles=(0, 15, 30, 45, 60, 75, 90), p: P = P(), tol_mm3: float = 1.0) -> list:
    """Exact OpenCascade booleans: every pair of parts closed, then the lid group against everything else
    through the swing, with the shipped tube in place. Returns [(angle, a, b, overlap_mm3)]; empty is a pass."""
    import itertools
    hits = []
    for ang in angles:
        parts = build_parts(ang, p, include_tube=True)
        sol = {k: v["shape"].val() for k, v in parts.items()}
        bb = {k: s.BoundingBox() for k, s in sol.items()}
        for a, b in itertools.combinations(parts, 2):
            if ang and (parts[a]["group"] == "lid") == (parts[b]["group"] == "lid"):
                continue                      # only the lid moves after the closed check
            A, B = bb[a], bb[b]
            if (A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin
                    or A.zmax < B.zmin or B.zmax < A.zmin):
                continue
            v = sol[a].intersect(sol[b]).Volume()
            if v > tol_mm3:
                hits.append((ang, a, b, round(v, 1)))
    return hits


DATUMS = datums()


def envelope(open_deg: float = 0.0, p: P = P()) -> tuple:
    """(L, W, H) bounding box of the drawn model, for the check against MTI's numbers."""
    bb = assembly(open_deg, p).val().BoundingBox()
    return bb.xlen, bb.ylen, bb.zlen, bb


# ------------------------------------------------------------------ render
def _mesh(shape, tol=0.4):
    import tempfile
    import pyvista as pv
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "m.stl"
        cq.exporters.export(shape, str(f), tolerance=tol, angularTolerance=0.25)
        return pv.read(str(f))


def render(path: Path, p: P = P(), size=(1600, 900)) -> None:
    """Two views side by side, closed and open, with the tube shipped with it; render, not a photo."""
    import pyvista as pv
    from PIL import Image, ImageDraw
    tiles = []
    for open_deg, cam in ((0.0, [(-700, -1250, 520), (0, 0, -60), (0, 0, 1)]),
                          (90.0, [(650, -1150, 700), (0, 40, -20), (0, 0, 1)])):
        parts = build_parts(open_deg, p, include_tube=True)
        pl = pv.Plotter(off_screen=True, window_size=(size[0] // 2, size[1] - 60))
        pl.set_background("white")
        for name, v in parts.items():
            m = _mesh(v["shape"])
            op = 0.45 if name == "tube" else 1.0
            pl.add_mesh(m, color=v["color"], opacity=op, smooth_shading=False, specular=0.25,
                        metallic=0.0, show_edges=False)
        pl.camera_position = cam
        pl.camera.view_angle = 30.0
        pl.reset_camera_clipping_range()
        pl.enable_anti_aliasing("ssaa")
        tiles.append(Image.fromarray(pl.screenshot(return_img=True)))
        pl.close()
    out = Image.new("RGB", size, "white")
    out.paste(tiles[0], (0, 60)); out.paste(tiles[1], (size[0] // 2, 60))
    d = ImageDraw.Draw(out)
    g = geometry(p)
    try:
        from PIL import ImageFont
        font = ImageFont.truetype("DejaVuSans.ttf", 17)
    except OSError:
        font = None
    d.text((14, 8), "MTI OTF-1200X-S (1 in. tube, 110 V): reconstruction from MTI's drawings, page dimensions and photos. "
                    "Render, not a photo.", fill="black", font=font)
    d.text((14, 32), f"Closed (left) and lid open 90 deg (right). Tube axis {g['axis_z']:.1f} mm above the floor; "
                     f"heated zone 200 mm; 25 x 20.5 x 450 mm tube as shipped.", fill="black", font=font)
    out.save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--open", type=float, default=0.0)
    ap.add_argument("--step", type=Path)
    ap.add_argument("--render", type=Path)
    ap.add_argument("--check", action="store_true", help="interference closed and through the lid swing; exit 1 on overlap")
    a = ap.parse_args()
    for od in (0.0, 90.0):
        L, W, H, bb = envelope(od)
        print(f"open {od:4.0f} deg: envelope L {L:.1f} W {W:.1f} H {H:.1f} mm "
              f"(x {bb.xmin:.1f}..{bb.xmax:.1f}, y {bb.ymin:.1f}..{bb.ymax:.1f}, z {bb.zmin:.1f}..{bb.zmax:.1f})")
    print("tube axis above floor:", round(geometry()["axis_z"], 1), "mm")
    if a.step:
        cq.exporters.export(assembly(a.open), str(a.step))
    if a.render:
        render(a.render)
    if a.check:
        hits = check_interference()
        print("interference, closed and lid at 15 to 90 deg, tube in place:", hits if hits else "none (pass)")
        raise SystemExit(1 if hits else 0)
