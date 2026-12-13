#!/usr/bin/env python3
"""MTI Corporation OTF-1200X-S compact split tube furnace, 1 in. tube, 110 V (SKU OTF1200XS25V110; G1).

A reconstruction: MTI publishes no CAD. Every dimension names its source and a confidence in SRC (and in
part.yaml). The 2026-12-10 ultra-fidelity run (RECONSTRUCTION.md beside this file) added: a sub-pixel
camera fit to MTI's 5712 x 3808 front photo (24 corners from gradient line fits), plane rectifications of
that photo's top face (28 vent slots) and panel face (controller, keys, DB9, buttons, labels, rocker),
structure from motion of a 1080p walk-around of a real OTF-1200X-S (WSU lab; f = 1909 px self-calibrated)
for the end caps, screws, liner and lid, MTI's heating-module photo (liner 280 x 190 x 95 + 95, cavity 85)
and MTI's two FL25 flange drawings (the 1 in. flange set; cad/library/mti/FL25).

Frame (mm): origin on the tube axis at the center of the heated zone. +X along the tube, left to right
seen from the control panel; +Y from the front (control panel, -Y) to the rear (hinges, +Y); +Z up.
The furnace stands on its feet at z = -AXIS_Z.

    build(source="auto", open_deg=0) -> (cadquery.Workplane, "drawing")   # cad/library/libcad.py convention
    assembly(open_deg=0, include_tube=False, flanges=False) -> cadquery.Workplane
    build_parts(open_deg, include_tube, flanges) -> {name: {"shape", "color", "material", "group"}}
    DATUMS / datums()       -> named mating datums (tube axis, tube ports, heated zone, feet, hinge axis ...)
    UNCERTAINTY             -> +/- (mm) on the fitted dimensions (part.yaml carries the same)

    python build.py --check --render render.png --step /tmp/otf.step      # CadQuery 2.8 on Python 3.12
"""
from __future__ import annotations

import argparse
import importlib.util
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
    ch_H: float = 223.0        # 2026-12-10 validation: front photo back-projection T 117.5 + S 105.5 (+/-2); was 216.4
    ch_split: float = 105.5    # split plane (= tube axis) above the chamber bottom: bottom corners at -104.7 to -107.2
    ch_chamfer: float = 21.0   # 45 deg bevel, top front edge: 24-corner fit 20.6 to 22.7
    ch_bot_chamfer: float = 5.0  # bottom front edge bevel: photo crop, low confidence
    endcap_t: float = 35.8     # blue end cap thickness along X: 24-corner fit, inner boundary at 129.2 +/- 0.9
    endcap_bore_d: float = 50.0  # end cap bore: MTI module drawing ("I.D 50 mm", 2 in. module)
    endcap_r: float = 3.0      # rounded outer edges of the caps (current photo: small radius; WSU unit larger)
    wall: float = 1.5          # sheet-metal skin (agent-proposed, typical)
    split_plate_t: float = 1.0     # stainless plates on the split faces (open-lid photos)
    split_plate_edge: float = 12.0 # beige shell edge left outside each plate (open-lid photo, low)
    # ---- liner (fibrous alumina): MTI heating-module photo and drawing
    liner_L: float = 280.0     # module photo and drawing
    liner_D: float = 190.0     # module photo and drawing (each half 190 wide)
    liner_half_h: float = 95.0 # module photo: each half 95 mm tall, rounded outer profile (half-cylinder R 95)
    cavity_w: float = 85.0     # heating cavity width (drawing and photo)
    cavity_depth: float = 35.0 # cavity depth per half (photos: 70 mm total opening; medium-low)
    heated_L: float = 200.0    # heating zone 8 in. (200 mm): MTI product page
    uniform_L: float = 60.0    # uniform zone 60 mm (+/-2 C) at 600 C: MTI product page
    liner_channel_d: float = 25.0  # tube channel through the liner ends: module drawing OTF-1200X--S-dimension1.jpg, 25 mm
                                   # (1 in. option); was 26 (25 + an agent-added clearance), issue 48
    coil_n: int = 4            # heating coils per half (module photo, WSU open-lid frames 0:20 to 1:06)
    coil_d: float = 7.0        # coil (helix) outer diameter, drawn as a solid rod (medium-low)
    # ---- thermal blocks (fibrous ceramic, a pair ships with the furnace; MTI howto-tube.pdf, FY7RXo9pbNg)
    block_d: float = 19.5      # fits the 20.5 mm ID tube
    block_L: float = 60.0      # length (agent-proposed; MTI gives none for the 1 in. block)
    block_x: float = 140.0     # block center at the liner end (+/-), straddling the end cap
    # ---- base (controller box)
    base_W: float = 350.0      # MTI 350 (dimension photo: along the base's front edge); front photo corners 347.7 to 350.2
    base_D: float = 390.0      # MTI closed W 390 mm, from the base's lower front edge to its rear
    ch_setback: float = 50.0   # chamber front face behind the base's lower front edge: MTI open W 440
    front_incline_top: float = 24.0   # control-panel face leans back 24 mm over its height (photo fit; 11 deg)
    foot_h: float = 23.5       # photo fit: the base's lower front edge at 23.7 mm; feet set back, partly hidden
    foot_d: float = 30.0       # photo, low confidence
    foot_inset: float = 32.0   # foot center from the front, rear and side faces (photo, low)
    plate_top: float = 162.1   # top of the base's blue top plate above the floor: photo fit
    plate_t: float = 1.5
    plate_lip: float = 16.3    # front lip of the top plate, down to the panel face's top edge (145.8): fit
    standoff_h: float = 14.9   # chamber bottom above the plate: 400 - 223.0 - 162.1 (cooling-air gap)
    standoff_d: float = 12.0
    # ---- vents on the lid top (rectified top face of MTI's front photo): 3 rows x 10, middle row skips 2
    vent_rows_y: tuple = (64.7, 9.8, -42.4)
    vent_pitch: float = 15.8
    vent_n: int = 10
    vent_x0: float = 0.0       # pattern center in x (measured +1.1, within the rectification's error)
    vent_len: float = 28.0     # slots run front to back
    vent_w: float = 3.0        # measured 2.7 (dark core) -> 3.0 punched
    vent_skip_mid: tuple = (4, 5)
    # ---- front panel (rectified panel face of MTI's front photo; u across from the face's left edge as a
    #      fraction of the face width, s up the face from its lower edge, mm; sizes are standard parts)
    recess_u: tuple = (0.0690, 0.9413)   # 22.9 to 312.5 of 332
    recess_s: tuple = (39.0, 109.0)
    recess_r: float = 8.0
    panel_depth: float = 4.0
    ctrl_u: float = 0.2228     # 74.0 of 332: controller bezel center
    ctrl_s: float = 72.4
    ctrl_w: float = 96.0       # 96 x 48 DIN bezel (apparent 93.7 x 51.6 incl. the bezel's top face)
    ctrl_h: float = 48.0
    db9_u: float = 0.4330      # 143.75 of 332, vertical DE-9
    db9_s: float = 74.0
    btn_u: tuple = (0.5229, 0.6355, 0.7461)   # Heating Off (red), Heating Ready (green), Power Indicator (red lamp)
    btn_s: float = 61.5
    btn_cap_d: float = 23.0    # measured 22.2 to 24.5
    btn_bezel_d: float = 30.0
    rocker_u: float = 0.8578   # 284.8 of 332: Main Power On/Off
    rocker_s: float = 66.5
    label_s: float = 98.5      # orange legend plates over each device, 17 x 9
    # ---- hardware
    hinge_x: float = 80.0      # hinge centers at +/-80 mm: module rear photo
    hinge_w: float = 56.0
    hinge_leaf_h: float = 34.0
    hinge_axis_back: float = 5.0   # knuckle axis behind the chamber's rear face (MTI open 440/560: a = 5.0 +/- 3)
    hinge_axis_up: float = 0.0     # knuckle axis above the split plane (MTI open 440/560: b = 2 +/- 3; hinges at the split)
    latch_w: float = 33.0      # draw latch: front photo
    latch_up: float = 39.0
    latch_down: float = 28.0
    latch_proud: float = 13.0
    tbox: tuple = (22.9, 52.6, 66.3)   # terminal box on the +X end cap (x, y, z): ray-cast fit, low
    tbox_front_y: float = -158.4
    tbox_bottom_z: float = -45.6
    conduit_d: float = 16.0
    estop_d: float = 40.0
    screw_head_d: float = 7.0  # end-cap screws, 8 per end (WSU frame t = 230 s)
    # ---- tube shipped with the 1 in. option (spare in this design)
    tube_od: float = 25.0
    tube_id: float = 20.5
    tube_L: float = 450.0      # MTI page: 25 OD x 20.5 ID x 450 L


