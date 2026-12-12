#!/usr/bin/env python3
"""TA Instruments Discovery DMA 850 (BOM M91), reconstructed in CadQuery. Millimeters throughout.

TA publishes no CAD for the DMA 850, so this is a reconstruction (source level 2 and 3 in the
fidelity rules): the envelope, open-furnace height, mass and utilities come from TA's own
Site Preparation Guide (Rev K, January 2024); the shape, the lift-and-tilt furnace, the shield stack, the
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
    depth: float = 470.0            # "Depth: 47 cm (18.5 in)". Checked by the pinhole fit of TA's 3/4 render (validate_views.py,
                                    #   free principal point, body stretched behind y 345): silhouette best for D 430-520
                                    #   (IoU 0.957-0.959), worse at 400 (0.951), 360 (0.946) and 580 (0.954, test
                                    #   landmarks 8.7 mm). So 470 +/-45 from the images, TA's figure kept (MEDIUM-LOW)
    height_closed: float = 535.0    # "Height with furnace CLOSED: 53.5 cm (21 in)"
    height_open: float = 685.0      # "Height with furnace OPEN: 68.5 cm (27 in)"
    mass_kg: float = 34.0           # "Weight: 34 kg (75 lbs)"
    # --- Body proportions: TA front image (site guide p. 5) and ghosted product render. MEDIUM.
    foot_h: float = 12.0            # chrome round feet, photo estimate (LOW)
    foot_d: float = 32.0            # photo estimate (LOW)
    base_top: float = 120.0         # seam between the base band and the side covers. The green power button sits just
                                    #   above the seam in TA's render (S3 ghost) and video (S4 4:05), and a pinhole fit to
                                    #   the seam at 4:05 gives 117 +/- 6; 135 put the seam through the button (MEDIUM, +/-10)
    deck_z: float = 372.0           # body top under the furnace = top of the bronze panel (MEDIUM, +/-10)
    body_taper_deg: float = 1.7     # side covers lean in: TA wireframe 315 at the base, 296 at the shoulders; 1.7 deg
                                    #   from the 120 mm seam gives 295 (MEDIUM);
                                    #   the front and back stay vertical (the rear panel is a flat plate: S8 Fig 30)
    corner_r: float = 45.0          # plan-view radius of the FRONT corners, photo estimate (LOW)
    rear_corner_r: float = 12.0     # rear corners are nearly sharp: the aluminum rear panel runs almost the full width
                                    #   (S8 Fig 30) and the side cover meets it at a crisp edge (S8 Figs 10, 12) (MEDIUM)
    rear_top_r: float = 40.0        # side covers' top rear corner, rounded in side view (S3 ghost, S4 4:05) (LOW)
    panel_top_w: float = 215.0      # bronze front panel at its top edge: TA wireframe 211 to 217, ghost 237 (MEDIUM, +/-12)
    panel_top_z: float = 367.0      # its top edge, a dark strip of shell above it: wireframe 361, ghost 369 (MEDIUM)
    panel_half_w: tuple = ((320.0, 104.0), (259.0, 102.0), (200.0, 97.0), (136.0, 91.0), (90.0, 83.0),
                           (46.0, 74.0), (28.0, 60.0), (21.0, 34.0))   # (z, half-width) down the sides, wireframe
    panel_t: float = 16.0           # how far the panel stands proud of the body (LOW)
    screen_w: float = 119.0         # touch-screen window: TA's front wireframe 119.6 x 87.8 (S4 0:33.8), site-guide
    screen_h: float = 88.0          #   image 119 x 84; a 5.7 in 4:3 panel (115 x 86 active) plus its border. 4:3 in TA's
                                    #   render (S4 4:20, 217 x 165 px). MEDIUM (TA states no size)
    screen_zc: float = 275.0        # screen center height (MEDIUM, +/-8)
    hood_w: float = 164.0           # bezel opening, top edge width (wireframe 163.8; MEDIUM)
    hood_w_bottom: float = 149.0    # bottom edge width (wireframe; MEDIUM)
    hood_top_z: float = 348.0       # opening top edge (wireframe and ghost agree within 3 mm)
    hood_bottom_z: float = 214.0    # opening bottom edge (wireframe 214 to 217; the screen sits low under a deep visor)
    hood_depth: float = 22.0        # screen recess: the GCA photo and ghost render show a deep bronze visor (LOW);
                                    #   the pocket is cut through the shell too, so the screen sits in it (checked)
    logo_zc: float = 168.0          # oval TA badge under the screen (MEDIUM)
    badge_zc: float = 46.0          # "DISCOVERY DMA850" plate (MEDIUM)
    power_zc: float = 136.0         # green-ringed power button, right side near the front: 3/4 render 138 (MEDIUM)
    power_y: float = 30.0           # 3/4 render pinhole fits 13-36 (two camera solutions); TA's 4:05 shot about 40
                                    #   (on the front corner's curve, which ends at y 45) (LOW, +/-12)
    gasport_zc: float = 362.0       # furnace cooling-gas inlet on the left shoulder: S8 Fig 20 (Swagelok fitting; the
    gasport_y: float = 95.0         #   factory tube comes from the rear COOLING GAS OUTLET, Fig 21) and S9 Figs 28-29 (the
                                    #   GCA/ACS hose lands here). Depth from two views: the front wireframe fixes x and z,
                                    #   the 3/4 render gives 90 to 105 (MEDIUM)
    gasport_reach: float = 56.0     # tube end beyond the body side (wireframe 51 to 57: two hexes and a tube end)
    # --- Furnace (hood: collar + box) on a lift-and-tilt mechanism, opened by hand. Opening: unlock the
    #     front latch, lift the hood straight up on the furnace guide, then tilt it back about a pivot on the
    #     guide carriage until its bore faces forward. Closing reverses it: tilt forward while raised, slide
    #     down, lock (S4 3:55-3:57, S11 13:59-14:03; S8 pp. 42-46 and Figs 25-34: furnace mechanism housing,
    #     a spring mechanism that "may try to close" when the furnace is lifted out). MEDIUM-LOW.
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
    mouth_top: float = 406.0        #   hood clears the stack (build.py sweep check); matches the large
                                    #   ring on the furnace face (S5 2:45, S4 0:26) (LOW)
    ring_od: float = 150.0          # bore ring on the furnace's bottom face (MEDIUM)
    furnace_lift: float = 65.0      # straight lift before the tilt: hood bottom about 90 px above the deck at 1.5 px/mm
                                    #   in S4 3:56 (hood raised, level), and about a third of the hood height in S11 14:00.5
                                    #   (MEDIUM-LOW, +/-20). S8 Fig 34 shows it higher, but that is the installation step
    pivot_y: float = 272.0          # tilt pivot (pin on the guide carriage, lugs on the hood's back), furnace closed.
    pivot_z: float = 392.0          #   Set so that the tilted hood's front edge tops out at TA's 685 mm with the lift above
                                    #   and the carriage just behind the collar (guide 85-95 mm behind the clamp axis in
                                    #   S4 3:56). S8 Fig 34 (side photo, carriage at the top of its travel): carriage center
                                    #   104-120 mm behind the seat-ring center (the 156 mm ring as scale), y 264-290.
                                    #   LOW: y +/-15, z +/-25 (no TA drawing; one tape measure on any DMA 850 would fix it)
    carriage_y: tuple = (266.0, 288.0)   # guide carriage (black rail block, S4 3:56, S8 Fig 34), y range (LOW)
    carriage_hw: float = 24.0
    guide_y: tuple = (288.0, 330.0)      # furnace mechanism housing (silver bracket in a deck opening behind the stack,
    guide_hw: float = 34.0               #   4 screws and a filler plate: S8 Figs 25-31) (LOW)
    guide_top: float = 455.0             # below the tilted hood's back face (sweep check)
    knob_d: float = 26.0            # knurled knob on the collar's right side (MEDIUM); function unconfirmed
    knob_zc: float = 425.0          # fidelity.py: front wireframe 427.5, ghost 421 (MEDIUM)
    knob_reach: float = 12.5        # stem plus knurled disc beyond the collar side (wireframe: faces 219 mm apart)
    knob_y: float = 175.0           # 3/4 render pinhole fits put the knob face at y 173-193 for every depth tried; TA's
                                    #   4:05 studio shot shows it about 60 % back along the collar side (LOW, +/-20)
    notch_w: float = 44.0           # front notch with the black latch (MEDIUM)
    notch_h: float = 34.0
    # --- Clamp axis, deck seat, shield stack, posts: TA clamp images and 3-point video. MEDIUM-LOW.
    axis_y: float = 160.0           # clamp axis behind the front face. TA's 3/4 render shows the drive column through its
                                    #   ghosted front: its base cylinder (axis at u 692.5 px) back-projected with the validated
                                    #   camera onto x = 0 gives 160.1 (+/-3 per 3 px); other camera solutions 155-168, and 191
                                    #   for the f 7570 px one (worse silhouette). S4 3:56: 174 +/- 25. MEDIUM-LOW, +/-15
    seat_od: float = 156.0          # deck seat ring (TA wireframe at 0:26) (LOW)
    seat_id: float = 108.0
    shield_d: float = 98.0          # 6 dark shield plates + a cross-scored stainless top plate (MEDIUM)
    shield_n: int = 6
    shield_t: float = 1.5
    shield_pitch: float = 4.0
    top_plate_t: float = 3.0
    post_d: float = 6.5             # 4 stationary posts (S5 3:31, from the 50 mm span) (MEDIUM, +/-1)
    post_dx: float = 21.5           # posts 43 x 24 mm apart: TA's clamp-area wireframe (S4 0:26.5: rear pair 140 px
    post_dy: float = 12.0           #   apart against the 510 px seat ring), TA's 3-point and film-clamp photos (S3: 41 to
                                    #   54 mm). The earlier 17.8 mm (S5 3:31) was the wrong pair. MEDIUM-LOW, +/-4
    post_len: float = 52.0          # stack top to clamp plate (MEDIUM, +/-5)
    drive_d: float = 7.0            # drive shaft (MEDIUM)
    travel: float = 25.0            # "25 mm continuous range of travel" (brochure p. 4). HIGH.
    tc_d: float = 2.0               # thermocouple sheath beside the shaft (MEDIUM)
    # --- 3-point bend clamp (TA spans 5, 10, 15, 20, 50 mm: brochure p. 18; samples up to 15 mm wide
    #     and 7 mm thick: UCSB MRL clamp table). Shapes from video gXYOjiwCJ5E 0:33-0:75, 3:31-4:22.
    span: float = 20.0              # REQ-507 asks for 10 to 20 mm spans
    cplate_t: float = 8.0           # stationary clamp plate (8.3 measured) (MEDIUM)
    cplate_d: float = 62.0          # round plate (two layers in TA's photo, S3 DMA850_3PtBend2-1.png): about 1.45 x the
                                    #   43 mm post spacing, the post screws inside its rim (MEDIUM-LOW, +/-5)
    cplate_flat: float = 29.0       # flats under the end supports (same photo): 58 mm across, as S5 3:31 measured head-on (MEDIUM)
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
    # --- Rear panel: S8 pp. 28-31 (Table 8, Figs 10-12) and Fig 30, S9 Fig 27. Directions in TA's text are
    #     "facing the back", so TA's LEFT rear is the instrument's +x. Positions scaled from Fig 30 (the panel
    #     spans 930 px for about 292 mm) and Figs 10 and 12 (fitting hexes about 22 mm). MEDIUM-LOW.
    rear_panel_z: tuple = (18.0, 345.0)  # brushed aluminum plate under the black top shell (MEDIUM)
    perf_d: float = 4.1             # staggered round perforations (Fig 30: 13 px holes at 22 px pitch) (MEDIUM)
    perf_pitch: float = 7.0
    heatsink_x: tuple = (-91.0, 7.0)     # black finned heat sink right of center facing the back (= -x) (MEDIUM)
    heatsink_z: tuple = (215.0, 322.0)
    heatsink_fin: float = 22.0           # fin depth behind the panel (LOW)
    rear_port_x: float = 128.0           # port column inboard of each side edge (Figs 10, 12) (MEDIUM)
    cool_in_z: float = 130.0        # COOLING GAS INLET (+x, green push-in, 830 kPa max), level with the seam (Fig 10)
    cool_out_z: float = 228.0       # COOLING GAS OUTLET (-x), 78 mm above the AIR BEARING GAS INLET (Fig 12)
    air_in_z: float = 150.0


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
BRASS = (0.80, 0.64, 0.32)


@dataclass
class Part:
    shape: cq.Shape
    color: tuple
    group: str            # body, furnace, stack, drive, clamp, sample
    moves: str = "fixed"  # fixed, furnace (lift + tilt), carriage (lift), drive (z), none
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
def _rrect_wire(w: float, y0: float, y1: float, rf: float, rr: float, z: float) -> cq.Wire:
    """Plan outline at height z: width w, from y0 to y1, front corners radius rf, rear corners rr."""
    sk = cq.Sketch().rect(w, y1 - y0).vertices("<Y").fillet(rf).reset().vertices(">Y").fillet(rr)
    return sk._faces.Faces()[0].outerWire().translate(cq.Vector(0, (y0 + y1) / 2, z))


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
    # Base band: full width and depth; large front corners, nearly sharp rear corners (S8 Figs 10, 12, 30).
    base = cq.Solid.makeLoft([_rrect_wire(p.width, 6.0, D, p.corner_r, p.rear_corner_r, p.foot_h),
                              _rrect_wire(p.width, 6.0, D, p.corner_r, p.rear_corner_r, p.base_top)], True)
    # Side covers: the sides lean in by the taper, the front and back stay vertical.
    w1 = p.width - 2 * (p.deck_z - p.base_top) * math.tan(math.radians(p.body_taper_deg))
    upper = cq.Solid.makeLoft([_rrect_wire(p.width, 14.0, D, p.corner_r, p.rear_corner_r, p.base_top),
                               _rrect_wire(w1, 14.0, D, p.corner_r, p.rear_corner_r, p.deck_z)], True)
    shell = cq.Workplane("XY").add(base).union(cq.Workplane("XY").add(upper))
    try:
        shell = shell.faces(">Z").edges().fillet(10.0)
    except Exception:
        pass
    # Side covers' top rear corner, rounded in side view (S3 ghost render, S4 4:05).
    r = p.rear_top_r
    prof = (_box(-200, 200, -10, D + 10, -1, p.deck_z + 1)
            .cut(_box(-201, 201, D - r, D + 11, p.deck_z - r, p.deck_z + 2))
            .union(_cyl_x(2 * r, -200, 200, D - r, p.deck_z - r)))
    shell = shell.intersect(prof)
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
    # Gas port, left shoulder: the furnace's Cooling Gas inlet. TA's factory Cooling Gas tube is 1/4 in tubing from the
    # rear 1/4 in COOLING GAS OUTLET to the Swagelok fitting here (S8 pp. 37-38, Fig 20), so a 1/4 in tube fitting: nut
    # 9/16 in = 14.29 mm A/F (Swagelok MS-01-140), body hex drawn the same. Was a 1/8 in fitting (7/16 in hex) after the
    # site guide's 1/8 in tubing, which is the air-bearing line (S8 p. 33) (issue 48).
    gas_tube, gas_hex = 6.35, 14.2875
    side_x = -(hw - (p.gasport_zc - p.base_top) * math.tan(math.radians(p.body_taper_deg)))
    hexb = (cq.Workplane("YZ").polygon(6, gas_hex / math.cos(math.pi / 6)).extrude(14.0)
            .translate((side_x - 14.0, p.gasport_y, p.gasport_zc)))
    nut = (cq.Workplane("YZ").polygon(6, gas_hex / math.cos(math.pi / 6)).extrude(10.0)
           .translate((side_x - 30.0, p.gasport_y, p.gasport_zc)))
    stub = _cyl_x(gas_tube, side_x - p.gasport_reach, side_x - 14.0, p.gasport_y, p.gasport_zc)
    hexb = hexb.union(nut)
    parts["gas_port"] = Part(hexb.union(stub).val(), STEEL, "body",
                             note="1/4 in Swagelok tube fitting and TA's factory 1/4 in Cooling Gas tube (S8 pp. 37-38)")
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
    # Furnace mechanism housing (the fixed half of the furnace guide), screwed into a deck opening behind the
    # stack, and the filler plate round it (S8 Figs 25-28; silver bracket behind the stack in S4 3:56).
    gy0, gy1 = p.guide_y
    guide = _box(-p.guide_hw, p.guide_hw, gy0, gy1, p.deck_z - 8.0, p.guide_top)
    guide = guide.cut(_box(-10.0, 10.0, gy0 - 1.0, gy0 + 7.0, p.deck_z - 9.0, p.guide_top + 1.0))   # rail slot
    for sx in (-1, 1):
        fx0, fx1 = sorted((sx * p.guide_hw, sx * (p.guide_hw + 8.0)))
        guide = guide.union(_box(fx0, fx1, gy0 + 4, gy1 - 4, p.deck_z + 2.0, p.deck_z + 8.0))   # screw flanges
    parts["furnace_guide"] = Part(guide.val(), ALU, "body",
                                  note="furnace mechanism housing: fixed half of the vertical furnace guide (LOW)")
    filler = _box(-58.0, 58.0, gy0 - 8.0, gy1 + 15.0, p.deck_z, p.deck_z + 2.0)
    filler = filler.cut(_box(-p.guide_hw - 8.5, p.guide_hw + 8.5, gy0 - 0.5, gy1 + 0.5, p.deck_z - 1, p.deck_z + 3))
    for sx in (-1, 1):
        for sy in (gy0 - 3.0, gy1 + 9.0):
            filler = filler.cut(_cyl_z(4.0, p.deck_z + 1.2, p.deck_z + 3, sx * 50.0, sy))   # 4 screws
    parts["deck_filler_plate"] = Part(filler.val(), CHARCOAL, "body", note="filler plate over the deck opening (S8 Fig 28)")
    return parts


def carriage_parts(p: P) -> dict:
    """Guide carriage (black rail block) and the tilt pivot pin: they move up with the lift only."""
    cy0, cy1 = p.carriage_y
    car = _box(-p.carriage_hw, p.carriage_hw, cy0, cy1, p.deck_z + 6.0, p.pivot_z + 10.0)
    car = car.union(_box(-8.0, 8.0, cy1 - 1.0, p.guide_y[0] + 5.0, p.deck_z + 6.0, p.pivot_z + 6.0))   # rail tongue
    car = car.cut(_cyl_x(10.2, -p.carriage_hw - 1, p.carriage_hw + 1, p.pivot_y, p.pivot_z))
    return {
        "furnace_carriage": Part(car.val(), DARK, "furnace", "carriage",
                                 note="guide carriage: lifts the hood straight up (S4 3:56, S8 Fig 34) (LOW)"),
        "pivot_pin": Part(_cyl_x(10.0, -40.0, 40.0, p.pivot_y, p.pivot_z).val(), STEEL, "furnace", "carriage",
                          note="tilt pivot on the carriage (LOW)"),
    }


# ---------------------------------------------------------------- rear panel (fixed)
def _perf_points(p: P) -> list:
    """Staggered perforation centers (x, z) on the rear panel, clear of the heat sink, label plate and ports."""
    pts = []
    keep_out = [(p.heatsink_x[0] - 4, p.heatsink_x[1] + 4, p.heatsink_z[0] - 4, p.heatsink_z[1] + 4),
                (37.0, 76.0, 264.0, 321.0)]
    dz = p.perf_pitch * math.sin(math.radians(60))
    k, z = 0, 108.0
    while z <= 333.0:
        x = -112.0 + (p.perf_pitch / 2 if k % 2 else 0.0)
        while x <= 112.0:
            if not any(a <= x <= b and c <= z <= d for a, b, c, d in keep_out):
                pts.append((x, z))
            x += p.perf_pitch
        z += dz
        k += 1
    return pts


def rear_parts(p: P) -> dict:
    """Rear panel as TA's Getting Started Guide shows it (S8 pp. 28-31, Figs 10-12, 19-21, 30-33; S9 Fig 27).
    TA's directions are facing the back, so TA's left is +x here."""
    parts = {}
    D = p.depth
    y0 = D + 1.5                                   # outer face of the rear panel
    z0, z1 = p.rear_panel_z
    hw = p.width / 2 - (z1 - p.base_top) * math.tan(math.radians(p.body_taper_deg)) - 4.0
    panel = _box(-hw, hw, D - 0.5, y0, z0, z1)
    holes = (cq.Workplane("XZ").pushPoints(_perf_points(p)).circle(p.perf_d / 2).extrude(10.0)
             .translate((0, y0 + 4.0, 0)))
    panel = panel.cut(holes)
    for x in (-hw + 9, -hw + 21, hw - 21, hw - 9):
        panel = panel.union(_cyl_y(6.0, y0, y0 + 1.5, x, z1 - 8.0))           # top-row screws (Fig 30)
    parts["rear_panel"] = Part(panel.val(), ALU, "rear",
                               note=f"brushed aluminum rear panel, {len(_perf_points(p))} perforations (S8 Fig 30)")
    # Black finned heat sink right of center facing the back (-x).
    hx0, hx1 = p.heatsink_x
    hz0, hz1 = p.heatsink_z
    hs = _box(hx0, hx1, y0, y0 + 4.0, hz0, hz1)
    n = int((hx1 - hx0 - 1.6) // 4.6) + 1
    for i in range(n):
        x = hx0 + 0.8 + i * 4.6
        hs = hs.union(_box(x - 0.8, x + 0.8, y0 + 4.0, y0 + 4.0 + p.heatsink_fin, hz0 + 2, hz1 - 2))
    parts["rear_heat_sink"] = Part(hs.val(), DARK, "rear", note="finned heat sink (S8 Figs 12, 30; fin depth LOW)")
    parts["rear_label_plate"] = Part(_box(41.0, 72.0, y0, y0 + 1.0, 268.0, 317.0).val(), STEEL, "rear",
                                     note="small plate left of center facing the back (S8 Fig 30)")
    # Moisture guard over the panel's top edge, held by the left, right and center screws (S8 Figs 30, 32).
    mg = _box(-hw, hw, y0, y0 + 3.0, z1 - 10.0, z1 + 3.0).union(_box(-hw, hw, y0, y0 + 13.0, z1, z1 + 3.0))
    for x in (-hw + 12.0, 0.0, hw - 12.0):
        mg = mg.union(_cyl_y(7.0, y0 + 3.0, y0 + 5.0, x, z1 - 5.0))
    parts["moisture_guard"] = Part(mg.val(), DARK, "rear", note="moisture guard bar (S8 Fig 32)")
    # Furnace cable clamp and ground screw, top of the panel at TA's right facing the back (-x) (S8 Figs 29, 31, 33).
    cc = _box(-118.0, -102.0, y0, y0 + 12.0, 312.0, 330.0).cut(_cyl_x(9.0, -119, -101, y0 + 7.0, 321.0))
    cc = cc.union(_cyl_y(7.0, y0, y0 + 4.0, -128.0, 300.0))
    parts["furnace_cable_clamp"] = Part(cc.val(), STEEL, "rear", note="furnace cable clamp and ground screw")
    # Gas bulkheads: brass hex and green push-in collet. COOLING GAS INLET at +x (Fig 10, 1/4 in Legris, 830 kPa max),
    # COOLING GAS OUTLET above AIR BEARING GAS INLET at -x (Fig 12). Tube sizes (S8): 1/4 in into the cooling gas inlet
    # and outlet (pp. 37-38), the thin 1/8 in tubing from the air filter regulator into the air bearing inlet (p. 33;
    # drawn 1/4 in before, issue 48). Hex and collet sizes are photo estimates.
    hexes, collets = None, None
    for x, z, tube in ((p.rear_port_x, p.cool_in_z, 6.35), (-p.rear_port_x, p.cool_out_z, 6.35),
                       (-p.rear_port_x, p.air_in_z, 3.175)):
        h = (cq.Workplane("XZ").polygon(6, 19.0 / math.cos(math.pi / 6)).extrude(8.0)
             .translate((x, y0 + 8.0, z)))
        c = _cyl_y(13.0, y0 + 8.0, y0 + 14.0, x, z).cut(_cyl_y(tube, y0 + 7.0, y0 + 15.0, x, z))
        hexes = h if hexes is None else hexes.union(h)
        collets = c if collets is None else collets.union(c)
    parts["rear_gas_fittings"] = Part(hexes.val(), BRASS, "rear", note="bulkheads: cooling gas in/out, air bearing in")
    parts["rear_gas_collets"] = Part(collets.val(), GREEN, "rear",
                                     note="push-in collets (Legris): 1/4 in cooling gas in and out, 1/8 in air bearing in")
    # Connector strip, low on the panel (Fig 10, Fig 11, S9 Fig 27): EXT INPUT (BNC), EVENT (mini-DIN), ETHERNET
    # (RJ45), COM1 (DB9), CAN BUS (dual RJ), MAIN POWER (circular, from the power control box); USB at -x (Fig 12).
    zc = 70.0
    con = _box(-62.0, 114.0, y0, y0 + 1.5, zc - 18.0, zc + 18.0)
    con = con.union(_cyl_y(9.5, y0, y0 + 13.0, 100.0, zc))                              # EXT INPUT, BNC
    con = con.union(_cyl_y(11.0, y0, y0 + 5.0, 79.0, zc))                               # EVENT, mini-DIN
    con = con.union(_box(49.0, 65.0, y0, y0 + 4.0, zc - 7.0, zc + 7.0))                 # ETHERNET, RJ45
    con = con.union(_box(12.0, 43.0, y0, y0 + 6.0, zc - 6.3, zc + 6.3))                 # COM1, DB9
    for x in (8.0, 47.0):
        con = con.union(_cyl_y(5.0, y0, y0 + 7.0, x, zc))                                 # DB9 jack screws
    con = con.union(_box(-21.0, -5.0, y0, y0 + 4.0, zc - 14.0, zc + 14.0))              # CAN BUS, dual RJ
    con = con.union(_cyl_y(24.0, y0, y0 + 18.0, -42.0, zc))                             # MAIN POWER, circular
    con = con.union(_box(-p.rear_port_x - 8.0, -p.rear_port_x + 8.0, y0, y0 + 1.5, 76.0, 94.0))   # 2 x USB
    parts["rear_connectors"] = Part(con.val(), DARK, "rear",
                                    note="EXT INPUT, EVENT, ETHERNET, COM1, CAN BUS, MAIN POWER, USB (order MEDIUM, spacing LOW)")
    return parts


# ---------------------------------------------------------------- furnace (lifts, then tilts)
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
    # Slot in the back of the collar for the guide carriage, which the hood tilts round (LOW).
    hood = hood.cut(_box(-p.carriage_hw - 2.0, p.carriage_hw + 2.0, p.carriage_y[0] - 18.0, p.collar_rear_y + 1.0,
                         z0 - 1.0, p.pivot_z + 22.0))
    parts["furnace_hood"] = Part(hood.val(), CHARCOAL, "furnace", "furnace",
                                 note="collar + top box: lifts, then tilts back about the carriage pivot")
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
    lugs = None
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (p.carriage_hw + 4.0), sx * (p.carriage_hw + 14.0)))
        lg = _box(x0, x1, p.carriage_y[0] - 11.0, p.pivot_y + 10.0, p.pivot_z - 10.0, p.pivot_z + 10.0)
        lugs = lg if lugs is None else lugs.union(lg)
    lugs = lugs.cut(_cyl_x(10.2, -80, 80, p.pivot_y, p.pivot_z))
    parts["hinge_lugs"] = Part(lugs.val(), STEEL, "furnace", "furnace",
                               note="lugs on the back of the hood round the carriage's pivot pin (LOW)")
    return parts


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
    # Round plate with flats under the end supports, post screws on top (S3 3-point photo).
    plate = (_cyl_z(p.cplate_d, zb, zt, ax, ay)
             .intersect(_box(ax - p.cplate_flat, ax + p.cplate_flat, ay - p.cplate_d, ay + p.cplate_d, zb - 1, zt + 1)))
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
            .sketch().rect(2 * p.post_dx + 9.0, 2 * p.post_dy + 10.0).vertices().fillet(4.0).finalize().extrude(6.0))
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


# ---------------------------------------------------------------- furnace kinematics (lift, then tilt)
def pose_furnace(shape: cq.Shape, p: P, lift: float, theta_deg: float) -> cq.Shape:
    """Hood pose: lifted straight up by `lift` on the guide, then tilted back by theta (front edge up) about
    the pivot axis (parallel to x), which rides up with the carriage."""
    s = shape.translate(cq.Vector(0, 0, lift)) if lift else shape
    if theta_deg:
        zc = p.pivot_z + lift
        s = s.rotate(cq.Vector(0, p.pivot_y, zc), cq.Vector(1, p.pivot_y, zc), -theta_deg)
    return s


def pose_part(part: "Part", p: P, lift: float, theta_deg: float) -> "Part":
    if part.moves == "furnace":
        return replace(part, shape=pose_furnace(part.shape, p, lift, theta_deg))
    if part.moves == "carriage" and lift:
        return replace(part, shape=part.shape.translate(cq.Vector(0, 0, lift)))
    return part


def rotate_furnace(shape: cq.Shape, p: P, theta_deg: float) -> cq.Shape:
    """Back-compatible: the hood at tilt theta with the full lift (no lift when theta is 0)."""
    return pose_furnace(shape, p, p.furnace_lift if theta_deg else 0.0, theta_deg)


def furnace_path(p: P, f: float, theta_open: float | None = None) -> tuple[float, float]:
    """(lift, theta) at fraction f (0 closed, 1 open) of the opening motion: the first 40 % lifts, the rest tilts."""
    th = OPEN_DEG if theta_open is None else theta_open
    f = min(max(f, 0.0), 1.0)
    if f <= 0.4:
        return p.furnace_lift * f / 0.4, 0.0
    return p.furnace_lift, th * (f - 0.4) / 0.6


def tight_bbox(shape: cq.Shape):
    """Optimal (tight) bounding box: (xmin, ymin, zmin, xmax, ymax, zmax)."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped, b, True, False)
    return b.Get()


