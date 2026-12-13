"""Alicat MC series mass flow controller, mid-range body (100 SCCM to 20 SLPM full scale), with display,
1/8 in. NPT female process ports and a DB-9 male connector (model codes MC-<range>-D-DB9M).

No vendor CAD: Alicat's CAD page returned 404 on 2026-12-10 and no STEP is published for the MC. This is a
reconstruction; RECONSTRUCTION.md in this folder gives the method and the evidence, and each part.yaml the
per-feature provenance, fitted values with uncertainty, and the camera fits.

Sources (read 2026-12-10):
- Alicat DOC-SPECS-MC-MID rev 6 (July 2025), https://documents.alicat.com/specifications/DOC-SPECS-MC-MID.pdf.
  Its table gives W 91.1, D 26.7, H 103.3, A 8.9, B 13.3, the mounting holes (C, E, F, G) and the 1/8 NPT
  ports: these are matched exactly. Page 2's drawing is vector artwork (1808 paths, every circle round), so
  its five views read at 1 pt = 1 mm to about 0.05 mm; the horizontal views are scaled to W and D (SX, SY).
- The drawing's height is 100.39 mm against the table's 103.3. Three calibrated product photos (camera fits
  with focal length, pose and principal point free; IoU 0.993 to 0.995) put the top of the lower flow-body
  tier at 17.55 to 17.59 mm, not the drawn 14.69, with the port at its mid-height. So the lower tier is
  2.913 mm taller than drawn and every feature above it is raised by DZ = 2.913, which gives H = 103.3
  exactly. The port height A = 8.9 is drawn correctly.
- The drawing shows the mini-DIN option. Four DB-9 units in Alicat's photos (S6, S8) put the DB-9's center at
  x = 70.6 to 72.2 mm, 71.8 on the three best-posed (validation/db9_check.py); S5's 66.4 is a pasted-in
  connector (its alpha channel has a separate block there).
- Standards: ASME B1.20.1 (1/8-27 NPT taper), ASME B1.1 (8-32 UNC), D-subminiature shell size E (DB-9).
Frame (the datasheet's front view): x along the flow, 0 at the inlet end face (left, valve side), 91.1 at
the outlet end; y from the front (display) face 0 to the back 26.7; z from the bottom 0 to the top 103.3.
Beyond that published envelope: the six keys stand 0.25 proud of the front face, the side plug 1.6 past the
outlet end, and the DB-9 5.1 above the top. Units: mm.
"""
from __future__ import annotations

import math

import cadquery as cq

# ------------------------------------------------------------------ published (DOC-SPECS-MC-MID table), exact
W, D, H = 91.1, 26.7, 103.3
PORT_Z, PORT_Y = 8.9, 13.35                   # A; B 13.3 in the table, centered in D
HOLES = [(W - 3.8, 3.2), (W - 56.5, 23.5)]    # (F, C) and (G, E): 8-32 UNC x 0.350 in. deep, bottom face
HOLE_DEPTH = 8.89
HOLE_MINOR, HOLE_MAJOR = 3.40, 4.20           # 8-32 tap drill (drawing: 3.25 minor, 4.20 major circles)

# ------------------------------------------------------------------ drawing scale and the height correction
SX = 91.1 / 91.253          # front view: drawn W 91.253 pt -> table 91.1
SY = 26.7 / 26.658          # side views: drawn D 26.658 pt -> table 26.7
DZ = H - 100.387            # 2.913: drawn housing top 100.387 -> table H (photo fits: lower tier 2.9 taller)


def zf(z_drawn: float) -> float:
    """A front-view height drawn above the lower flow-body tier -> model z."""
    return z_drawn + DZ


