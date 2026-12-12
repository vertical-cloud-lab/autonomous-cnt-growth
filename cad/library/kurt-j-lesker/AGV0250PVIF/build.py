"""Kurt J. Lesker AGV0250PVIF: GATE VALVE, PNEUMATIC, ALUMINUM, 2.5 IN., ISO63-F FLANGES, 24 VDC SOLENOID, POSITION INDICATORS.

Reconstruction run 13 (2026-12-10), feature by feature from Lesker's public, to-scale vector drawing
(https://www.lesker.com/part/api/AGV0250PVIF.svg), the KJLC AGV Series user manual (materials, dimension
table, part names, open/close sequence, switch and solenoid models, mounting side) and the part page's spec
table. Every outline below is written in the drawing's own SVG coordinates and converted with FX/FY/SZ, so
each number traces back to one line of the drawing; part.yaml lists each dimension with its uncertainty and
RECONSTRUCTION.md the method and the silhouette checks. Lesker's STEP is behind a login, so it is not used:
a person can save it in cad/vendor-cache/kurt-j-lesker/AGV0250PVIF/, list it in part.yaml `vendor_cad.files`
(file and sha256), and build() returns it instead.

Frame (mm): bore axis z, faces at z = +-30 (face_a +z, face_b -z), bonnet and actuator along +y, origin on the
bore axis at mid-body, solenoid valve on +x, position switches on -x. The front view of the drawing looks along
-z (x right, y up); the side view is a third-angle right-side view, seen from +x, so its drawing x runs along -z.
The gate seals against the +z (face_a) side: the side-view break-out draws the gate face at z = +12 and the
manual (p. 8) marks the same face "Blade Sealing side", which it mounts toward the chamber.

Options: build(part=...) with part "body" (default: everything but the gate, one solid), "gate" (blade, O-ring,
tab and rod; open=True lifts it into the bonnet), "housing" (body without switches and solenoid stack),
"switches", "solenoid", "connectors" (the two 3M plugs, nominal cable position) and "assembly" (body + gate).
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
import threads as TH  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "AGV0250PVIF"

# ------------------------------------------------------------------------------------------ drawing scale
# Lesker's SVG is to scale. The ISO63-F flange circle (r 62.2 units, center 123.4, 345.1) is the stated 130.05 mm
# OD, so S = 1.04542 mm per unit; checks: flange bottom to actuator top 425.3 mm (stated 425.0), side-view face
# to face 277.3 -> 334.7 = 60.0 mm (stated 60.0), red bolt circle r 52.6 units = 110.0 mm (ISO 1609: 110).
S = 130.05 / 124.4


def FX(u):  # front view: drawing x -> part x (bore center at u = 123.4)
    return (u - 123.4) * S


def FY(v):  # front view: drawing y (down) -> part y (up), bore axis at v = 345.1
    return (345.1 - v) * S


def SZ(u):  # side view (third angle, seen from +x): drawing x -> part z, body mid-plane at u = 306.0
    return (306.0 - u) * S


# ------------------------------------------------------------------------------- stated and key numbers
F2F = 60.0                 # face to face (drawing 2.36 in./60 mm; manual dim B 60.0)                  high
FLANGE_OD = 130.05         # ISO63-F (spec table; manual dim C 130.0; drawing circle r 62.2 units)       high
H_TOTAL = 425.0            # flange bottom to actuator top (drawing 16.73 in./425 mm; manual dim A)       high
BORE = 2 * 31.3 * S        # 65.4: through bore, front-view circle r 31.3 units                          high
CB_D_DRAWN = 2 * 33.5 * S  # 70.04: centering-ring counterbore, front-view circle r 33.5 units           high
# The shared ISO63 centering-ring model (vacuum_flanges ring_lip 70.5, agent-proposed) is wider than the drawn
# counterbore. The default opens it to clear that lip by 0.2 mm (70.7) so the growth cell stays free of
# interference; it returns to the drawn 70.04 once ring_lip is 69.84 or less. build(cb_d=CB_D_DRAWN) is drawing-true.
CB_D = max(CB_D_DRAWN, V.ISO["ISO63"]["ring_lip"] + 0.2)
CB_DEPTH = 5.0  # counterbore depth, both faces: the CAD mesh floors at z +-25.0 (drawing break-out 4.91)  high
BC, TAP_D = 110.0, 6.8     # ISO 1609 bolt circle (the red circle r 52.6 units reads 109.98); M8 tap drill high
TAP_DEPTH = 12.0           # M8 hole depth: not on the drawing; the CAD mesh floors all eight at z +-18.0  high
SEAT_Z = SZ(294.5)         # +12.0: seat face (gate sealing plane), side-view break-out line at u 294.5    medium
# gate (blade) and its L-motion: internals are not drawn; sized to cover the bore with an O-ring seal,
# to fit the 38 mm bonnet and to clear the bore when open                                               low
GATE_D, GATE_T = 84.0, 10.0
TRAVEL = 80.0              # vertical stroke: open blade 5.3 mm above the bore (manual: blade travels, then seals)
SEAL_STROKE = 3.0          # sideways (+z) seal stroke at the end of the closing stroke (manual p. 6 sequence)
ORING_CS, ORING_D = 3.5, 76.0   # gate O-ring (FKM, manual): cross-section and centerline diameter      low
POCKET_R, POCKET_Z = 44.0, SEAT_Z  # internal gate pocket: half-width (gate + 2 mm), z half-depth (to the seat)

# body (valve housing + bonnet ("top housing"), 6061 aluminum, white anodized)
R_F = FLANGE_OD / 2
XW = (185.6 - 61.1) / 2 * S         # 65.08: body half-width, front-view sides u 61.1 and 185.6         high
ZN = (324.2 - 287.8) / 2 * S        # 19.03: neck half-thickness (38.05), side-view lines u 287.8/324.2  high
Y_SPLIT = FY(281.9)                 # 66.07: bottom/top housing parting line (both views)                high
Y_TOP = FY(195.8)                   # 156.08: bonnet top = actuator-housing seat                         high
EDGE_R = (65.9 - 61.1) * S          # 5.0: vertical edge fillets, tangent lines 4.8 units inside both views medium
FLAT_Y = FY(404.7)                  # -62.31: flat under the body between the flange rims (side view)    medium
RIM_Z = SZ(281.6)                   # 25.5: flange rim thickness 4.5 mm at the bottom (side view)        medium
CBORE = dict(x=-FX(66.9), z=SZ(293.5), r=6.7 * S, y0=FY(253.2))   # 4 screw counterbores in the wings: x 59.1,
#                                  z 13.1, r 7.0, floor y 96.1 (elliptic slant intersection fits r 6.7 units)  high
SCREW = dict(head_d=(71.7 - 62.1) * S, head_y0=FY(251.8), head_y1=FY(246.0), washer_d=12.0)  # M6 SHCS + washer
# actuator (white anodized aluminum): housing block, round cylinder, end cap
HOUSING = dict(x=FX(168.4), y0=Y_TOP, y1=FY(151.7), z=(SZ(271.5) - SZ(340.4)) / 2)  # 47.0, 156.1..202.2, 36.0
CYL = dict(r=(157.8 - 88.9) / 2 * S, y0=FY(151.7), y1=FY(20.6))   # 72.0 dia, 202.2..339.2               high
CAP = dict(y0=FY(20.6), y1=FY(0.5), notch_x=FX(108.3), notch_y=FY(12.5))  # 339.2..360.3, open-switch step
CAP_PORTS = dict(x=10.0, z=14.5, d=11.0)   # two plugged ports on the end face (manual p. 7 photos)    low
TOP_PLUG = dict(x=FX(161.65), z=14.0, d=(166.4 - 156.9) * S, base_d=(167.5 - 155.8) * S,
                y0=FY(151.7), y1=FY(150.3), y2=FY(145.1), y3=FY(144.6))   # small port on the housing top; z guessed
# switches: SAIA XCG3-J1Z1 microswitches in black holders, 3M 37103-3122-000FL 3-pin plugs on flying cables
SW_OPEN = dict(y0=FY(12.5), y1=FY(1.0))          # open-switch holder in the cap step (drawing, front v 1.0..12.5)
SW_CLOSE = dict(y0=FY(171.4), y1=FY(159.9))      # holder end on the housing's -x face (drawing)
POCKET_SW = dict(y0=171.5, y1=193.25, z=25.0, depth=47.04 - 15.7)  # closed-switch pocket, -x face, floor x -15.7 (CAD mesh)
# switch holders (both the same; CAD mesh, run 13 second pass): block from the pocket floor / cap step out to x -57.2,
# z +-17.5, R0.4 long edges; a raised center strip z +-6 out to x -60.2 over the holder's length; two screw heads
SW_HOLDER = dict(x0=-57.2, x1=-15.7, z=17.5, r=0.4)
SW_STRIP = dict(x0=-60.2, z=6.0)
SW_SCREWS = dict(d=5.5, z=13.0, x0=-60.27)
# switch cables and plugs as the CAD draws them, straight out along -x: a 1.0 x 1.0 wire, plug 15.6 x 6.0 x 12.9
SW_CABLE = dict(x_end=-135.1, t=1.0, z=(-0.5, 0.5))
SW_PLUG = dict(x=(-150.7, -135.1), w=6.0, z=(-7.0, 5.9))
# SMC SY3140-5MZ pilot valve stack (+x side): base blocks, valve, pilot, coil, M-plug, leads, silencer, fittings
SOL = dict(x0=HOUSING["x"], x1=FX(189.4), z_lo=SZ(336.6), z_hi=SZ(298.3),
           y_low0=FY(191.9), y_up0=FY(173.8), y_up1=FY(159.4), y_gasket=FY(158.9))
VALVE = dict(x0=FX(172.4), x1=FX(183.5), y1=FY(141.2), z0=SZ(339.0), z1=SZ(302.6))
SILENCER = dict(x=FX(177.9), y=(FY(176.6) + FY(191.9)) / 2, r=7.7 * S, z1=SZ(277.3))
ELBOW = dict(y=(FY(163.4) + FY(171.8)) / 2, z=(SZ(313.5) + SZ(321.3)) / 2, x_leg=FX(201.0), r=(171.8 - 163.4) / 2 * S,
             top=FY(155.2), collar=FY(154.3))   # elbow body lines u 163.4/171.8; leg 197.1..204.9; collar 197.0..205.0
LEADS = dict(x=(FX(176.7), FX(179.1)), z=SZ(279.65), y0=FY(121.0), y1=FY(73.2), y2=FY(68.4), d=1.4 * S)

DATUMS = dict(
    face_a=dict(origin=[0, 0, F2F / 2], normal=[0, 0, 1], xref=[1, 0, 0],
                note="ISO63-F tapped face, 4 x M8 on 110 at 45 deg from xref; blade sealing side (seat at z = +12); "
                     "the KJLC manual (p. 8) mounts this side toward the chamber"),
    face_b=dict(origin=[0, 0, -F2F / 2], normal=[0, 0, -1], xref=[1, 0, 0],
                note="ISO63-F tapped face, 4 x M8 on 110 at 45 deg from xref; pump side in the KJLC manual"),
    bonnet_up=dict(origin=[0, 0, 0], normal=[0, 1, 0], xref=[1, 0, 0],
                   note="bore axis is z; bonnet and actuator along +y; gate travels +y to open"),
    seat=dict(origin=[0, 0, round(SEAT_Z, 2)], normal=[0, 0, -1], xref=[1, 0, 0],
              note="gate seat plane; the blade presses toward +z by SEAL_STROKE at the end of closing"),
    air_inlet=dict(origin=[round(ELBOW["x_leg"], 2), round(ELBOW["collar"], 2), round(ELBOW["z"], 2)],
                   normal=[0, 1, 0], xref=[1, 0, 0],
                   note="main air: push-in elbow for 4 mm OD tube, 0.45-0.6 MPa (manual), tube enters along -y"),
    exhaust=dict(origin=[round(SILENCER["x"], 2), round(SILENCER["y"], 2), round(SILENCER["z1"], 2)],
                 normal=[0, 0, 1], xref=[1, 0, 0], note="pilot-valve exhaust silencer, 16 mm dia; keep 20 mm clear"),
    solenoid_leads=dict(origin=[round(sum(LEADS["x"]) / 2, 2), round(LEADS["y2"], 2), round(LEADS["z"], 2)],
                        normal=[0, 1, 0], xref=[1, 0, 0],
                        note="SMC SY3140-5MZ 24 VDC coil, M-plug with two flying leads (ends drawn 55 mm long)"),
    switch_open=dict(origin=[round(FX(65.7), 2), round((FY(12.5) + FY(1.0)) / 2, 2), 0], normal=[-1, 0, 0],
                     xref=[0, 1, 0], note="open-position microswitch holder end (cable to 3M 3-pin plug)"),
    switch_closed=dict(origin=[round(FX(65.7), 2), round((FY(171.4) + FY(159.9)) / 2, 2), 0], normal=[-1, 0, 0],
                       xref=[0, 1, 0], note="closed-position microswitch holder end (cable to 3M 3-pin plug)"),
)


# ------------------------------------------------------------------------------------------- helpers
def _wp(*solids):
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(list(solids))] if len(solids) > 1 else list(solids))


def _box(x0, x1, y0, y1, z0, z1):
    x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def _cyl(r, p, d, h):
    """Cylinder of radius r from point p along unit axis d for length h."""
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d))


# OCC puts a cylinder's seam at +z (axis y or x) or +x (axis z); the helpers turn it to the back (-z) or the
# bottom (-y) so seams do not draw as lines in the front and side views used for the fidelity checks.
def _cy(r, x, z, y0, y1):
    return _cyl(r, (0, min(y0, y1), 0), (0, 1, 0), abs(y1 - y0)).rotate(
        cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 180).translate(cq.Vector(x, 0, z))


def _cz(r, x, y, z0, z1):
    return _cyl(r, (0, 0, min(z0, z1)), (0, 0, 1), abs(z1 - z0)).rotate(
        cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -90).translate(cq.Vector(x, y, 0))


def _cx(r, y, z, x0, x1):
    return _cyl(r, (min(x0, x1), 0, 0), (1, 0, 0), abs(x1 - x0)).rotate(
        cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate(cq.Vector(0, y, z))


def _fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    out = shapes[0].fuse(*shapes[1:]) if len(shapes) > 1 else shapes[0]
    return out.clean()


def _cut(shape, tools):
    return shape.cut(*tools).clean() if tools else shape


def _hexagon(af, x, y, z, axis, depth):
    """Hex prism (across flats af) centered on (x, y, z), extending `depth` along -axis from that point."""
    plane = {"y": cq.Plane((x, y, z), (1, 0, 0), (0, 1, 0)), "x": cq.Plane((x, y, z), (0, 1, 0), (1, 0, 0)),
             "z": cq.Plane((x, y, z), (1, 0, 0), (0, 0, 1))}[axis[-1]]
    sgn = -1 if axis[0] != "-" else 1
    return cq.Workplane(plane).polygon(6, af / math.cos(math.pi / 6)).extrude(sgn * depth).val()


def _rounded_polygon(pts, radii):
    """Closed XY wire through pts with a tangent arc of radius radii[i] at corner i (0 = sharp)."""
    n = len(pts)
    segs = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        r = radii[i]
        if r <= 0:
            segs.append((p1, None, p1))
            continue
        a = (p0[0] - p1[0], p0[1] - p1[1])
        b = (p2[0] - p1[0], p2[1] - p1[1])
        la, lb = math.hypot(*a), math.hypot(*b)
        a, b = (a[0] / la, a[1] / la), (b[0] / lb, b[1] / lb)
        ang = math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1])))
        t = r / math.tan(ang / 2)
        ta = (p1[0] + a[0] * t, p1[1] + a[1] * t)
        tb = (p1[0] + b[0] * t, p1[1] + b[1] * t)
        bis = (a[0] + b[0], a[1] + b[1])
        lbis = math.hypot(*bis)
        dc = r / math.sin(ang / 2)
        c = (p1[0] + bis[0] / lbis * dc, p1[1] + bis[1] / lbis * dc)
        m = (c[0] - bis[0] / lbis * r, c[1] - bis[1] / lbis * r)
        segs.append((ta, m, tb))
    w = cq.Workplane("XY").moveTo(*segs[0][2])
    for i in range(1, n + 1):
        ta, m, tb = segs[i % n]
        w = w.lineTo(*ta)
        if m is not None:
            w = w.threePointArc(m, tb)
    return w.close()


# --------------------------------------------------------------------------------------------- body
def _bonnet_profile():
    """Outline of the body's 38 mm neck in the front view (x, y): vertical sides to y 121.8, fillet r 9.6,
    slanted wings (lines 62.0,224.6 -> 73.6,199.9 and mirror), r 4.7 corners onto the 94 mm housing seat."""
    xs0, ys0 = (FX(185.6 - 62.0 + 61.1) + FX(184.7)) / 2, (FY(224.6) + FY(224.7)) / 2   # 64.14, 125.92
    xs1, ys1 = (FX(173.1) - FX(73.6)) / 2, FY(199.9)                                    # 52.01, 151.79
    k = (ys1 - ys0) / (xs1 - xs0)
    p1 = (XW, ys0 + k * (XW - xs0))        # sharp corner side/slant
    p2 = (xs0 + (Y_TOP - ys0) / k, Y_TOP)  # sharp corner slant/top
    r1 = 9.6   # side-to-slant fillet: tangent points (61.1, 228.6) and (62.0, 224.6)
    r2 = 4.7   # slant-to-top corner: arc (78.6, 195.8) -> (74.3, 198.6), center (78.4, 200.2)
    pts = [(-XW, 0.0), (XW, 0.0), p1, p2, (-p2[0], p2[1]), (-p1[0], p1[1])]
    return _rounded_polygon(pts, [0, 0, r1, r2, r2, r1])


def _cavity():
    """Internal space the blade moves in: a stadium around the closed (y 0) and open (y TRAVEL) blade between the
    seat (z +12) and z -12, the tab slot, and the rod bore up into the actuator (simplified: no piston, no cams)."""
    pocket = (cq.Workplane("XY").slot2D(TRAVEL + 2 * POCKET_R, 2 * POCKET_R, angle=90)
              .extrude(2 * POCKET_Z).translate((0, TRAVEL / 2, -POCKET_Z)).val())
    return [pocket, _box(-17, 17, TRAVEL, TRAVEL + GATE_D / 2 + 16, -POCKET_Z, POCKET_Z),
            _cy(7.0, 0, 5.0, TRAVEL + GATE_D / 2 + 10, CYL["y1"] - 5)]   # rod at z 3.5..6.5


# Threads (cad/library/standards/THREADS.md). threads=True: the eight M8 x 1.25 tapped holes get the real right-hand
# thread, ISO 68-1 basic internal profile (crest flat P/4 at the minor diameter, root flat P/8 at the 8.000 major), cut
# as a helical groove from the 6.8 tap-drill bore (inside the 6H minor-diameter range, 6.647 to 6.912, so the crests
# are the bore's own cylinder) over the full 12 mm hole depth to the flat floor. Lesker's file draws the holes plain,
# so nothing fixes the phase: the root flat's middle crosses +X at z = 0 in every hole.
M8_INT = TH.iso_basic(8.0, 1.25, external=False)


def _tap_threads(body):
    """The eight M8 holes' helical grooves cut from the body (threads=True)."""
    taps = []
    for s in (1, -1):
        z0, z1 = (F2F / 2 - TAP_DEPTH, F2F / 2 + 1.0) if s > 0 else (-F2F / 2 - 1.0, -F2F / 2 + TAP_DEPTH)
        g = TH.internal_cutter(M8_INT, z0, z1, 0.0, "right")
        for k in range(4):
            a = math.radians(45 + 90 * k)
            taps.append(g.translate(cq.Vector(BC / 2 * math.cos(a), BC / 2 * math.sin(a), 0)))
    return _cut(body, taps)