def _hood_shapes(furn: dict) -> list:
    return [furn[k].shape for k in ("furnace_hood", "furnace_plate", "hinge_lugs", "furnace_latch")]


def _max_z(shapes, p, theta, lift=None):
    lift = p.furnace_lift if lift is None else lift
    comp = cq.Compound.makeCompound([pose_furnace(s, p, lift, theta) for s in shapes])
    return tight_bbox(comp)[5]


def open_angle(p: P, furn: dict | None = None, rest_guess: float = 88.0) -> float:
    """Tilt angle (after the full lift) at which the hood's highest point is TA's open height (685 mm).

    The highest point rises, peaks and falls as the hood tilts, so 685 mm can be crossed twice; TA's videos show
    the bore facing forward with the hood about upright, so take the crossing in 75 to 100 degrees nearest
    `rest_guess` (or the peak, if the peak is within 0.5 mm of 685)."""
    furn = furn or furnace_parts(p)
    shapes = _hood_shapes(furn)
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
    """Highest point reached while the hood lifts and then tilts to open: (z, tilt angle)."""
    furn = furn or furnace_parts(p)
    shapes = _hood_shapes(furn)
    best = (_max_z(shapes, p, 0.0), 0.0)
    t = 1.0
    while t <= theta_open + 1e-9:
        z = _max_z(shapes, p, t)
        if z > best[0]:
            best = (z, t)
        t += 1.0
    return best