# ------------------------------------------------------------------ flow body (stainless), three blocks
X_B1 = 14.334 * SX          # 14.31: inlet end block | valve block (front-view segment line)
X_H = 30.889 * SX           # 30.84: valve block | main block, and the housing's inlet-side face
Z_BLK = zf(14.685)          # 17.60: top of the inlet and valve blocks (photo fits 17.55 +- 0.11, 17.58 +- 0.08)
Z_SEAM = zf(14.747)         # 17.66: seam on the main block between the lower tier and the band above it
Z_HB = zf(24.244)           # 27.16: top of the main block = bottom of the black housing
EDGE = 0.25                 # edge break on the flow-body blocks (photos), so the seams read as V-lines

NPT_DEPTH = 10.0            # tapped depth of the 1/8 NPT port (> L1 + wrench makeup, 7.39)
NPT_FACE_D = 10.29 - (9.96 - 7.39) / 16 + 0.1   # male OD at the face when made up, plus 0.1 (10.23)
NPT_CSK_D = 11.0            # 90 deg countersink at the port mouth (photos: bright ring)
PORT_DRILL_D = 7.47         # bore beyond the thread (drawing's bold circle)

# end-face socket screws in the flow body: y from the drawing's side views; z from three photos back-projected on
# the end faces, less each face's bias from its bottom edge and port center (validation/label_bias.json):
# lower S4 3.79, S5 3.75, S7 3.89; upper S4 13.94, S5 13.69, S7 14.17; symmetric about the port axis (8.9).
# The drawn 3.4 / 11.2 belong to the short tier.
END_SCREW_D = 4.27
END_SCREWS = {"inlet": [(22.81 * SY, 13.9), (3.76 * SY, 3.8)],
              "outlet": [(3.99 * SY, 13.9), (23.03 * SY, 3.8)]}

# FLOW label, back-projected onto y = 0 with each photo's validated camera (validation/label_check.json), then
# corrected for each photo's bias, fitted to edges of known position (block seam, outlet edge, tier seam, bottom
# edge: validation/label_bias.py). Means of S4, S5, S7 for x and S4, S5 for z (S7's older label sits 4 mm lower):
# recess 39.66 to 82.14, 8.54 to 16.65; arrow 41.64 to 79.83 at 11.13; text (S4) centered at 60.0, 12.41 to 15.23
FLOW_RECESS = (39.7, 82.1, 8.55, 16.65, 2.5)  # x0, x1, z0, z1, corner r
FLOW_RECESS_DEPTH = 0.20
FLOW_ARROW = {"z": 11.1, "x0": 41.6, "x_head": 74.0, "x_tip": 79.8, "shaft_w": 0.9, "head_h": 3.2}
FLOW_TEXT = {"x_c": 60.0, "z0": 12.4, "cap": 2.8}
ENGRAVE = 0.10

BOTTOM_PLATE = (14.33 * SX, 27.28 * SX, 6.856 * SY, 19.805 * SY)   # 12.95 square plate, bottom view

# ------------------------------------------------------------------ valve (proportional, normally closed)
VALVE_R = 26.56 / 2
VALVE_X = 20.05 * SX        # 20.02 (top view)
VALVE_FLAT = 30.42 * SX     # 30.37: flat that clears the housing by 0.47
VALVE_TOP = zf(53.229)      # 56.14 (photo S5: 56.3 +- 0.1; the store photo shows a taller can, see part.yaml)
VALVE_CAP = 6.99            # cap band at the top of the can (seam line)
VALVE_SCREWS = [(20.278 * SX, 3.146 * SY), (20.278 * SX, 23.511 * SY)]
VALVE_SCREW_D = 4.29