UNCERTAINTY = {   # +/- mm (or deg), 2026-12-10 fits and validation; see part.yaml fit_table
    "ch_H": 3.0, "ch_split": 2.0, "ch_chamfer": 1.5, "endcap_t": 0.9, "base_W": 5.0, "plate_top": 4.0, "standoff_h": 4.0,
    "front_incline_top": 6.0, "hinge_axis_back": 3.0, "hinge_axis_up": 3.0, "lid_rest_deg": 4.0, "vent_pitch": 0.3,
    "vent_rows_y": 1.5, "vent_len": 1.0, "panel_positions": 2.0, "tube_axis_above_floor": 3.0,
}

SRC = {   # dimension -> (source, confidence)
    "overall_closed": ("MTI product page, DIMENSION tab: 350 x 390 x 400 mm (L x W x H), lid closed", "high"),
    "overall_open": ("MTI product page, DIMENSION tab: 350 x 440 x 560 mm, lid open", "high"),
    "ch_L": ("MTI heating-module page, drawing OTF1200_ModuleSize.jpg: 330 mm", "high"),
    "ch_D": ("MTI heating-module page, drawing: 270 mm", "high"),
    "ch_H": ("223.0 (2026-12-10 validation): MTI's 5712 px front photo, its landmarks back-projected through the silhouette-fitted camera (IoU 0.972): top corners 116.9 to 119.5 above the split, bottom-front corners 104.7 to 107.2 below; earlier free fit 221.7; WSU end cap 221.7 by vanishing points (older 2 in. unit); MTI's older module drawing 230; the previous 216.4 left the photo's bottom corners 5 to 8 mm low", "medium-high"),
    "ch_split": ("105.5: the chamber's bottom-front corners at z = -104.7 to -107.2 in the fitted front-photo camera; the tube axis stays 282.5 above the floor (MTI's open height 560 gives 285 with the 5 mm hinge offset)", "medium"),
    "ch_chamfer": ("24-corner fit: 20.6 to 22.7 mm (the bright bevel band)", "medium"),
    "ch_bot_chamfer": ("front photo crop, bottom edge band", "low"),
    "endcap_t": ("24-corner fit: cap/shell boundary at x = +/-129.2 +/- 0.9 -> 35.8 mm", "high"),
    "endcap_bore_d": ("MTI module drawing: I.D 50 mm (2 in. standard module; the 1 in. module's end-cap bore is not shown)", "medium"),
    "endcap_screws": ("WSU walk-around (XrDaBlwhtCU, 3:50): 4 button-head screws per half cap, two near the outer face and two near the seam, mapped through the cap's homography; one view, +/-5 mm", "low"),
    "liner": ("MTI heating-module photo KSL1100XSfinal_dimen.jpg: halves 280 long, 190 wide, 95 tall, rounded outer profile; cavity 85 wide; drawing OTF-1200X--S-dimension1.jpg: 25 mm tube channel (1 in.)", "high"),
    "coils": ("module photo and WSU open-lid frames (0:20 to 1:06): four helical coils per half in grooves along X", "medium"),
    "blocks": ("MTI product page: a pair of fibrous ceramic thermal blocks ships with the furnace; howto-tube.pdf: always inserted at both ends of the chamber; length agent-proposed", "low"),
    "heated_L": ("MTI product page: heating zone 8 in. (200 mm), single zone; temperature distribution chart: 20 cm", "high"),
    "uniform_L": ("MTI product page: uniform temp zone 2.3 in. (60 mm) (+/-2 C) at 600 C", "high"),
    "base_W": ("350: MTI's dimension photo draws the 350 mm arrow along the base's front edge; the front photo's base corners back-projected through the fitted camera are 347.7 to 350.2 apart; earlier fit 347.7; the 96 mm DIN bezel on the rectified panel suggests 343; the WSU unit's base is another version", "medium-high"),
    "base_D": ("MTI closed W 390 mm", "medium"),
    "ch_setback": ("MTI open W 440 = setback + 270 + 5 (hinge) + 117 (lid at 90 deg) -> 48", "medium"),
    "foot_h": ("front photo: feet set back and partly hidden below the base", "low"),
    "plate_top": ("camera fit: 162.1 mm", "medium"),
    "plate_lip": ("camera fit: lip from the plate top (162.1) down to the panel face's top edge (145.8)", "medium"),
    "standoff_h": ("400 - 223.0 - 162.1 = 14.9 mm cooling-air gap; standoffs visible in the front photo, gap about 12 to 15 mm there", "medium"),
    "front_incline_top": ("camera fit: the control-panel face leans back 24.0 mm over its height (11.1 deg)", "medium"),
    "vents": ("rectified top face of MTI's 5712 px photo: 28 slots, 28 x 2.7 mm, along Y, x pitch 15.8 (15.5 to 16.1), rows at y = 64.7, 9.8, -42.4; the middle row omits the two center slots", "high"),
    "front_panel": ("rectified panel face of MTI's 5712 px photo (W = 332 rectification, scaled to base_W): recess 22.9 to 312.5 x 39 to 109; controller bezel center 74.0, 72.4; DE-9 at 143.8; buttons at 173.6, 211.0, 247.7 (37 mm pitch); rocker 284.8; legend plates at s = 98.5", "high"),
    "controller": ("96 x 48 DIN bezel (Yudian AI series, as on MTI's controllers): PV 4-digit red, SV 4-digit green, keys left/cycle, up, down (photo and the WSU close-ups 4:10 to 6:50)", "medium"),
    "hinge": ("MTI module rear photo: two butt hinges, 4 screws each, at about +/-80 mm; axis from MTI's open 440/560 with closed 390/400: 5.0 behind the rear face, 2 above the split (+/-3)", "medium"),
    "lid_support": ("no gas spring: the WSU lid stays fully open by itself 0:20 to 1:06 with no strut at either end; MTI's open-lid photo shows only the two rear hinges", "high"),
    "latch": ("front and open photos: chrome draw latch, lever on the lid, keeper on the lower half", "medium"),
    "labels": ("front photo through the fitted scale (5.64 px/mm): DANGER x -128 to -47, z -48 to -2; WARNING/CAUTION x 31 to 122, z -64 to -4; MTI plate x -113 to -34, z 65 to 82; OTF-1200X letters x 37 to 123, z 17 to 30", "medium"),
    "terminal_box": ("front photo: blue box on the +X end cap, corrugated conduit to the base's +X side", "low"),
    "estop": ("front photo: red mushroom button on the base's +X side face", "low"),
    "power_inlet": ("MTI module rear photo: IEC inlet with fuse on the base's rear, +X side", "low"),
    "split_plates": ("MTI's open-lid photo (dimension tab): slotted stainless plates in front of and behind the liner (the WSU unit's are perforated)", "low"),
    "tube": ("MTI product page: 1 in. option, 25 mm OD x 20.5 mm ID x 450 mm L quartz tube", "high"),
    "flanges": ("MTI FL25 drawings: outer flange 59.5, sleeve 40 x 27.5 bore, 3 x M6 x 20, two silicone O-rings; see cad/library/mti/FL25", "high"),
}

C = {"blue": "#5f8fc4", "beige": "#ddd2b4", "liner": "#f4f1ea", "chrome": "#c9ced3", "dark": "#2f3337",
     "rubber": "#26282a", "panel": "#26304a", "red": "#c8262b", "green": "#2e9a46", "yellow": "#f0c419",
     "orange": "#e8a33a", "quartz": "#cfe8f3", "steel": "#9aa3ab", "white": "#f2f2f2", "gray": "#bfc3c6",
     "display": "#141414", "led_red": "#e0202a", "led_green": "#22c25a", "coil": "#6b6058", "block": "#f7f3e8",
     "keyblue": "#2a4f8f", "silver": "#b8bcc0"}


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
            "hinge_y": ch_rear + p.hinge_axis_back, "hinge_z": p.hinge_axis_up}


# ------------------------------------------------------------------ primitive helpers
def box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(r, p0, d, h) -> cq.Workplane:
    return cq.Workplane(cq.Solid.makeCylinder(r, h, cq.Vector(*p0), cq.Vector(*d)))


def chamfer_prism_x(x0, x1, y0, y1, z0, z1, top_front=0.0, bot_front=0.0) -> cq.Workplane:
    """Box along X whose front (-Y) top and bottom edges are 45 deg bevels; profile drawn in YZ."""
    pts = [(y0, z0 + bot_front), (y0 + bot_front, z0), (y1, z0), (y1, z1), (y0 + top_front, z1), (y0, z1 - top_front)]
    pts = [q for i, q in enumerate(pts) if i == 0 or q != pts[i - 1]]
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(pts).close().extrude(x1 - x0)


def _safe_fillet(wp, sel, r):
    try:
        out = wp.edges(sel).fillet(r)
        return out if out.val().isValid() else wp
    except Exception:
        return wp


