"""Macurco 6-series detector housing (GD-6 here; OX-6, CM-6, TX-6 and the 12-series share it).

Part frame (part.yaml `frame`): origin at the center of the back face of the 4 in. square raised cover
("mud plate") that becomes the cover of the 4S electrical box; +Z out of the wall into the room; +Y up;
+X to the right as seen from the room.

Reconstructed from Macurco's manuals and photos and from video (sources and every measurement, with its
uncertainty, in ../recon/sources.yaml and ../recon/measurements.yaml; the method in RECONSTRUCTION.md).
The metric scale comes from a structure-from-motion model of a bench video scaled by the keyboard on the
same bench (19.05 mm key pitch), which reproduces the published 4 1/2 in. height to -0.4 %.

What the evidence changed from the first library model: the housing is 77.4 x 109.7 mm at its front face and
tapers to 82.0 x 114.3 mm (the published 4 1/2 in.) at the back, not 4 in. wide; the size line's "4 in." is the
104 mm 4S raised cover behind it (a 5/8 in. raised one-device cover, opening 49.0 x 88.7); the total depth is the
published 2 1/8 in. (53.975 mm); there is no front TEST button (the buttons are on the board under the cover;
the round feature on the window is the cover screw). Validated in 8 bench-video views and 9 of Macurco's product
photos with fitted cameras (IoU and keypoint errors per view in part.yaml).

build() returns the physical solids (housing, window, screw, plate, plugs, device screws); parts() returns
them by name with a color and a confidence, plus printed and embossed graphics, for renders and checks.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4

# ------------------------------------------------------------------ parameters (mm); source in brackets
# envelope
# The front outline is measured on the front-face plane of the bench SfM model (keyboard scale; edges by gradient
# peaks in 5 views): left -38.3, right +39.1, top +57.0, bottom +-52.7 (flat face ends at -51.2, then R1.5).
# The back is the published 4 1/2 in.: the cover tapers about 3.5 deg per side, which also matches Macurco's side
# photo (back 3 % taller than the front) and rear photo (housing back 80-83 mm wide behind the plate).
W_FRONT = 77.4            # front-face width [bench SfM, +/- 0.4]
H_FRONT = 109.7           # front-face height [bench SfM, +/- 0.7]
H = 114.3                 # height at the back [size line 4 1/2 in.]
W_BACK = 82.0             # width at the back [same taper as the height; rear photo 80-83; +/- 1.5]
MEAS_TO_PART = (-0.4, -2.15)   # measurement frame (window center line; top edge assumed at 57.15) -> housing center
R_PLAN = 3.5              # plan-view corner radius [orthophoto, +/- 1.0]
R_FRONT = 1.5             # front-edge round-over [orthophoto rim, +/- 0.7]
T_WALL = 2.0              # cover wall thickness [estimate, low]
D_TOTAL = 2.125 * IN      # 53.975 flange back to front face [size line 2 1/8 in.; side photos, camera fitted, depth free: 53.2, 54.0 +/- 1.5]
Z_BACK = 0.625 * IN       # 15.875 housing back face = raised face of the 5/8 in. raised cover [side photos, camera fitted: 15.0, 15.3]
D_HOUSING = D_TOTAL - Z_BACK   # 38.1 housing back face to front face [side photos, camera fitted: 38.2, 38.75 +/- 1.5]
T_BASE = 4.0              # base plate (housing back) thickness [estimate, low]
# 4 in. square one-device raised cover (galvanized steel)
FLANGE = 104.0            # flange square [side photos 104.1 / 104.2; SfM 103.4 if centered]
T_FLANGE = 1.0            # [estimate]
R_FLANGE = 1.5            # flange corner radius [photo, low]
SLOT_C = (44.85, 43.6)    # corner slot centers (+/-x, +/-y) [rear photo 7.2 / 8.4 from the edges]
SLOT_W = 4.5              # corner slot width [rear photo]
COLLAR_BASE = (59.2, 102.1)   # raised portion where it leaves the flange [rear photo, fitted camera: edge profiles; +/-0.8]
COLLAR_TOP = (57.0, 98.0)     # outer edge of the raised rim [rear photo, fitted camera; +/-1.0]
OPENING = (49.0, 88.7)    # device opening at the raised face [rear photo, fitted camera: dark-edge profiles at 3 rows and 2 columns; +/-0.6]
DEV_SCREW_Y = 83.34 / 2   # 6-32 device screws, 3 9/32 in. apart [wiring-device standard; photo 42.3 / 40.5]
_dx, _dy = MEAS_TO_PART
# front (front frame: origin at the housing center on the front face, +y up)
WIN = dict(x0=-28.5 + _dx, x1=28.5 + _dx, y0=-3.75 + _dy, y1=53.45 + _dy, r=2.5)       # dark window panel [SfM 57.0 x 57.2]
LED = dict(x=-23.9 + _dx, y=45.0 + _dy, d=3.5)                             # status LED [SfM; OX-6 photo]
DISPLAY = dict(x=0.0 + _dx, y=29.5 + _dy, w=19.8, h=7.1)                   # 3-digit red LED display [OX-6 photo]
SCREW = dict(x=0.0 + _dx, y=3.1 + _dy, d=7.7, cb=8.6, depth=2.2)           # cover screw [SfM Hough; manual p. 17]
GRILLE = dict(n=5, l=12.5, w=2.1, pitch=3.68, y_top=-20.45 + _dy, x=_dx)    # sensor vent slots [SfM]
SIDE_SLOTS = dict(y=tuple(v + _dy for v in (-35.7, -23.2, -10.8, 13.85, 38.9)), w=3.0, into_front=5.6, along=10.3)   # [SfM; side photos]
BOTTOM_SLOTS = dict(x=tuple(v + _dx for v in (-24.6, -12.3, 0.0, 12.3, 24.6)), w=2.7, into_front=8.3, along=10.0)  # [SfM: slot tops at -44.4]
TEXT = {   # (w, h, cx, cy) of each printed item: half-contrast extents on the kbd orthophoto (+/-0.2)
    k: (w, h, cx + _dx, cy + _dy) for k, (w, h, cx, cy) in {
        "logo": (17.3, 5.2, 15.8, 45.35), "model": (12.2, 3.7, 0.15, 19.7), "gas_detector": (18.7, 1.9, -0.2, 15.8),
        "power": (4.6, 5.3, -17.75, 45.0)}.items()}
TEXT_DNP = dict(text="DO NOT PAINT", x=-0.6 + _dx, y=-10.35 + _dy, w=32.9, h=3.0, emboss=0.3)   # [orthophoto rows -8.85 to -11.85, columns -17.05 to 15.85; Macurco front photo: 6.6 below the window]
# Rating text printed on the left side wall (GD-6 only), transcribed from Macurco's GD-6 side photo (photo-7, legible at
# 4x) and placed by back-projecting each line's ink box through that photo's fitted camera onto the tapered wall
# [recon/val_photo_side_print.py, recon/validation/side_print.json; +/-0.4, one photo pixel]. Each entry: text, weight,
# center (y, z) on the wall, w along -Y (the reading direction, top to bottom) and h up the wall toward the front
# (each line's own ink extent, above 30 % of its peak; 15 % for mixed case, whose ascenders are thin).
# Left out: one French line above "ETL LISTED" (too blurred to transcribe), the trademark sign and the small "c" and
# "us" beside the ETL ring. The OX-6's side print (photo-8) is too faint to read, so the OX-6 has none.
SIDE_PRINT = [
    ("MACURCO", "bold", 44.02, 37.66, 11.31, 3.54),
    ("GD-6", "bold", 29.36, 37.40, 9.80, 2.85),
    ("DETECTOR, CONTROLLER AND TRANSDUCER.", "bold", 25.37, 33.67, 48.49, 1.84),
    ("FOR COMBUSTIBLE GAS DETECTION ONLY.", "bold", 27.03, 30.98, 45.10, 1.83),
    ("NOT SUITABLE FOR HAZARDOUS LOCATIONS.", "bold", 25.87, 28.09, 47.35, 1.81),
    ("RATED FOR 12 TO 48 VDC (3.0 W MAX.).", "bold", 29.60, 25.07, 39.83, 1.76),
    ("12 TO 24 VAC (47 TO 63 HZ, 5VA MAX.). USE CLASS 2 POWER SUPPLY ONLY.", "bold", 9.27, 22.13, 80.43, 2.23),
    ("CE", "regular", -0.52, 37.56, 7.19, 4.65),
    ("ETL LISTED", "bold", -20.10, 34.89, 14.69, 2.20),
    ("Conforms to Std. UL", "regular", -20.51, 31.55, 22.96, 2.34),
    ("2075 and ULC S588", "regular", -20.54, 28.39, 22.96, 2.65),
    ("Methane (NG) Only", "regular", -20.20, 25.13, 22.21, 2.33),
    ("Intertek", "bold", -42.75, 26.74, 10.17, 1.90),
    ("4006280", "bold", -42.41, 23.75, 10.93, 1.80),
]
SIDE_PRINT_ETL = dict(y=-42.68, z=34.89, d=10.1, line=0.6)   # ETL mark: ring (10.35 x 9.78 measured) with ETL inside
# rear (front-frame x, y)
KEYHOLE_RECESS = dict(x=0.0, y=21.0, w=23.4, h=26.0, depth=3.0)  # [rear photo; depth estimate]
KEYHOLE = dict(x=0.0, y=17.2, d=9.0, slot_w=3.7, y_top=30.6)      # [rear photo; head 9.1 x 8.9 with the fitted camera]
PLUGS = {"plug_4way": dict(x=(2.2, 18.4), y=(-33.0, -9.5), n=4, h=14.0),     # [rear photo; height estimate]
         "plug_5way": dict(x=(-19.0, -2.8), y=(-33.8, -5.4), n=5, h=14.0)}
PITCH_TB = 5.08           # pluggable terminal block pitch [photo: 4 and 5 ways over 20 and 28 mm]
# inside (cover off): Macurco's sensor-replacement video Ny-sYd2jNUs at t 145 s, PCB-plane positions read
# against the board's edges and the LED, display and cover screw (known from the front); +/-3 mm, heights low
Z_PCB = Z_BACK + T_BASE + 6.0   # board on four snap standoffs [video; height estimate]
PCB = dict(w=70.0, h=104.0, cy=-1.5, t=1.6)                      # white board nearly filling the base
STANDOFFS = [(-31.0, 45.0), (31.0, 45.0), (-31.0, -48.0), (31.0, -48.0)]
BUTTONS = {"button_menu_next": (-29.5, 34.4 + _dy), "button_enter_test": (-29.5, 20.8 + _dy)}   # 6 mm tact switches, blue caps
RELAY = dict(x=(-28.85, -16.15), y=(-20.4 + _dy, 8.6 + _dy), h=15.7)          # RT1-type power relay (29.0 x 12.7 x 15.7, maker's size)
SIGNAL_RELAY = dict(x=(-27.0, -17.0), y=(-31.0 + _dy, -25.0 + _dy), h=5.65)   # small signal relay
CAPACITOR = dict(x=24.5, y=-20.0 + _dy, d=10.0, h=12.5)
CONNECTOR = dict(x=(16.5, 22.5), y=(17.5 + _dy, 36.5 + _dy), h=8.5)           # board header right of the display
PAD_STRIP = dict(x=(-13.4, 25.8), y=(41.2 + _dy, 49.2 + _dy))                 # green contact strip along the top edge
HOLDER = dict(x=(-15.0 + _dx, 15.0 + _dx), y=(-36.0 + _dy, 21.0 + _dy), h=10.0)           # black sensor holder carrying the center standoff
SENSOR = dict(x=0.0 + _dx, y=-35.5 + _dy, d=20.0, h=16.5, cap_d=22.0, cap_h=5.0)   # 20 mm sensor can in its socket, black cap
STANDOFF_TOP = Z_PCB + PCB["t"] + HOLDER["h"] + 7.5                # hex standoff the cover screw threads into

VARIANTS = {"GD-6": dict(model="GD-6", digits="0", side_print=True), "OX-6": dict(model="OX-6", digits="20.9"),
            "CM-6": dict(model="CM-6", digits="0"), "TX-6": dict(model="TX-6", digits="0.0")}

DATUMS = {
    "box_cover_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
                       "note": "back of the 4S raised cover's flange; seats on the front rim of a 4 in. square box (contractor-supplied)"},
    "box_wall_face": {"origin": (0.0, 0.0, -2.125 * IN), "normal": (0.0, 0.0, -1.0),
                      "note": "wall face if a 4S box 2 1/8 in. deep is surface-mounted; flush (recessed) box: wall at box_cover_face"},
    "box_cover_screws": {"points": [(-SLOT_C[0], SLOT_C[1], 0.0), (SLOT_C[0], -SLOT_C[1], 0.0)], "screw": "#8-32 (box)",
                         "axis": (0.0, 0.0, 1.0), "note": "corner slots on one diagonal; the other diagonal's slots fit a box drilled the other way"},
    "device_screws": {"points": [(0.0, DEV_SCREW_Y, Z_BACK), (0.0, -DEV_SCREW_Y, Z_BACK)], "screw": "6-32",
                      "note": "hold the housing to the raised cover; inserted from the box side"},
    "front_face": {"origin": (0.0, 0.0, D_TOTAL), "normal": (0.0, 0.0, 1.0)},
    "sensor_vent": {"origin": (GRILLE["x"], GRILLE["y_top"] - 2 * GRILLE["pitch"], D_TOTAL), "normal": (0.0, 0.0, 1.0),
                    "note": "grille center; gas also enters through the 10 side and 5 bottom slots; keep unobstructed. "
                            "For hydrogen or methane mount high, about 1 ft (0.3 m) below the ceiling (GD-6 manual p. 7)"},
    "display": {"origin": (DISPLAY["x"], DISPLAY["y"], D_TOTAL), "normal": (0.0, 0.0, 1.0), "note": "3-digit LED display behind the dark window"},
    "status_led": {"origin": (LED["x"], LED["y"], D_TOTAL), "normal": (0.0, 0.0, 1.0)},
    "cover_screw": {"origin": (SCREW["x"], SCREW["y"], D_TOTAL), "axis": (0.0, 0.0, 1.0),
                    "note": "one Phillips screw; the cover then pulls straight off along +Z (about 40 mm travel)"},
    "wiring_opening": {"origin": (0.0, 0.0, 0.0), "size": OPENING, "normal": (0.0, 0.0, -1.0),
                       "note": "field wires reach the two plugs through the raised cover's opening from the box"},
}


# ------------------------------------------------------------------ helpers
def _rrect(w: float, h: float, r: float, z: float, cx: float = 0.0, cy: float = 0.0) -> cq.Wire:
    wire = cq.Workplane("XY", origin=(cx, cy, z)).rect(w, h).val()
    return wire.fillet2D(min(r, 0.49 * min(w, h)), wire.Vertices())


def _rr_solid(w, h, r, z0, z1, cx=0.0, cy=0.0) -> cq.Workplane:
    s = cq.Workplane("XY", origin=(cx, cy, z0)).rect(w, h).extrude(z1 - z0)
    return s.edges("|Z").fillet(min(r, 0.49 * min(w, h))) if r > 0 else s


def _loft(w0, h0, r0, z0, w1, h1, r1, z1) -> cq.Workplane:
    return cq.Workplane("XY").add(cq.Solid.makeLoft([_rrect(w0, h0, r0, z0), _rrect(w1, h1, r1, z1)], True))


def _stadium(cx, cy, length, width, z0, z1, vertical=False) -> cq.Workplane:
    wp = cq.Workplane("XY").workplane(offset=z0).center(cx, cy)
    wp = wp.slot2D(length, width, angle=90 if vertical else 0)
    return wp.extrude(z1 - z0)


def _grow(x0, x1, y0, y1, z0, z1):
    return L.box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))


def outline_at(z: float) -> tuple[float, float]:
    """Cover outline (width, height) at height z: linear taper from the back (z = Z_BACK) to the front face."""
    f = (z - Z_BACK) / D_HOUSING
    return W_BACK + (W_FRONT - W_BACK) * f, H + (H_FRONT - H) * f


DRAFT = math.degrees(math.atan((H - H_FRONT) / 2 / D_HOUSING))   # about 3.5 deg per side


def inner_at(z: float) -> tuple[float, float]:
    """Inside of the cover wall at height z (the inner loft runs from Z_BACK - 1 to the front wall's inner face)."""
    wb, hb = outline_at(Z_BACK); wf, hf = outline_at(D_TOTAL)
    f = (z - (Z_BACK - 1.0)) / (D_TOTAL - T_WALL - (Z_BACK - 1.0))
    return (wb - 2 * T_WALL) + (wf - wb) * f, (hb - 2 * T_WALL) + (hf - hb) * f


# ------------------------------------------------------------------ parts
def cover() -> cq.Workplane:
    """Front cover: a drafted, round-cornered shell open at the back, with the vents, the overlay recess,
    the display and LED apertures under the overlay, and the screw boss that lands on the chassis standoff."""
    zb, zf = Z_BACK, D_TOTAL
    wb, hb = outline_at(zb)
    wf, hf = outline_at(zf)
    outer = _loft(wb, hb, R_PLAN, zb, wf, hf, R_PLAN, zf)
    try:
        outer = outer.faces(">Z").edges().fillet(R_FRONT)
    except Exception:  # noqa: BLE001 - keep the sharp edge if OCC refuses the fillet
        pass
    inner = _loft(wb - 2 * T_WALL, hb - 2 * T_WALL, max(R_PLAN - T_WALL, 0.5), zb - 1.0,
                  wf - 2 * T_WALL, hf - 2 * T_WALL, max(R_PLAN - T_WALL, 0.5), zf - T_WALL)
    body = outer.cut(inner)
    zi = zf - T_WALL                               # inner face of the front wall
    # overlay recess (the dark printed overlay sits in it, flush with the face)
    body = body.cut(_rr_solid(WIN["x1"] - WIN["x0"], WIN["y1"] - WIN["y0"], WIN["r"], zf - 0.6, zf + 1,
                              (WIN["x0"] + WIN["x1"]) / 2, (WIN["y0"] + WIN["y1"]) / 2))
    # display and LED apertures behind the overlay
    body = body.cut(_rr_solid(DISPLAY["w"] + 4.0, DISPLAY["h"] + 4.0, 1.0, zi - 1, zf, DISPLAY["x"], DISPLAY["y"]))
    body = body.cut(L.cyl(LED["d"] / 2 + 0.5, zi - 1, zf, LED["x"], LED["y"]))
    # cover screw: counterbore, clearance hole, and the boss down to the chassis standoff
    boss = L.cyl(3.5, STANDOFF_TOP, zi + 0.5, SCREW["x"], SCREW["y"])
    body = body.union(boss)
    body = body.cut(L.cyl(SCREW["cb"] / 2, zf - SCREW["depth"], zf + 1, SCREW["x"], SCREW["y"]))
    body = body.cut(L.cyl(1.9, STANDOFF_TOP - 1, zf, SCREW["x"], SCREW["y"]))
    # sensor vent grille (through)
    for i in range(GRILLE["n"]):
        y = GRILLE["y_top"] - i * GRILLE["pitch"]
        body = body.cut(_stadium(GRILLE["x"], y, GRILLE["l"], GRILLE["w"], zi - 1, zf + 1))
    # side slots: L-shaped notches through the front-side edge (into the front face and back along the wall)
    for sx in (-1, 1):
        for y in SIDE_SLOTS["y"]:
            body = body.cut(_grow(sx * (wf / 2 - SIDE_SLOTS["into_front"]), sx * (wb / 2 + 2), y - SIDE_SLOTS["w"] / 2,
                                  y + SIDE_SLOTS["w"] / 2, zf - SIDE_SLOTS["along"], zf + 1))
    # bottom slots
    for x in BOTTOM_SLOTS["x"]:
        body = body.cut(_grow(x - BOTTOM_SLOTS["w"] / 2, x + BOTTOM_SLOTS["w"] / 2, -(hf / 2 - BOTTOM_SLOTS["into_front"]),
                              -(hb / 2 + 2), zf - BOTTOM_SLOTS["along"], zf + 1))
    return body.clean()


def base() -> cq.Workplane:
    """Housing back (base) inside the cover's open back: keyhole recess and keyhole, center hole, 6-32 bosses for the
    device screws, and the two openings the plug headers pass through."""
    wi, hi = inner_at(Z_BACK + T_BASE)              # the cover's inside narrows toward the front: size at the base's top
    b = _rr_solid(wi - 0.3, hi - 0.3, max(R_PLAN - T_WALL, 0.5), Z_BACK, Z_BACK + T_BASE)
    k = KEYHOLE_RECESS
    b = b.cut(_rr_solid(k["w"], k["h"], 1.0, Z_BACK - 1, Z_BACK + k["depth"], k["x"], k["y"]))
    kh = KEYHOLE
    b = b.cut(L.cyl(kh["d"] / 2, Z_BACK - 1, Z_BACK + T_BASE + 1, kh["x"], kh["y"]))
    b = b.cut(L.box(kh["x"] - kh["slot_w"] / 2, kh["x"] + kh["slot_w"] / 2, kh["y"], kh["y_top"], Z_BACK - 1, Z_BACK + T_BASE + 1))
    b = b.cut(L.cyl(1.5, Z_BACK - 1, Z_BACK + T_BASE + 1, 0.0, 0.3))            # center hole [rear photo]
    for y in (DEV_SCREW_Y, -DEV_SCREW_Y):                                          # 6-32 (thread at major dia.)
        b = b.cut(L.cyl(1.75, Z_BACK - 1, Z_BACK + T_BASE - 0.5, 0.0, y))
    for pl in PLUGS.values():                                                      # header openings
        b = b.cut(L.box(pl["x"][0] - 0.25, pl["x"][1] + 0.25, pl["y"][0] - 0.25, pl["y"][1] + 0.25, Z_BACK - 1, Z_BACK + T_BASE + 1))
    return b.clean()


def window_panel() -> cq.Workplane:
    """Dark printed overlay over the display and LED apertures (graphics printed on it)."""
    w = _rr_solid(WIN["x1"] - WIN["x0"], WIN["y1"] - WIN["y0"], WIN["r"], D_TOTAL - 0.6, D_TOTAL,
                  (WIN["x0"] + WIN["x1"]) / 2, (WIN["y0"] + WIN["y1"]) / 2)
    return w.cut(L.cyl(SCREW["cb"] / 2, D_TOTAL - 1, D_TOTAL + 1, SCREW["x"], SCREW["y"]))


def cover_screw() -> cq.Workplane:
    """Phillips pan-head cover screw, threaded into the hex standoff on the sensor holder."""
    z0 = D_TOTAL - SCREW["depth"]
    z1 = z0 + 2.0                                   # head top sits 0.2 below the face
    head = L.cyl(SCREW["d"] / 2 - 0.3, z0, z1, SCREW["x"], SCREW["y"])
    for a in (0, 90):                               # Phillips recess
        head = head.cut(L.box(-0.45, 0.45, -2.2, 2.2, z1 - 1.2, z1 + 1).rotate((0, 0, 0), (0, 0, 1), a).translate((SCREW["x"], SCREW["y"], 0)))
    shank = L.cyl(1.7, STANDOFF_TOP - 6.0, z0, SCREW["x"], SCREW["y"])
    return head.union(shank)


def plate() -> cq.Workplane:
    """4 in. square one-device raised cover, 5/8 in. raise (galvanized steel)."""
    f = _rr_solid(FLANGE, FLANGE, R_FLANGE, 0.0, T_FLANGE)
    for sx in (-1, 1):                              # corner slots open to the side edges
        for sy in (-1, 1):
            x, y = sx * SLOT_C[0], sy * SLOT_C[1]
            f = f.cut(_stadium(x + sx * 4.0, y, 8.0 + SLOT_W, SLOT_W, -1, T_FLANGE + 1))
    outer = _loft(*COLLAR_BASE, 3.0, 0.0, *COLLAR_TOP, 2.5, Z_BACK)
    inner = _loft(COLLAR_BASE[0] - 2 * T_FLANGE, COLLAR_BASE[1] - 2 * T_FLANGE, 2.0, -1.0,
                  COLLAR_TOP[0] - 2 * T_FLANGE, COLLAR_TOP[1] - 2 * T_FLANGE, 1.5, Z_BACK - T_FLANGE)
    collar = outer.cut(inner).cut(_rr_solid(*OPENING, 2.0, Z_BACK - 2, Z_BACK + 1))
    f = f.cut(_rr_solid(COLLAR_BASE[0] - 2 * T_FLANGE, COLLAR_BASE[1] - 2 * T_FLANGE, 2.0, -1, T_FLANGE + 0.01))
    p = f.union(collar)
    for sy in (1, -1):                              # device ears reaching into the opening, 6-32 tapped
        y = sy * DEV_SCREW_Y
        ear = _grow(-6.0, 6.0, y - sy * 5.0, sy * (OPENING[1] / 2 + 0.6), Z_BACK - T_FLANGE, Z_BACK)
        p = p.union(ear.cut(L.cyl(1.75, Z_BACK - 3, Z_BACK + 1, 0.0, y)))
    return p.clean()


def device_screws() -> cq.Workplane:
    s = None
    for y in (DEV_SCREW_Y, -DEV_SCREW_Y):           # 6-32 pan heads on the box side of the ears
        zh = Z_BACK - T_FLANGE
        one = L.cyl(3.2, zh - 2.2, zh, 0.0, y).union(L.cyl(1.7, zh, Z_BACK + T_BASE - 0.8, 0.0, y))
        one = one.cut(L.box(-0.4, 0.4, y - 2.2, y + 2.2, zh - 2.4, zh - 1.2))
        s = one if s is None else s.union(one)
    return s


def plugs() -> dict[str, cq.Workplane]:
    """Green pluggable terminal blocks (5.08 mm) on headers through the base; screws face the box, wires enter from the side."""
    out = {}
    for name, pl in PLUGS.items():
        x0, x1 = pl["x"]; y0, y1 = pl["y"]
        zt = Z_BACK - pl["h"]
        blk = L.box(x0, x1, y0, y1, zt, Z_BACK).union(L.box(x0 + 1.0, x1 - 1.0, y0 + 0.5, y1 - 0.5, Z_BACK, Z_PCB))
        yc = (y0 + y1) / 2
        for i in range(pl["n"]):
            y = yc + (i - (pl["n"] - 1) / 2) * PITCH_TB
            blk = blk.cut(L.cyl(1.4, zt - 1, zt + 3.0, x0 + 0.35 * (x1 - x0), y))          # screw access
            blk = blk.cut(L.box(x1 - 5.0, x1 + 1, y - 1.6, y + 1.6, zt + 3.5, zt + 7.0))     # wire entry
        out[name] = blk
    return out


def chassis() -> dict[str, cq.Workplane]:
    """Simplified board stack under the cover (layout from the cover-off video; low confidence on heights)."""
    zb = Z_BACK + T_BASE
    z0, z1 = Z_PCB, Z_PCB + PCB["t"]
    c = {}
    pcb = _rr_solid(PCB["w"], PCB["h"], 1.0, z0, z1, 0.0, PCB["cy"])
    for x, y in STANDOFFS:
        pcb = pcb.cut(L.cyl(1.6, z0 - 1, z1 + 1, x, y))
    for pl in PLUGS.values():                      # header pins pass up into the board: keep clear
        pass
    c["pcb"] = pcb
    so = None
    for x, y in STANDOFFS:                         # nylon snap standoffs
        one = L.cyl(2.5, zb, z0, x, y).union(L.cyl(1.55, z0, z1, x, y)).union(L.cyl(3.0, z1, z1 + 1.5, x, y))
        so = one if so is None else so.union(one)
    c["pcb_standoffs"] = so
    for name, (x, y) in BUTTONS.items():
        body = L.box(x - 3, x + 3, y - 3, y + 3, z1, z1 + 3.5)
        c[name] = body.union(L.cyl(1.75, z1 + 3.5, z1 + 7.0, x, y))
    d = DISPLAY
    c["display_module"] = L.box(d["x"] - 11.0, d["x"] + 11.0, d["y"] - 5.5, d["y"] + 5.5, z1, z1 + 7.0)
    zl = D_TOTAL - T_WALL - 1.4                    # LED dome top just under the aperture
    led = L.cyl(2.5, zl - 8.6, zl - 2.5, LED["x"], LED["y"]).union(
        cq.Workplane("XY").sphere(2.5).translate((LED["x"], LED["y"], zl - 2.5)).intersect(L.cyl(2.5, zl - 2.5, zl, LED["x"], LED["y"])))
    led = led.union(L.cyl(2.9, zl - 8.6, zl - 7.6, LED["x"], LED["y"]))
    for dx in (-1.27, 1.27):
        led = led.union(L.box(LED["x"] + dx - 0.25, LED["x"] + dx + 0.25, LED["y"] - 0.25, LED["y"] + 0.25, z1, zl - 8.6))
    c["status_led_part"] = led
    r = RELAY
    c["relay"] = L.box(r["x"][0], r["x"][1], r["y"][0], r["y"][1], z1, z1 + r["h"])
    r = SIGNAL_RELAY
    c["signal_relay"] = L.box(r["x"][0], r["x"][1], r["y"][0], r["y"][1], z1, z1 + r["h"])
    k = CAPACITOR
    c["capacitor"] = L.cyl(k["d"] / 2, z1 + 0.5, z1 + 0.5 + k["h"], k["x"], k["y"])
    k = CONNECTOR
    c["board_connector"] = L.box(k["x"][0], k["x"][1], k["y"][0], k["y"][1], z1, z1 + k["h"])
    k = PAD_STRIP
    c["contact_strip"] = L.box(k["x"][0], k["x"][1], k["y"][0], k["y"][1], z1, z1 + 1.6)
    h = HOLDER
    hold = L.box(h["x"][0], h["x"][1], h["y"][0], h["y"][1], z1, z1 + h["h"])
    hold = hold.cut(L.cyl(SENSOR["cap_d"] / 2 + 0.5, z1 - 1, z1 + h["h"] + 1, SENSOR["x"], SENSOR["y"]))
    c["sensor_holder"] = hold.cut(L.box(-SENSOR["cap_d"] / 2 - 0.5, SENSOR["cap_d"] / 2 + 0.5, h["y"][0] - 1, SENSOR["y"], z1 - 1, z1 + h["h"] + 1))
    zs = z1 + h["h"]
    hexs = cq.Workplane("XY").workplane(offset=zs).center(SCREW["x"], SCREW["y"]).polygon(6, 6.35 / math.cos(math.pi / 6)).extrude(STANDOFF_TOP - zs)
    c["center_standoff"] = hexs.cut(L.cyl(1.75, zs - 1, STANDOFF_TOP + 1, SCREW["x"], SCREW["y"]))
    sz0 = z1 + 2.0                                 # socket height
    sens = L.cyl(SENSOR["d"] / 2, sz0, sz0 + SENSOR["h"], SENSOR["x"], SENSOR["y"])
    c["sensor"] = sens
    capz = sz0 + SENSOR["h"] - 3.0
    cap = L.cyl(SENSOR["cap_d"] / 2, capz, capz + SENSOR["cap_h"], SENSOR["x"], SENSOR["y"]).cut(
        L.cyl(SENSOR["d"] / 2, capz - 1, capz + 3.0, SENSOR["x"], SENSOR["y"])).cut(
        L.cyl(4.0, capz, capz + SENSOR["cap_h"] + 1, SENSOR["x"], SENSOR["y"]))
    c["sensor_cap"] = cap
    c["sensor_socket"] = L.cyl(SENSOR["d"] / 2 - 1.0, z1, sz0, SENSOR["x"], SENSOR["y"])
    return c


def box_4s() -> cq.Workplane:
    """Contractor-supplied 4 in. square box, 2 1/8 in. deep (accessory, not part of the detector): two #8-32 cover
    ears on a diagonal and 1/2-3/4 in. concentric knockouts, two per side [trade-standard 4S box]."""
    s, dpt, t = 4.0 * IN, 2.125 * IN, 1.6
    bx = _rr_solid(s, s, 3.0, -dpt, 0.0).cut(_rr_solid(s - 2 * t, s - 2 * t, 1.5, -dpt + t, 1.0))
    for sx, sy in ((-1, 1), (1, -1)):              # cover ears with tapped holes, under the cover's diagonal slots
        x, y = sx * SLOT_C[0], sy * SLOT_C[1]
        ear = _grow(x - 4.0, sx * (s / 2 - t), y - 4.0, y + 4.0, -6.0, 0.0)
        bx = bx.union(ear.cut(L.cyl(1.8, -7, 1, x, y)))
    kd = 28.2                                       # 3/4 in. trade-size knockout (1.11 in.)
    for ang in (0, 90, 180, 270):
        for u in (-22.0, 22.0):
            ko = cq.Workplane("YZ").workplane(offset=s / 2 - 3).center(u, -dpt / 2).circle(kd / 2).extrude(6)
            bx = bx.cut(ko.rotate((0, 0, 0), (0, 0, 1), ang))
            ring = cq.Workplane("YZ").workplane(offset=s / 2 - t).center(u, -dpt / 2).circle(kd / 2 - 0.3).circle(22.2 / 2).extrude(t)
            bx = bx.union(ring.rotate((0, 0, 0), (0, 0, 1), ang))
    return bx.clean()


def _fit(shape: cq.Shape, w: float, h: float, cx: float, cy: float) -> cq.Shape:
    """Scale a flat shape (non-uniformly) so its bounding box is w x h, centered at (cx, cy)."""
    bb = shape.BoundingBox()
    sh = shape.translate(cq.Vector(-bb.center.x, -bb.center.y, 0))
    m = cq.Matrix([[w / bb.xlen, 0, 0, 0], [0, h / bb.ylen, 0, 0], [0, 0, 1, 0]])
    return sh.transformGeometry(m).translate(cq.Vector(cx, cy, 0))


def _text(s: str, w: float, h: float, cx: float, cy: float, z0: float, thick: float, kind: str = "bold") -> cq.Workplane:
    t = cq.Workplane("XY").text(s, 10.0, thick, kind=kind, halign="center", valign="center", font="DejaVu Sans")
    comp = cq.Compound.makeCompound([v for v in t.vals() if isinstance(v, cq.Shape)])
    return cq.Workplane("XY").add(_fit(comp, w, h, cx, cy).translate(cq.Vector(0, 0, z0)))


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
       "8": "abcdefg", "9": "abcdfg", "-": "g", " ": ""}