# ------------------------------------------------------------------ electronics housing (black)
R_V = 2.47                  # vertical edges (top view)
CH_X = (X_H + 3.784 * SX, X_H + 56.581 * SX)    # 34.62..87.32: full-height channel, front and back
CH_FRONT, CH_BACK = 1.02, 1.09                  # channel depths (top view), = face/back plate thickness
PLATE = (34.899 * SX, 87.215 * SX, zf(24.498), zf(100.144), 3.138)   # face plate, rounded rect
DISP = (39.083 * SX, 83.118 * SX, zf(52.096), zf(85.011), 0.876)     # display window
DISP_RECESS = 0.40          # guessed (photos show a shallow step)
KEY_OUT = (11.702 * SX, 7.631, 1.393)           # w, h, r at the base of each key
KEY_IN = (11.023 * SX, 6.840, 1.136)            # w, h, r of the key top
KEY_X0 = [41.230 * SX, 55.277 * SX, 69.239 * SX]
KEY_Z0 = [zf(42.587), zf(86.820)]               # lower row, upper row (bottom edges)
KEY_PROUD = 0.25            # top view 0.22, side views 0.29
LOGO_KEY = (45.26 * SX, 76.741 * SX, zf(30.96), zf(38.515), 1.393)   # the logo is the backlight key
LOGO_PROUD = 0.10           # guessed
TOP_PANEL = ((168.181 - 135.666) * SX, (225.37 - 135.666) * SX,
             (397.249 - 394.89) * SY, (397.249 - 372.952) * SY, 0.451)   # cap seam on the top face
DC_JACK = ((176.835 - 135.666) * SX, (397.249 - 383.799) * SY, 9.581)   # x 41.10, y 13.47, bezel d
END_SEAM_Y = {"inlet": 12.785, "outlet": 13.86}  # vertical seam on each housing end (side views)
TORX_HEAD, TORX_CBORE = 4.91, 5.79
_ZS = lambda z_side: Z_BLK + (z_side - 14.685) * (H - Z_BLK) / (100.689 - 14.685)   # side-view height
TORX = {"inlet": [(9.003 * SY, _ZS(96.912)), (17.656 * SY, _ZS(96.912)),
                  (9.003 * SY, _ZS(28.188)), (17.656 * SY, _ZS(28.188))],   # lower pair hidden by the valve
        "outlet": [(9.003 * SY, _ZS(96.799)), (17.656 * SY, _ZS(96.799)),
                   (9.003 * SY, _ZS(28.188)), (17.656 * SY, _ZS(28.188))]}
DOME = {"R": 4.085, "inset": 2.483, "y": 13.33 * SY, "z": zf(47.787)}    # outlet-end plug, 1.6 proud

# ------------------------------------------------------------------ DB-9 male (D-sub shell size E)
DB9_X = 71.8                # mean of the three units whose DC jack back-projects onto its drawn x (S8 top-center
                            # 72.15, S8 lower-left 71.13, S6 right 72.21); all five estimates (four units) 70.6 to 72.2. +-0.7
                            # S5's pasted-in connector: 66.4 (validation/db9_check.json)
DB9_Y = D / 2
DB9_FLANGE = (30.81, 12.55, 0.80)               # standard flange; thickness assumed
DB9_SHELL = (16.92, 8.36, 10.0)                 # outside top width, height, side angle (deg)
DB9_SHELL_TOP = 4.6         # above the housing top (photo fit 4.58 +- 0.04)
DB9_POST_TOP = 5.1          # 4-40 jack posts (photo fit 5.10 +- 0.04)
DB9_POST_AF, DB9_POST_PITCH = 4.76, 24.99


# ================================================================== helpers
def _box(x0, x1, y0, y1, z0, z1) -> cq.Solid:
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def _cyl(r, p, d, h) -> cq.Solid:
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d))


def _rr_wire(plane: cq.Plane, w: float, h: float, r: float) -> cq.Wire:
    wire = cq.Workplane(plane).rect(w, h).val()
    return wire.fillet2D(min(r, 0.49 * min(w, h)), wire.Vertices()) if r > 0 else wire


def _rr_y(x0, x1, z0, z1, r, y0, y1) -> cq.Solid:
    """Rounded rectangle in the x-z plane (corner r), extruded from y0 to y1."""
    pl = cq.Plane(((x0 + x1) / 2, y0, (z0 + z1) / 2), (1, 0, 0), (0, 1, 0))
    return cq.Solid.extrudeLinear(_rr_wire(pl, x1 - x0, z1 - z0, r), [], cq.Vector(0, y1 - y0, 0))