# ------------------------------------------------------------------ chamber
def _chamber_half(p: P, g: dict, upper: bool) -> dict:
    """One half of the split chamber: shell with vents, two end caps with screws, split plates, liner with
    its cavity, coil grooves and coils."""
    out = {}
    z0, z1 = (0.0, g["ch_top"]) if upper else (g["ch_bot"], 0.0)
    tf = p.ch_chamfer if upper else 0.0
    bf = 0.0 if upper else p.ch_bot_chamfer
    y0, y1 = g["ch_front"], g["ch_rear"]
    xe = p.ch_L / 2
    xi = xe - p.endcap_t
    half = "lid" if upper else "body"
    # pocket for the liner and its steel can: the casing is a skin around a hollow
    inner = box(-p.liner_L / 2, p.liner_L / 2, -p.liner_D / 2, p.liner_D / 2,
                0.0 if upper else z0 + p.wall, z1 - p.wall if upper else 0.0)
    bore = cyl(p.endcap_bore_d / 2, (-xe - 1, 0, 0), (1, 0, 0), p.ch_L + 2)
    for side, (xa, xb), sg in (("L", (-xe, -xi), -1), ("R", (xi, xe), 1)):
        cap = chamfer_prism_x(xa, xb, y0, y1, z0, z1, tf, bf)
        cap = _safe_fillet(cap, ">X" if sg > 0 else "<X", p.endcap_r)
        cap = cap.cut(bore).cut(inner)
        out[f"endcap_{side}_{half}"] = (cap, "blue", "painted steel")
        # four button-head screws per half cap on the outer face (WSU walk-around, one view)
        zs = ((g["ch_top"] - 9.0, 18.0) if upper else (-18.0, g["ch_bot"] + 9.0))
        heads = None
        for (yy, zz) in ((-74.0, zs[0]), (108.0, zs[0]), (-92.0, zs[1]), (115.0, zs[1])):
            h = cyl(p.screw_head_d / 2, (sg * xe, yy, zz), (sg, 0, 0), 1.6)
            heads = h if heads is None else heads.union(h)
        out[f"capscrews_{side}_{half}"] = (heads, "dark", "M4 button-head screws")
    # sheet-metal skin (front, rear, top or bottom, bevel), open at the split face, closed at the ends by the caps;
    # an air gap between the skin and the liner (double-wall, air-cooled casing)
    w = p.wall
    k45 = 2.0 - math.sqrt(2.0)     # a 45 deg bevel's leg shrinks by k45 * w when offset inward by w
    shell = chamfer_prism_x(-xi, xi, y0, y1, z0, z1, tf, bf)
    hollow = chamfer_prism_x(-xi - 1, xi + 1, y0 + w, y1 - w, -1.0 if upper else z0 + w, z1 - w if upper else 1.0,
                             max(tf - k45 * w, 0.0), max(bf - k45 * w, 0.0))
    shell = shell.cut(hollow)
    if upper:   # vent slots in the lid top: measured on the rectified top face (3 rows x 10, middle row skips 2)
        slots = None
        for r, yy in enumerate(p.vent_rows_y):
            for k in range(p.vent_n):
                if r == 1 and k in p.vent_skip_mid:
                    continue
                xx = p.vent_x0 + (k - (p.vent_n - 1) / 2) * p.vent_pitch
                s = (cq.Workplane("XY").slot2D(p.vent_len, p.vent_w, angle=90).extrude(p.wall + 2)
                     .translate((xx, yy, g["ch_top"] - p.wall - 1)))
                slots = s if slots is None else slots.union(s)
        shell = shell.cut(slots)
    # stainless plates on the split face, in front of and behind the liner, each with two staggered rows of slots
    zs0, zs1 = (0.0, p.split_plate_t) if upper else (-p.split_plate_t, 0.0)
    plates = None
    for ya, yb in ((y0 + p.split_plate_edge, -p.liner_D / 2), (p.liner_D / 2, y1 - p.split_plate_edge)):
        plate = box(-xi, xi, ya, yb, zs0, zs1)
        shell = shell.cut(box(-xi, xi, ya, yb, zs0, zs1))
        for row, ym in enumerate((ya + (yb - ya) / 3, ya + 2 * (yb - ya) / 3)):
            for k in range(11):
                xx = -110.0 + 22.0 * k + (11.0 if row else 0.0)
                if abs(xx) < 118.0:
                    plate = plate.cut(box(xx - 8.0, xx + 8.0, ym - 1.5, ym + 1.5, zs0 - 1, zs1 + 1))
        plates = plate if plates is None else plates.union(plate)
    out[f"split_plates_{half}"] = (plates, "steel", "stainless steel")
    out[f"shell_{half}"] = (shell, "beige", "painted steel")
    # liner: fibrous alumina half-cylinder R 95 (190 wide, 95 tall), 280 long; rectangular cavity 85 wide,
    # 200 long, 35 deep; 25 mm tube channel through the ends; four coil grooves along X in the cavity floor
    sgn = 1.0 if upper else -1.0
    R = p.liner_half_h
    liner = (cq.Workplane("YZ", origin=(-p.liner_L / 2, 0, 0)).circle(R).extrude(p.liner_L)
             .intersect(box(-p.liner_L / 2 - 1, p.liner_L / 2 + 1, -R - 1, R + 1, 0.0 if upper else -R - 1, R + 1 if upper else 0.0)))
    cav = box(-p.heated_L / 2, p.heated_L / 2, -p.cavity_w / 2, p.cavity_w / 2,
              0.0 if upper else -p.cavity_depth, p.cavity_depth if upper else 0.0)
    liner = liner.cut(cav)
    liner = liner.cut(cyl(p.liner_channel_d / 2, (-p.liner_L / 2 - 1, 0, 0), (1, 0, 0), p.liner_L + 2))
    coils = None
    span = p.cavity_w - 2 * 10.0
    for k in range(p.coil_n):
        yy = -span / 2 + k * span / (p.coil_n - 1)
        zz = sgn * (p.cavity_depth + p.coil_d / 2 - 1.0)
        liner = liner.cut(cyl(p.coil_d / 2 + 0.6, (-p.heated_L / 2 + 6, yy, zz), (1, 0, 0), p.heated_L - 12))
        c = cyl(p.coil_d / 2, (-p.heated_L / 2 + 8, yy, zz), (1, 0, 0), p.heated_L - 16)
        coils = c if coils is None else coils.union(c)
    out[f"liner_{half}"] = (liner, "liner", "fibrous alumina, alumina-coated")
    out[f"coils_{half}"] = (coils, "coil", "Fe-Cr-Al (Mo) resistance coils")
    return out


def _labels(p: P, g: dict) -> dict:
    """Safety labels and name plates on the front face (thin plates), from the fitted front photo."""
    y = g["ch_front"]
    t = 0.3
    return {
        "label_danger": (box(-128.0, -47.0, y - t, y, -48.0, -2.0), "white", "DANGER label"),
        "label_warning": (box(31.0, 122.0, y - t, y, -64.0, -4.0), "yellow", "WARNING / CAUTION label"),
        "plate_mti": (box(-113.0, -34.0, y - t, y, 65.0, 82.0), "dark", "MTI CORPORATION plate"),
        "logo_otf": (box(37.0, 123.0, y - t, y, 17.0, 30.0), "gray", "OTF-1200X raised letters"),
    }


# ---- makers' markings (build(markings=True)): the label artwork, MTI's badge and the OTF-1200X letters, read off MTI's
# 5712 x 3808 front photo (part.yaml sources, sha256 124dfd76) at its fitted scale (5.64 px/mm), each item in its own
# label's frame (mm from the label's bottom-left corner as modeled in _labels()); text set in free fonts fitted to the
# photo's line widths (cad/library/standards/markings.py). (text, cap height, u, v baseline, width or 0, font, kind, color)
INK = 0.02
_SANS, _COND = "Liberation Sans", "DejaVu Sans Condensed"
DANGER_ART = dict(
    band=(0.0, 81.0, 30.4, 46.0),                              # black header band (u0, u1, v0, v1)
    oval=(40.15, 38.25, 40.5, 10.9, 0.6),                      # red oval: center u, v, width, height, white rim
    text=[("DANGER", 6.6, 23.75, 34.95, 32.8, _SANS, "bold", "white"),
          ("NO flammable, explosive or poisonous", 2.9, 4.3, 23.0, 72.8, _COND, "bold", "black"),
          ("materials allowed in the furnace.", 2.9, 4.7, 17.0, 61.1, _COND, "bold", "black"),
          ("NO inflammable, explosif ou mat\u00e9riaux", 2.9, 4.3, 8.7, 73.7, _COND, "bold", "black"),
          ("toxiques permis dans le four.", 2.9, 4.3, 2.7, 0.0, _COND, "bold", "black")])
