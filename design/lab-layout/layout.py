"""Lab layout for the robot cell in Rob's lab (two long benches and a fume hood), packed as tight as the MiR250's
published spacing, the robot's reach and the codes allow.

This module is the plan view: room, furniture, where each group of ping A's cell goes, the robot's docks, lanes and
turn spots, the VL-markers, utilities and clearance zones. It needs only numpy and shapely, so the 2-D checks
(check_layout.py) and the search for the smallest room run in seconds. lab_cell.py moves ping A's 3-D cell
(design/robotics/cell) onto this plan, so ping A's own scripts (plan.py, check.py, mujoco_sim.py, routes.py,
run_faults.py) re-run on it with CNT_CELL_LAYOUT=lab.

Frame: x east along the room, y north, z up, origin at the room's south-west inside corner, millimeters.
Every number has its source next to it. "agent-proposed" means a design choice for Sterling to accept.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

IN = 25.4

# ---------------------------------------------------------------------------------------------------------------
# Products (BOM lines in bom.csv carry vendor, part number, link, price and lead time)
# ---------------------------------------------------------------------------------------------------------------
PRODUCTS = {
    "bench_72x30": dict(model="Uline H-11220 lab workbench, 72 x 30 in., phenolic top, with bottom shelf",
                        w=72 * IN, d=30 * IN, h=35 * IN,
                        src="uline.com/BL_3509 (read 2026-12-12): phenolic resin top, height adjustable 29-39 in. "
                            "in 2 in. steps, 1,000 lb capacity; set at 35 in. (889 mm), the step nearest the "
                            "cell's 900 mm bench height"),
    "bench_72x36": dict(model="Uline H-11221 lab workbench, 72 x 36 in., phenolic top, with bottom shelf",
                        w=72 * IN, d=36 * IN, h=29 * IN,
                        src="uline.com/BL_3509: same family, 36 in. deep for the at-line enclosure's 900 mm; set "
                            "at its lowest step, 29 in. (737 mm), the nearest to the 750 mm isolation table it "
                            "replaces"),
    "hood": dict(model="Labconco Protector XStream 4 ft bench-top fume hood (110410000, 115 V)",
                 w=48 * IN, d=37.75 * IN, h=59 * IN, sash_open=18 * IN, face_fpm=(60, 100), cfm_at_60=None,
                 src="Labconco XStream product data via distributor listings (Zoro, Fisher S28183, read "
                     "2026-12-12): 48 W x 37-3/4 D x 59 H in., interior 27.2 x 38.1 x 42.75 in., runs at face "
                     "velocities down to 60 fpm, 12.8 in. ID exhaust collar, 18 in. sash stop; remote blower, "
                     "ductwork and base cabinet not included"),
    "hood_base": dict(model="Labconco Protector standard storage base cabinet, 48 in.", w=48 * IN, d=22.5 * IN,
                      h=35.5 * IN, src="Labconco base cabinet listing (35.5 in. high); depth 22.5 in. from the "
                                       "Protector base cabinet family (to confirm on the quote)"),
}
# hood exhaust: 4 ft XStream, interior width 38.1 in. x 18 in. sash opening = 4.76 ft2; at 60 / 100 fpm
HOOD_OPEN_FT2 = 38.1 * 18 / 144.0
HOOD_CFM = {fpm: HOOD_OPEN_FT2 * fpm for fpm in (60, 80, 100)}

# ---------------------------------------------------------------------------------------------------------------
# Rules (numbers with sources)
# ---------------------------------------------------------------------------------------------------------------
RULES = {
    "mir_corridor": (1450.0, "MiR250 Specifications (MiR, 2023): operational corridor width, default footprint and "
                             "SICK safety configuration"),
    "mir_pivot": (1800.0, "MiR250 Specifications: operational width for pivoting, default setup"),
    "vl_front": (2400.0, "MiR250 Specifications: minimum space around VL-markers, 2,400 mm in front"),
    "vl_side": (150.0, "MiR250 Specifications: minimum space around VL-markers, 150 mm to the sides"),
    "vl_wall_left": (500.0, "MiR250 Specifications: minimum space to an adjacent wall for a VL-marker, 500 mm to "
                            "the left (read as from the marker's docking axis; to confirm with MiR)"),
    "vl_wall_right": (450.0, "MiR250 Specifications: ... 450 mm to the right"),
    "charger_side": (550.0, "MiR250 Specifications p. 8: minimum space around MiR Charge 48V, 550 mm to the sides"),
    "charger_front": (2800.0, "MiR250 Specifications p. 5: minimum space required in front of chargers, default "
                              "footprint and SICK safety configuration (read as dock.py does: the unit's width plus "
                              "550 mm each side, from its face; design/robotics/cell/dock.py, ping G)"),
    "charger_wall_right": (700.0, "MiR250 Specifications p. 7: a charging station's marker 700 mm from an adjacent "
                                  "wall to its right"),
    "charger_wall_left": (350.0, "MiR250 Specifications p. 7: 350 mm to the left of the marker"),
    "lane_len": (1850.0, "agent-proposed: the lane starts where the VL-marker's 2,400 mm front zone starts "
                         "(2,400 - 550 mm from the marker's apex to the docked robot's center)"),
    "lane_clear": (50.0, "agent-proposed: the base's footprint keeps 50 mm from fixed things while it docks at "
                         "0.3 m/s (the exact 3-D check, check.py, keeps 1.5 mm from everything)"),
    "keepout_gas": (500.0, "REQ-704: the robot keeps 500 mm from the gas cabinet"),
    "hood_face": (1000.0, "agent-proposed: no robot motion within 1,000 mm of the hood's sash over its width (a "
                          "person's standing space at the hood); UW EH&S asks for hoods 4 ft from main traffic "
                          "aisles, BYU EHS to confirm"),
    "hood_door": (3048.0, "10 ft from the room's door: NCSU lab design standard; trade guidance cites NFPA 45's "
                          "annex for hoods away from doors"),
    "nec_depth": (914.0, "NEC 110.26(A)(1): 36 in. working space in front of a panel (0-150 V to ground, condition 1)"),
    "nec_width": (762.0, "NEC 110.26(A)(2): 30 in. wide, or the equipment's width if wider"),
    "nec_height": (1981.0, "NEC 110.26(A)(3): 6.5 ft high"),
    "ada_route": (915.0, "2010 ADA Standards 403.5.1: accessible route clear width 36 in."),
    "osha_aisle": (711.0, "OSHA 1910.36(g)(2): exit access at least 28 in. wide"),
    "door_clear": (813.0, "2010 ADA Standards 404.2.3: door clear opening 32 in. minimum"),
    "gas_cab_front": (914.0, "agent-proposed: 36 in. clear in front of the gas cabinet's doors for cylinder "
                             "changes on a hand truck (the routes check needs 860 mm with a hand truck)"),
}
R = {k: v[0] for k, v in RULES.items()}

ROBOT = dict(length=800.0, width=580.0, arm_x=-247.0, apex=550.0)
# VL-marker footprint in its own frame (cad/library vl_marker, read from ping A's mesh): x across the V (apex at 0),
# y along its width; the L-leg is the long side (-y), which falls on the docked robot's left (yaw = heading + 180)
VL_X = (-40.0, 76.6)
VL_Y = (-479.9, 130.7)
# MiR Charge 48V (cad/library mobile-industrial-robots/mir-charge-48v, as design/robotics/cad/model.py reads it): the
# charging plate is plate_y = 192 mm right of the unit's center (MiR's Fig. 4.1), so on the east wall the unit's center
# is 192 mm north of the docking line; v_apex_y: the VL-marker's apex 125 mm left of the unit's center
CHG = dict(depth=179.0, width=622.0, plate_total=487.0, plate_w=212.0, height=345.0, plate_y=192.0, v_apex_y=-125.0)
# the docked bumper's gap to the unit's face: 12.6 mm, from the robot's four pads centered on the plate's short (CAN)
# contact strips (design/robotics/cell/dock.py and model.charger_dock_x, ping G's fix, DEC-716; it was 13 mm typed in)
CHARGER_GAP = 12.6


def rect(x0, y0, x1, y1):
    return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def footprint(x, y, h, grow=0.0):
    """Robot base footprint at pose (x, y, heading deg), grown by grow mm."""
    c, s = math.cos(math.radians(h)), math.sin(math.radians(h))
    hl, hw = ROBOT["length"] / 2 + grow, ROBOT["width"] / 2 + grow
    pts = [(x + c * a - s * b, y + s * a + c * b) for a, b in ((hl, hw), (-hl, hw), (-hl, -hw), (hl, -hw))]
    return Polygon(pts)


def marker_poly(dock):
    """VL-marker footprint for a dock pose (apex 150 mm ahead of the docked robot's front, ping A's convention)."""
    x, y, h = dock
    ax, ay = x + ROBOT["apex"] * math.cos(math.radians(h)), y + ROBOT["apex"] * math.sin(math.radians(h))
    yaw = math.radians(h + 180.0)
    c, s = math.cos(yaw), math.sin(yaw)
    pts = [(ax + c * a - s * b, ay + s * a + c * b) for a in VL_X for b in (VL_Y if a == VL_X[0] else VL_Y[::-1])]
    return Polygon(pts)


def marker_front_zone(dock):
    """MiR's free zone for a VL-marker: 2,400 mm in front of it, 150 mm beyond each side."""
    x, y, h = dock
    yaw = math.radians(h + 180.0)
    ax, ay = x + ROBOT["apex"] * math.cos(math.radians(h)), y + ROBOT["apex"] * math.sin(math.radians(h))
    c, s = math.cos(yaw), math.sin(yaw)
    # in the marker frame the robot sits on +x (its center 550 mm from the apex): the zone runs from the marker's back
    # to 2,400 mm in front of the apex
    a0, a1 = VL_X[0], R["vl_front"]
    b0, b1 = VL_Y[0] - R["vl_side"], VL_Y[1] + R["vl_side"]
    pts = [(ax + c * a - s * b, ay + s * a + c * b) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
    return Polygon(pts)


# ---------------------------------------------------------------------------------------------------------------
# Robot motion in plan view (same rules as design/robotics/cad/model.py: lane, turn, straight, drive_poses)
# ---------------------------------------------------------------------------------------------------------------
def _wrap(d):
    return ((d + 180.0) % 360.0) - 180.0


def lane(entry, dock, n=24, reverse=False):
    h = math.radians(dock[2])
    c, s_ = math.cos(h), math.sin(h)
    dx, dy = dock[0] - entry[0], dock[1] - entry[1]
    lon, lat = dx * c + dy * s_, -dx * s_ + dy * c
    pts = []
    for k in range(n + 1):
        u = k / n
        sm, dsm = 3 * u * u - 2 * u ** 3, 6 * u - 6 * u * u
        lo, la = lon * u, lat * sm
        hd = dock[2] + math.degrees(math.atan2(lat * dsm, lon)) if abs(lon) > 1e-6 else dock[2]
        pts.append((entry[0] + lo * c - la * s_, entry[1] + lo * s_ + la * c, hd))
    return pts[::-1] if reverse else pts


def turn(x, y, h0, h1, step=12.0):
    d = _wrap(h1 - h0)
    n = max(1, int(abs(d) / step))
    return [(x, y, h0 + d * k / n) for k in range(1, n + 1)]


def straight(p0, p1, h, step=120.0):
    n = max(2, int(math.dist(p0, p1) / step))
    return [(p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n, h) for k in range(1, n + 1)]


def hub_points(hub):
    """A trip's turn spots as a list of (x, y): hub is one spot (x, y), a sequence of spots, or None."""
    if hub is None:
        return []
    if len(hub) == 2 and not hasattr(hub[0], "__len__"):
        return [(float(hub[0]), float(hub[1]))]
    return [(float(q[0]), float(q[1])) for q in hub]


def drive_poses(dock_a, entry_a, dock_b, entry_b, hub):
    """model.py's drive_poses with the turn spots given per trip (lab layout: one or two spots, or the next entry)."""
    out = lane(entry_a, dock_a, reverse=True)[1:]
    x, y, h = entry_a
    for (lx, ly) in hub_points(hub) + [(entry_b[0], entry_b[1])]:
        if math.dist((x, y), (lx, ly)) < 1:
            continue
        hd = math.degrees(math.atan2(ly - y, lx - x))
        out += turn(x, y, h, hd)
        out += straight((x, y), (lx, ly), hd)
        x, y, h = lx, ly, hd
    out += turn(x, y, h, entry_b[2])
    out += lane(entry_b, dock_b)[1:]
    return out


def pivots(poses):
    """Points where the base turns in place by more than 1 degree."""
    out = []
    for a, b in zip(poses[:-1], poses[1:]):
        if math.dist(a[:2], b[:2]) < 0.5 and abs(_wrap(b[2] - a[2])) > 1.0:
            if not out or math.dist(out[-1], a[:2]) > 0.5:
                out.append((a[0], a[1]))
    return out


# ---------------------------------------------------------------------------------------------------------------
# The layout
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class Fixture:
    name: str
    poly: object
    kind: str            # bench, floor (floor-standing), wall (wall-mounted), marker, zone
    z: tuple = (0.0, 0.0)
    label: str = ""
    station: str = ""


@dataclass
class Plan:
    L: float
    W: float
    yc: float
    params: dict
    fixtures: dict = field(default_factory=dict)
    docks: dict = field(default_factory=dict)
    entries: dict = field(default_factory=dict)
    handoffs: dict = field(default_factory=dict)
    faces: dict = field(default_factory=dict)       # station -> (face y, side 'N'/'S')
    door: tuple = (0.0, 0.0)
    hood: dict = field(default_factory=dict)
    panel: dict = field(default_factory=dict)
    charger: dict = field(default_factory=dict)
    zones: dict = field(default_factory=dict)       # named clearance zones (not obstacles)
    trips: list = field(default_factory=list)       # (from, to, hub, poses)
    notes: list = field(default_factory=list)

    def obstacles(self, kinds=("bench", "floor", "marker", "wall_low"), skip=()):
        return [f for f in self.fixtures.values() if f.kind in kinds and f.name not in skip]


# Default parameters: the result of search() (check_layout.py --search), rounded; see README.md
DEFAULTS = dict(
    x_h=857.0,        # hotel hand-off x (pocket (1, 3)): its VL-marker stands 20 mm from the west wall
    x_a=3300.0,       # at-line hand-off x: its VL-marker clears the hotel's 2,400 mm front zone
    s2_west=820.0,    # bench S2 starts this far west of the at-line hand-off (enclosure off-center on the bench)
    x_g=3250.0,       # growth hand-off x (load-lock tray): its turn spot clears the hood's face zone
    yc=2400.0,        # robot travel line (aisle axis): 725 mm (half of MiR's corridor) from the at-line marker
    W=4650.0,
    L=6000.0,
    door_x=4350.0,    # door opening (915 mm) in the south wall
    hood_x=0.0,       # hood in the north-west corner, the dead end farthest from the door
    gas_dx=45.0,      # gas cabinet this far east of the growth module's VL-marker
    panel_y=600.0,    # safety panel on the east wall, south of the charger's side space
    y_ch=2000.0,      # the charger's docking line, 400 mm south of the travel line: MiR's 2,800 mm in front of the
                      # charger (unit width plus 550 mm each side) then clears the growth VL-marker (y >= 3,179) and
                      # the panel (y <= 1,210); on the travel line (2,400) it covered 274 mm of the growth marker
    hood=True,        # False: the tidy-room option, no hood on the robot's side of the room (check_layout --search)
)

STATION_FACE_GAP = dict(hotel=R["vl_wall_left"] - ROBOT["width"] / 2, balance=R["vl_wall_left"] - ROBOT["width"] / 2,
                        growth=150.0 + 100.0 + 50.0, mechanical=100.0 + 250.0)
# growth: the load-lock tray protrudes 150 mm and ping A docks 100 mm from its end (both above the 210 mm the
# VL-marker wall rule asks), plus 50 mm because the station is on the robot's left here (ping A: right), so the arm's
# stow from the pod swings the upper arm toward the enclosure: the exact check found -7.1 mm at 250 mm, and REQ-704
# keeps the robot 20 mm off the face; mechanical: ping A's 100 mm gap + DEC-713's 250 mm standoff


def build(p=None) -> Plan:
    p = dict(DEFAULTS, **(p or {}))
    L, W, yc = p["L"], p["W"], p["yc"]
    pl = Plan(L=L, W=W, yc=yc, params=p)
    F = pl.fixtures
    b30, b36 = PRODUCTS["bench_72x30"], PRODUCTS["bench_72x36"]
    hw = ROBOT["width"] / 2
    # --- south line (faces north; the robot docks heading 180 = west, station on its left) ------------------------
    F["bench_s1"] = Fixture("bench_s1", rect(0, 0, b30["w"], b30["d"]), "bench", (0, b30["h"]),
                            "Bench S1: Uline H-11220 (72 x 30 in., top at 35 in.)")
    xa = p["x_a"]
    s2x0 = xa - p["s2_west"]
    F["bench_s2"] = Fixture("bench_s2", rect(s2x0, 0, s2x0 + b36["w"], b36["d"]), "bench",
                            (0, b36["h"]), "Bench S2: Uline H-11221 (72 x 36 in., top at 29 in.)")
    hotel_face = b30["d"]
    pl.faces["hotel"] = (hotel_face, "S")
    pl.faces["mechanical"] = (900.0, "S")      # the at-line enclosure's front (ping A: y = 900)
    pl.docks["hotel"] = (p["x_h"] + ROBOT["arm_x"], hotel_face + STATION_FACE_GAP["hotel"] + hw, 180.0)
    pl.docks["mechanical"] = (xa + ROBOT["arm_x"], 900.0 + STATION_FACE_GAP["mechanical"] + hw, 180.0)
    # --- north line (faces south; the robot docks heading 0 = east, station on its left) -------------------------
    growth_face = W - 750.0
    pl.faces["growth"] = (growth_face, "N")
    xg = p["x_g"]
    pl.docks["growth"] = (xg - ROBOT["arm_x"], growth_face - STATION_FACE_GAP["growth"] - hw, 0.0)
    F["growth_enclosure"] = Fixture("growth_enclosure", rect(xg - 1215.0, growth_face, xg + 585.0, W), "floor",
                                    (0, 2100.0), "Growth module enclosure (ping A)", "growth")
    # hood on its base cabinet against the north wall, in the north-west corner
    hood, base = PRODUCTS["hood"], PRODUCTS["hood_base"]
    hx = p["hood_x"]
    if p["hood"]:
        F["hood"] = Fixture("hood", rect(hx, W - hood["d"], hx + hood["w"], W), "floor", (0, base["h"] + hood["h"]),
                            "Fume hood: Labconco XStream 4 ft on a 48 in. base cabinet")
        pl.hood = dict(x0=hx, x1=hx + hood["w"], face_y=W - hood["d"])
        pl.zones["hood_face"] = rect(hx, W - hood["d"] - R["hood_face"], hx + hood["w"], W - hood["d"])
    # gas cabinet (1179F, 1016 x 516) against the north wall, east of the growth module's VL-marker
    vg = marker_poly(pl.docks["growth"]).bounds
    gx = vg[2] + p["gas_dx"]
    F["gas_cabinet"] = Fixture("gas_cabinet", rect(gx, W - 516.0, gx + 1016.0, W), "floor", (0, 2400.0),
                               "1179F gas cabinet (ping A safety)")
    pl.zones["gas_front"] = rect(gx, W - 516.0 - R["gas_cab_front"], gx + 1016.0, W - 516.0)
    # --- entries on the travel line ----------------------------------------------------------------------------
    for n, d in pl.docks.items():
        sgn = 1.0 if abs(d[2]) < 1 else -1.0       # heading 0: lane comes from the west
        pl.entries[n] = (d[0] - sgn * R["lane_len"], yc, d[2])
    # --- VL-markers ----------------------------------------------------------------------------------------------
    for n, d in pl.docks.items():
        F["vl_" + n] = Fixture("vl_" + n, marker_poly(d), "marker", (0, 300.0), f"VL-marker ({n})", n)
    # --- charger on the east wall, on the travel line ------------------------------------------------------------
    ych = p.get("y_ch", yc)
    uy = ych + CHG["plate_y"]                     # the wall unit's center (the plate is on the docking line)
    F["charger"] = Fixture("charger", rect(L - CHG["depth"], uy - CHG["width"] / 2, L, uy + CHG["width"] / 2),
                           "floor", (0, CHG["height"]), "MiR Charge 48V")
    pl.docks["charger"] = (L - CHG["depth"] - CHARGER_GAP - ROBOT["length"] / 2, ych, 0.0)
    pl.entries["charger"] = (pl.docks["charger"][0] - 1200.0, ych, 0.0)
    # MiR's free spaces, as dock.py checks them: the sides beside the unit over the plate's depth, the front from the
    # unit's face, and the marker's distances to the side walls
    pl.zones["charger_sides"] = unary_union([
        rect(L - CHG["plate_total"], uy + CHG["width"] / 2, L, uy + CHG["width"] / 2 + R["charger_side"]),
        rect(L - CHG["plate_total"], uy - CHG["width"] / 2 - R["charger_side"], L, uy - CHG["width"] / 2)])
    pl.zones["charger_front"] = rect(L - CHG["depth"] - R["charger_front"], uy - CHG["width"] / 2 - R["charger_side"],
                                     L - CHG["depth"], uy + CHG["width"] / 2 + R["charger_side"])
    pl.charger = dict(unit_y=uy, marker_y=uy - CHG["v_apex_y"])
    # --- door, extinguisher, panel, consumables, waste ----------------------------------------------------------
    pl.door = (p["door_x"], p["door_x"] + 915.0)
    pl.zones["door_landing"] = rect(pl.door[0], 0, pl.door[1], 1000.0)
    F["extinguisher"] = Fixture("extinguisher", rect(pl.door[1] + 135.0, 0, pl.door[1] + 365.0, 220.0), "wall_low",
                                (450.0, 1060.0), "Amerex 330 CO2 extinguisher (10 lb) by the door")
    py0 = p["panel_y"]
    F["panel"] = Fixture("panel", rect(L - 209.0, py0, L, py0 + 610.0), "wall", (968.0, 1794.0),
                         "Safety panel (ping A) on the east wall")
    pl.panel = dict(y0=py0, y1=py0 + 610.0)
    wsw = max(R["nec_width"], 610.0)
    pc = py0 + 305.0
    pl.zones["panel_working_space"] = rect(L - 209.0 - R["nec_depth"], pc - wsw / 2, L - 209.0, pc + wsw / 2)
    F["consumables"] = Fixture("consumables", rect(L - 520.0, W - 900.0, L, W), "floor", (0, 900.0),
                               "Consumables cabinet (carriers, quartz, tips)")
    s1x1 = b30["w"]
    F["waste_bin"] = Fixture("waste_bin", rect(s1x1 + 60.0, 20.0, s1x1 + 460.0, 340.0), "floor", (0, 460.0),
                             "Sealed CNT waste container")
    return pl


# ---------------------------------------------------------------------------------------------------------------
# Trips S1-S4 with a turn spot per trip
# ---------------------------------------------------------------------------------------------------------------
TRIPS = [("charger", "hotel"), ("hotel", "growth"), ("growth", "mechanical"), ("mechanical", "hotel"),
         ("hotel", "charger")]


def free_circle(pl, c, r, skip=()):
    disk = Point(c).buffer(r, 64)
    room = rect(0, 0, pl.L, pl.W)
    if not room.buffer(1.0).contains(disk):
        return False, "wall"
    for f in pl.obstacles(skip=skip):
        if f.poly.intersects(disk):
            return False, f.name
    return True, ""


def legs_free(pl, ea, hub, eb):
    """MiR's 1,450 mm operational corridor (flat ends, as check_layout.py tests it) free along each open-floor leg
    entry -> hub -> entry."""
    pts = [tuple(ea[:2])] + [q for q in hub_points(hub) if math.dist(q, ea[:2]) > 1 and math.dist(q, eb[:2]) > 1] \
        + [tuple(eb[:2])]
    room = rect(0, 0, pl.L, pl.W).buffer(1.0)
    obs = pl.obstacles()
    for p0, p1 in zip(pts[:-1], pts[1:]):
        if math.dist(p0, p1) <= 1:
            continue
        corr = LineString([p0, p1]).buffer(R["mir_corridor"] / 2, cap_style=2)
        if not room.contains(corr) or any(f.poly.intersects(corr) for f in obs):
            return False
    return True


def plan_trips(pl, spots=None):
    """For each trip pick the hub (turn spot) whose in-place turns all have MiR's 1,800 mm pivot circle free and whose
    open-floor legs have MiR's 1,450 mm corridor free (the corridor test was added when the charger's docking line left
    the travel line, ping G's dock rules; before that every leg ran along the travel line)."""
    spots = spots if spots is not None else [(x, pl.yc) for x in np.arange(900.0, pl.L - 900.0 + 1, 50.0)]
    pl.trips = []
    ok_all = True
    for a, b in TRIPS:
        da, ea, db, eb = pl.docks[a], pl.entries[a], pl.docks[b], pl.entries[b]
        best = None
        for hub in [(eb[0], eb[1]), (ea[0], ea[1])] + spots:
            poses = drive_poses(da, ea, db, eb, hub)
            pv = pivots(poses)
            bad = [c for c in pv if not free_circle(pl, c, R["mir_pivot"] / 2)[0]]
            if bad or not legs_free(pl, ea, hub, eb):
                continue
            length = sum(math.dist(p0[:2], p1[:2]) for p0, p1 in zip(poses[:-1], poses[1:]))
            if best is None or length < best[0] - 1.0:
                best = (length, hub, poses)
            if hub in ((eb[0], eb[1]), (ea[0], ea[1])):
                break           # a direct drive is the shortest when it works
        if best is None:
            # two turn spots (a trip that must turn around on the travel line and then leave it: the charger's docking
            # line is south of the travel line). Spots whose pivot circle is free, 100 mm apart; legs tested first
            free = [q for q in spots[::2] if free_circle(pl, q, R["mir_pivot"] / 2)[0]]
            for s1 in free:
                for s2 in free:
                    if math.dist(s1, s2) < 1 or not legs_free(pl, ea, (s1, s2), eb):
                        continue
                    poses = drive_poses(da, ea, db, eb, (s1, s2))
                    if any(not free_circle(pl, c, R["mir_pivot"] / 2)[0] for c in pivots(poses)):
                        continue
                    length = sum(math.dist(p0[:2], p1[:2]) for p0, p1 in zip(poses[:-1], poses[1:]))
                    if best is None or length < best[0] - 1.0:
                        best = (length, (tuple(s1), tuple(s2)), poses)
        if best is None:
            ok_all = False
            pl.trips.append((a, b, None, drive_poses(da, ea, db, eb, (eb[0], eb[1]))))
        else:
            pl.trips.append((a, b, best[1], best[2]))
    return ok_all