def _rr_z(x0, x1, y0, y1, r, z0, z1) -> cq.Solid:
    """Rounded rectangle in the x-y plane, extruded from z0 to z1."""
    pl = cq.Plane(((x0 + x1) / 2, (y0 + y1) / 2, z0), (1, 0, 0), (0, 0, 1))
    return cq.Solid.extrudeLinear(_rr_wire(pl, x1 - x0, y1 - y0, r), [], cq.Vector(0, 0, z1 - z0))


def _frustum_y(xc, zc, base, top, y0, y1) -> cq.Solid:
    """Key cap: rounded-rect base (w, h, r) at y0 lofted to the rounded-rect top at y1."""
    w0 = _rr_wire(cq.Plane((xc, y0, zc), (1, 0, 0), (0, 1, 0)), *base)
    w1 = _rr_wire(cq.Plane((xc, y1, zc), (1, 0, 0), (0, 1, 0)), *top)
    return cq.Solid.makeLoft([w0, w1], True)


def _groove_ring_y(x0, x1, z0, z1, r, y0, y1, w=0.25) -> cq.Shape:
    """Outline groove of a rounded rectangle (width w) between y0 and y1."""
    return _rr_y(x0 - w / 2, x1 + w / 2, z0 - w / 2, z1 + w / 2, r + w / 2, y0, y1).cut(
        _rr_y(x0 + w / 2, x1 - w / 2, z0 + w / 2, z1 - w / 2, max(r - w / 2, 0.01), y0 - 1, y1 + 1))


def _hex_prism(af, p, d, h) -> cq.Solid:
    """Hexagonal prism (across flats af) from point p along unit axis d (one of the frame axes)."""
    pl = cq.Plane(cq.Vector(*p), _perp(d), cq.Vector(*d))
    return cq.Workplane(pl).polygon(6, af / math.cos(math.pi / 6)).extrude(h).val()


def _star_prism(a, p, d, h) -> cq.Solid:
    """Six-lobe (Torx-like) socket approximated by a 12-point star, point-to-point a."""
    pl = cq.Plane(cq.Vector(*p), _perp(d), cq.Vector(*d))
    ro, ri = a / 2, a / 2 * 0.72
    pts = [((ro if i % 2 == 0 else ri) * math.cos(i * math.pi / 6), (ro if i % 2 == 0 else ri) * math.sin(i * math.pi / 6))
           for i in range(12)]
    return cq.Workplane(pl).polyline(pts).close().extrude(h).val()


def _perp(d) -> cq.Vector:
    d = cq.Vector(*d)
    return cq.Vector(0, 0, 1) if abs(d.z) < 0.9 else cq.Vector(1, 0, 0)


def _socket_head(p, d, head_d, kind="hex") -> tuple[cq.Shape, cq.Shape]:
    """Flush screw head in a counterbore at point p on a face with outward normal d:
    (material to cut: counterbore and socket, the screw head to add back). Head top 0.1 below the face."""
    dv, pv = cq.Vector(*d), cq.Vector(*p)
    cb = _cyl(head_d / 2 + 0.25, tuple(pv - dv * 0.35), d, 0.36)
    s = 0.47 * head_d
    sock = (_hex_prism(s, tuple(pv - dv * 1.4), d, 1.45) if kind == "hex"
            else _star_prism(s, tuple(pv - dv * 1.3), d, 1.35))
    head = _cyl(head_d / 2, tuple(pv - dv * 0.35), d, 0.25).cut(sock)
    return cb.fuse(sock), head