def _valve_body(cb_d=CB_D, threads=False):
    """Bottom housing (ISO63-F flanges, 60 thick) + top housing (38 thick neck with slanted wings), with bore,
    centering counterbores, tapped holes, gate pocket, rod bore, wing counterbores, M6 screws and washers.
    threads: the M8 holes' threads (M8_INT above)."""
    disc = _cz(R_F, 0, 0, -F2F / 2, F2F / 2)
    # flat under the body between the flange rims (side view: rims 4.5 thick, center 2.7 mm higher, r 5 blend)
    prof = (cq.Workplane("YZ").polyline([(-90, -RIM_Z), (FY(406.1), -RIM_Z), (FY(405.2), -SZ(283.1)),
                                         (FLAT_Y, -SZ(286.8)), (FLAT_Y, SZ(286.8)), (FY(405.2), SZ(283.1)),
                                         (FY(406.1), RIM_Z), (-90, RIM_Z)]).close()
            .extrude(80, both=True).val())
    disc = disc.cut(prof)
    neck = _neck()
    body = _fuse([disc, neck])
    # parting line between the bottom and top housings (manual: remove the bolts to separate them)
    inner = (cq.Workplane("XZ").sketch().rect(2 * XW - 0.8, 2 * ZN - 0.8).vertices().fillet(EDGE_R - 0.4).finalize()
             .extrude(-0.4).translate((0, Y_SPLIT - 0.2, 0)).val())
    groove = _box(-XW - 2, XW + 2, Y_SPLIT - 0.2, Y_SPLIT + 0.2, -ZN - 2, ZN + 2).cut(inner)
    cuts = [_cz(BORE / 2, 0, 0, -F2F / 2 - 1, F2F / 2 + 1)]
    for s in (1, -1):    # centering-ring counterbores on both faces
        z0 = s * (F2F / 2 - CB_DEPTH)
        cuts.append(_cz(cb_d / 2, 0, 0, z0, s * (F2F / 2 + 1)))
        for k in range(4):   # M8 x 1.25 tapped holes (drawn at the 6.8 tap drill), 45 deg, 110 bolt circle
            a = math.radians(45 + 90 * k)
            x, y = BC / 2 * math.cos(a), BC / 2 * math.sin(a)
            cuts.append(_cz(TAP_D / 2, x, y, s * (F2F / 2 - TAP_DEPTH), s * (F2F / 2 + 1)))
    cuts += _cavity()
    # wing slots for the four M6 bonnet screws: U-slots open to the face and the side, round end toward the
    # mid-plane (front view: wall line u 73.6 and slot axis 66.9; side view: round end 300.2, tangent 293.5)
    cb = CBORE
    for sx in (1, -1):
        for sz in (1, -1):
            cuts.append(_cy(cb["r"], sx * cb["x"], sz * cb["z"], cb["y0"], Y_TOP + 1))
            cuts.append(_box(sx * (cb["x"] - cb["r"]), sx * (XW + 5), cb["y0"], Y_TOP + 1, sz * cb["z"], sz * (ZN + 5)))
            cuts.append(_box(sx * cb["x"], sx * (XW + 5), cb["y0"], Y_TOP + 1, sz * (cb["z"] - cb["r"]),
                             sz * (cb["z"] + cb["r"])))   # open to the side too (side-view wall u 300.2)
            cuts.append(_cy(3.3, sx * cb["x"], sz * cb["z"], Y_SPLIT - 14, cb["y0"] + 0.1))
    body = _cut(body, cuts + [groove])
    if threads:
        body = _tap_threads(body)
    adds = []
    for sx in (1, -1):
        for sz in (1, -1):
            x, z = sx * cb["x"], sz * cb["z"]
            adds.append(_cy(SCREW["washer_d"] / 2, x, z, cb["y0"], SCREW["head_y0"]))
            ch = (246.6 - 246.0) * S   # head-top chamfer, drawn line at y 246.6
            head = _fuse([_cy(SCREW["head_d"] / 2, x, z, SCREW["head_y0"], SCREW["head_y1"] - ch),
                          cq.Solid.makeCone(SCREW["head_d"] / 2, SCREW["head_d"] / 2 - ch, ch,
                                            cq.Vector(x, SCREW["head_y1"] - ch, z), cq.Vector(0, 1, 0))])
            head = head.cut(_hexagon(5.0, x, SCREW["head_y1"] + 0.01, z, "y", 3.0))
            adds.append(head)
            adds.append(_cy(3.0, x, z, Y_SPLIT - 12, cb["y0"]))   # screw shank (tapped part not drawn)
    return _fuse([body] + adds)