# ---------------------------------------------------------------- assembly
def build_parts(p: P = P(), state: str = "closed", clamp: str = "3pb", theta: float | None = None,
                drive_dz: float = 0.0, specimen: bool = True, lift: float | None = None, rear: bool = True) -> dict:
    """Named parts in the instrument frame. state: closed | raised (lifted, not tilted) | open (lifted, tilted to
    open_angle, or to theta if given) | angle (tilt theta, lift p.furnace_lift unless given). clamp: 3pb | film |
    none. rear=False leaves out the rear-panel details (faster when only the front matters)."""
    parts = {}
    parts.update(body_parts(p))
    if rear:
        parts.update(rear_parts(p))
    parts.update(stack_parts(p))
    if clamp == "3pb":
        parts.update(clamp_3pb_parts(p, drive_dz))
        if specimen:
            parts["foil_specimen"] = foil_specimen(p)
    elif clamp == "film":
        parts.update(clamp_film_parts(p, drive_dz))
    furn = furnace_parts(p)
    furn.update(carriage_parts(p))
    if state == "closed":
        lf, th = 0.0, 0.0
    elif state == "raised":
        lf, th = p.furnace_lift, 0.0
    elif state == "open":
        lf = p.furnace_lift
        th = open_angle(p, furn) if theta is None else theta
    else:
        th = float(theta or 0.0)
        lf = p.furnace_lift if lift is None else float(lift)
    for k, v in furn.items():
        parts[k] = pose_part(v, p, lf, th)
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
                       "uncertainty_mm": {"y": 15.0, "x": 5.0}},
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
        "furnace_guide": {"x": [-p.guide_hw, p.guide_hw], "y": list(p.guide_y), "dir": [0, 0, 1],
                          "travel_mm": p.furnace_lift, "top_z": p.guide_top,
                          "note": "vertical furnace guide in a deck opening behind the stack; the hood lifts first"},
        "furnace_pivot": {"point": [0.0, p.pivot_y, p.pivot_z], "point_raised": [0.0, p.pivot_y, p.pivot_z + p.furnace_lift],
                          "dir": [1, 0, 0], "open_deg": round(th, 2), "uncertainty_mm": {"y": 15.0, "z": 25.0},
                          "note": "tilt axis on the guide carriage; the hood tilts back about it after the lift"},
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
    frozenset({"pivot_pin", "furnace_carriage"}), frozenset({"pivot_pin", "hinge_lugs"}),
    frozenset({"furnace_hood", "hinge_lugs"}), frozenset({"furnace_plate", "hinge_lugs"}),
    frozenset({"body_shell", "front_panel"}),
    frozenset({"front_panel", "touch_screen"}), frozenset({"front_panel", "ta_badge"}),
    frozenset({"front_panel", "model_badge"}), frozenset({"body_shell", "power_button"}),
    frozenset({"body_shell", "gas_port"}), frozenset({"body_shell", "feet"}),
    frozenset({"body_shell", "furnace_guide"}), frozenset({"body_shell", "deck_seat_ring"}),
    frozenset({"furnace_guide", "deck_filler_plate"}), frozenset({"body_shell", "deck_filler_plate"}),
    frozenset({"furnace_hood", "furnace_plate"}), frozenset({"furnace_hood", "furnace_heater"}),
    frozenset({"furnace_hood", "furnace_latch"}), frozenset({"furnace_hood", "furnace_knob"}),
    frozenset({"furnace_hood", "furnace_knob_left"}),
    frozenset({"furnace_plate", "furnace_heater"}), frozenset({"furnace_plate", "furnace_latch"}),
    frozenset({"shield_stack", "stack_top_plate"}), frozenset({"stack_top_plate", "clamp_posts"}),
    frozenset({"stack_top_plate", "thermocouple"}), frozenset({"clamp_posts", "clamp_plate"}),
    frozenset({"clamp_plate", "clamp_supports"}), frozenset({"clamp_posts", "film_frame"}),
    frozenset({"film_frame", "film_upper_grip"}), frozenset({"film_upper_grip", "film_specimen"}),
    frozenset({"film_lower_grip", "film_specimen"}), frozenset({"drive_shaft", "clamp_loop"}),
    frozenset({"drive_shaft", "film_lower_grip"}), frozenset({"body_shell", "drive_shaft"}),
    frozenset({"shield_stack", "gas_cone"}), frozenset({"body_shell", "gas_cone"}),
    frozenset({"foil_specimen", "clamp_supports"}), frozenset({"deck_seat_ring", "gas_cone"}),
    frozenset({"body_shell", "shield_stack"}),
    # rear panel: plate set into the shell, fittings through it
    frozenset({"rear_panel", "body_shell"}), frozenset({"rear_heat_sink", "rear_panel"}),
    frozenset({"rear_label_plate", "rear_panel"}), frozenset({"moisture_guard", "rear_panel"}),
    frozenset({"furnace_cable_clamp", "rear_panel"}), frozenset({"rear_gas_fittings", "rear_panel"}),
    frozenset({"rear_gas_fittings", "rear_gas_collets"}), frozenset({"rear_connectors", "rear_panel"}),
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
    allshapes = [v.shape for k, v in closed.items()
                 if not k.startswith("_") and k != "gas_port" and v.group != "rear"]
    x0, y0, z0, x1, y1, z1 = tight_bbox(cq.Compound.makeCompound(allshapes))
    gp = tight_bbox(closed["gas_port"].shape)
    row("side gas fitting protrudes past the body (excluded from its width)", round(-(gp[0] - x0), 1), "report",
        "", "mm", True, "left shoulder: furnace cooling-gas inlet")
    rb = tight_bbox(cq.Compound.makeCompound([v.shape for k, v in closed.items()
                                              if not k.startswith("_") and v.group == "rear"]))
    row("rear panel details protrude past the body's back (excluded from its depth)", round(rb[4] - p.depth, 1),
        f"<= {p.wall_gap:g}", "", "mm", rb[4] - p.depth <= p.wall_gap,
        "heat sink fins, MAIN POWER plug, BNC; inside TA's 31 cm wall gap with the cables")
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
    row("open tilt plausible (videos: bore faces forward, hood about upright)", round(th, 1), "75 to 100", "",
        "deg", 75.0 <= th <= 100.0, f"after a {p.furnace_lift:g} mm lift")
    raised = build_parts(p, "raised", "3pb")
    zr = tight_bbox(cq.Compound.makeCompound([v.shape for k, v in raised.items() if not k.startswith("_")]))[5]
    row("raised (lifted, not tilted) stays under the open height", round(zr, 1), f"< {p.height_open:g}", "", "mm",
        zr < p.height_open, "hood top during the lift")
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
    # Furnace sweep, both stages: the lift in 5 mm steps (no tilt), then the tilt in 1 degree steps at the full
    # lift (a 5 degree grid once missed a plate edge crossing the stack between two steps). The hood is checked
    # against every fixed part and against the carriage it tilts round; the carriage against the fixed parts.
    # Boxes first, exact booleans only where they overlap.
    furn = furnace_parts(p)
    carr = carriage_parts(p)
    fixed = {k: v for k, v in closed.items() if not k.startswith("_") and v.moves not in ("furnace", "carriage")}
    fbox = {k: tight_bbox(v.shape) for k, v in fixed.items()}

    def _boxes_meet(a, b, pad=0.5):
        return all(a[i] - pad <= b[i + 3] and b[i] - pad <= a[i + 3] for i in range(3))

    def _hits(moving: dict, others: dict, obox: dict, tag):
        out = []
        for fk, s_ in moving.items():
            sb = s_.BoundingBox()
            sbox = (sb.xmin, sb.ymin, sb.zmin, sb.xmax, sb.ymax, sb.zmax)
            for k, v in others.items():
                if frozenset({fk, k}) in ALLOWED or not _boxes_meet(sbox, obox[k]):
                    continue
                vol = _vol_common(s_, v)
                if vol != vol or vol > 0.5:
                    out.append((tag, fk, k, round(vol, 1)))
        return out

    fixed_s = {k: v.shape for k, v in fixed.items()}
    sweep_bad = []
    lifts = [min(p.furnace_lift, 5.0 * i) for i in range(1, int(math.ceil(p.furnace_lift / 5.0)) + 1)]
    for lf in lifts:
        mv = {k: pose_furnace(v.shape, p, lf, 0.0) for k, v in furn.items()}
        mv.update({k: v.shape.translate(cq.Vector(0, 0, lf)) for k, v in carr.items()})
        sweep_bad += _hits(mv, fixed_s, fbox, f"lift {lf:g}")
    carr_up = {k: v.shape.translate(cq.Vector(0, 0, p.furnace_lift)) for k, v in carr.items()}
    others = dict(fixed_s, **carr_up)
    obox = dict(fbox, **{k: tight_bbox(v) for k, v in carr_up.items()})
    for t in [float(i) for i in range(1, int(th) + 1)] + [th]:
        mv = {k: pose_furnace(v.shape, p, p.furnace_lift, t) for k, v in furn.items()}
        sweep_bad += _hits(mv, others, obox, f"tilt {t:.0f}")
    row("furnace sweep: lift in 5 mm steps, then tilt in 1 deg steps: no collision", len(sweep_bad), 0, "0.5 mm3",
        "hits", not sweep_bad, "; ".join(str(s_) for s_ in sweep_bad[:5]))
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
                    "clamp_plate_top", "sample_plane_3pb", "supports_3pb_x", "loop_window", "furnace_guide",
                    "furnace_pivot", "loading_path_3pb", "loading_window_open"):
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
        fn = out / f"DMA850_{tag}_recon_revB.step"
        asm.save(str(fn))
        written.append(fn)
    return written


# ---------------------------------------------------------------- library interface (cad/library/libcad.py)
OPEN_DEG = 82.93   # open_angle(P()) to 0.01 deg (tilt after the lift); run_checks fails if the solver and this drift apart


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