# ================================================================== parts
def _flow_body() -> cq.Shape:
    blocks = [_box(0, X_B1, 0, D, 0, Z_BLK), _box(X_B1, X_H, 0, D, 0, Z_BLK),
              _box(X_H, W, 0, D, 0, Z_SEAM), _box(X_H, W, 0, D, Z_SEAM, Z_HB)]
    blocks = [cq.Workplane().add(b).edges().chamfer(EDGE).val() for b in blocks]
    body = blocks[0].fuse(*blocks[1:]).clean()
    # FLOW recess (the engraving is cut later, in build(), so the paint can fill it in renders)
    x0, x1, z0, z1, r = FLOW_RECESS
    body = body.cut(_rr_y(x0, x1, z0, z1, r, -1, FLOW_RECESS_DEPTH))
    # process ports: 1/8-27 NPT female drawn as the thread envelope (1:16 taper on diameter, ASME B1.20.1):
    # 10.23 at the face, so a male thread made up hand-tight plus 3 turns (7.39 mm) sits 0.05 mm clear
    for x0, sgn in ((0.0, 1), (W, -1)):
        bore = cq.Solid.makeCone(NPT_FACE_D / 2, (NPT_FACE_D - NPT_DEPTH / 16) / 2, NPT_DEPTH,
                                 cq.Vector(x0, PORT_Y, PORT_Z), cq.Vector(sgn, 0, 0))
        csk = cq.Solid.makeCone(NPT_CSK_D / 2 + 0.05, NPT_FACE_D / 2 - 0.3, (NPT_CSK_D - NPT_FACE_D) / 2 + 0.35,
                                cq.Vector(x0 - sgn * 0.05, PORT_Y, PORT_Z), cq.Vector(sgn, 0, 0))
        drill = _cyl(PORT_DRILL_D / 2, (x0 + sgn * (NPT_DEPTH - 0.1), PORT_Y, PORT_Z), (sgn, 0, 0), 2.6)
        tip = cq.Solid.makeCone(PORT_DRILL_D / 2, 0.0, PORT_DRILL_D / 2 * math.tan(math.radians(31)),
                                cq.Vector(x0 + sgn * (NPT_DEPTH + 2.5), PORT_Y, PORT_Z), cq.Vector(sgn, 0, 0))
        body = body.cut(bore).cut(csk).cut(drill).cut(tip)
    # mounting holes: 8-32 UNC x 8.89 deep (tap drill, drill point, thread-major countersink)
    for x, y in HOLES:
        body = body.cut(_cyl(HOLE_MINOR / 2, (x, y, -0.1), (0, 0, 1), HOLE_DEPTH + 0.1))
        body = body.cut(cq.Solid.makeCone(HOLE_MINOR / 2, 0.0, HOLE_MINOR / 2 * math.tan(math.radians(31)),
                                          cq.Vector(x, y, HOLE_DEPTH), cq.Vector(0, 0, 1)))
        body = body.cut(cq.Solid.makeCone(HOLE_MAJOR / 2 + 0.1, HOLE_MINOR / 2, (HOLE_MAJOR - HOLE_MINOR) / 2 + 0.1,
                                          cq.Vector(x, y, -0.1), cq.Vector(0, 0, 1)))
    # bottom square plate (bottom view): its outline as a seam
    bx0, bx1, by0, by1 = BOTTOM_PLATE
    ring = _box(bx0 - 0.1, bx1 + 0.1, by0 - 0.1, by1 + 0.1, -0.1, 0.15).cut(_box(bx0 + 0.1, bx1 - 0.1, by0 + 0.1, by1 - 0.1, -1, 1))
    body = body.cut(ring)
    # end-face socket screws (inlet x = 0, outlet x = W)
    heads = []
    for end, x0, n in (("inlet", 0.0, (-1, 0, 0)), ("outlet", W, (1, 0, 0))):
        for y, z in END_SCREWS[end]:
            cb, head = _socket_head((x0, y, z), n, END_SCREW_D)
            body = body.cut(cb)
            heads.append(head)
    return body.fuse(*heads).clean()