def _neck():
    """Neck: front-view outline extruded over z +-19.03, intersected with a 5 mm round-cornered prism so the
    vertical edges carry the fillets whose tangent lines the drawing shows 4.8 units inside both views."""
    neck = _bonnet_profile().extrude(2 * ZN).translate((0, 0, -ZN)).val()
    prism = (cq.Workplane("XZ").sketch().rect(2 * XW, 2 * ZN).vertices().fillet(EDGE_R).finalize()
             .extrude(-(Y_TOP + 2)).translate((0, -1, 0)).val())
    return neck.intersect(prism)


def _actuator():
    hs = HOUSING
    cx_, cz_ = (83.6 - 78.4) * S, (278.6 - 271.5) * S   # corner breaks 5.4 (front-view lines) x 7.4 (side view)
    x, z = hs["x"], hs["z"]
    oct_ = [(-x + cx_, -z), (x - cx_, -z), (x, -z + cz_), (x, z - cz_), (x - cx_, z), (-x + cx_, z), (-x, z - cz_),
            (-x, -z + cz_)]
    block = (cq.Workplane(cq.Plane((0, hs["y0"], 0), (1, 0, 0), (0, -1, 0))).polyline([(a, b) for a, b in oct_])
             .close().extrude(-(hs["y1"] - hs["y0"])).val())
    p = POCKET_SW
    block = block.cut(_box(-hs["x"] - 1, -hs["x"] + p["depth"], p["y0"], p["y1"], -p["z"], p["z"]))
    cyl = _cy(CYL["r"], 0, 0, CYL["y0"] - 0.5, CYL["y1"])
    cap = _cy(CYL["r"], 0, 0, CAP["y0"], CAP["y1"])
    act = _fuse([block, cyl, cap])
    cuts = [_box(-CYL["r"] - 2, CAP["notch_x"], CAP["notch_y"], CAP["y1"] + 1, -CYL["r"] - 2, CYL["r"] + 2),
            # seam between tube and end cap (drawn line at y 20.6)
            cq.Workplane("XZ").circle(CYL["r"] + 1).circle(CYL["r"] - 0.4).extrude(-0.5)
            .translate((0, CAP["y0"] - 0.25, 0)).val()]
    for s in (1, -1):   # two plugged ports on the end face, hex socket plugs (manual photos)
        cuts.append(_cy(CAP_PORTS["d"] / 2, CAP_PORTS["x"], s * CAP_PORTS["z"], CAP["y1"] - 1.2, CAP["y1"] + 1))
        cuts.append(_hexagon(5.0, CAP_PORTS["x"], CAP["y1"] - 1.2, s * CAP_PORTS["z"], "y", 3.0))
    act = _cut(act, cuts)
    tp = TOP_PLUG
    plug = _fuse([_cy(tp["base_d"] / 2, tp["x"], tp["z"], tp["y0"] - 0.2, tp["y1"]),
                  _cy(tp["d"] / 2, tp["x"], tp["z"], tp["y1"], tp["y2"]),
                  cq.Solid.makeCone(tp["d"] / 2, tp["d"] / 2 - 0.5, tp["y3"] - tp["y2"],
                                    cq.Vector(tp["x"], tp["y2"], tp["z"]), cq.Vector(0, 1, 0))])
    plug = plug.cut(_hexagon(5.0, tp["x"], tp["y3"] + 0.01, tp["z"], "y", 3.0))
    return _fuse([act, plug])