YELLOW_ART = dict(
    frames=[(2.1, 90.0, 30.9, 57.4), (2.1, 90.0, 1.9, 27.4)],  # two framed panels (u0, u1, v0, v1), 0.7 lines
    split_u=30.4, rules=[(30.4, 90.0, 45.4, 0.35), (30.4, 90.0, 16.2, 0.7)],   # icon column; rules (u0, u1, v, t)
    disc=(16.3, 44.6, 11.0),                                   # blue mandatory-action disc (ISO 7010 M002): u, v, r
    triangle=(15.2, 8.0, 17.6, 15.0, 1.0),                     # red-rimmed warning triangle: u center, v base, w, h, rim
    small=[(36.2, 52.6), (36.2, 41.9)],                        # small warning triangles before the two headers (u, v base)
    text=[("WARNING", 2.1, 41.0, 52.0, 18.0, _SANS, "bold", "black"),
          ("Read and understand operation manual and all other", 1.5, 33.4, 49.0, 54.0, _COND, "bold", "black"),
          ("safety instructions before using this equipment.", 1.5, 33.4, 46.4, 0.0, _COND, "bold", "black"),
          ("AVERTISSEMENT", 2.2, 40.9, 40.7, 0.0, _SANS, "bold", "black"),
          ("Lire et comprendre le manuel d'op\u00e9ration et", 1.5, 33.4, 38.0, 0.0, _COND, "bold", "black"),
          ("toutes les autres consignes de s\u00e9curit\u00e9 avant", 1.5, 33.4, 35.4, 0.0, _COND, "bold", "black"),
          ("utilisation de cet \u00e9quipement.", 1.5, 33.4, 32.8, 0.0, _COND, "bold", "black"),
          ("CAUTION", 1.75, 0.0, 23.6, 0.0, _SANS, "bold", "black"),
          ("The refractory thermoblocks must be placed", 1.3, 33.2, 21.8, 0.0, _COND, "bold", "black"),
          ("inside the processing tube to minimize the", 1.3, 33.2, 19.7, 0.0, _COND, "bold", "black"),
          ("heat damage to the silicone O-ring.", 1.3, 33.2, 17.5, 0.0, _COND, "bold", "black"),
          ("ATTENTION", 1.75, 0.0, 12.9, 0.0, _SANS, "bold", "black"),
          ("Les thermoblocs r\u00e9fractaires doivent \u00eatre plac\u00e9s", 1.3, 33.2, 10.8, 0.0, _COND, "bold", "black"),
          ("\u00e0 l'int\u00e9rieur le tube de traitement afin de minimiser", 1.3, 33.2, 8.2, 0.0, _COND, "bold", "black"),
          ("les dommages de la chaleur", 1.3, 33.2, 5.9, 0.0, _COND, "bold", "black"),
          ("le joint torique de silicone.", 1.3, 33.2, 3.5, 0.0, _COND, "bold", "black")],
    centered=("CAUTION", "ATTENTION"), center_u=60.2)
MTI_BADGE = dict(
    hexes=[("M", 6.9, 13.0), ("T", 3.7, 6.4), ("I", 11.2, 6.4)], hex_r=3.9, hex_cap=3.2,   # MTI's three hexagons
    kj=(0.4, 15.1, 0.0, 2.4, 1.5),                             # "KJ GROUP" tab: u0, u1, v0, v1, cap
    text=[("MTI CORPORATION", 3.3, 17.3, 8.6, 61.3, _SANS, "bold", "white"),
          ("www.mtixtl.com", 3.0, 22.0, 3.3, 52.3, _SANS, "bold", "white")])
OTF_LETTERS = dict(text="OTF-1200X", cap=8.9, width=86.0, slant=15.0, proud=1.0,   # chrome italic letters (proud: estimate)
                   rim=0.6, base=0.6)                          # on a black base 0.6 mm wider, 0.6 mm proud (estimates)
MARK_COLORS = {"white": "#f7f7f7", "black": "#161616", "red": "#d0202a", "blue": "#1f4e9c", "yellow": "#f0c419",
               "hex": "#d9dadb", "chrome": "#aeb3b8"}


def _markings(p: P, g: dict) -> tuple[dict, dict]:
    """({name: (shape, color, material)} on the chamber body, the same on the lid): printed label art as INK-thick
    layers on the labels' faces, MTI's badge on its plate, and the OTF-1200X letters standing proud of the lid."""
    import sys
    std = str(Path(__file__).resolve().parents[2] / "standards")
    if std not in sys.path:
        sys.path.insert(0, std)
    import markings as M
    y = g["ch_front"]
    lab = _labels(p, g)

    def corner(name, proud=0.3):                       # a label's bottom-left corner on its outer face
        bb = lab[name][0].val().BoundingBox()
        return (bb.xmin, y - proud, bb.zmin)

    def lines(items, center_u=None, centered=()):
        out = {}
        for txt, cap, u, v, w, font, kind, col in items:
            f = M.text_faces(txt, cap, font, kind)
            b = cq.Compound.makeCompound(f).BoundingBox()
            sx = w / (b.xmax - b.xmin) if w else 1.0
            if w:
                f = M.text_faces(txt, cap, font, kind, width_scale=sx)
                b = cq.Compound.makeCompound(f).BoundingBox()
            dx = (center_u - (b.xmin + b.xmax) / 2) if txt in centered else (u - b.xmin)
            out.setdefault(col, []).extend(fc.translate(cq.Vector(dx, v, 0)) for fc in f)
        return out

    def rect(u0, u1, v0, v1):
        return M.outline_face([M.rounded_rect(u1 - u0, v1 - v0, 0.0, (u0 + u1) / 2, (v0 + v1) / 2)])

    def ring(u0, u1, v0, v1, t):
        return [rect(u0, u1, v1 - t, v1), rect(u0, u1, v0, v0 + t), rect(u0, u0 + t, v0, v1), rect(u1 - t, u1, v0, v1)]

    def tri(uc, v0, w, h):
        return M.outline_face([[(uc - w / 2, v0), ("line", (uc + w / 2, v0)), ("line", (uc, v0 + h)),
                                ("line", (uc - w / 2, v0))]])

    def ellipse(uc, vc, w, h):
        e = cq.Workplane("XY").ellipse(w / 2, h / 2).val()
        return cq.Face.makeFromWires(cq.Wire.assembleEdges([e]) if not isinstance(e, cq.Wire) else e).translate(cq.Vector(uc, vc, 0))

    def put(layers, at, t=INK, base=0.0):
        return {c: M.raised(fs, at, (0, -1, 0), (1, 0, 0), base + t, sink=-base) for c, fs in layers.items() if fs}

    body, lid = {}, {}
    # DANGER label: black band, white-rimmed red oval, white DANGER, black body text
    d = DANGER_ART
    o = corner("label_danger")
    layers = {"black": [rect(*d["band"])]}
    uc, vc, w, h, rim = d["oval"]
    layers["white"] = [ellipse(uc, vc, w + 2 * rim, h + 2 * rim)]
    for k, v in put(layers, o).items():
        body[f"label_danger_{k}"] = (cq.Workplane().newObject([v]), MARK_COLORS[k], "printed label")
    top = {"red": [ellipse(uc, vc, w, h)]}
    for k, v in put(top, o, base=INK).items():
        body[f"label_danger_{k}"] = (cq.Workplane().newObject([v]), MARK_COLORS[k], "printed label")
    tl = lines(d["text"])
    for k, v in put({"white": tl.get("white", [])}, o, base=2 * INK).items():
        body["label_danger_text_white"] = (cq.Workplane().newObject([v]), MARK_COLORS[k], "printed label")
    for k, v in put({"black": tl.get("black", [])}, o).items():
        body["label_danger_text_black"] = (cq.Workplane().newObject([v]), MARK_COLORS[k], "printed label")
    # yellow WARNING / CAUTION label: frames, rules, icons and text
    yl = YELLOW_ART
    o = corner("label_warning")
    blk = [f for fr in yl["frames"] for f in ring(*fr, 0.7)]
    blk += [rect(yl["split_u"] - 0.35, yl["split_u"] + 0.35, fr[2], fr[3]) for fr in yl["frames"]]
    blk += [rect(u0, u1, v - t / 2, v + t / 2) for u0, u1, v, t in yl["rules"]]
    tl = lines(yl["text"], yl["center_u"], yl["centered"])
    blk += tl.get("black", [])
    uc, vc, r = yl["disc"]
    blue = [cq.Face.makeFromWires(cq.Wire.makeCircle(r, cq.Vector(uc, vc, 0), cq.Vector(0, 0, 1)))]
    tu, tv, tw, th, trim = yl["triangle"]
    red = [tri(tu, tv, tw, th)] + [tri(su, sv, 3.4, 2.9) for su, sv in yl["small"]]
    for k, v in put({"black": blk, "blue": blue, "red": red}, o).items():
        body[f"label_warning_{k}"] = (cq.Workplane().newObject([v]), MARK_COLORS[k], "printed label")
    # second layer: the yellow insides of the triangles, the "!" marks, the white pictogram in the disc (a reader)
    k_in = trim * 1.9
    inner = [tri(tu, tv + trim, tw - 2 * k_in, th - k_in - trim * 1.2)]
    inner += [tri(su, sv + 0.3, 3.4 - 1.1, 2.9 - 0.95) for su, sv in yl["small"]]
    excl = [rect(tu - 0.6, tu + 0.6, tv + 4.2, tv + 10.0), rect(tu - 0.6, tu + 0.6, tv + 2.4, tv + 3.6)]
    excl += [rect(su - 0.15, su + 0.15, sv + 0.85, sv + 1.95) for su, sv in yl["small"]]
    man = [cq.Face.makeFromWires(cq.Wire.makeCircle(1.9, cq.Vector(uc - 3.2, vc + 4.6, 0), cq.Vector(0, 0, 1))),
           M.outline_face([[(uc - 7.2, vc - 7.0), ("line", (uc + 1.0, vc - 7.0)), ("line", (uc + 0.6, vc + 0.6)),
                            ("line", (uc - 3.2, vc + 2.2)), ("line", (uc - 6.4, vc + 0.8)), ("line", (uc - 7.2, vc - 7.0))]]),
           M.outline_face([[(uc - 1.5, vc - 2.5), ("line", (uc + 6.8, vc + 0.5)), ("line", (uc + 5.2, vc + 4.8)),
                            ("line", (uc - 3.0, vc + 1.8)), ("line", (uc - 1.5, vc - 2.5))]])]
    for k, v in put({"yellow": inner, "white": man}, o, base=INK).items():
        body[f"label_warning_{k}"] = (cq.Workplane().newObject([v]), MARK_COLORS[k], "printed label")
    for k, v in put({"black": excl}, o, base=2 * INK).items():
        body["label_warning_exclamation"] = (cq.Workplane().newObject([v]), MARK_COLORS[k], "printed label")
    # MTI's badge on its dark plate: three light hexagons with dark M, T, I; the KJ GROUP tab; white lettering
    bd = MTI_BADGE
    o = corner("plate_mti")
    hx = [M.outline_face([[(hu + bd["hex_r"] * math.cos(math.radians(90 + 60 * i)), hv + bd["hex_r"] * math.sin(math.radians(90 + 60 * i)))
                           if i == 0 else ("line", (hu + bd["hex_r"] * math.cos(math.radians(90 + 60 * (i % 6))),
                                                    hv + bd["hex_r"] * math.sin(math.radians(90 + 60 * (i % 6)))))
                           for i in range(7)]]) for _, hu, hv in bd["hexes"]]
    u0, u1, v0, v1, kcap = bd["kj"]
    for k, v in put({"hex": hx + [rect(u0, u1, v0, v1)]}, o).items():
        lid["badge_mti_hexagons"] = (cq.Workplane().newObject([v]), MARK_COLORS[k], "badge")
    dark = []
    for ch, hu, hv in bd["hexes"]:
        f = M.text_faces(ch, bd["hex_cap"], _SANS, "bold", halign="center", valign="center")
        dark += [fc.translate(cq.Vector(hu, hv, 0)) for fc in f]
    f = M.text_faces("KJ GROUP", kcap, _SANS, "bold", halign="center", valign="center")
    dark += [fc.translate(cq.Vector((u0 + u1) / 2, (v0 + v1) / 2, 0)) for fc in f]
    for k, v in put({"black": dark}, o, base=INK).items():
        lid["badge_mti_letters"] = (cq.Workplane().newObject([v]), MARK_COLORS[k], "badge")
    for k, v in put(lines(bd["text"]), o).items():
        lid["badge_mti_text"] = (cq.Workplane().newObject([v]), MARK_COLORS[k], "badge")
    # OTF-1200X: chrome italic letters centered on the modeled letter box, standing proud of the lid
    ol = OTF_LETTERS
    bb = lab["logo_otf"][0].val().BoundingBox()
    f = M.text_faces(ol["text"], ol["cap"], _SANS, "bold", slant_deg=ol["slant"])
    b = cq.Compound.makeCompound(f).BoundingBox()
    f = M.text_faces(ol["text"], ol["cap"], _SANS, "bold", slant_deg=ol["slant"], width_scale=ol["width"] / (b.xmax - b.xmin))
    b = cq.Compound.makeCompound(f).BoundingBox()
    f = [fc.translate(cq.Vector((bb.xmin + bb.xmax) / 2 - (b.xmin + b.xmax) / 2, (bb.zmin + bb.zmax) / 2 - ol["cap"] / 2, 0)) for fc in f]
    lid["logo_otf_letters"] = (cq.Workplane().newObject([M.raised(f, (0.0, y, 0.0), (0, -1, 0), (1, 0, 0), ol["proud"], sink=0.05)]),
                               MARK_COLORS["chrome"], "chrome-plated letters")
    # the photo shows each letter on a black base cut 0.6 mm wider than the letter (outer grown, counters shrunk)
    d = ol["rim"]
    base = [cq.Face.makeFromWires(fc.outerWire().offset2D(d, "arc")[0],
                                  [w2 for w in fc.innerWires() for w2 in w.offset2D(-d, "arc")]) for fc in f]
    base = M.raised(base, (0.0, y, 0.0), (0, -1, 0), (1, 0, 0), ol["base"], sink=0.05).fix()   # fix(): the arc offsets' pcurves
    lid["logo_otf_base"] = (cq.Workplane().newObject([base]), MARK_COLORS["black"], "letter base")
    return body, lid