def _flow_marking() -> cq.Shape:
    """The FLOW arrow and lettering engraved in the recess floor (paint, for renders; cut in build())."""
    a = FLOW_ARROW
    y0, y1 = FLOW_RECESS_DEPTH - 0.01, FLOW_RECESS_DEPTH + ENGRAVE
    shaft = _box(a["x0"], a["x_head"] + 0.2, y0, y1, a["z"] - a["shaft_w"] / 2, a["z"] + a["shaft_w"] / 2)
    pl = cq.Plane((0, y0, 0), (1, 0, 0), (0, 1, 0))    # local (u, v) = (x, -z)
    tri = (cq.Workplane(pl).polyline([(a["x_head"], -(a["z"] - a["head_h"] / 2)), (a["x_tip"], -a["z"]),
                                      (a["x_head"], -(a["z"] + a["head_h"] / 2))]).close().extrude(y1 - y0).val())
    txt = (cq.Workplane(cq.Plane((FLOW_TEXT["x_c"], y1, FLOW_TEXT["z0"]), (1, 0, 0), (0, -1, 0)))
           .text("FLOW", FLOW_TEXT["cap"] / 0.73, y1 - y0, kind="bold", halign="center", valign="bottom").val())
    return shaft.fuse(tri, txt).clean()


def _valve() -> cq.Shape:
    can = _cyl(VALVE_R, (VALVE_X, D / 2, Z_BLK - 0.05), (0, 0, 1), VALVE_TOP - Z_BLK + 0.05)
    can = can.intersect(_box(VALVE_X - 20, VALVE_FLAT, -5, D + 5, 0, 200))
    can = cq.Workplane().add(can).faces(">Z").edges().chamfer(0.5).val()
    zc = VALVE_TOP - VALVE_CAP                                   # cap seam
    ring = _cyl(VALVE_R + 1, (VALVE_X, D / 2, zc - 0.15), (0, 0, 1), 0.3).cut(
        _cyl(VALVE_R - 0.2, (VALVE_X, D / 2, zc - 1), (0, 0, 1), 2))
    can = can.cut(ring)
    heads = []
    for x, y in VALVE_SCREWS:
        cb, head = _socket_head((x, y, VALVE_TOP), (0, 0, 1), VALVE_SCREW_D)
        can = can.cut(cb)
        heads.append(head)
    return can.fuse(*heads).clean()


def _housing() -> cq.Shape:
    hb = cq.Workplane().add(_box(X_H, W, 0, D, Z_HB, H)).edges("|Z").fillet(R_V).val()
    hb = hb.cut(_box(CH_X[0], CH_X[1], -1, CH_FRONT, Z_HB - 1, H + 1))          # front channel
    hb = hb.cut(_box(CH_X[0], CH_X[1], D - CH_BACK, D + 1, Z_HB - 1, H + 1))    # back channel
    # top: cap seam, DC power jack (2.1 mm center pin)
    x0, x1, y0, y1, r = TOP_PANEL
    hb = hb.cut(_rr_z(x0 - 0.125, x1 + 0.125, y0 - 0.125, y1 + 0.125, r + 0.125, H - 0.3, H + 1)
                .cut(_rr_z(x0 + 0.125, x1 - 0.125, y0 + 0.125, y1 - 0.125, r - 0.125, H - 1, H + 2)))
    jx, jy, jd = DC_JACK
    hb = hb.cut(_cyl(jd / 2, (jx, jy, H - 0.5), (0, 0, 1), 1)).cut(_cyl(3.2, (jx, jy, H - 9.5), (0, 0, 1), 10))
    hb = hb.fuse(_cyl(1.0, (jx, jy, H - 9.6), (0, 0, 1), 8.1))
    # ends: vertical seam, Torx T8 screws, the outlet-end plug
    for end, x0, n in (("inlet", X_H, (-1, 0, 0)), ("outlet", W, (1, 0, 0))):
        ys = END_SEAM_Y[end]
        hb = hb.cut(_box(x0 - 0.2, x0 + 0.2, ys - 0.125, ys + 0.125, Z_HB, H + 1))
        for y, z in TORX[end]:
            cb, head = _socket_head((x0, y, z), n, TORX_HEAD, kind="torx")
            hb = hb.cut(_cyl(TORX_CBORE / 2, tuple(cq.Vector(x0, y, z) - cq.Vector(*n) * 0.35), n, 0.36)).cut(cb)
            hb = hb.fuse(head)
    dome = cq.Solid.makeSphere(DOME["R"], cq.Vector(W - DOME["inset"], DOME["y"], DOME["z"]), cq.Vector(0, 0, 1),
                               -90, 90, 360)      # full sphere (the defaults, 0 to 90, make only the upper half)
    hb = hb.fuse(dome.intersect(_box(W - 0.05, W + 5, 0, D, Z_HB, H)))
    return hb.clean()