def _seven_seg(text: str, cx: float, cy: float, w: float, h: float, z0: float, n_digits: int = 3, slant_deg: float = 6.0):
    """Lit segments of a right-aligned n-digit display in a w x h field (thin solids, slanted like the real display)."""
    cells = []                                     # (char, decimal point after it)
    for ch in text:
        if ch == "." and cells:
            cells[-1] = (cells[-1][0], True)
        else:
            cells.append((ch, False))
    cells = [(" ", False)] * (n_digits - len(cells)) + cells
    pitch = w / n_digits; dw = 0.62 * pitch; t = 0.14 * h; sl = math.tan(math.radians(slant_deg))
    segs = []
    for i, (ch, dp) in enumerate(cells):
        x0 = cx - w / 2 + i * pitch + (pitch - dw) / 2
        y0 = cy - h / 2
        rect = {"a": (x0 + t, x0 + dw - t, y0 + h - t, y0 + h), "g": (x0 + t, x0 + dw - t, y0 + h / 2 - t / 2, y0 + h / 2 + t / 2),
                "d": (x0 + t, x0 + dw - t, y0, y0 + t), "f": (x0, x0 + t, y0 + h / 2 + t / 2, y0 + h - t),
                "b": (x0 + dw - t, x0 + dw, y0 + h / 2 + t / 2, y0 + h - t), "e": (x0, x0 + t, y0 + t, y0 + h / 2 - t / 2),
                "c": (x0 + dw - t, x0 + dw, y0 + t, y0 + h / 2 - t / 2)}
        for sname in SEG.get(ch, ""):
            a, b, c_, d_ = rect[sname]
            pts = [(a + sl * (c_ - cy), c_), (b + sl * (c_ - cy), c_), (b + sl * (d_ - cy), d_), (a + sl * (d_ - cy), d_)]
            segs.append(cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(0.05))
        if dp:
            xd = x0 + dw + 0.12 * pitch
            segs.append(L.box(xd, xd + t, y0, y0 + t, z0, z0 + 0.05))
    out = None
    for sg in segs:
        out = sg if out is None else out.union(sg)
    return out