def _hinges(p: P, g: dict) -> dict:
    out = {}
    yh, zh = g["hinge_y"], g["hinge_z"]
    for side, xc in (("L", -p.hinge_x), ("R", p.hinge_x)):
        x0, x1 = xc - p.hinge_w / 2, xc + p.hinge_w / 2
        leaf_b = box(x0, x1, g["ch_rear"], g["ch_rear"] + 2.0, -p.hinge_leaf_h, zh - 1.0)
        leaf_t = box(x0, x1, g["ch_rear"], g["ch_rear"] + 2.0, zh + 1.0, p.hinge_leaf_h)
        knuckle = cyl(4.0, (x0, yh, zh), (1, 0, 0), p.hinge_w)
        for zz in (-p.hinge_leaf_h + 9, p.hinge_leaf_h - 9):    # 4 screw heads per hinge (rear photo)
            for dx in (-p.hinge_w / 2 + 11, p.hinge_w / 2 - 11):
                head = cyl(3.5, (xc + dx, g["ch_rear"] + 2.0, zz), (0, 1, 0), 2.5)
                if zz < 0:
                    leaf_b = leaf_b.union(head)
                else:
                    leaf_t = leaf_t.union(head)
        k_body = knuckle.intersect(box(x0, xc - 0.25, yh - 5, yh + 5, zh - 5, zh + 5))
        k_lid = knuckle.intersect(box(xc + 0.25, x1, yh - 5, yh + 5, zh - 5, zh + 5))
        leaf_b = leaf_b.cut(cyl(4.5, (xc - 0.25, yh, zh), (1, 0, 0), p.hinge_w / 2 + 0.25))
        leaf_t = leaf_t.cut(cyl(4.5, (x0, yh, zh), (1, 0, 0), p.hinge_w / 2 + 0.25))
        pin = cyl(1.6, (x0 - 0.5, yh, zh), (1, 0, 0), p.hinge_w + 1.0)
        out[f"hinge_{side}_body"] = (leaf_b.union(k_body).cut(pin), "chrome", "steel butt hinge")
        out[f"hinge_{side}_lid"] = (leaf_t.union(k_lid).cut(pin), "chrome", "steel butt hinge")
        out[f"hinge_{side}_pin"] = (pin, "steel", "hinge pin")
    return out


def _latch(p: P, g: dict) -> dict:
    y0 = g["ch_front"]
    w = p.latch_w
    lever = (box(-w / 2, w / 2, y0 - p.latch_proud, y0, 4.0, p.latch_up)
             .edges("|Y").fillet(3.0)
             .union(box(-w / 2 + 6, w / 2 - 6, y0 - p.latch_proud + 2, y0 - 2, -p.latch_down + 9.0, 6.0)))
    lever = lever.cut(box(-w / 2 + 5, w / 2 - 5, y0 - p.latch_proud - 1, y0 - p.latch_proud + 1.5, 14.0, p.latch_up - 6.0))
    keeper = box(-w / 2 + 4, w / 2 - 4, y0 - 6.0, y0, -p.latch_down, -p.latch_down + 9.0)
    return {"latch_lever": (lever, "chrome", "stainless steel"), "latch_keeper": (keeper, "chrome", "stainless steel")}