def _face_plates() -> list[cq.Shape]:
    x0, x1, z0, z1, r = PLATE
    front = _rr_y(x0, x1, z0, z1, r, 0.0, CH_FRONT + 0.01)
    dx0, dx1, dz0, dz1, dr = DISP
    front = front.cut(_rr_y(dx0, dx1, dz0, dz1, dr, -1, DISP_RECESS))
    keys = []
    for zb in KEY_Z0:
        for xl in KEY_X0:
            xc, zc = xl + KEY_OUT[0] / 2, zb + KEY_OUT[1] / 2
            keys.append(_frustum_y(xc, zc, KEY_OUT, KEY_IN, 0.0, -KEY_PROUD))
    lx0, lx1, lz0, lz1, lr = LOGO_KEY
    keys.append(_frustum_y((lx0 + lx1) / 2, (lz0 + lz1) / 2, (lx1 - lx0, lz1 - lz0, lr),
                           (lx1 - lx0 - 0.6, lz1 - lz0 - 0.6, lr - 0.25), 0.0, -LOGO_PROUD))
    back = _rr_y(x0, x1, z0, z1, r, D - CH_BACK - 0.01, D)
    return [front, back, keys]


def _display() -> cq.Shape:
    """LCD glass at the bottom of the display recess (separate only for color)."""
    dx0, dx1, dz0, dz1, dr = DISP
    return _rr_y(dx0 + 0.02, dx1 - 0.02, dz0 + 0.02, dz1 - 0.02, dr, DISP_RECESS - 0.05, DISP_RECESS)


def _db9() -> cq.Shape:
    """DB-9 male on the top face: flange, D shell with its pin insulator and 9 pins, two 4-40 jack posts."""
    fw, fh, ft = DB9_FLANGE
    z0 = H
    flange = _rr_z(DB9_X - fw / 2, DB9_X + fw / 2, DB9_Y - fh / 2, DB9_Y + fh / 2, 1.0, z0, z0 + ft)
    tw, th, ang = DB9_SHELL
    bw = tw - 2 * th * math.tan(math.radians(ang))
    pl = cq.Plane((DB9_X, DB9_Y, z0 + ft), (1, 0, 0), (0, 0, 1))
    def trap(off):   # wide side toward +y (back): orientation not resolved in the photos
        return [(-(bw / 2 - off), -(th / 2 - off)), (bw / 2 - off, -(th / 2 - off)),
                (tw / 2 - off, th / 2 - off), (-(tw / 2 - off), th / 2 - off)]
    h_shell = H + DB9_SHELL_TOP - (z0 + ft)
    shell = cq.Workplane(pl).polyline(trap(0)).close().extrude(h_shell).val()
    shell = shell.cut(cq.Workplane(cq.Plane((DB9_X, DB9_Y, z0 + ft + 1.2), (1, 0, 0), (0, 0, 1)))
                      .polyline(trap(0.3)).close().extrude(h_shell).val())
    pins = []
    for i in range(5):
        pins.append(_cyl(0.5, (DB9_X + (i - 2) * 2.77, DB9_Y + 1.42, z0 + ft + 1.1), (0, 0, 1), h_shell - 1.9))
    for i in range(4):
        pins.append(_cyl(0.5, (DB9_X + (i - 1.5) * 2.77, DB9_Y - 1.42, z0 + ft + 1.1), (0, 0, 1), h_shell - 1.9))
    posts = []
    for s in (-1, 1):
        p = _hex_prism(DB9_POST_AF, (DB9_X + s * DB9_POST_PITCH / 2, DB9_Y, z0 + ft), (0, 0, 1),
                       H + DB9_POST_TOP - (z0 + ft))
        posts.append(p.cut(_cyl(1.1, (DB9_X + s * DB9_POST_PITCH / 2, DB9_Y, H + DB9_POST_TOP - 3.5), (0, 0, 1), 4)))
    return flange.fuse(shell, *pins, *posts).clean()