def graphics(variant: str = "GD-6") -> dict[str, cq.Workplane]:
    """Printed graphics on the overlay (thin solids, 0.05 mm proud), the lit display and the embossed DO NOT PAINT,
    each fitted to the box measured on the kbd-scaled orthophoto."""
    v = VARIANTS[variant]; z = D_TOTAL; g = {}
    t = TEXT
    g["text_model"] = _text(v["model"], *t["model"], z, 0.05, "bold")
    g["text_gas_detector"] = _text("GAS DETECTOR", *t["gas_detector"], z, 0.05, "regular")
    g["text_logo"] = _text("MACURCO", *t["logo"], z, 0.05, "bold")
    w, h, cx, cy = t["power"]
    r = w / 2
    yc = cy + h / 2 - h + r                           # ring center: the bar rises above the ring
    pw = (cq.Workplane("XY").workplane(offset=z).center(cx, yc).circle(r).circle(r - 0.6).extrude(0.05)
          .cut(L.box(cx - 0.9, cx + 0.9, yc, yc + r + 1, z - 1, z + 1))
          .union(L.box(cx - 0.3, cx + 0.3, yc - 0.2, cy + h / 2, z, z + 0.05)))
    g["power_symbol"] = pw
    g["status_led"] = L.cyl(LED["d"] / 2, z, z + 0.05, LED["x"], LED["y"])
    g["display_digits"] = _seven_seg(v["digits"], DISPLAY["x"], DISPLAY["y"], DISPLAY["w"], DISPLAY["h"], z)
    d = TEXT_DNP
    dnp = _text(d["text"], d["w"], 3.0, d["x"], d["y"] + 0.2, z, d["emboss"], "regular")
    for i in range(GRILLE["n"]):                    # keep the lettering off the top vent slot
        dnp = dnp.cut(_stadium(GRILLE["x"], GRILLE["y_top"] - i * GRILLE["pitch"], GRILLE["l"] + 0.6, GRILLE["w"] + 0.6, z - 1, z + 1))
    g["text_do_not_paint"] = dnp
    if v.get("side_print"):
        g["side_print"] = side_print()
    return g