def _housing(cb_d=CB_D, threads=False):
    return _cut(_fuse([_valve_body(cb_d, threads), _actuator()]), _cavity()[2:])   # rod bore runs on into the actuator


def _switches():
    """Open and closed position switches, the CAD's holders (run 13 second pass): the open one in the cap step
    (y SW_OPEN), the closed one in the housing pocket (y SW_CLOSE); the drawing gave their x and y extents, the
    CAD their z height, the raised strip and the two screw heads."""
    h, st, sc = SW_HOLDER, SW_STRIP, SW_SCREWS
    out = []
    for y0, y1 in ((SW_OPEN["y0"], SW_OPEN["y1"]), (SW_CLOSE["y0"], SW_CLOSE["y1"])):
        block = _box(h["x0"], h["x1"], y0, y1, -h["z"], h["z"])
        try:
            block = _wp(block).edges("|Y").fillet(h["r"]).val()
        except Exception:
            pass
        strip = _box(st["x0"], h["x0"] + 0.01, y0, y1, -st["z"], st["z"])
        yc = (y0 + y1) / 2
        heads = [_cx(sc["d"] / 2, yc, s_ * sc["z"], sc["x0"], h["x0"] + 0.01) for s_ in (1, -1)]
        out.append(_fuse([block, strip, *heads]))
    return out