# Alicat Scientific's mark on the face plate (markings=True): the red ALICAT wordmark and swept block over the logo key,
# the white underline and SCIENTIFIC below it, traced from a nearly frontal product photo rectified onto this face by the
# six keys' corners (../standards/logos.py alicat(); part.yaml reconstruction). Printed as ink standing INK proud of the
# logo key (and so LOGO_PROUD + INK of the plate around it), sunk 0.05 into the plate for a clean union.
LOGO_AT = (39.64, 33.04)    # x, z of the red mark's bottom-left corner (+-0.3)
INK = 0.02


def _logo_prints() -> list[tuple[str, cq.Shape, str]]:
    import sys
    from pathlib import Path
    std = str(Path(__file__).resolve().parents[1] / "standards")
    if std not in sys.path:
        sys.path.insert(0, std)
    import logos
    import markings as Mk
    marks = logos.alicat()
    o = (LOGO_AT[0], 0.0, LOGO_AT[1])
    return [(f"logo ({k} print)", Mk.raised(marks[k], o, (0, -1, 0), (1, 0, 0), LOGO_PROUD + INK, sink=0.05), c)
            for k, c in (("red", "#e2231a"), ("white", "#f2f2f2"))]


def parts(markings: bool = False) -> list[tuple[str, cq.Shape, str]]:
    """(name, shape, render color) for each visible part, in the part frame. build() fuses them. markings=True adds
    Alicat's printed mark on the face plate (red and white prints)."""
    front, back, keys = _face_plates()
    return [("flow body (stainless)", _flow_body(), "#c9ced3"),
            ("FLOW marking (paint)", _flow_marking(), "#2b2e33"),
            ("valve", _valve(), "#1f2124"),
            ("housing (black anodized)", _housing(), "#232529"),
            ("face plate", front, "#16171a"),
            ("back plate", back, "#16171a"),
            ("keys", keys[0].fuse(*keys[1:]), "#3a3d42"),
            ("display glass", _display(), "#c4dbe8"),
            ("DB-9 male", _db9(), "#c3c7cb")] + (_logo_prints() if markings else [])


def build(markings: bool = False) -> cq.Workplane:
    """One solid: every part fused; the FLOW marking stays engraved. markings=True adds Alicat's printed mark."""
    ps = {n: s for n, s, _ in parts(markings)}
    mark = ps.pop("FLOW marking (paint)")
    body = ps.pop("flow body (stainless)")
    body = body.fuse(*ps.values()).cut(mark).clean()
    return cq.Workplane().add(body)


def datums() -> dict:
    return {"ports": {"inlet": {"point": (0.0, PORT_Y, PORT_Z), "axis": (-1.0, 0.0, 0.0), "kind": "1/8-27 NPT female"},
                      "outlet": {"point": (W, PORT_Y, PORT_Z), "axis": (1.0, 0.0, 0.0), "kind": "1/8-27 NPT female"}},
            "mount_face": {"point": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
                           "holes_8-32_8.89deep": HOLES},
            "display_normal": (0.0, -1.0, 0.0),
            "connector": {"type": "DB-9 male", "point": (DB9_X, DB9_Y, H + DB9_SHELL_TOP), "axis": (0.0, 0.0, 1.0),
                          "jack_posts": "4-40 UNC, 24.99 apart along x"},
            "power_jack": {"type": "2.1 mm DC barrel, center positive", "point": (round(DC_JACK[0], 2), round(DC_JACK[1], 2), H),
                           "axis": (0.0, 0.0, 1.0)},
            "envelope": (W, D, H)}
