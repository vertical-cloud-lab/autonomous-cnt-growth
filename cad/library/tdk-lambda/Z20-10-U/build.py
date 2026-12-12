"""TDK-Lambda Z20-10-U (Z+ series, 200 W, standard 70 mm body): programmable bench DC supply, 0-20 V, 0-10 A,
USB + RS-232/RS-485 + analog programming, North America AC cord ("-U"), no options (DigiKey 285-2199-ND,
BOM G84). Stage (button) heater supply.

Frame (part.yaml `frame`): X across the width (+X to the right when facing the front panel), Y front to back
(front panel face at y = 0, rear panel face at y = 350), Z up from the bottoms of the rubber feet (z = 0).

Reconstruction from TDK-Lambda's Z+ outline drawing (user manual IA710-04-01F, section 2.6, Z200W/400W/600W/800W,
70 mm body; the same drawing is on page 3 of the 2022 Z+ Low Voltage datasheet), read from the PDF's vector
paths at the drawing's own scale (0.7206 pt/mm, from its toleranced dimensions): every toleranced dimension is
used at its nominal value; the front-panel layout, rear connectors, vents and feet are read off the same views
to about +/-0.3 mm and cross-checked on TDK-Lambda UK's own videos (straight-on front and rear frames and a
3/4 view; recon/). The busbars, screws and the rear keep-out are where the drawing puts them.

    build(source="auto") -> (cq.Workplane, source used); drawing() -> cq.Workplane; DATUMS
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402
from libcad import box  # noqa: E402

# ---------------------------------------------------------------- toleranced dimensions (outline drawing)
W, H_BODY, D = 70.0, 83.0, 350.0     # 70.0 +/-0.5 wide, 83.0 +/-0.5 body, 350.0 +/-1.0 front panel to rear panel
H_TOTAL = 89.5                       # 89.5 +/-1.0 over the rubber legs
FOOT_H = H_TOTAL - H_BODY            # 6.5
KNOB_PROUD = 11.3                    # knobs in front of the front panel: 11.3 on TDK-Lambda's STEP (issue 48), within the
                                     # datasheet's 12.0 +/-1.0
FRONT_FRAME = 20.0                   # (20.0): plastic front frame depth before the metal case (drawn 19.5)
REAR_PROUD = 26.0                    # 26.0 +/-1.0: busbars behind the rear panel
FOOT_X0, FOOT_PITCH_X = 11.5, 47.0   # 11.5 from the left edge (front view) and 47.0 +/-1.0 apart
FOOT_Y_REAR = D - 70.0               # 70.0 +/-1.0 from the rear panel
FOOT_PITCH_Y = 245.0                 # 245.0 +/-1.0
HOLE_Y_REAR = D - 48.0               # mounting holes M4 "A": 48.0 from the rear panel ...
HOLE_PITCH_Y = 254.0                 # ... 254.0 +/-0.5 to the front pair
HOLE_PITCH_X = 48.0                  # front pair 48.0 +/-0.5 apart; rear hole 35.0 +/-0.5 from the side (center)
HOLE_MAX_ENGAGE = 6.0                # note 1: mounting screws must not protrude more than 6.0 mm into the supply
BUSBAR_SCREW_Y = D + 16.0            # 16.0 +/-1.0: busbar screw axis behind the rear panel
BUSBAR_X = (35.0 - 29.0, 35.0 - 29.0 - 24.0)   # (+) 29.0 +/-1.0 from the +X side, (-) 24.0 +/-1.0 further
REAR_KEEPOUT = 55.0                  # 55.0 +/-0.5 outline at the busbars in the bottom view (see part.yaml)

# ---------------------------------------------------------------- read from the views (+/-0.3 mm unless noted)
Z0 = FOOT_H                          # body bottom
R_CASE = 1.5                         # case and front-frame corner radius (front view)
FRAME_BOTTOM = 1.0                   # front frame sits 1.0 above the case bottom (side view)
FOOT_D = 12.9                        # rubber leg diameter (front and rear views)
# front face, u from the left edge facing the front, v up from the body bottom
LENS = (0.9, 47.0, 39.2, 79.9, 52.0)            # display lens: u0, u1 (start of the arc), v0, v1, arc apex u
V_WIN = (5.4, 42.5, 62.4, 75.4)                 # voltage display window
I_WIN = (5.4, 42.5, 43.5, 56.6)                 # current display window
LEDS = ((46.0, 69.4), (46.0, 50.1))             # CV and CC indicators, 2.4 mm
KNOBS = ((58.1, 71.4), (58.1, 49.7))            # VOLTAGE, CURRENT encoders
KNOB_D, KNOB_COLLAR_D, KNOB_COLLAR = 10.4, 9.0, 2.6
BUTTONS_U = (7.0, 17.5, 28.0, 38.5, 49.0)       # MENU, PROT, FINE, PREV, REM (10.5 pitch), 5.7 mm
BUTTON_V, BUTTON_D, BUTTON_PROUD = 35.1, 5.7, 1.5
OUTPUT_BTN = (60.4, 35.1, 7.1, 2.1)             # OUTPUT: u, v, diameter, proud (side view)
SWITCH_BEZEL = (4.7, 26.4, 4.1, 20.1)
SWITCH_ROCKER = (7.6, 23.8, 6.1, 18.0)
VENTS = ((2.4, 67.5, 22.2, 26.6), (28.5, 67.4, 14.3, 17.9), (28.5, 67.7, 6.3, 9.9))   # dark slots, measured on the
                                                                                  # rectified front frame (recon/)
# rear face, u from the left edge facing the rear (model X = 35 - u), v up from the body bottom
J1 = (7.4, 14.0, 63.0, 78.6, 2, 6)               # Samtec IPL1-106 (2 x 6, 2.54 pitch): u0, u1, v0, v1, cols, rows
J2 = (7.2, 14.0, 55.7, 61.1, 2, 2)               # sense plug IA710-81-06
J3 = (7.2, 14.0, 42.9, 53.6, 2, 4)               # Samtec IPL1-104 (2 x 4)
# J4: two RJ-45 jacks on their sides, latch notches facing outward, contacts along the inner sides (drawing vectors,
# confirmed on the rectified rear photo)
J4_HOUSING = (6.3, 32.2, 23.8, 40.7)
J4_OPEN = ((10.0, 18.3, 7.15), (20.6, 28.9, 31.9))  # opening u0, u1 and the latch notch's outer edge
J4_V, J4_NOTCH_V = (26.2, 38.7), (29.0, 35.7)
RJ_CONTACTS = (28.7, 1.0, 8)                        # first finger v, pitch, count
# J5: USB-B receptacle turned 90 degrees, chamfered corners to the right (facing the rear), tongue upright
USB_HOUSING = (6.3, 18.3, 9.8, 22.8)
USB_SHELL = (8.2, 17.0, 11.7, 21.1, 1.6)            # u0, u1, v0, v1, corner chamfer
USB_TONGUE = (11.0, 14.2, 13.4, 19.4)
LAN_BLANK = (20.2, 37.6, 8.2, 22.9)             # J6 LAN opening, blanked on models without the LAN option
IEC = (39.9, 63.6, 9.1, 40.0, (43.4, 59.9, 12.3, 36.4))   # IEC 60320 C16 inlet frame and socket
GND_SCREWS = ((36.2, 38.2, 7.0), (36.0, 29.3, 6.6))       # SEMS M4 heads: u, v, diameter
BUSBAR_WIN = ((20.8, 37.2), (44.7, 61.1), 65.7, 71.6)
SLOT_COLS = ((20.1, 35.4), (36.5, 52.0), (52.9, 68.1))
SLOT_ROWS = ((73.9, 77.5), (60.7, 63.9), (56.1, 59.5), (51.6, 55.0), (47.1, 50.5), (42.5, 46.1))
REAR_PROUD_CONN = 1.4                           # connector faces behind the rear panel (side view)
BUSBAR = (2.5, 10.0, 67.4)                      # thickness, width, bottom v: the maker's STEP (cached privately, PR 40
                                                #   integration pass); the side and bottom views gave 2.6, 10.8, 66.5
BUSBAR_SCREW = (12.0, 4.2, 10.0, 5.2, 6.0)      # M6 pan head dia, head h, nut AF, nut h, thread dia
INSULATOR_PROUD = 2.0                           # busbar window insulators (+ red, - dark gray) stand 2.0 +/-1.0
                                                # proud; outline = the drawn window (V1 1:42, V2 0:55)


def _f(u, v):
    """Front-face (u, v) -> model (X, Z)."""
    return u - W / 2, v + Z0


def _r(u, v):
    """Rear-face (u, v) -> model (X, Z)."""
    return W / 2 - u, v + Z0


def _xz_box(x0, x1, z0, z1, y0, y1):
    return box(min(x0, x1), max(x0, x1), y0, y1, z0, z1)


def _front_rect(u0, u1, v0, v1, y0, y1):
    (xa, za), (xb, zb) = _f(u0, v0), _f(u1, v1)
    return _xz_box(xa, xb, za, zb, y0, y1)


def _rear_rect(u0, u1, v0, v1, y0, y1):
    (xa, za), (xb, zb) = _r(u0, v0), _r(u1, v1)
    return _xz_box(xa, xb, za, zb, y0, y1)


def _rear_poly(pts, y0, y1):
    """Prism from a rear-face (u, v) polygon, between y0 and y1."""
    return cq.Workplane("XZ").polyline([_r(u, v) for u, v in pts]).close().extrude(-(y1 - y0)).translate((0, y0, 0))


def _ycyl(r, x, z, y0, y1):
    return cq.Workplane("XZ").circle(r).extrude(-(y1 - y0)).translate((x, y0, z))


def _stadium(u0, u1, v0, v1, y0, y1, rear=True):
    h = v1 - v0
    r = h / 2
    s = (cq.Workplane("XZ").slot2D(u1 - u0, h).extrude(-(y1 - y0)))
    uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
    x, z = _r(uc, vc) if rear else _f(uc, vc)
    return s.translate((x, y0, z)) if r > 0 else s


def case():
    """Metal case (from the front frame to the rear panel) with the bottom M4 holes."""
    c = (box(-W / 2, W / 2, FRONT_FRAME, D, Z0, Z0 + H_BODY).edges("|Y").fillet(R_CASE))
    for x, y in ((-HOLE_PITCH_X / 2, HOLE_Y_REAR - HOLE_PITCH_Y), (HOLE_PITCH_X / 2, HOLE_Y_REAR - HOLE_PITCH_Y),
                 (0.0, HOLE_Y_REAR)):
        c = c.cut(libcad.cyl(2.0, Z0 - 0.1, Z0 + HOLE_MAX_ENGAGE, x, y))
    return c


def front():
    """Plastic front frame with the lens, displays, knobs, buttons, power switch and vents."""
    fr = (box(-W / 2, W / 2, 0.0, FRONT_FRAME, Z0 + FRAME_BOTTOM, Z0 + H_BODY).edges("|Y").fillet(R_CASE)
          .faces("<Y").edges().fillet(0.6))
    # vents: dark slots 4 deep
    for u0, u1, v0, v1 in VENTS:
        fr = fr.cut(_front_rect(u0, u1, v0, v1, -0.1, 4.0))
    # power switch bezel recess and rocker
    fr = fr.cut(_front_rect(*SWITCH_BEZEL, -0.1, 0.4))
    parts = [fr]
    u0, u1, v0, v1 = SWITCH_ROCKER
    rocker = _front_rect(u0, u1, v0, v1, -0.6, 0.4)
    um = (u0 + u1) / 2
    xm, _ = _f(um, 0)
    tilt = (cq.Workplane("XY").polyline([(_f(u0, 0)[0], -0.6), (xm, -2.0), (_f(u1, 0)[0], -0.6), (_f(u1, 0)[0], 0.4),
                                         (_f(u0, 0)[0], 0.4)]).close().extrude(v1 - v0).translate((0, 0, _f(0, v0)[1])))
    parts.append(rocker.union(tilt))
    # display lens (raised 0.4) with an arc on its right edge, display windows and LEDs
    lu0, lu1, lv0, lv1, apex = LENS
    (xa, za), (xb, zb) = _f(lu0, lv0), _f(lu1, lv1)
    xc = _f(apex, 0)[0]
    lens = (cq.Workplane("XZ").moveTo(xa, za).lineTo(xb, za).threePointArc((xc, (za + zb) / 2), (xb, zb))
            .lineTo(xa, zb).close().extrude(0.4))     # XZ normal is -Y: extrude 0.4 toward the operator
    for u0, u1, v0, v1 in (V_WIN, I_WIN):
        lens = lens.cut(_front_rect(u0, u1, v0, v1, -0.5, -0.1))
    parts.append(lens)
    for u, v in LEDS:
        x, z = _f(u, v)
        parts.append(_ycyl(1.2, x, z, -0.6, 0.0))
    # encoders: collar and knurled knob (24 flutes)
    for u, v in KNOBS:
        x, z = _f(u, v)
        collar = _ycyl(KNOB_COLLAR_D / 2, x, z, -KNOB_COLLAR, 0.0)
        knob = _ycyl(KNOB_D / 2, x, z, -KNOB_PROUD, -KNOB_COLLAR).faces("<Y").edges().fillet(1.0)
        for k in range(24):
            a = 2 * math.pi * k / 24
            knob = knob.cut(_ycyl(0.35, x + (KNOB_D / 2 + 0.1) * math.cos(a), z + (KNOB_D / 2 + 0.1) * math.sin(a),
                                  -KNOB_PROUD + 1.2, -KNOB_COLLAR))
        parts.append(collar.union(knob))
    # buttons
    for u in BUTTONS_U:
        x, z = _f(u, BUTTON_V)
        parts.append(_ycyl(BUTTON_D / 2, x, z, -BUTTON_PROUD, 0.0).faces("<Y").edges().fillet(0.8))
    u, v, d, p = OUTPUT_BTN
    x, z = _f(u, v)
    parts.append(_ycyl(d / 2, x, z, -p, 0.0).faces("<Y").edges().fillet(1.2))
    return parts


def rear():
    """Rear panel connectors, inlet, ground screws, exhaust slots and busbars."""
    y0 = D
    parts = []
    # exhaust slots and busbar windows cut into a thin rear plate so they read as openings
    plate = box(-W / 2 + 1.5, W / 2 - 1.5, y0 - 1.0, y0, Z0 + 2.1, Z0 + 81.6)
    for c0, c1 in SLOT_COLS:
        for v0, v1 in SLOT_ROWS:
            plate = plate.cut(_stadium(c0, c1, v0, v1, y0 - 1.1, y0 + 0.1))
    (b0, b1), (b2, b3), bv0, bv1 = BUSBAR_WIN
    plate = plate.cut(_rear_rect(b0, b1, bv0, bv1, y0 - 1.1, y0 + 0.1)).cut(_rear_rect(b2, b3, bv0, bv1, y0 - 1.1, y0 + 0.1))
    parts.append(plate)
    p = REAR_PROUD_CONN
    # Samtec headers J1 to J3 with pin cavities on a 2.54 pitch
    for u0, u1, v0, v1, nc, nr in (J1, J2, J3):
        hdr = _rear_rect(u0, u1, v0, v1, y0, y0 + p)
        uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
        for i in range(nc):
            for j in range(nr):
                pu, pv = uc + (i - (nc - 1) / 2) * 2.54, vc + (j - (nr - 1) / 2) * 2.54
                hdr = hdr.cut(_rear_rect(pu - 0.8, pu + 0.8, pv - 0.8, pv + 0.8, y0 + 0.4, y0 + p + 0.1))
        parts.append(hdr)
    # RJ-45 pair (J4), USB-B (J5), blank LAN plate (J6)
    rj = _rear_rect(*J4_HOUSING, y0, y0 + p)
    v0, dv, n = RJ_CONTACTS
    for u0, u1, un in J4_OPEN:
        rj = rj.cut(_rear_rect(u0, u1, *J4_V, y0 - 12.0, y0 + p + 0.1))
        nu0, nu1 = (un, u0) if un < u0 else (u1, un)
        rj = rj.cut(_rear_rect(nu0, nu1, *J4_NOTCH_V, y0 - 12.0, y0 + p + 0.1))
        cu0, cu1 = (u1 - 2.3, u1 - 0.7) if un < u0 else (u0 + 0.7, u0 + 2.3)   # contacts opposite the latch
        for k in range(n):
            rj = rj.union(_rear_rect(cu0, cu1, v0 + k * dv, v0 + k * dv + 0.45, y0 - 6.0, y0 - 3.0))
    parts.append(rj)
    u0, u1, v0, v1, c = USB_SHELL
    shell = _rear_poly([(u0, v0), (u1 - c, v0), (u1, v0 + c), (u1, v1 - c), (u1 - c, v1), (u0, v1)], y0 - 10.0, y0 + p + 0.1)
    usb = _rear_rect(*USB_HOUSING, y0, y0 + p).cut(shell)
    parts.append(usb.union(_rear_rect(*USB_TONGUE, y0 - 8.0, y0 + p - 1.0)))
    parts.append(_rear_rect(*LAN_BLANK, y0, y0 + 0.8))
    # IEC 60320 C16 inlet: frame, socket recess with the hot-condition notch, three pins
    u0, u1, v0, v1, (s0, s1, t0, t1) = IEC
    iec = _rear_rect(u0, u1, v0, v1, y0, y0 + 2.5).edges("|Y").fillet(1.5)
    sock = _rear_rect(s0, s1, t0, t1, y0 - 8.0, y0 + 2.6).edges("|Y").fillet(2.0)
    iec = iec.cut(sock)
    iec = iec.union(_rear_rect(s0 + 13.2, s1 + 0.2, (t0 + t1) / 2 - 2.6, (t0 + t1) / 2 + 2.6, y0 - 8.0, y0 + 2.5)
                    .cut(_rear_rect(s0 + 13.2, s1 + 0.3, (t0 + t1) / 2 - 1.3, (t0 + t1) / 2 + 1.3, y0 - 8.1, y0 + 2.6)))
    su, sv = (s0 + s1) / 2, (t0 + t1) / 2
    for du, dv in ((-4.7, 0.0), (1.2, 7.0), (1.2, -7.0)):     # earth pin to the left facing the rear, as drawn
        iec = iec.union(_rear_rect(su + du - 2.0, su + du + 2.0, sv + dv - 1.0, sv + dv + 1.0, y0 - 8.0, y0 - 2.0))
    parts.append(iec)
    for u, v, d in GND_SCREWS:
        x, z = _r(u, v)
        parts.append(_ycyl(d / 2, x, z, y0, y0 + 2.8).faces(">Y").edges().fillet(1.0))
    # busbars (+ at x = +6.0, - at x = -18.0), M6 screws, washers and nuts
    t, wb, bv = BUSBAR
    zb0 = Z0 + bv
    hd, hh, af, nh, td = BUSBAR_SCREW
    for xb in BUSBAR_X:
        bar = (box(xb - wb / 2, xb + wb / 2, y0 - 2.0, y0 + REAR_PROUD - wb / 2, zb0, zb0 + t)
               .union(libcad.cyl(wb / 2, zb0, zb0 + t, xb, y0 + REAR_PROUD - wb / 2)))
        bar = bar.cut(libcad.cyl(3.25, zb0 - 0.1, zb0 + t + 0.1, xb, BUSBAR_SCREW_Y))
        screw = (libcad.cyl(hd / 2, zb0 + t + 0.8, zb0 + t + 0.8 + hh, xb, BUSBAR_SCREW_Y).faces(">Z").edges().fillet(1.5)
                 .union(libcad.cyl(6.0, zb0 + t, zb0 + t + 0.8, xb, BUSBAR_SCREW_Y))
                 .union(libcad.cyl(td / 2, zb0 - 9.6, zb0 + t, xb, BUSBAR_SCREW_Y)))
        nut = (cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6)).extrude(nh)
               .translate((xb, BUSBAR_SCREW_Y, zb0 - 0.8 - nh)).union(libcad.cyl(5.5, zb0 - 0.8, zb0, xb, BUSBAR_SCREW_Y)))
        parts += [bar, screw, nut]
    # busbar insulators: colored blocks filling the windows, the busbar leaving through a slot in each. Their face
    # matches the drawn window to 0.5 mm in the straight-on rear frame; the oblique frame shows them about 2 mm proud
    (wa, wb_), (wc, wd), wv0, wv1 = BUSBAR_WIN
    for (u0, u1), xb in zip(((wa, wb_), (wc, wd)), BUSBAR_X):
        ins = _rear_rect(u0, u1, wv0, wv1, y0 - 1.0, y0 + INSULATOR_PROUD)
        ins = ins.cut(box(xb - wb / 2 - 0.1, xb + wb / 2 + 0.1, y0 - 1.1, y0 + INSULATOR_PROUD + 0.1, zb0 - 0.1, zb0 + t + 0.1))
        parts.append(ins)
    return parts


def feet():
    out = []
    for y in (FOOT_Y_REAR - FOOT_PITCH_Y, FOOT_Y_REAR):
        for u in (FOOT_X0, FOOT_X0 + FOOT_PITCH_X):
            x = u - W / 2
            out.append(libcad.cyl(FOOT_D / 2, 0.0, Z0, x, y).faces("<Z").edges().fillet(1.5))
    return out


def drawing() -> cq.Workplane:
    parts = [case()] + front() + rear() + feet()
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([p.val() for p in parts])])


DATUMS = {
    "front_panel": {"origin": (0.0, 0.0, Z0 + H_BODY / 2), "normal": (0.0, -1.0, 0.0),
                    "note": "displays, encoders (11.3 proud), keys and the power switch; keep 15 mm in front for hands"},
    "feet": {"origin": (0.0, D / 2, 0.0), "normal": (0.0, 0.0, -1.0),
             "points": [(u - W / 2, y, 0.0) for y in (FOOT_Y_REAR - FOOT_PITCH_Y, FOOT_Y_REAR) for u in (FOOT_X0, FOOT_X0 + FOOT_PITCH_X)],
             "note": "rubber legs, 13 mm, removable; remove them to screw the supply down"},
    "mount_holes_m4": {"points": [(-HOLE_PITCH_X / 2, HOLE_Y_REAR - HOLE_PITCH_Y, Z0), (HOLE_PITCH_X / 2, HOLE_Y_REAR - HOLE_PITCH_Y, Z0),
                                  (0.0, HOLE_Y_REAR, Z0)], "thread": "M4", "axis": (0.0, 0.0, 1.0),
                       "max_engagement": HOLE_MAX_ENGAGE, "note": "case bottom face; screws may enter at most 6.0 mm"},
    "rear_panel": {"origin": (0.0, D, Z0 + H_BODY / 2), "normal": (0.0, 1.0, 0.0),
                   "keepout_mm": REAR_KEEPOUT, "note": "busbars to 26.0 behind; 55.0 outline at the busbars in the bottom view; cables need more"},
    "busbar_plus": {"origin": (BUSBAR_X[0], BUSBAR_SCREW_Y, Z0 + BUSBAR[2] + BUSBAR[0]), "normal": (0.0, 0.0, 1.0), "screw": "M6"},
    "busbar_minus": {"origin": (BUSBAR_X[1], BUSBAR_SCREW_Y, Z0 + BUSBAR[2] + BUSBAR[0]), "normal": (0.0, 0.0, 1.0), "screw": "M6"},
    "ac_inlet": {"origin": (*_r((IEC[0] + IEC[1]) / 2, (IEC[2] + IEC[3]) / 2)[:1], D, _r(0, (IEC[2] + IEC[3]) / 2)[1]),
                 "normal": (0.0, 1.0, 0.0), "type": "IEC 60320 C16 (takes a C15 cord set)"},
    "comm_rj45_usb": {"origin": (_r(19.3, 0)[0], D, _r(0, 31.8)[1]), "normal": (0.0, 1.0, 0.0),
                      "note": "J4 RS-232/RS-485 IN/OUT (RJ-45), J5 USB-B below at x = +22.4"},
    "analog_j1": {"origin": (_r(10.7, 0)[0], D, _r(0, 70.8)[1]), "normal": (0.0, 1.0, 0.0),
                  "note": "J1 Samtec IPL1-106 (mates IPD1-06-D-K); J2 sense below, J3 signals below that"},
}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3;"
          f" x {bb.xmin:.1f}..{bb.xmax:.1f}, y {bb.ymin:.1f}..{bb.ymax:.1f}, z {bb.zmin:.1f}..{bb.zmax:.1f}")