# ------------------------------------------------------------------ base
def _base(p: P, g: dict) -> dict:
    """Controller box: sheet-metal body whose front (control panel) face leans back 11 deg, blue top plate
    with a front lip, feet, the measured front-panel layout on the inclined face, E-stop, rear inlet, vents."""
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

    def on_face(shape):
        """Place a shape built in a local frame (x across the furnace, -y out of the face, z = s up the
        face from its lower edge) on the inclined face."""
        return (shape.rotate((0, 0, 0), (1, 0, 0), -math.degrees(incl)).translate((0, yf, zb0)))

    def ux(frac):
        return x0 + frac * p.base_W

    face_len = math.hypot(dy, zft - zb0)
    rx0, rx1 = ux(p.recess_u[0]), ux(p.recess_u[1])
    s0, s1 = p.recess_s
    recess = on_face(box(rx0, rx1, -1.0, p.panel_depth, s0, s1).edges("|Y").fillet(p.recess_r))
    body = body.cut(recess)
    for zc in (zb0 + 40.0, zb0 + 92.0):         # rear vent slots, two rows of 12 (module rear photo)
        for k in range(12):
            xx = x0 + 62.0 + k * 14.0
            body = body.cut(box(xx - 2.5, xx + 2.5, yr - 2, yr + 1, zc - 18, zc + 18))
    out["base_body"] = (body, "beige", "painted steel")
    yv = p.panel_depth - 1.0                    # panel surface in the local frame (-y is out of the face)
    out["base_panel"] = (on_face(box(rx0, rx1, yv, p.panel_depth, s0, s1).edges("|Y").fillet(p.recess_r)),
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
    # ---- controller: 96 x 48 DIN bezel, PV (red) and SV (green) 4-digit windows, four keys
    cx, cs = ux(p.ctrl_u), p.ctrl_s
    bz = box(cx - p.ctrl_w / 2, cx + p.ctrl_w / 2, yv - 8.0, yv, cs - p.ctrl_h / 2, cs + p.ctrl_h / 2)
    bz = _safe_fillet(bz, "|Y", 1.5)
    bz = bz.cut(box(cx - 40.0, cx + 10.0, yv - 9.0, yv - 7.0, cs + 4.0, cs + 19.0))      # PV window
    bz = bz.cut(box(cx - 30.0, cx + 10.0, yv - 9.0, yv - 7.0, cs - 14.0, cs + 0.5))      # SV window
    out["controller"] = (on_face(bz), "gray", "96 x 48 PID controller bezel")
    trim = (box(rx0 + 3, rx1 - 3, yv - 0.4, yv, s0 + 3, s1 - 3).edges("|Y").fillet(p.recess_r - 2)
            .cut(box(rx0 + 4.5, rx1 - 4.5, yv - 1, yv + 1, s0 + 4.5, s1 - 4.5).edges("|Y").fillet(p.recess_r - 3))
            .cut(box(cx - p.ctrl_w / 2, cx + p.ctrl_w / 2, yv - 9, yv + 1, cs - p.ctrl_h / 2, cs + p.ctrl_h / 2)))
    out["panel_trim"] = (on_face(trim), "silver", "printed silver trim line")
    out["display_pv"] = (on_face(box(cx - 40.0, cx + 10.0, yv - 7.6, yv - 7.0, cs + 4.0, cs + 19.0)), "led_red", "PV LED display")
    out["display_sv"] = (on_face(box(cx - 30.0, cx + 10.0, yv - 7.6, yv - 7.0, cs - 14.0, cs + 0.5)), "led_green", "SV LED display")
    keys = None
    for (du, ds) in ((21.0, 13.3), (36.4, 13.3), (21.0, 2.1), (21.0, -9.6)):     # left/cycle, up, down (photo)
        kk = cyl(3.2, (cx + du, yv - 8.0, cs + ds), (0, -1, 0), 1.5).union(
            cyl(3.2, (cx + du + 2.5, yv - 8.0, cs + ds), (0, -1, 0), 1.5)).union(
            box(cx + du, cx + du + 2.5, yv - 9.5, yv - 8.0, cs + ds - 3.2, cs + ds + 3.2))
        keys = kk if keys is None else keys.union(kk)
    out["controller_keys"] = (on_face(keys), "keyblue", "membrane keys")
    # ---- DE-9 (vertical), three 22 mm pilot devices, rocker, legend plates
    du = ux(p.db9_u)
    db9 = box(du - 6.25, du + 6.25, yv - 1.0, yv, p.db9_s - 15.4, p.db9_s + 15.4).union(
        box(du - 4.2, du + 4.2, yv - 6.0, yv - 1.0, p.db9_s - 8.5, p.db9_s + 8.5))
    out["db9"] = (on_face(db9), "steel", "DE-9 RS-232 port")
    for name, frac, col in (("button_heat_off", p.btn_u[0], "red"), ("button_heat_ready", p.btn_u[1], "green"),
                            ("lamp_power", p.btn_u[2], "red")):
        bx = ux(frac)
        b = cyl(p.btn_bezel_d / 2, (bx, yv, p.btn_s), (0, -1, 0), 4.0)
        out[name + "_bezel"] = (on_face(b), "dark", "22 mm pilot device bezel")
        cap = cyl(p.btn_cap_d / 2, (bx, yv - 4.0, p.btn_s), (0, -1, 0), 7.0 if name != "lamp_power" else 9.0)
        out[name] = (on_face(cap), col, "22 mm pilot device")
    for k, frac in enumerate((p.btn_u[0], p.btn_u[1], p.btn_u[2], p.rocker_u)):
        bx = ux(frac)
        out[f"legend_{k + 1}"] = (on_face(box(bx - 8.5, bx + 8.5, yv - 0.3, yv, p.label_s - 4.5, p.label_s + 4.5)),
                                  "orange", "legend plate")
    rx = ux(p.rocker_u)
    rb = box(rx - 12.5, rx + 12.5, yv - 3.0, yv, p.rocker_s - 16.5, p.rocker_s + 16.5)
    out["rocker_bezel"] = (on_face(rb), "dark", "rocker switch bezel")
    rk = box(rx - 8.75, rx + 8.75, yv - 8.0, yv - 3.0, p.rocker_s - 11.0, p.rocker_s + 11.0)
    out["main_switch"] = (on_face(rk), "red", "illuminated rocker, Main Power On/Off")
    ey, ez = yf + 48.3, fl + 87.3                 # E-stop on the +X side face: ray-cast fit, low
    out["estop"] = (cyl(p.estop_d / 2, (x1 + 12.0, ey, ez), (1, 0, 0), 12.0), "red", "E-stop mushroom head")
    out["estop_collar"] = (cyl(16.0, (x1, ey, ez), (1, 0, 0), 12.0), "yellow", "E-stop collar")
    out["power_inlet"] = (box(x1 - 95.0, x1 - 65.0, yr, yr + 3.0, zb0 + 30.0, zb0 + 75.0), "dark", "IEC C14 inlet with fuse")
    return out


def _chamber_extras(p: P, g: dict) -> dict:
    """Terminal box, conduit, standoffs and the thermocouple connector."""
    out = {}
    xe = p.ch_L / 2
    tx, ty, tz = p.tbox
    by0, bz0 = p.tbox_front_y, p.tbox_bottom_z
    tb = box(xe, xe + tx, by0, by0 + ty, bz0, bz0 + tz).edges("|X").fillet(2.0)
    tb = tb.union(cyl(4.0, (xe + tx, by0 + 10.0, bz0 + tz - 12.0), (1, 0, 0), 5.0))
    tb = tb.union(cyl(4.0, (xe + tx, by0 + 25.0, bz0 + tz - 22.0), (1, 0, 0), 5.0))
    out["terminal_box"] = (tb, "blue", "painted steel")
    gl1 = cyl(9.0, (xe + 12.0, by0 + 22.0, bz0), (0, 0, -1), 16.0)
    x_side = p.base_W / 2
    gl2 = cyl(10.0, (x_side, g["base_front"] + 40.0, g["floor"] + 133.6), (1, 0, 0), 14.0)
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
    for sx in (-103.0, 103.0):
        for sy in (g["ch_front"] + 35.0, g["ch_rear"] - 35.0):
            sd = cyl(p.standoff_d / 2, (sx, sy, g["plate_top"]), (0, 0, 1), p.standoff_h)
            st = sd if st is None else st.union(sd)
    out["standoffs"] = (st, "steel", "steel")
    out["tc_connector"] = (box(-xe - 14.0, -xe, 20.0, 45.0, 38.0, 56.0), "yellow", "mini TC connector")
    return out


def _lid_parts(p: P, g: dict) -> dict:
    out = {}
    out.update(_chamber_half(p, g, upper=True))
    out.update({k: v for k, v in _latch(p, g).items() if k == "latch_lever"})
    out.update({k: v for k, v in _hinges(p, g).items() if k.endswith("_lid")})
    out.update({k: v for k, v in _labels(p, g).items() if k in ("plate_mti", "logo_otf")})
    out["tc_connector"] = _chamber_extras(p, g)["tc_connector"]
    return out


def tube_part(p: P = P(), length: float | None = None) -> cq.Workplane:
    L = p.tube_L if length is None else length
    return (cq.Workplane("YZ").circle(p.tube_od / 2).circle(p.tube_id / 2).extrude(L).translate((-L / 2, 0, 0)))


def blocks(p: P = P()) -> dict:
    out = {}
    for side, sg in (("L", -1), ("R", 1)):
        out[f"thermal_block_{side}"] = (cyl(p.block_d / 2, (sg * p.block_x - p.block_L / 2, 0, 0), (1, 0, 0), p.block_L),
                                        "block", "fibrous ceramic tube block")
    return out


def _fl25():
    spec = importlib.util.spec_from_file_location("mti_fl25_build", HERE.parent / "FL25" / "build.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def flanges(p: P = P(), accessories: bool = True) -> dict:
    """The FL25 1 in. flange pair as shipped on the 450 mm tube: barb flanges on both ends, the gauge and a
    needle valve on the left (-X) end, a needle valve on the right (MTI's FL25 photo; spares in this design)."""
    m = _fl25()
    out = {}
    seat = m.datums("barb")["tube_seat"]["point"][0]
    for side, sg, layout in (("L", -1, "gauge"), ("R", 1, "valve")):
        for k, (wp, col, mat) in m.parts("barb", accessories=layout if accessories else False).items():
            s = wp.translate((p.tube_L / 2 - seat, 0, 0))
            if sg < 0:
                s = s.rotate((0, 0, 0), (0, 0, 1), 180)
            out[f"fl25_{side}_{k}"] = (s, col, mat)
    return out


def build_parts(open_deg: float = 0.0, p: P = P(), include_tube: bool = False, flanges_on: bool = False,
                markings: bool = False) -> dict:
    """Every part as {"shape", "color", "material", "group"}; the lid group turns open_deg about the hinge axis.
    markings=True adds the labels' printed art, MTI's badge and the OTF-1200X letters (in place of their plain box)."""
    g = geometry(p)
    parts = {}

    def add(d, group):
        for k, (s, col, mat) in d.items():
            parts[k] = {"shape": s, "color": C.get(col, col), "material": mat, "group": group}

    add(_base(p, g), "base")
    add(_chamber_half(p, g, upper=False), "chamber_body")
    add({k: v for k, v in _latch(p, g).items() if k == "latch_keeper"}, "chamber_body")
    add({k: v for k, v in _hinges(p, g).items() if not k.endswith("_lid")}, "chamber_body")
    add({k: v for k, v in _labels(p, g).items() if k in ("label_danger", "label_warning")}, "chamber_body")
    ex = _chamber_extras(p, g)
    add({k: v for k, v in ex.items() if k != "tc_connector"}, "chamber_body")
    lid = _lid_parts(p, g)
    if markings:
        mk_body, mk_lid = _markings(p, g)
        add(mk_body, "chamber_body")
        lid.pop("logo_otf", None)
        lid.update(mk_lid)
    if open_deg:
        # opening turns the lid's front up and back about the hinge axis (parallel to X)
        for k, v in lid.items():
            s, col, mat = v
            lid[k] = (s.rotate((0, g["hinge_y"], g["hinge_z"]), (1, g["hinge_y"], g["hinge_z"]), -open_deg), col, mat)
    add(lid, "lid")
    if include_tube:
        parts["tube"] = {"shape": tube_part(p), "color": C["quartz"], "material": "fused quartz", "group": "tube"}
        add(blocks(p), "tube")
    if flanges_on:
        add(flanges(p), "flanges")
    return parts


def build(source: str = "auto", open_deg: float = 0.0, p: P = P(), include_tube: bool = False, markings: bool = False):
    """(workplane, source used), as cad/library/libcad.py expects. MTI publishes no CAD for this furnace,
    so the source is always this reconstruction ("drawing"). markings=True adds the labels' art and lettering."""
    if source not in ("auto", "vendor", "drawing"):
        raise ValueError(source)
    if source == "vendor":
        raise FileNotFoundError("MTI publishes no CAD for the OTF-1200X-S; use the reconstruction")
    return assembly(open_deg, p, include_tube, markings=markings), "drawing"


def assembly(open_deg: float = 0.0, p: P = P(), include_tube: bool = False, flanges_on: bool = False,
             markings: bool = False) -> cq.Workplane:
    """One compound of every part (closed by default)."""
    parts = build_parts(open_deg, p, include_tube, flanges_on, markings)
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([v["shape"].val() for v in parts.values()])])