def _on_left_wall(wp: cq.Workplane, y: float, z: float, lift: float = 0.005) -> list:
    """Move a flat solid built on XY (reading along +X, letters up +Y, thickness +Z) onto the left side wall of the
    drafted cover, centered at (y, z): +X goes to -Y, +Y up the wall toward the front, +Z out of the wall."""
    t = (W_BACK - W_FRONT) / 2 / D_HOUSING
    s = math.sqrt(1 + t * t)
    n, xd, yd = (-1 / s, 0.0, t / s), (0.0, -1.0, 0.0), (t / s, 0.0, 1 / s)
    o = (-outline_at(z)[0] / 2 + n[0] * lift, y, z + n[2] * lift)
    pln = cq.Plane(origin=o, xDir=xd, normal=n)          # its yDir, normal x xDir, is yd: up the wall
    return [v.transformShape(pln.rG) for v in wp.vals() if isinstance(v, cq.Shape)]


def side_print() -> cq.Workplane:
    """The GD-6's printed rating text, CE mark and ETL mark on the left side wall (thin solids, 0.05 mm proud)."""
    shapes = []
    for text, kind, y, z, w, h in SIDE_PRINT:
        shapes += _on_left_wall(_text(text, w, h, 0.0, 0.0, 0.0, 0.05, kind), y, z)
    e = SIDE_PRINT_ETL
    ring = cq.Workplane("XY").circle(e["d"] / 2).circle(e["d"] / 2 - e["line"]).extrude(0.05)
    shapes += _on_left_wall(ring, e["y"], e["z"])
    shapes += _on_left_wall(_text("ETL", 0.62 * e["d"], 0.36 * e["d"], 0.0, 0.0, 0.0, 0.05, "bold"), e["y"], e["z"])
    return cq.Workplane("XY").add(cq.Compound.makeCompound(shapes))


