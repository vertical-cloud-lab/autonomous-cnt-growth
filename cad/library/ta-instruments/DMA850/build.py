#!/usr/bin/env python3
"""TA Instruments Discovery DMA 850 (BOM M91), reconstructed in CadQuery. Millimeters throughout.

TA publishes no CAD for the DMA 850, so this is a reconstruction (source level 2 and 3 in the
fidelity rules): the envelope, open-furnace height, mass and utilities come from TA's own
Site Preparation Guide (Rev K, January 2024); the shape, the hinged furnace, the shield stack, the
clamp posts and the 3-point and film clamps come from TA's product images and TA's own YouTube
videos, scaled from the published numbers (the 50 mm span of the 3-point clamp, the 380 mm width,
the 535 and 685 mm heights). Every parameter below names its source and a confidence; part.yaml
lists the same with URLs and timestamps. Nothing here is TA's geometry.

    python build.py                       build, run the self-checks, print the table (exit 1 on a failure)
    python build.py --out DIR --step      also export STEP files (closed, open, 3-point and film clamps)

Frame: x to the instrument's right (seen from the front), y from the front face toward the back,
z up from the bench top. Origin: bench top, left-right center, front-most point of the body.

Importing: `libcad.part("ta-instruments/DMA850")` gives (Workplane, DATUMS, "drawing") like every
library part. For named parts and other states use build_parts(P(span=20), state="open",
clamp="3pb" | "film") -> dict name -> Part(shape, color, group, moves); datums() gives the named
mating datums in the same frame.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class P:
    # --- Envelope and utilities: TA DMA 850 Site Preparation Guide, Rev K (Jan 2024), p. 5 and 6. HIGH.
    site_width: float = 380.0       # "Width: 38 cm (15 in)": kept as the site envelope for bench layout (datum)
    width: float = 310.0            # body at its widest (the base), from TA's own CAD: the front wireframe in S4 at
                                    #   0:33.8 with a camera fitted to 7 landmarks (fidelity.py, rms 3 mm). TA's photo
                                    #   (S1 p.5) and ghost render (S3) agree (300 to 316). 380 cannot be the body: at
                                    #   TA's 535 mm height the images would then be 658 mm tall. MEDIUM, +/-8
    depth: float = 470.0            # "Depth: 47 cm (18.5 in)". No TA side view checks it (LOW for the body itself)
    height_closed: float = 535.0    # "Height with furnace CLOSED: 53.5 cm (21 in)"
    height_open: float = 685.0      # "Height with furnace OPEN: 68.5 cm (27 in)"
    mass_kg: float = 34.0           # "Weight: 34 kg (75 lbs)"
    # --- Body proportions: TA front image (site guide p. 5) and ghosted product render. MEDIUM.
    foot_h: float = 12.0            # chrome round feet, photo estimate (LOW)
    foot_d: float = 32.0            # photo estimate (LOW)
    base_top: float = 135.0         # seam between the base band and the side covers (MEDIUM, +/-15)
    deck_z: float = 372.0           # body top under the furnace = top of the bronze panel (MEDIUM, +/-10)
    body_taper_deg: float = 2.3     # side covers lean in: wireframe 309 at the base, 291 at the shoulders (MEDIUM)
    corner_r: float = 45.0          # plan-view corner radius, photo estimate (LOW)
    panel_top_w: float = 215.0      # bronze front panel at its top edge: TA wireframe 211 to 217, ghost 237 (MEDIUM, +/-12)
    panel_top_z: float = 367.0      # its top edge, a dark strip of shell above it: wireframe 361, ghost 369 (MEDIUM)
    panel_half_w: tuple = ((320.0, 104.0), (259.0, 102.0), (200.0, 97.0), (136.0, 91.0), (90.0, 83.0),
                           (46.0, 74.0), (28.0, 60.0), (21.0, 34.0))   # (z, half-width) down the sides, wireframe
    panel_t: float = 16.0           # how far the panel stands proud of the body (LOW)
    screen_w: float = 115.2         # 5.7 in 4:3 touch screen, active area; site-guide front image gives
    screen_h: float = 86.4          #   119 x 84 mm (MEDIUM: the diagonal is inferred, not stated by TA)
    screen_zc: float = 275.0        # screen center height (MEDIUM, +/-8)
    hood_w: float = 164.0           # bezel opening, top edge width (wireframe 163.8; MEDIUM)
    hood_w_bottom: float = 149.0    # bottom edge width (wireframe; MEDIUM)
    hood_top_z: float = 348.0       # opening top edge (wireframe and ghost agree within 3 mm)
    hood_bottom_z: float = 214.0    # opening bottom edge (wireframe 214 to 217; the screen sits low under a deep visor)
    hood_depth: float = 22.0        # screen recess: the GCA photo and ghost render show a deep bronze visor (LOW);
                                    #   the pocket is cut through the shell too, so the screen sits in it (checked)
    logo_zc: float = 168.0          # oval TA badge under the screen (MEDIUM)
    badge_zc: float = 46.0          # "DISCOVERY DMA850" plate (MEDIUM)
    power_zc: float = 136.0         # green-ringed power button, right side near the front: ghost fit (MEDIUM)
    power_y: float = 40.0
    gasport_zc: float = 362.0       # 1/8 in tube fitting on the left shoulder (MEDIUM); TA supplies 1/8 in
    gasport_y: float = 95.0         #   polyethylene tubing (site guide p. 6); function not stated by TA. Depth from
                                    #   two views: the front wireframe fixes x and z, the 3/4 render gives 90 to 105
    gasport_reach: float = 56.0     # tube end beyond the body side (wireframe 51 to 57: two hexes and a tube end)
    # --- Furnace (hinged hood: collar + box). Hinge at the back, opened by hand: TA video egR8QpDcZOg
    #     at 3:52-3:57 and the clamp videos (bore faces the camera behind the clamp). MEDIUM-LOW.
    furn_front_y: float = 45.0      # collar front face behind the panel top (MEDIUM, +/-10)
    collar_w0: float = 212.0        # collar width at its base, front view: TA wireframe 210 (MEDIUM, +/-6)
    collar_w1: float = 184.0        # at its top: wireframe 179, ghost 189
    collar_top: float = 448.0       # collar/box seam (MEDIUM, +/-8)
    collar_rear_y: float = 265.0    # (LOW, +/-25)
    chamfer_start_y: float = 215.0  # rear corners chamfered in plan (TA wireframe at 0:26) (LOW)
    rear_w: float = 140.0           # rear edge width (LOW)
    box_w0: float = 172.0           # top box: front-view trapezoid 172 -> 158 (MEDIUM, +/-6)
    box_w1: float = 158.0
    box_front_y: float = 57.0       # (MEDIUM)
    box_rear_y0: float = 240.0      # box rear at its base (LOW)
    box_rear_y1: float = 205.0      # box rear at its top: sloped back (LOW)
    seat_gap: float = 4.0           # furnace plate rests on the seat ring, 4 mm above the deck (LOW)
    plate_t: float = 8.0            # silver bottom plate of the furnace (LOW)
    bore_d: float = 104.0           # heated bore, clears the shield stack (MEDIUM, +/-8)
    bore_top: float = 500.0         # top of the heated cavity (LOW, +/-10)
    mouth_d: float = 150.0          # counterbore at the furnace mouth around the shield stack: needed so the
    mouth_top: float = 406.0        #   hinged hood clears the stack (build.py sweep check); matches the large
                                    #   ring on the furnace face (S5 2:45, S4 0:26) (LOW)
    ring_od: float = 150.0          # bore ring on the furnace's bottom face (MEDIUM)
    hinge_y: float = 283.0          # hinge pin axis: set so that the open height is 685 mm with the
    hinge_z: float = 452.0          #   bore standing just behind the clamp, as TA's videos show (LOW, +/-25)
    knob_d: float = 26.0            # knurled knob on the collar's right side (MEDIUM); function unconfirmed
    knob_zc: float = 425.0          # fidelity.py: front wireframe 427.5, ghost 421 (MEDIUM)
    knob_reach: float = 12.5        # stem plus knurled disc beyond the collar side (wireframe: faces 219 mm apart)
    knob_y: float = 95.0
    notch_w: float = 44.0           # front notch with the black latch (MEDIUM)
    notch_h: float = 34.0
    # --- Clamp axis, deck seat, shield stack, posts: TA clamp images and 3-point video. MEDIUM-LOW.
    axis_y: float = 160.0           # clamp axis behind the front face (LOW, +/-30; the key unknown)
    seat_od: float = 156.0          # deck seat ring (TA wireframe at 0:26) (LOW)
    seat_id: float = 108.0
    shield_d: float = 98.0          # 6 dark shield plates + a cross-scored stainless top plate (MEDIUM)
    shield_n: int = 6
    shield_t: float = 1.5
    shield_pitch: float = 4.0
    top_plate_t: float = 3.0
    post_d: float = 6.5             # 4 stationary posts, 17.7 mm apart in x (video gXYOjiwCJ5E 3:31,
    post_dx: float = 8.9            #   scaled from the 50 mm span) (MEDIUM, +/-1)
    post_dy: float = 8.9            # (LOW: rear pair hidden in every view)
    post_len: float = 52.0          # stack top to clamp plate (MEDIUM, +/-5)
    drive_d: float = 7.0            # drive shaft (MEDIUM)
    travel: float = 25.0            # "25 mm continuous range of travel" (brochure p. 4). HIGH.
    tc_d: float = 2.0               # thermocouple sheath beside the shaft (MEDIUM)
    # --- 3-point bend clamp (TA spans 5, 10, 15, 20, 50 mm: brochure p. 18; samples up to 15 mm wide
    #     and 7 mm thick: UCSB MRL clamp table). Shapes from video gXYOjiwCJ5E 0:33-0:75, 3:31-4:22.
    span: float = 20.0              # REQ-507 asks for 10 to 20 mm spans
    cplate_t: float = 8.0           # stationary clamp plate (8.3 measured) (MEDIUM)
    cplate_dy: float = 30.0         # (LOW)
    support_h: float = 12.5         # plate top to sample plane (MEDIUM, +/-1.5)
    roller_d: float = 4.0           # roller-bearing supports on the 20 and 50 mm clamps (brochure) (LOW size)
    loop_t: float = 7.0             # movable loop (window plate) on the drive shaft, 7 mm thick (MEDIUM)
    loop_w: float = 24.0            # (LOW)
    window_w: float = 16.0          # passes samples up to 15 mm wide (TA) (derived)
    window_h: float = 8.5           # 7 mm thickness + 1.5 mm (derived)
    sample_max_t: float = 7.0       # TA 3-point limit (UCSB MRL table). HIGH (secondary source)
    # --- Film tension clamp (samples 5 to 30 mm long, up to 8 mm wide, 2 mm thick: UCSB MRL table).
    film_len: float = 20.0
    # --- Specimen: REQ-507 foil.
    foil_t: float = 0.025
    foil_w: float = 4.0
    foil_overhang: float = 15.0     # agent-proposed: each end past the support, so a gripper can hold it
    # --- Power control box (site guide p. 5): 18 W x 43 D x 25 H cm, 5.6 kg, 2 m cable. HIGH.
    pcb_w: float = 180.0
    pcb_d: float = 430.0
    pcb_h: float = 250.0
    # --- Bench (site guide p. 3): marble table 89 x 61 cm, at least 31 cm from the wall. HIGH.
    table_w: float = 890.0
    table_d: float = 610.0
    wall_gap: float = 310.0


CONE_XY = (-52.0, -44.0)   # ceramic cone, relative to the clamp axis (photo estimate, LOW)
TC_XY = (15.5, -4.0)       # thermocouple, relative to the clamp axis (video 3:31, MEDIUM)

# Colors (RGB 0-1) for renders.
BRONZE = (0.80, 0.47, 0.24)
CHARCOAL = (0.20, 0.22, 0.25)
DARK = (0.12, 0.13, 0.15)
STEEL = (0.74, 0.75, 0.77)
ALU = (0.83, 0.84, 0.86)
GLASS = (0.10, 0.16, 0.22)
COPPER = (0.78, 0.50, 0.30)
CERAMIC = (0.95, 0.95, 0.92)
GREEN = (0.15, 0.75, 0.35)
RED = (0.85, 0.15, 0.12)


@dataclass
class Part:
    shape: cq.Shape
    color: tuple
    group: str            # body, furnace, stack, drive, clamp, sample
    moves: str = "fixed"  # fixed, furnace (hinge), drive (z), none
    material: str = ""
    note: str = ""


# ---------------------------------------------------------------- helpers
def _box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _cyl_z(d, z0, z1, x=0.0, y=0.0) -> cq.Workplane:
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def _cyl_x(d, x0, x1, y, z) -> cq.Workplane:
    return cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0).translate((x0, y, z))


def _cyl_y(d, y0, y1, x, z) -> cq.Workplane:
    w = cq.Workplane("XZ").circle(d / 2).extrude(y1 - y0)      # XZ extrudes toward -y
    return w.translate((x, y1, z))


def _front_extrude(pts, y0, y1) -> cq.Workplane:
    """Extrude a front-view outline (x, z) from y0 to y1."""
    w = cq.Workplane("XZ").polyline(pts).close().extrude(y1 - y0)
    return w.translate((0, y1, 0))


def _plan_loft(outline0, z0, outline1, z1) -> cq.Workplane:
    """Loft between two plan outlines [(x, y), ...] at heights z0 and z1 (same vertex count)."""
    w = (cq.Workplane("XY").workplane(offset=z0).polyline(outline0).close()
         .workplane(offset=z1 - z0).polyline(outline1).close().loft(ruled=True))
    return w


def _furnace_outline(p: P, inset: float, rear_inset: float = 0.0):
    hw = p.collar_w0 / 2 - inset
    rw = p.rear_w / 2 - inset * 0.5
    y0 = p.furn_front_y + inset * 0.3
    yc = p.chamfer_start_y
    y1 = p.collar_rear_y - rear_inset
    return [(-hw, y0), (hw, y0), (hw, yc), (rw, y1), (-rw, y1), (-hw, yc)]


# ---------------------------------------------------------------- body (fixed)
def body_parts(p: P) -> dict:
    parts = {}
    hw, D = p.width / 2, p.depth
    # Feet: four chrome rounds.
    feet = None
    for fx in (-hw + 38, hw - 38):
        for fy in (40.0, D - 40.0):
            f = _cyl_z(p.foot_d, 0, p.foot_h, fx, fy)
            feet = f if feet is None else feet.union(f)
    parts["feet"] = Part(feet.val(), STEEL, "body", note="photo estimate")
    # Base band: full width and depth, rounded in plan.
    base = (cq.Workplane("XY").workplane(offset=p.foot_h)
            .sketch().rect(p.width, D - 6).vertices().fillet(p.corner_r).finalize()
            .extrude(p.base_top - p.foot_h).translate((0, (D - 6) / 2 + 6, 0)))
    # Side covers and back: tapered extrusion up to the deck.
    upper = (cq.Workplane("XY").workplane(offset=p.base_top)
             .sketch().rect(p.width, D - 14).vertices().fillet(p.corner_r).finalize()
             .extrude(p.deck_z - p.base_top, taper=p.body_taper_deg).translate((0, (D - 14) / 2 + 14, 0)))
    shell = base.union(upper)
    try:
        shell = shell.faces(">Z").edges().fillet(10.0)
    except Exception:
        pass
    # Front panel (bronze), waisted outline in front view.
    zt = p.deck_z
    right = [(p.panel_top_w / 2, p.panel_top_z)] + [(hw_, z) for (z, hw_) in p.panel_half_w]
    pts = right + [(-x, z) for (x, z) in reversed(right)]
    panel = _front_extrude(pts, 0.0, p.panel_t + 12)
    # Screen hood: tapered pocket in the panel.
    hz = p.screen_zc

    def bezel(grow: float, depth: float) -> cq.Workplane:
        front = [(-p.hood_w / 2 - grow, p.hood_top_z + grow), (p.hood_w / 2 + grow, p.hood_top_z + grow),
                 (p.hood_w_bottom / 2 + grow, p.hood_bottom_z - grow),
                 (-p.hood_w_bottom / 2 - grow, p.hood_bottom_z - grow)]
        w = (cq.Workplane("XZ").polyline(front).close()
             .workplane(offset=depth).center(0, hz).rect(p.screen_w + 14 + 2 * grow, p.screen_h + 12 + 2 * grow)
             .loft())
        return w.mirror("XZ")      # XZ lofts toward -y; mirrored, the pocket runs from y=0 back to y=depth

    panel = panel.cut(bezel(0.0, p.hood_depth))
    shell = shell.cut(bezel(1.0, p.hood_depth + 3.0))   # 1 mm larger, hidden behind the panel's walls
    parts["front_panel"] = Part(panel.val(), BRONZE, "body", note="bronze panel; shape from TA images")
    parts["body_shell"] = Part(shell.val(), CHARCOAL, "body", note="base band, side covers, back")
    screen = _box(-p.screen_w / 2, p.screen_w / 2, p.hood_depth - 2.0, p.hood_depth,
                  hz - p.screen_h / 2, hz + p.screen_h / 2)   # sits on the pocket floor
    parts["touch_screen"] = Part(screen.val(), GLASS, "body", note="5.7 in class color touch screen")
    logo = cq.Workplane("XZ").center(0, p.logo_zc).ellipse(17, 10).extrude(2.0).translate((0, 0.6, 0))
    parts["ta_badge"] = Part(logo.val(), STEEL, "body")
    badge = _box(-31, 31, -1.4, 0.6, p.badge_zc - 8.5, p.badge_zc + 8.5)
    parts["model_badge"] = Part(badge.val(), STEEL, "body", note="DISCOVERY DMA850 plate")
    # Power button on the right side (base band is full width there).
    pw = _cyl_x(16.0, hw - 1.0, hw + 3.0, p.power_y, p.power_zc)
    parts["power_button"] = Part(pw.val(), GREEN, "body", note="green ring; photo")
    # Gas port, left shoulder: 1/8 in tube fitting (hex 7/16 in = 11.1 mm A/F) and tube stub.
    side_x = -(hw - (p.gasport_zc - p.base_top) * math.tan(math.radians(p.body_taper_deg)))
    hexb = (cq.Workplane("YZ").polygon(6, 11.1 / math.cos(math.pi / 6)).extrude(14.0)
            .translate((side_x - 14.0, p.gasport_y, p.gasport_zc)))
    nut = (cq.Workplane("YZ").polygon(6, 11.1 / math.cos(math.pi / 6)).extrude(10.0)
           .translate((side_x - 30.0, p.gasport_y, p.gasport_zc)))
    stub = _cyl_x(3.175, side_x - p.gasport_reach, side_x - 14.0, p.gasport_y, p.gasport_zc)
    hexb = hexb.union(nut)
    parts["gas_port"] = Part(hexb.union(stub).val(), STEEL, "body",
                             note="1/8 in tube fitting; TA supplies 1/8 in tubing (site guide p. 6)")
    # Deck seat ring around the shield stack, with screw heads.
    ax, ay = 0.0, p.axis_y
    seat = (cq.Workplane("XY").workplane(offset=p.deck_z).center(ax, ay)
            .circle(p.seat_od / 2).circle(p.seat_id / 2).extrude(p.seat_gap))
    rs = 0.5 * (p.seat_od + p.seat_id) / 2
    for k in range(12):
        a = 2 * math.pi * k / 12
        seat = seat.cut(_cyl_z(5.5, p.deck_z + p.seat_gap - 0.6, p.deck_z + p.seat_gap + 1,
                               ax + rs * math.cos(a), ay + rs * math.sin(a)))
    parts["deck_seat_ring"] = Part(seat.val(), ALU, "body", note="TA wireframe at 0:26 of egR8QpDcZOg")
    # Hinge brackets (two plates either side of the pin), rising from the deck.
    br = None
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 40.0, sx * 52.0))
        b = _box(x0, x1, p.hinge_y - 13, p.hinge_y + 13, p.deck_z, p.hinge_z + 10)
        br = b if br is None else br.union(b)
    parts["hinge_brackets"] = Part(br.val(), STEEL, "body", note="silver post at the right rear, video 3:55 (LOW)")
    return parts


# ---------------------------------------------------------------- furnace (moves about the hinge)
def furnace_parts(p: P) -> dict:
    parts = {}
    z0 = p.deck_z + p.seat_gap
    zp = z0 + p.plate_t
    # Silver bottom plate with the bore ring.
    plate = _plan_loft(_furnace_outline(p, 0.0), z0 + 1.5, _furnace_outline(p, 0.0), zp)
    plate = plate.cut(_cyl_z(p.mouth_d, z0 - 1, zp + 1, 0, p.axis_y))
    plate = plate.cut(_cyl_z(16.0, z0 - 1, zp + 4.0, CONE_XY[0], p.axis_y + CONE_XY[1]))
    ring = (cq.Workplane("XY").workplane(offset=z0).center(0, p.axis_y)
            .circle(p.ring_od / 2 + 6).circle(p.mouth_d / 2).extrude(1.5))
    plate = plate.union(ring).cut(_cyl_z(16.0, z0 - 1, zp + 4.0, CONE_XY[0], p.axis_y + CONE_XY[1]))
    parts["furnace_plate"] = Part(plate.val(), ALU, "furnace", "furnace",
                                  note="silver plate with the bore ring; faces forward when open")
    # Collar: lofted, narrower at the top in front view.
    inset = (p.collar_w0 - p.collar_w1) / 2
    collar = _plan_loft(_furnace_outline(p, 0.0), zp, _furnace_outline(p, inset, 6.0), p.collar_top)
    # Top box: lofted, sloped back.
    b0 = [(-p.box_w0 / 2, p.box_front_y), (p.box_w0 / 2, p.box_front_y),
          (p.box_w0 / 2, p.box_rear_y0), (-p.box_w0 / 2, p.box_rear_y0)]
    b1 = [(-p.box_w1 / 2, p.box_front_y + 7), (p.box_w1 / 2, p.box_front_y + 7),
          (p.box_w1 / 2, p.box_rear_y1), (-p.box_w1 / 2, p.box_rear_y1)]
    box = _plan_loft(b0, p.collar_top, b1, p.height_closed)
    hood = collar.union(box)
    # Heated bore and the front notch.
    hood = hood.cut(_cyl_z(p.bore_d, z0 - 1, p.bore_top, 0, p.axis_y))
    hood = hood.cut(_cyl_z(p.mouth_d, z0 - 1, p.mouth_top, 0, p.axis_y))
    hood = hood.cut(_cyl_z(16.0, z0 - 1, zp + 4.0, CONE_XY[0], p.axis_y + CONE_XY[1]))
    hood = hood.cut(_box(-p.notch_w / 2, p.notch_w / 2, p.furn_front_y - 1, p.furn_front_y + 24,
                         zp, zp + p.notch_h))
    # Cooling-gas port on top (GCA/ACS hose connects at the top: TA accessory images).
    hood = hood.cut(_cyl_z(14.0, p.height_closed - 12, p.height_closed + 1, 0, 150.0))
    parts["furnace_hood"] = Part(hood.val(), CHARCOAL, "furnace", "furnace",
                                 note="collar + top box, one hinged hood")
    heater = (cq.Workplane("XY").workplane(offset=p.mouth_top).center(0, p.axis_y)
              .circle(p.bore_d / 2 + 4).circle(p.bore_d / 2).extrude(p.bore_top - p.mouth_top - 4))
    parts["furnace_heater"] = Part(heater.val(), COPPER, "furnace", "furnace",
                                   note="bifilar-wound heater, -160 to 600 C (brochure)")
    latch = _box(-10, 10, p.furn_front_y + 6, p.furn_front_y + 22, zp + 2, zp + p.notch_h - 4)
    latch = latch.union(_cyl_x(8.0, -10, 10, p.furn_front_y + 6, zp + p.notch_h - 9))
    parts["furnace_latch"] = Part(latch.val(), DARK, "furnace", "furnace",
                                  note="black latch in the front notch (function inferred from video 3:57)")
    kx = p.collar_w0 / 2 - inset * (p.knob_zc - zp) / (p.collar_top - zp)
    knob = _cyl_x(10.0, kx - 2, kx + 3, p.knob_y, p.knob_zc).union(
        cq.Workplane("YZ").polygon(30, p.knob_d).extrude(p.knob_reach - 3.0).translate((kx + 3, p.knob_y, p.knob_zc)))
    parts["furnace_knob"] = Part(knob.val(), STEEL, "furnace", "furnace",
                                 note="knurled knob, right; function not stated by TA")
    parts["furnace_knob_left"] = Part(knob.mirror("YZ").val(), STEEL, "furnace", "furnace",
                                      note="knurled knob, left: TA wireframe S4 0:33.8 (hidden in the 3/4 images)")
    arms = None
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 54.0, sx * 66.0))
        a = _box(x0, x1, p.collar_rear_y - 20, p.hinge_y + 9, p.hinge_z - 9, p.hinge_z + 9)
        arms = a if arms is None else arms.union(a)
    arms = arms.cut(_cyl_x(10.2, -80, 80, p.hinge_y, p.hinge_z))
    parts["hinge_arms"] = Part(arms.val(), STEEL, "furnace", "furnace", note="LOW confidence")
    return parts


def hinge_pin(p: P) -> Part:
    return Part(_cyl_x(10.0, -70, 70, p.hinge_y, p.hinge_z).val(), STEEL, "body", note="hinge pin")


# ---------------------------------------------------------------- shield stack, posts, drive (fixed)
def stack_parts(p: P) -> dict:
    parts = {}
    ax, ay = 0.0, p.axis_y
    st = None
    for k in range(p.shield_n):
        z = p.deck_z + 0.5 + k * p.shield_pitch
        d = _cyl_z(p.shield_d, z, z + p.shield_t, ax, ay)
        if k:
            d = d.union(_cyl_z(10.0, z - (p.shield_pitch - p.shield_t), z, ax + 30, ay + 30))
            d = d.union(_cyl_z(10.0, z - (p.shield_pitch - p.shield_t), z, ax - 30, ay + 30))
            d = d.union(_cyl_z(10.0, z - (p.shield_pitch - p.shield_t), z, ax, ay - 40))
        st = d if st is None else st.union(d)
    st = st.cut(_cyl_z(12.0, p.deck_z - 1, p.deck_z + 40, ax, ay))
    parts["shield_stack"] = Part(st.val(), DARK, "stack", note="6 dark shield plates")
    ztop0 = p.deck_z + 0.5 + p.shield_n * p.shield_pitch - (p.shield_pitch - p.shield_t)
    ztop = ztop0 + p.top_plate_t
    top = _cyl_z(p.shield_d + 2, ztop0, ztop, ax, ay).cut(_cyl_z(12.0, ztop0 - 1, ztop + 1, ax, ay))
    for gx, gy, w, l in ((0, 0, 1.0, p.shield_d + 4), (0, 0, p.shield_d + 4, 1.0)):
        top = top.cut(_box(ax + gx - w / 2, ax + gx + w / 2, ay + gy - l / 2, ay + gy + l / 2, ztop - 0.4, ztop + 1))
    parts["stack_top_plate"] = Part(top.val(), STEEL, "stack", note="cross-scored stainless plate")
    posts = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = _cyl_z(p.post_d, ztop, ztop + p.post_len, ax + sx * p.post_dx, ay + sy * p.post_dy)
            posts = c if posts is None else posts.union(c)
    parts["clamp_posts"] = Part(posts.val(), STEEL, "stack", note="4 stationary posts")
    tc = _cyl_z(p.tc_d, ztop, ztop + p.post_len + p.cplate_t + p.support_h - 3.0, ax + TC_XY[0], ay + TC_XY[1])
    parts["thermocouple"] = Part(tc.val(), STEEL, "stack", note="sample thermocouple")
    cone = (cq.Workplane("XY").workplane(offset=p.deck_z).center(CONE_XY[0], ay + CONE_XY[1])
            .circle(5.5).workplane(offset=p.seat_gap + 6).circle(3.0).loft())
    parts["gas_cone"] = Part(cone.val(), CERAMIC, "stack",
                             note="white ceramic cone at the front left of the stack; function unconfirmed")
    return parts


def loop_thickness(p: P) -> float:
    """Movable loop thickness in x: 7 mm measured on the 50 mm clamp; thinner for short spans so the
    loop fits between the supports (TA's 5/10/15 mm kit uses separate inserts, not reconstructed)."""
    return min(p.loop_t, p.span / 2 - 1.0)


def stack_top_z(p: P) -> float:
    return p.deck_z + 0.5 + p.shield_n * p.shield_pitch - (p.shield_pitch - p.shield_t) + p.top_plate_t


def plate_top_z(p: P) -> float:
    return stack_top_z(p) + p.post_len + p.cplate_t


def sample_plane_z(p: P) -> float:
    """Top of the 3-point supports: the bottom face of the specimen."""
    return plate_top_z(p) + p.support_h


# ---------------------------------------------------------------- clamps
def clamp_3pb_parts(p: P, drive_dz: float = 0.0) -> dict:
    """3-point bend clamp at span p.span. drive_dz moves the loop (0 = loading position, window
    centered on the specimen; negative pulls the loading nose down onto it)."""
    parts = {}
    ax, ay = 0.0, p.axis_y
    zb = stack_top_z(p) + p.post_len
    zt = zb + p.cplate_t
    L = max(p.span + 8.0, 40.0)
    plate = (cq.Workplane("XY").workplane(offset=zb).center(ax, ay)
             .sketch().rect(L, p.cplate_dy).vertices().fillet(4.0).finalize().extrude(p.cplate_t))
    plate = plate.cut(_box(ax - 5.0, ax + 5.0, ay - (p.loop_w / 2 + 1.5), ay + (p.loop_w / 2 + 1.5), zb - 1, zt + 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            plate = plate.union(_cyl_z(5.0, zt, zt + 3.0, ax + sx * p.post_dx, ay + sy * p.post_dy))
    plate = plate.cut(_cyl_z(p.tc_d + 1.5, zb - 1, zt + 4, ax + TC_XY[0], ay + TC_XY[1]))
    parts["clamp_plate"] = Part(plate.val(), STEEL, "clamp", note="stationary 3-point plate on the posts")
    sup = None
    zs = sample_plane_z(p)
    lt = loop_thickness(p)
    sw = min(6.0, p.span / 2 - lt / 2 - 1.0)          # support width in x
    rd = min(p.roller_d, sw)
    for sx in (-1, 1):
        x = ax + sx * p.span / 2
        blk = _box(x - sw / 2, x + sw / 2, ay - 9.0, ay + 9.0, zt, zs - rd / 2)
        roll = _cyl_y(rd, ay - 9.0, ay + 9.0, x, zs - rd / 2)
        s = blk.union(roll)
        sup = s if sup is None else sup.union(s)
    parts["clamp_supports"] = Part(sup.val(), STEEL, "clamp", note=f"outer supports, span {p.span:g} mm")
    # Movable loop: plate thin in x, window along x through which the specimen passes.
    wz0 = zs - 1.0 + drive_dz                          # window bottom
    wz1 = wz0 + p.window_h                             # window top = loading nose
    lz0 = zb - 14.0 + drive_dz
    loop = _box(ax - lt / 2, ax + lt / 2, ay - p.loop_w / 2, ay + p.loop_w / 2, lz0, wz1 + 5.0)
    loop = loop.cut(_box(ax - lt, ax + lt, ay - p.window_w / 2, ay + p.window_w / 2, wz0, wz1))
    parts["clamp_loop"] = Part(loop.val(), STEEL, "clamp", "drive", note="movable loop on the drive shaft")
    shaft = _cyl_z(p.drive_d, p.deck_z - 30.0 + drive_dz, lz0 + 0.5, ax, ay)
    dove = _box(ax - 4.5, ax + 4.5, ay - 6, ay + 6, lz0 - 8, lz0 + 0.5)
    parts["drive_shaft"] = Part(shaft.union(dove).val(), STEEL, "drive", "drive",
                                note="drive shaft with dovetail; 25 mm travel")
    return parts


def clamp_film_parts(p: P, drive_dz: float = 0.0) -> dict:
    """Film tension clamp (cyclic tests): inverted U frame with the fixed upper grip, lower grip on
    the drive shaft. Shapes from the film clamp video (mI1M3Uc6Cm8) and TA's product image."""
    parts = {}
    ax, ay = 0.0, p.axis_y
    zb = stack_top_z(p) + p.post_len
    base = (cq.Workplane("XY").workplane(offset=zb).center(ax, ay)
            .sketch().rect(52.0, 30.0).vertices().fillet(4.0).finalize().extrude(6.0))
    base = base.cut(_box(ax - 8.0, ax + 8.0, ay - 8.0, ay + 8.0, zb - 1, zb + 7))
    base = base.cut(_cyl_z(p.tc_d + 1.5, zb - 1, zb + 7, ax + TC_XY[0], ay + TC_XY[1]))
    top_z = p.bore_top - 6.0
    frame = base
    for sx in (-1, 1):
        frame = frame.union(_box(ax + sx * 22 - 3, ax + sx * 22 + 3, ay - 5, ay + 5, zb + 6, top_z))
    frame = frame.union(_box(ax - 25, ax + 25, ay - 5, ay + 5, top_z - 7, top_z))
    parts["film_frame"] = Part(frame.val(), STEEL, "clamp", note="stationary U frame")
    ug_top = top_z - 7
    ug_bot = ug_top - 10
    upper = _box(ax - 8, ax + 8, ay - 8, ay + 8, ug_bot, ug_top)
    parts["film_upper_grip"] = Part(upper.val(), STEEL, "clamp", note="fixed grip, two screws")
    lg_top = ug_bot - p.film_len + drive_dz
    lower = _box(ax - 5.5, ax + 5.5, ay - 5.5, ay + 5.5, lg_top - 8, lg_top)
    parts["film_lower_grip"] = Part(lower.val(), STEEL, "clamp", "drive", note="moving grip, passes between the posts")
    shaft = _cyl_z(p.drive_d, p.deck_z - 30.0, lg_top - 7.5, ax, ay)
    parts["drive_shaft"] = Part(shaft.val(), STEEL, "drive", "drive", note="drive shaft")
    film = _box(ax - 4.0, ax + 4.0, ay - 0.025, ay + 0.025, lg_top - 6, ug_bot + 6)
    parts["film_specimen"] = Part(film.val(), RED, "sample", note="film, 8 mm wide max (TA)")
    return parts


def foil_specimen(p: P, insert: float = 0.0) -> Part:
    """REQ-507 foil on the 3-point supports, length span + 2 x overhang. `insert` < 0 shifts it toward -x
    (the loading direction is +x through the loop)."""
    L = p.span + 2 * p.foil_overhang
    z = sample_plane_z(p)
    f = _box(-L / 2 + insert, L / 2 + insert, p.axis_y - p.foil_w / 2, p.axis_y + p.foil_w / 2, z, z + max(p.foil_t, 0.05))
    return Part(f.val(), RED, "sample", note="25 um stainless foil, 4 mm wide (REQ-507); drawn 0.05 mm thick")


# ---------------------------------------------------------------- hinge kinematics
def rotate_furnace(shape: cq.Shape, p: P, theta_deg: float) -> cq.Shape:
    """Open by theta (front edge up): rotation about the hinge axis (parallel to x)."""
    if theta_deg == 0:
        return shape
    return shape.rotate(cq.Vector(0, p.hinge_y, p.hinge_z), cq.Vector(1, p.hinge_y, p.hinge_z), -theta_deg)


def tight_bbox(shape: cq.Shape):
    """Optimal (tight) bounding box: (xmin, ymin, zmin, xmax, ymax, zmax)."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped, b, True, False)
    return b.Get()


def _max_z(shapes, p, theta):
    comp = cq.Compound.makeCompound([rotate_furnace(s, p, theta) for s in shapes])
    return tight_bbox(comp)[5]


def open_angle(p: P, furn: dict | None = None, rest_guess: float = 88.0) -> float:
    """Hinge angle at which the open furnace's highest point is TA's open height (685 mm).

    The hood's highest point rises, dips and rises again as it swings, so 685 mm is crossed more
    than once; TA's videos show the hood resting about upright, so take the crossing in 75 to 100
    degrees nearest `rest_guess`."""
    furn = furn or furnace_parts(p)
    shapes = [furn["furnace_hood"].shape, furn["furnace_plate"].shape, furn["hinge_arms"].shape]
    f = lambda t: _max_z(shapes, p, t) - p.height_open  # noqa: E731
    grid = [75.0 + i for i in range(26)]
    vals = [f(t) for t in grid]
    crossings = []
    for (t0, v0), (t1, v1) in zip(zip(grid, vals), zip(grid[1:], vals[1:])):
        if v0 == 0 or v0 * v1 < 0:
            lo, hi, flo = t0, t1, v0
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                fm = f(mid)
                if fm * flo <= 0:
                    hi = mid
                else:
                    lo, flo = mid, fm
            crossings.append(0.5 * (lo + hi))
    if crossings:
        return min(crossings, key=lambda t: abs(t - rest_guess))
    return min(zip(grid, vals), key=lambda tv: abs(tv[1]))[0]


def swing_max_z(p: P, theta_open: float, furn: dict | None = None) -> tuple[float, float]:
    """Highest point reached while the hood swings from closed to open: (z, angle)."""
    furn = furn or furnace_parts(p)
    shapes = [furn["furnace_hood"].shape, furn["furnace_plate"].shape, furn["hinge_arms"].shape]
    best = (0.0, 0.0)
    t = 0.0
    while t <= theta_open + 1e-9:
        z = _max_z(shapes, p, t)
        if z > best[0]:
            best = (z, t)
        t += 1.0
    return best


# ---------------------------------------------------------------- assembly
def build_parts(p: P = P(), state: str = "closed", clamp: str = "3pb", theta: float | None = None,
                drive_dz: float = 0.0, specimen: bool = True) -> dict:
    """Named parts in the instrument frame. state: closed | open (theta from open_angle) | angle
    (use theta). clamp: 3pb | film | none."""
    parts = {}
    parts.update(body_parts(p))
    parts["hinge_pin"] = hinge_pin(p)
    parts.update(stack_parts(p))
    if clamp == "3pb":
        parts.update(clamp_3pb_parts(p, drive_dz))
        if specimen:
            parts["foil_specimen"] = foil_specimen(p)
    elif clamp == "film":
        parts.update(clamp_film_parts(p, drive_dz))
    furn = furnace_parts(p)
    if state == "closed":
        th = 0.0
    elif state == "open":
        th = open_angle(p, furn) if theta is None else theta
    else:
        th = float(theta or 0.0)
    for k, v in furn.items():
        parts[k] = replace(v, shape=rotate_furnace(v.shape, p, th))
    parts["_theta"] = th
    return parts


def datums(p: P = P(), theta_open: float | None = None) -> dict:
    """Named mating datums in the instrument frame (mm, unit vectors)."""
    th = open_angle(p) if theta_open is None else theta_open
    zs = sample_plane_z(p)
    d = {
        "frame": "x right (from the front), y back from the front face, z up from the bench top",
        "feet_plane": {"z": 0.0},
        "footprint": {"x": [-p.width / 2, p.width / 2], "y": [0.0, p.depth]},
        "site_envelope": {"x": [-p.site_width / 2, p.site_width / 2], "y": [0.0, p.depth],
                          "z_closed": p.height_closed, "z_open": p.height_open,
                          "note": "TA's site-guide figures; reserve this on the bench (the body is narrower)"},
        "front_face": {"y": 0.0, "normal": [0, -1, 0]},
        "clamp_axis": {"point": [0.0, p.axis_y, stack_top_z(p)], "dir": [0, 0, 1],
                       "uncertainty_mm": {"y": 30.0, "x": 5.0}},
        "stack_top": {"z": round(stack_top_z(p), 3)},
        "clamp_plate_top": {"z": round(plate_top_z(p), 3)},
        "sample_plane_3pb": {"z": round(zs, 3), "note": "top of the supports = specimen bottom face",
                             "uncertainty_mm": 8.0},
        "specimen_axis_3pb": {"point": [0.0, p.axis_y, round(zs, 3)], "dir": [1, 0, 0],
                              "note": "specimen long axis runs left-right, through the loop's window"},
        "supports_3pb_x": [-p.span / 2, p.span / 2],
        "loop_window": {"y": [p.axis_y - p.window_w / 2, p.axis_y + p.window_w / 2],
                        "z": [round(zs - 1.0, 3), round(zs - 1.0 + p.window_h, 3)],
                        "x": [-loop_thickness(p) / 2, loop_thickness(p) / 2]},
        "furnace_hinge_axis": {"point": [0.0, p.hinge_y, p.hinge_z], "dir": [1, 0, 0],
                               "open_deg": round(th, 2), "uncertainty_mm": 25.0},
        "furnace_bore": {"d": p.bore_d, "z": [p.deck_z + p.seat_gap, p.bore_top]},
        "loading_path_3pb": {
            "note": ("furnace open; approach from the front-left above the deck, lower to the sample "
                     "plane left of the clamp, slide +x through the loop to center; the loop is in its "
                     "loading position (window centered on the specimen)"),
            "waypoints": [[-260.0, p.axis_y - 120.0, zs + 60.0], [-60.0, p.axis_y, zs + 30.0],
                          [-60.0, p.axis_y, zs + 0.5], [0.0, p.axis_y, zs + 0.5]],
        },
        "loading_window_open": {
            "note": "space clear of the instrument with the furnace open (checked in build.py)",
            "x": [-p.site_width / 2, p.site_width / 2], "y": [0.0, p.axis_y + 25.0],
            "z": [round(zs + 2.0, 3), p.height_open]},
        "service": {"wall_gap_min": p.wall_gap, "table": [p.table_w, p.table_d],
                    "power_control_box": [p.pcb_w, p.pcb_d, p.pcb_h]},
    }
    return d


# ---------------------------------------------------------------- checks
def _vol_common(a: cq.Shape, b: cq.Shape) -> float:
    bb1, bb2 = a.BoundingBox(), b.BoundingBox()
    if (bb1.xmax < bb2.xmin or bb2.xmax < bb1.xmin or bb1.ymax < bb2.ymin or bb2.ymax < bb1.ymin
            or bb1.zmax < bb2.zmin or bb2.zmax < bb1.zmin):
        return 0.0
    try:
        return a.intersect(b).Volume()
    except Exception:
        return float("nan")


ALLOWED = {
    frozenset({"hinge_pin", "hinge_brackets"}), frozenset({"hinge_pin", "hinge_arms"}),
    frozenset({"body_shell", "front_panel"}),
    frozenset({"front_panel", "touch_screen"}), frozenset({"front_panel", "ta_badge"}),
    frozenset({"front_panel", "model_badge"}), frozenset({"body_shell", "power_button"}),
    frozenset({"body_shell", "gas_port"}), frozenset({"body_shell", "feet"}),
    frozenset({"body_shell", "hinge_brackets"}), frozenset({"body_shell", "deck_seat_ring"}),
    frozenset({"furnace_hood", "furnace_plate"}), frozenset({"furnace_hood", "furnace_heater"}),
    frozenset({"furnace_hood", "furnace_latch"}), frozenset({"furnace_hood", "furnace_knob"}),
    frozenset({"furnace_hood", "furnace_knob_left"}),
    frozenset({"furnace_hood", "hinge_arms"}), frozenset({"furnace_plate", "furnace_heater"}),
    frozenset({"furnace_plate", "furnace_latch"}),
    frozenset({"shield_stack", "stack_top_plate"}), frozenset({"stack_top_plate", "clamp_posts"}),
    frozenset({"stack_top_plate", "thermocouple"}), frozenset({"clamp_posts", "clamp_plate"}),
    frozenset({"clamp_plate", "clamp_supports"}), frozenset({"clamp_posts", "film_frame"}),
    frozenset({"film_frame", "film_upper_grip"}), frozenset({"film_upper_grip", "film_specimen"}),
    frozenset({"film_lower_grip", "film_specimen"}), frozenset({"drive_shaft", "clamp_loop"}),
    frozenset({"drive_shaft", "film_lower_grip"}), frozenset({"body_shell", "drive_shaft"}),
    frozenset({"shield_stack", "gas_cone"}), frozenset({"body_shell", "gas_cone"}),
    frozenset({"foil_specimen", "clamp_supports"}), frozenset({"deck_seat_ring", "gas_cone"}),
    frozenset({"body_shell", "shield_stack"}),
}


def interference(parts: dict, threshold_mm3: float = 0.5) -> list:
    names = [k for k in parts if not k.startswith("_")]
    bad = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if frozenset({a, b}) in ALLOWED:
                continue
            v = _vol_common(parts[a].shape, parts[b].shape)
            if v != v or v > threshold_mm3:
                bad.append((a, b, v))
    return bad


def run_checks(p: P = P(), verbose: bool = True) -> tuple[bool, list]:
    rows = []
    ok = True

    def row(name, value, target, tol, unit, passed, note=""):
        nonlocal ok
        ok = ok and passed
        rows.append({"check": name, "value": value, "target": target, "tol": tol, "unit": unit,
                     "pass": passed, "note": note})

    closed = build_parts(p, "closed", "3pb")
    allshapes = [v.shape for k, v in closed.items() if not k.startswith("_") and k != "gas_port"]
    x0, y0, z0, x1, y1, z1 = tight_bbox(cq.Compound.makeCompound(allshapes))
    gp = tight_bbox(closed["gas_port"].shape)
    row("side gas fitting protrudes past the body (excluded from its width)", round(-(gp[0] - x0), 1), "report",
        "", "mm", True, "left shoulder")
    for nm, val, tgt, src in (("body width", x1 - x0, p.width, "TA's CAD (S4 0:33.8)"),
                              ("depth", y1 - y0, p.depth, "TA site guide"),
                              ("height closed", z1, p.height_closed, "TA site guide")):
        dev = abs(val - tgt) / tgt * 100
        row(f"envelope {nm} vs {src}", round(val, 1), tgt, "2 %", "mm", dev <= 2.0, f"{dev:.2f} %")
    overall = max(x1, gp[3]) - min(x0, gp[0])
    row("site guide's 38 cm width vs the body with its fittings (not a pass/fail)", round(overall, 1), p.site_width,
        "report", "mm", True, f"{overall - p.site_width:+.0f} mm; the site_envelope datum keeps TA's figure for layout")
    th = open_angle(p)
    opened = build_parts(p, "open", "3pb", theta=th)
    zmax_open = tight_bbox(cq.Compound.makeCompound(
        [v.shape for k, v in opened.items() if not k.startswith("_")]))[5]
    dev = abs(zmax_open - p.height_open) / p.height_open * 100
    row("envelope height open vs TA site guide", round(zmax_open, 1), p.height_open, "2 %", "mm", dev <= 2.0,
        f"{dev:.2f} % at {th:.1f} deg")
    row("open angle plausible (video: hood stands about upright)", round(th, 1), "75 to 100", "", "deg",
        75.0 <= th <= 100.0)
    row("OPEN_DEG constant matches the solver", round(OPEN_DEG, 2), round(th, 2), "0.05", "deg",
        abs(OPEN_DEG - th) <= 0.05)
    zsw, tsw = swing_max_z(p, th)
    row("swing envelope: highest point while opening (for overhead clearance)", round(zsw, 1),
        "report", "", "mm", True, f"at {tsw:.0f} deg; keep anything overhead above this")
    bad = interference(closed)
    row("interference, closed, 3-point clamp", len(bad), 0, "0.5 mm3", "pairs", not bad,
        "; ".join(f"{a}/{b}: {v:.1f}" for a, b, v in bad[:6]))
    # Bore clearance around the tallest and widest clamps.
    for clamp_kind, span, fl in (("3pb", 50.0, 20.0), ("3pb", 10.0, 20.0), ("film", 20.0, 30.0),
                                 ("film", 20.0, 5.0)):
        q = replace(p, span=span, film_len=fl)
        up = p.travel / 2 if clamp_kind == "3pb" else min(p.travel / 2, fl - 1.0)   # film: grips must not meet
        cl = build_parts(q, "closed", clamp_kind, drive_dz=up, specimen=False)
        bad = interference(cl)
        lab = f"3-point {span:g} mm" if clamp_kind == "3pb" else f"film {fl:g} mm long"
        row(f"interference, closed, {lab}, drive at +{up:g} mm", len(bad), 0, "0.5 mm3",
            "pairs", not bad, "; ".join(f"{a}/{b}: {v:.1f}" for a, b, v in bad[:6]))
    # Hinge sweep: the hood must clear the clamp, stack and body at every angle. 1 degree steps: a
    # 5 degree grid missed the plate's mouth edge crossing the stack top plate between 17 and 19
    # degrees (found by render.py's motion replay). Boxes first, exact booleans only where they overlap.
    furn = furnace_parts(p)
    fixed = {k: v for k, v in closed.items() if not k.startswith("_") and v.moves != "furnace"}
    fbox = {k: tight_bbox(v.shape) for k, v in fixed.items()}

    def _boxes_meet(a, b, pad=0.5):
        return all(a[i] - pad <= b[i + 3] and b[i] - pad <= a[i + 3] for i in range(3))

    sweep_bad = []
    for t in [float(i) for i in range(1, int(th) + 1)] + [th]:
        for fk, fv in furn.items():
            s = rotate_furnace(fv.shape, p, t)
            sb = s.BoundingBox()
            sbox = (sb.xmin, sb.ymin, sb.zmin, sb.xmax, sb.ymax, sb.zmax)
            for k, v in fixed.items():
                if frozenset({fk, k}) in ALLOWED or not _boxes_meet(sbox, fbox[k]):
                    continue
                vol = _vol_common(s, v.shape)
                if vol != vol or vol > 0.5:
                    sweep_bad.append((round(t, 1), fk, k, round(vol, 1)))
    row("hinge sweep 0 to open in 1 deg steps: no collision", len(sweep_bad), 0, "0.5 mm3", "hits", not sweep_bad,
        "; ".join(str(s) for s in sweep_bad[:5]))
    # Loading path: the foil (span + 2 x overhang) held by its left overhang in a parallel gripper
    # (fingers 3 mm thick above and below the foil, 12 mm wide, 10 mm bite; gripper body 40 x 40 x 50
    # mm behind the fingers) moves along the datum waypoints with the furnace open and the loop in its
    # loading position. Nothing but the foil may touch the instrument, and the foil only touches
    # nothing (it rides 0.5 mm above the supports and through the loop's window).
    d = datums(p, th)
    wp = d["loading_path_3pb"]["waypoints"]
    zs = sample_plane_z(p)
    L = p.span + 2 * p.foil_overhang
    corridor_hits = []
    fixed_open = {k: v for k, v in opened.items() if not k.startswith("_") and k != "foil_specimen"}
    for (a, b) in zip(wp[:-1], wp[1:]):
        for s in range(0, 21):
            f = s / 20.0
            x, y, z = (a[i] + f * (b[i] - a[i]) for i in range(3))
            xe = x - L / 2                       # left end of the foil
            zf = z - 0.5                         # foil bottom = z - 0.5 at the waypoint height zs + 0.5
            pieces = {
                "foil": _box(x - L / 2, x + L / 2, y - p.foil_w / 2, y + p.foil_w / 2, zf, zf + 0.05).val(),
                "fingers": _box(xe - 20.0, xe + 10.0, y - 6.0, y + 6.0, zf - 3.0, zf + 3.05).val(),
                "gripper_body": _box(xe - 60.0, xe - 20.0, y - 20.0, y + 20.0, zf - 10.0, zf + 40.0).val(),
            }
            for gk, g in pieces.items():
                for k, v in fixed_open.items():
                    vol = _vol_common(g, v.shape)
                    if vol != vol or vol > 0.05:
                        corridor_hits.append((round(x, 1), round(z - zs, 1), gk, k, round(vol, 2)))
    row("loading path clear (foil, fingers, gripper body), furnace open", len(corridor_hits), 0, "0.05 mm3",
        "hits", not corridor_hits, "; ".join(str(s) for s in corridor_hits[:5]))
    # Foil passes through the loop window with margin (loading position).
    win = d["loop_window"]["z"]
    margin = min(zs - win[0], win[1] - (zs + p.sample_max_t))
    row("loop window passes a 7 mm thick sample (TA limit) in loading position", round(margin, 2), ">= 0.5",
        "", "mm", margin >= 0.5)
    stroke_needed = (win[1] - (zs + p.foil_t))
    row("drive travel reaches the 25 um foil from loading position", round(stroke_needed, 2),
        f"<= {p.travel / 2:g}", "", "mm", stroke_needed <= p.travel / 2)
    # Fidelity against TA's CAD images (fidelity.py): camera fitted to centerline and hood landmarks,
    # every other landmark and key length measured in that view.
    import fidelity as FID  # noqa: WPS433 (imports build; loaded here to avoid a cycle at import time)
    fres, fworst = FID.run(p, verbose=False)
    row("fidelity: worst key length vs TA's CAD wireframe and ghost render", round(fworst, 2),
        "<= 1", "", "x tol", fworst <= 1.0,
        f"camera fit rms {fres['front']['camera']['fit_rms_mm']} mm (front), "
        f"{fres['ghost']['camera']['fit_rms_mm']} mm (3/4); tol = max(2 %, 2-sigma pick band)")
    # part.yaml datums in sync with the code.
    try:
        import yaml  # noqa: WPS433
        y = yaml.safe_load((HERE / "part.yaml").read_text())
        dy = y.get("datums", {})
        diffs = []

        def leaves(v, path=""):
            if isinstance(v, dict):
                for k2, v2 in v.items():
                    yield from leaves(v2, f"{path}.{k2}")
            elif isinstance(v, (list, tuple)):
                for i, v2 in enumerate(v):
                    yield from leaves(v2, f"{path}[{i}]")
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                yield path, float(v)

        for key in ("feet_plane", "footprint", "site_envelope", "front_face", "clamp_axis", "stack_top",
                    "clamp_plate_top", "sample_plane_3pb", "supports_3pb_x", "loop_window", "furnace_hinge_axis",
                    "loading_path_3pb", "loading_window_open"):
            code = dict(leaves(d[key]))
            yml = dict(leaves(dy.get(key, {})))
            for path, v in code.items():
                if path not in yml or abs(yml[path] - v) > 0.1:
                    diffs.append(f"{key}{path}: yaml {yml.get(path)} vs code {round(v, 3)}")
        row("part.yaml datums match the code", len(diffs), 0, "0.1 mm", "diffs", not diffs, "; ".join(diffs))
    except FileNotFoundError:
        row("part.yaml datums match the code", "missing", 0, "", "", False)
    if verbose:
        w = max(len(r["check"]) for r in rows)
        for r in rows:
            print(f"{'PASS' if r['pass'] else 'FAIL'}  {r['check']:<{w}}  {r['value']} {r['unit']}"
                  f" (target {r['target']}{', ' + r['tol'] if r['tol'] else ''}) {r['note']}")
    return ok, rows


def export_step(p: P, out: Path) -> list:
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for tag, kw in (("closed_3pb20", dict(state="closed", clamp="3pb")),
                    ("open_3pb20", dict(state="open", clamp="3pb")),
                    ("open_film", dict(state="open", clamp="film"))):
        parts = build_parts(p, **kw)
        asm = cq.Assembly(name=f"DMA850_{tag}")
        for k, v in parts.items():
            if k.startswith("_"):
                continue
            asm.add(cq.Workplane().add(v.shape), name=k, color=cq.Color(*v.color))
        fn = out / f"DMA850_{tag}_recon_revA.step"
        asm.save(str(fn))
        written.append(fn)
    return written


# ---------------------------------------------------------------- library interface (cad/library/libcad.py)
OPEN_DEG = 86.14   # open_angle(P()) to 0.01 deg; run_checks fails if the solver and this drift apart


def build(source: str = "auto", p: P = P(), state: str = "closed", clamp: str = "3pb"):
    """(cadquery.Workplane of the whole instrument, source used), as libcad.part() expects.

    TA publishes no CAD for the DMA 850, so there is no vendor file: "vendor" raises, and "auto" and
    "drawing" return the reconstruction (named "drawing" as in the rest of the library)."""
    if source == "vendor":
        raise FileNotFoundError("TA publishes no CAD for the DMA 850; only the reconstruction exists")
    if source not in ("auto", "drawing"):
        raise ValueError(source)
    parts = build_parts(p, state, clamp, theta=OPEN_DEG if state == "open" else None)
    comp = cq.Compound.makeCompound([v.shape for k, v in parts.items() if not k.startswith("_")])
    return cq.Workplane("XY").add(comp), "drawing"


DATUMS = datums(P(), theta_open=OPEN_DEG)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--step", action="store_true")
    ap.add_argument("--json", type=Path, default=None, help="write the check table as JSON")
    a = ap.parse_args(argv)
    p = P()
    ok, rows = run_checks(p)
    if a.json:
        a.json.write_text(json.dumps({"ok": ok, "rows": rows, "params": asdict(p),
                                      "datums": datums(p)}, indent=1, default=str))
    if a.out and a.step:
        for f in export_step(p, a.out):
            print("wrote", f)
    print("ALL CHECKS PASS" if ok else "CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