def _connectors():
    """Switch cables and their 3M 37103-3122-000FL 3-pin plugs (manual pp. 4, 7, 8), drawn straight out along -x as
    in the CAD: a 1.0 x 1.0 wire from each holder's strip to a 15.6 x 6.0 x 12.9 plug ending at x -150.7.
    Real cable length and routing are not given."""
    out = []
    c, p = SW_CABLE, SW_PLUG
    for y0, y1 in ((SW_OPEN["y0"], SW_OPEN["y1"]), (SW_CLOSE["y0"], SW_CLOSE["y1"])):
        yc = (y0 + y1) / 2
        cable = _box(c["x_end"] - 0.01, SW_STRIP["x0"] + 0.01, yc - c["t"] / 2, yc + c["t"] / 2, c["z"][0], c["z"][1])
        plug = _box(p["x"][0], p["x"][1], yc - p["w"] / 2, yc + p["w"] / 2, p["z"][0], p["z"][1])
        out.append(_fuse([cable, plug]))
    return out


def _solenoid():
    """SMC SY3140-5MZ (24 VDC, M-plug with leads, body ported M5) on Lesker's base blocks, the exhaust silencer
    (axis +z) and the main-air push-in elbow (4 mm tube) with two port plugs, all from both drawing views."""
    s, v = SOL, VALVE
    parts = [
        _box(s["x0"] - 0.5, s["x1"], s["y_low0"] + 0.9, s["y_up0"], s["z_lo"], 0.0),       # lower block
        _box(s["x0"] - 0.5, s["x1"] - 0.9, s["y_low0"], s["y_low0"] + 0.9, s["z_lo"] + 0.9, 0.0),  # its chamfer
        _box(s["x0"] - 0.5, s["x1"], s["y_up0"], s["y_up1"], s["z_lo"], s["z_hi"]),        # upper block
        _box(v["x0"], v["x1"], s["y_up1"], s["y_gasket"], SZ(337.1), SZ(297.8)),           # valve gasket plate
        _box(v["x0"], v["x1"], s["y_gasket"], v["y1"], v["z0"], v["z1"]),                  # valve body
    ]
    pilot = (cq.Workplane("YZ").polyline([(s["y_gasket"], v["z1"]), (s["y_gasket"], SZ(293.6)),
                                          (FY(135.0), SZ(293.6)), (FY(135.0), SZ(298.3)), (FY(141.2), SZ(300.0)),
                                          (FY(141.2), v["z1"])]).close()
             .extrude(FX(182.7) - FX(173.1)).translate((FX(173.1), 0, 0)).val())
    xc0, xc1 = FX(173.1), FX(182.7)     # pilot, coil and M-plug width 10.0 (front view)
    blocks = _fuse(parts[:3])
    j0, j1 = FY(174.7), FY(173.8)
    joint = _box(s["x0"] + 0.5, s["x1"] + 1, j0, j1, s["z_lo"] - 1, s["z_hi"] + 1).cut(
        _box(s["x0"], s["x1"] - 0.4, j0 - 1, j1 + 1, s["z_lo"] + 0.4, s["z_hi"] - 0.4))
    step = _box(s["x0"] + 0.5, s["x1"] + 1, FY(160.4), s["y_up1"] + 1, s["z_lo"] - 1, s["z_hi"] + 1).cut(
        _box(s["x0"], s["x1"] - 0.4, FY(160.4) - 1, s["y_up1"] + 2, s["z_lo"] + 0.4, s["z_hi"] - 0.4))
    parts[:3] = [blocks.cut(joint, step)]
    body = parts.pop()   # valve body: grooves between its sections (side-view line pairs u 306.1/308.4, 326.5/328.8)
    for u0, u1, dep in ((305.6, 308.8, 0.15), (306.1, 308.4, 0.3), (326.1, 329.3, 0.15), (326.5, 328.8, 0.3),
                        (332.3, 332.6, 0.3)):
        ring = _box(v["x0"] - 1, v["x1"] + 1, s["y_gasket"] + 0.5, v["y1"] + 1, SZ(u1), SZ(u0)).cut(
            _box(v["x0"] + dep, v["x1"] - dep, s["y_gasket"], v["y1"] - dep, SZ(u1) - 1, SZ(u0) + 1))
        body = body.cut(ring)
    parts.append(body)
    screws = [_cz(1.55, FX(x), FY(151.9), SZ(281.5), SZ(281.5) + 0.8) for x in (174.75, 181.05)]   # two small
    #                                       round heads on the coil base (front view circles at y 151.9)
    parts += screws
    parts += [pilot,
              _box(xc0, xc1, s["y_gasket"], FY(147.6), SZ(293.6), SZ(281.5)),        # coil base
              _box(xc0, xc1, FY(147.6), FY(131.6), SZ(292.5), SZ(282.0)),            # coil
              _box(xc0, xc1, FY(150.3), FY(132.5), SZ(282.0), SZ(274.9)),            # M-plug connector
              _box(FX(174.0), FX(181.9), FY(132.5), FY(125.8), SZ(282.0), SZ(276.5)),   # M-plug top
              _box(FX(174.6), FX(181.3), FY(125.8), FY(121.0), SZ(281.6), SZ(276.9))]   # lead boot
    for x in LEADS["x"]:   # two flying leads (drawn straight up, 50 mm + 5 mm bare ends)
        parts.append(_cy(LEADS["d"] / 2, x, LEADS["z"], LEADS["y0"] - 0.2, LEADS["y1"]))
        parts.append(_cy(0.37, x, LEADS["z"], LEADS["y1"] - 0.1, LEADS["y2"]))
    sil = _cz(SILENCER["r"], SILENCER["x"], SILENCER["y"], 0.0, SILENCER["z1"] - 1.0)
    sil = _fuse([sil, cq.Solid.makeCone(SILENCER["r"], SILENCER["r"] - 1.0, 1.0,
                                        cq.Vector(SILENCER["x"], SILENCER["y"], SILENCER["z1"] - 1.0),
                                        cq.Vector(0, 0, 1))])
    slots = []   # 7 x 2 rows of exhaust windows each side, as the side view draws them
    for u0, u1 in ((278.7, 281.6), (282.5, 285.4), (286.3, 289.2), (290.2, 293.0), (294.0, 296.9), (297.8, 300.7),
                   (301.7, 304.5)):
        for ang in (30, -30, 150, -150):
            a = math.radians(ang)
            c = cq.Vector(SILENCER["x"] + (SILENCER["r"] - 0.5) * math.cos(a),
                          SILENCER["y"] + (SILENCER["r"] - 0.5) * math.sin(a), (SZ(u0) + SZ(u1)) / 2)
            b = cq.Solid.makeBox(2.4, 6.4, (u1 - u0) * S, cq.Vector(-1.2, -3.2, -(u1 - u0) * S / 2))
            slots.append(b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang).translate(c))
    parts.append(sil.cut(*slots))
    e = ELBOW
    elbow = [_cx(e["r"], e["y"], e["z"], s["x1"] - 0.2, FX(192.3)),                    # threaded stem
             cq.Workplane(cq.Plane((FX(192.3), e["y"], e["z"]), (0, 1, 0), (1, 0, 0)))
             .polygon(6, (172.6 - 161.5) * S).extrude((194.9 - 192.3) * S).val(),   # 10 A/F hex
             _cx(e["r"], e["y"], e["z"], FX(194.9), e["x_leg"]),                    # elbow body
             cq.Solid.makeSphere(e["r"], cq.Vector(e["x_leg"], e["y"], e["z"])),
             _cy((204.9 - 197.1) / 2 * S, e["x_leg"], e["z"], e["y"], e["top"]),     # tube leg
             _cy((204.96 - 197.04) / 2 * S, e["x_leg"], e["z"], e["top"], e["collar"])]  # release collar
    parts += elbow
    for u in (303.1, 331.8):   # two hex-socket port plugs on the base block (side view circles r 3.7 units)
        z = SZ(u)
        plug = _cx(3.7 * S, FY(167.1), z, s["x1"] - 0.1, s["x1"] + 0.4)
        plug = plug.cut(_hexagon(5.0, s["x1"] + 0.41, FY(167.1), z, "x", 2.5))
        parts.append(plug)
    return _fuse(parts)