def datums(p: P = P()) -> dict:
    """Named mating datums in the furnace frame (mm)."""
    g = geometry(p)
    xe = p.ch_L / 2
    feet = [(sx * (p.base_W / 2 - p.foot_inset), y, g["floor"])
            for sx in (-1, 1) for y in (g["base_front"] + p.foot_inset, g["base_rear"] - p.foot_inset)]
    return {
        "tube_axis": {"point": (0.0, 0.0, 0.0), "direction": (1.0, 0.0, 0.0), "height_above_floor": round(g["axis_z"], 1),
                      "uncertainty": "+/-3"},
        "heated_zone": {"x": (-p.heated_L / 2, p.heated_L / 2), "center": (0.0, 0.0, 0.0)},
        "uniform_zone_600C": {"x": (-p.uniform_L / 2, p.uniform_L / 2)},
        "tube_port_left": {"point": (-xe, 0.0, 0.0), "normal": (-1.0, 0.0, 0.0), "bore_d": p.endcap_bore_d,
                           "liner_channel_d": p.liner_channel_d},
        "tube_port_right": {"point": (xe, 0.0, 0.0), "normal": (1.0, 0.0, 0.0), "bore_d": p.endcap_bore_d,
                            "liner_channel_d": p.liner_channel_d},
        "thermal_blocks": {"x": ((-p.block_x - p.block_L / 2, -p.block_x + p.block_L / 2),
                                 (p.block_x - p.block_L / 2, p.block_x + p.block_L / 2)), "d": p.block_d},
        "shipped_tube_ends": {"x": (-p.tube_L / 2, p.tube_L / 2), "note": "450 mm tube centered (MTI); spare here"},
        "fl25_tube_seats": {"x": (-p.tube_L / 2, p.tube_L / 2), "note": "FL25 outer-flange faces on the shipped tube's ends"},
        "feet": feet,
        "foot_d": p.foot_d,
        "floor_plane_z": g["floor"],
        "base_footprint": {"x": (-p.base_W / 2, p.base_W / 2), "y": (g["base_front"], g["base_rear"])},
        "base_front_face_y": g["base_front"],
        "chamber_box": {"x": (-xe, xe), "y": (g["ch_front"], g["ch_rear"]), "z": (g["ch_bot"], g["ch_top"])},
        "split_plane_z": 0.0,
        "hinge_axis": {"point": (0.0, g["hinge_y"], g["hinge_z"]), "direction": (1.0, 0.0, 0.0),
                       "open_angle_max_deg": 104.0, "rest_angle_deg": "90 to 104",
                       "swept_height_above_floor": 573.9, "rest_reach_y_max": 315.5,
                       "lid_support": "none (no gas spring); rests open on the hinges and a stop (not identified)"},
        "latch": {"point": (0.0, g["ch_front"] - p.latch_proud, 0.0)},
        "power_inlet": {"point": (p.base_W / 2 - 80.0, g["base_rear"], g["floor"] + p.foot_h + 52.0), "type": "IEC C14"},
        "conduit_entry_base": {"point": (p.base_W / 2, g["base_front"] + 40.0, g["floor"] + 133.6)},
        "terminal_box": {"x": (xe, xe + p.tbox[0]), "y": (p.tbox_front_y, p.tbox_front_y + p.tbox[1]),
                         "z": (p.tbox_bottom_z, p.tbox_bottom_z + p.tbox[2])},
        "db9": {"note": "RS-232 to the controller (MTS01 software), on the panel face", "u_from_left": round(p.db9_u * p.base_W, 1)},
    }


def check_interference(angles=(0, 15, 30, 45, 60, 75, 90, 104), p: P = P(), tol_mm3: float = 1.0, flanges_on: bool = True) -> list:
    """Exact OpenCascade booleans: every pair of parts closed, then the lid group against everything else
    through the swing, with the shipped tube, blocks and flanges in place. Returns [(angle, a, b, mm3)]."""
    import itertools
    hits = []
    for ang in angles:
        parts = build_parts(ang, p, include_tube=True, flanges_on=flanges_on)
        sol = {k: v["shape"].val() for k, v in parts.items()}
        bb = {k: s.BoundingBox() for k, s in sol.items()}
        for a, b in itertools.combinations(parts, 2):
            if ang and (parts[a]["group"] == "lid") == (parts[b]["group"] == "lid"):
                continue
            A, B = bb[a], bb[b]
            if (A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin
                    or A.zmax < B.zmin or B.zmax < A.zmin):
                continue
            v = sol[a].intersect(sol[b]).Volume()
            if v > tol_mm3:
                hits.append((ang, a, b, round(v, 1)))
    return hits


DATUMS = datums()


def envelope(open_deg: float = 0.0, p: P = P(), flanges_on: bool = False) -> tuple:
    bb = assembly(open_deg, p, flanges_on=flanges_on).val().BoundingBox()
    return bb.xlen, bb.ylen, bb.zlen, bb


# ------------------------------------------------------------------ render
def _mesh(shape, tol=0.3):
    import tempfile
    import pyvista as pv
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "m.stl"
        cq.exporters.export(shape, str(f), tolerance=tol, angularTolerance=0.2)
        return pv.read(str(f))


def _section(parts: dict, keep: cq.Workplane) -> dict:
    """Exact section: every part intersected with the half-space box `keep` (capped faces, not open meshes)."""
    out = {}
    for k, v in parts.items():
        try:
            s = v["shape"].intersect(keep)
            if s.val().Volume() > 1e-3:
                out[k] = {**v, "shape": s}
        except Exception:
            continue
    return out