PART_STYLE = {   # name: (color, confidence)
    "cover": ("#4a4c4e", "high: envelope, slots, grille, overlay recess (measured); wall thickness and boss estimated"),
    "base": ("#3a3c3e", "medium: keyhole recess, keyhole and plug openings from the rear photo; thickness estimated"),
    "window_panel": ("#161718", "high: outline (kbd orthophoto)"),
    "cover_screw": ("#2b2b2b", "high: position; medium: head size; low: length"),
    "plate": ("#b8bec4", "high: flange, raise, opening; medium: corner slots; low: collar draft"),
    "device_screws": ("#9aa0a6", "high: spacing (wiring-device standard); low: head size"),
    "plug_4way": ("#2fbf71", "medium: footprint and pitch; low: height"),
    "plug_5way": ("#2fbf71", "medium: footprint and pitch; low: height"),
    "pcb": ("#eef0ea", "medium: outline (video); low: height"),
    "pcb_standoffs": ("#f4f4f0", "low"),
    "button_menu_next": ("#2f7fd6", "medium: position (video, +/-3 mm); low: height"),
    "button_enter_test": ("#2f7fd6", "medium: position (video, +/-3 mm); low: height"),
    "display_module": ("#c9c9c9", "high: position (front); medium: body size"),
    "status_led_part": ("#7ddc7a", "high: position (front); low: lead length"),
    "relay": ("#202020", "medium: size (maker's RT1 size); position +/-3 mm"),
    "signal_relay": ("#e9dfc4", "low"),
    "capacitor": ("#303438", "low"),
    "board_connector": ("#202020", "low"),
    "contact_strip": ("#1f8a4c", "low"),
    "sensor_holder": ("#1b1b1b", "medium: outline (video); low: height"),
    "center_standoff": ("#c0c4c8", "medium"),
    "sensor": ("#8a8f96", "medium: position (video, +/-3 mm); low: GD-6 sensor type and size"),
    "sensor_cap": ("#1b1b1b", "low"),
    "sensor_socket": ("#1f8a4c", "low"),
    "box_4s": ("#c7ccd1", "trade standard (accessory, contractor-supplied)"),
    "text_model": ("#f2f2f2", "high: box; medium: font"), "text_gas_detector": ("#f2f2f2", "high: box; medium: font"),
    "text_logo": ("#f2f2f2", "medium: box; low: wordmark shape"), "power_symbol": ("#f2f2f2", "high"),
    "status_led": ("#58d468", "high"), "display_digits": ("#ff2a2a", "high: digit field (OX-6 photo); reading illustrative"),
    "text_do_not_paint": ("#55585b", "high: position; medium: font"),
    "side_print": ("#d6c9a0", "high: line positions and sizes (side photo, fitted camera, +/-0.4); medium: font"),
}


def parts(variant: str = "GD-6", with_graphics: bool = True, with_chassis: bool = True, with_box: bool = False) -> dict[str, cq.Workplane]:
    p = {"cover": cover(), "base": base(), "window_panel": window_panel(), "cover_screw": cover_screw(),
         "plate": plate(), "device_screws": device_screws()}
    p.update(plugs())
    if with_chassis:
        p.update(chassis())
    if with_graphics:
        p.update(graphics(variant))
    if with_box:
        p["box_4s"] = box_4s()
    return p


def drawing(variant: str = "GD-6") -> cq.Workplane:
    ps = parts(variant, with_graphics=False, with_chassis=True)
    solids = [s for wp in ps.values() for v in wp.vals() if isinstance(v, cq.Shape) for s in v.Solids()]
    return cq.Workplane("XY").add(cq.Compound.makeCompound(solids))


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