# --------------------------------------------------------------------------------------------- gate
def gate_pose(open: bool = False, sealed: bool | None = None, lift: float | None = None):
    """(lift along +y, shift along +z) of the blade. Closing: blade travels down TRAVEL, then presses +z by
    SEAL_STROKE onto the seat (L-motion, manual p. 6); opening reverses it. `lift` (0..TRAVEL) gives an
    intermediate position with the blade retracted from the seat."""
    if lift is not None:
        return float(lift), -SEAL_STROKE
    if open:
        return TRAVEL, -SEAL_STROKE
    if sealed is None or sealed:
        return 0.0, 0.0
    return 0.0, -SEAL_STROKE


def _gate(open=False, sealed=None, lift=None):
    """304 stainless blade (buffed), FKM O-ring on the seat side, tab and 10 mm rod (O-ring shaft seal)."""
    dy, dz = gate_pose(open, sealed, lift)
    z1 = SEAT_Z - 0.5                     # sealing face, O-ring proud by 0.5 and touching the seat when sealed
    blade = _cz(GATE_D / 2, 0, 0, z1 - GATE_T, z1)
    tab = _box(-15, 15, GATE_D / 2 - 6, GATE_D / 2 + 12, z1 - GATE_T, z1)
    rod = _cy(5.0, 0, z1 - GATE_T / 2, GATE_D / 2 + 11.9, GATE_D / 2 + 200)
    groove_r = ORING_D / 2
    ring = cq.Solid.makeTorus(groove_r, ORING_CS / 2, cq.Vector(0, 0, z1 + 0.5 - ORING_CS / 2), cq.Vector(0, 0, 1))
    g = _fuse([blade, tab, rod, ring])
    return g.translate(cq.Vector(0, dy, dz))