def _panel_camera(p: P = P(), dist: float = 760.0, side: float = 140.0):
    """Camera square to the inclined control-panel face (slightly from the right), for close-ups."""
    g = geometry(p)
    zb0 = g["floor"] + p.foot_h
    zft = g["plate_top"] - p.plate_lip
    L = math.hypot(p.front_incline_top, zft - zb0)
    up = (0.0, p.front_incline_top / L, (zft - zb0) / L)
    n = (0.0, -up[2], up[1])
    sc = sum(p.recess_s) / 2
    c = (-p.base_W / 2 + p.base_W * sum(p.recess_u) / 2, g["base_front"] + sc * up[1], zb0 + sc * up[2])
    eye = (c[0] + side, c[1] + dist * n[1], c[2] + dist * n[2])
    return [eye, c, up]


def render(path: Path, p: P = P(), size=(1800, 1480)) -> None:
    """Five views: closed with the shipped tube, blocks and FL25 flanges; lid open 90 deg; the control panel
    square on; a cross-section at the heated zone's center (x = 0); a long section through the tube axis."""
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    g = geometry(p)
    big = 1e4
    closed_all = build_parts(0.0, p, include_tube=True, flanges_on=True)
    views = [
        ("Closed, with the 450 mm tube, thermal blocks and FL25 flanges as shipped", closed_all,
         [(-760, -1350, 560), (0, 0, -60), (0, 0, 1)], 30.0, (900, 760)),
        ("Lid open 90 deg on its two rear hinges (no gas spring); liner halves, cavity and coils",
         build_parts(90.0, p), [(620, -1100, 760), (0, 40, -20), (0, 0, 1)], 30.0, (900, 760)),
        ("Control panel as measured on MTI's photo (controller, DE-9, buttons, lamp, rocker)",
         {k: v for k, v in build_parts(0.0, p).items() if v["group"] == "base"}, _panel_camera(p), 21.0, (700, 560)),
        ("Section x = 0: liner R 95, cavity 85 x 70, coils, tube",
         _section(closed_all, box(-big, 0.0, -big, big, -big, big)), [(900, -260, 380), (0, 0, -60), (0, 0, 1)], 30.0, (500, 560)),
        ("Section y = 0: heated zone 200, liner 280, caps 35.8, blocks",
         _section(closed_all, box(-big, big, 0.0, big, -big, big)), [(-420, -1350, 420), (0, 0, -40), (0, 0, 1)], 27.0, (600, 560)),
    ]
    tiles = []
    for title, parts, cam, va, (w, h) in views:
        pl = pv.Plotter(off_screen=True, window_size=(w, h))
        pl.set_background("white")
        for name, v in parts.items():
            m = _mesh(v["shape"])
            op = 0.45 if name == "tube" and "Section" not in title else 1.0
            pl.add_mesh(m, color=v["color"], opacity=op, smooth_shading=False, specular=0.25, show_edges=False)
            if "Section" in title:     # outlines make the cut faces readable
                e = m.extract_feature_edges(35.0)
                if e.n_points:
                    pl.add_mesh(e, color="#222222", line_width=1)
        pl.camera_position = cam
        pl.camera.view_angle = va
        pl.reset_camera_clipping_range()
        pl.enable_anti_aliasing("ssaa")
        tiles.append((title, Image.fromarray(pl.screenshot(return_img=True))))
        pl.close()
    out = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(out)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 17)
        small = ImageFont.truetype("DejaVuSans.ttf", 14)
    except OSError:
        font = small = None
    d.text((14, 8), "MTI OTF-1200X-S, 1 in. tube, 110 V: reconstruction from MTI's drawings and photos and a 1080p walk-around "
                    "(SfM, f = 1909 px). Render, not a photo.", fill="black", font=font)
    d.text((14, 32), f"Tube axis {g['axis_z']:.1f} mm above the floor; chamber 330 x 270 x {p.ch_H:.1f}; base {p.base_W:.0f} x "
                     f"{p.base_D:.0f}; closed 400 high, open {g['axis_z'] + p.ch_D + p.hinge_axis_back:.0f} to the lid's front edge.",
             fill="black", font=font)
    pos = [(0, 60), (900, 60), (0, 900), (700, 900), (1200, 900)]
    for (title, t), (x, y) in zip(tiles, pos):
        out.paste(t, (x, y + 22))
        d.text((x + 10, y + 2), title, fill="black", font=small)
    out.save(path)


def turntable(path: Path, p: P = P(), size=(1280, 720), fps: int = 30) -> None:
    """MP4: one turn closed with the tube and flanges, the lid opening to 90 deg and closing, and the two
    sections. Meshes once and moves the lid meshes about the hinge axis per frame."""
    import numpy as np
    import pyvista as pv
    import imageio.v2 as imageio
    g = geometry(p)
    parts = build_parts(0.0, p, include_tube=True, flanges_on=True)
    meshes = {k: (_mesh(v["shape"]), v["color"], v["group"]) for k, v in parts.items()}
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    actors = {}
    for k, (m, col, grp) in meshes.items():
        actors[k] = pl.add_mesh(m.copy(), color=col, opacity=0.45 if k == "tube" else 1.0, smooth_shading=False, specular=0.25)
    pl.enable_anti_aliasing("ssaa")
    w = imageio.get_writer(str(path), fps=fps, codec="libx264", quality=8, macro_block_size=8,
                           ffmpeg_params=["-pix_fmt", "yuv420p"])
    tgt = np.array([0.0, 10.0, -60.0])

    def shot(az_deg, elev=380.0, r=1500.0, va=30.0):
        a = math.radians(az_deg)
        pl.camera_position = [tuple(tgt + np.array([r * math.sin(a), -r * math.cos(a), elev])), tuple(tgt), (0, 0, 1)]
        pl.camera.view_angle = va
        pl.reset_camera_clipping_range()
        pl.render()
        w.append_data(pl.screenshot(return_img=True))

    def set_lid(deg):
        for k, (m, col, grp) in meshes.items():
            if grp != "lid":
                continue
            mm = m.copy()
            if deg:
                mm.translate((0, -g["hinge_y"], -g["hinge_z"]), inplace=True)
                mm.rotate_x(-deg, inplace=True)
                mm.translate((0, g["hinge_y"], g["hinge_z"]), inplace=True)
            actors[k].mapper.SetInputData(mm)
            actors[k].mapper.Update()

    for i in range(fps * 8):                       # one turn, closed
        shot(-30 + 360 * i / (fps * 8))
    for i in range(fps * 3):                       # open the lid
        set_lid(90.0 * (1 - math.cos(math.pi * i / (fps * 3 - 1))) / 2)
        shot(-30 + 10 * i / (fps * 3))
    for i in range(fps * 4):                       # look in, slowly
        shot(-20 + 50 * i / (fps * 4), elev=520.0)
    for i in range(fps * 3):                       # close
        set_lid(90.0 * (1 + math.cos(math.pi * i / (fps * 3 - 1))) / 2)
        shot(30 - 60 * i / (fps * 3))
    pl.close()
    big = 1e4
    for title, keep, cam_fn in (
            ("x", box(-big, 0.0, -big, big, -big, big), lambda i, n: [(900 - 300 * i / n, -260 - 200 * i / n, 380), (0, 0, -60), (0, 0, 1)]),
            ("y", box(-big, big, 0.0, big, -big, big), lambda i, n: [(-80 + 160 * i / n, -1500, 150 + 100 * i / n), (0, 0, -40), (0, 0, 1)])):
        sec = _section(parts, keep)
        pl = pv.Plotter(off_screen=True, window_size=size)
        pl.set_background("white")
        for k, v in sec.items():
            m = _mesh(v["shape"])
            pl.add_mesh(m, color=v["color"], smooth_shading=False, specular=0.25)
            e = m.extract_feature_edges(35.0)
            if e.n_points:
                pl.add_mesh(e, color="#222222", line_width=1)
        pl.enable_anti_aliasing("ssaa")
        n = fps * 4
        for i in range(n):
            pl.camera_position = cam_fn(i, n)
            pl.camera.view_angle = 30.0 if title == "x" else 24.0
            pl.reset_camera_clipping_range()
            pl.render()
            w.append_data(pl.screenshot(return_img=True))
        pl.close()
    w.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--open", type=float, default=0.0)
    ap.add_argument("--step", type=Path)
    ap.add_argument("--render", type=Path)
    ap.add_argument("--check", action="store_true", help="interference closed and through the lid swing; exit 1 on overlap")
    ap.add_argument("--turntable", type=Path, help="write an MP4 turntable (lid swing and sections included)")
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
    if a.turntable:
        turntable(a.turntable)
    if a.check:
        hits = check_interference()
        print("interference, closed and lid at 15 to 104 deg (its fitted rest angle), tube, blocks and flanges in place:", hits if hits else "none (pass)")
        raise SystemExit(1 if hits else 0)