# --------------------------------------------------------------------------------------------- API
def reconstruction(part: str = "body", open: bool = False, sealed: bool | None = None,
                   lift: float | None = None, cb_d: float = CB_D, threads: bool = False) -> cq.Workplane:
    """part: body (default), gate, housing, switches, solenoid, connectors, assembly (body and gate) or full
    (assembly and the switch cables with their plugs); open/sealed/lift set the
    gate pose (gate_pose); cb_d is the counterbore diameter (CB_D_DRAWN for the drawing-true 70.04); threads=True
    draws the eight M8 tapped holes' threads (M8_INT)."""
    if part == "gate":
        return _wp(_gate(open, sealed, lift))
    if part == "housing":
        return _wp(_housing(cb_d, threads))
    if part == "switches":
        return _wp(*_switches())
    if part == "solenoid":
        return _wp(_solenoid())
    if part == "connectors":
        return _wp(*_connectors())
    if part in ("body", "assembly", "full"):
        body = _fuse([_housing(cb_d, threads), *_switches(), _solenoid()])
        if part == "assembly":
            return _wp(body, _gate(open, sealed, lift))
        if part == "full":
            return _wp(body, _gate(open, sealed, lift), *_connectors())
        return _wp(body)
    raise ValueError(f"part must be body, gate, housing, switches, solenoid, connectors, assembly or full: {part}")


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    for kw in (dict(), dict(part="gate", open=True), dict(part="gate"), dict(part="body")):
        wp, used = build(**kw) if kw else build()
        v = wp.val()
        print(PN, kw or "default", used, "solids", len(v.Solids()), "valid", v.isValid(),
              round(v.Volume() / 1000, 1), "cm3")
