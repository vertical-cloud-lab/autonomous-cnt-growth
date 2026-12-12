"""CI Precision MK2-M5 recording microbalance head: photo reconstruction (no drawing or CAD is published).

Every number below was measured from the maker's photos by the scripts in recon/ (camera calibration
against the DISBAL controller, a joint fit of two views, and the published 80 mm hang-down spacing for the
absolute scale), or is a published value, or is marked as estimated or guessed. RECONSTRUCTION.md and
part.yaml give the method, the uncertainty of each value and what is still guessed.

Part frame: origin at the center of the base plate's underside (the mounting face), +Z up, X along the
plate's long side and the balance beam (the sample hang-down at +X, the counterweight at -X), the two
connectors on the -X face, +Y toward the plate's back (the NW10 port side).

    build("auto") -> (workplane, "drawing")     the covered head, as installed
    drawing_open()                              the cover and its base ring lifted 70 mm, movement and beam visible
    parts(state)                                {name: (workplane, color)} for colored renders
"""
from __future__ import annotations

import math
import sys

import numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

# ---------------------------------------------------------------- published values (matched exactly)
S_HANG = 80.0          # hang-down spacing: datasheet DataRM V1.0 (Aug 2012) arm radius 40 mm
NW10_OD = 30.0         # Edwards NW10 vacuum flange (ISO 2861 KF10): 30 mm OD, 10 mm bore
NW10_BORE = 10.0

# ---------------------------------------------------------------- measured (recon/results/*.json; 1-sigma in brackets)
W, D, T = 169.67, 125.84, 18.93          # base plate (+-1.0, +-0.9, +-0.16)
XC, YC = -0.40, 0.41                     # cover axis (+-0.2; Y fixed by the clamp blocks' symmetry, +-1.5)
R_COVER, Z_COVER_TOP = 59.45, 79.93      # cover outer radius (+-0.4) and top height above the mounting face (+-0.5)
Z_COVER_BOT = T + 10.10                  # cover's lower edge (+-0.3; joint fit 10.18, circle fit 10.05)
R_RING, H_RING = 60.2, 5.2               # base ring flange: outer radius (+-0.8) and height above the plate (+-0.3)
R_SPIGOT = 56.3                          # band between the flange top and the cover (+-0.7), ring_circles.json
XB, YB = -0.35, -18.29                   # beam center: X on the cover axis (+-2, assumed), Y +-0.4
HOLES = [(-74.95, -51.22), (-74.95, 30.56), (74.95, -51.22), (74.95, 30.56)]  # -X pair measured in P1 (+-1); +X mirrored
# (P8 shows the +X back hole at X 74.1 to 74.8, Y 30.2 to 31.2: measure_p8.py mount_holes; the +X front one is unseen)
HOLE_D = 7.3                             # (+-0.4) through, for M6
BLOCK_L, BLOCK_W, BLOCK_H = 15.9, 12.1, 9.0   # clamp blocks: radial length, width, height (+-0.8, +-0.6, +-0.3)
BLOCK_R_IN = 62.6                        # inner end from the cover axis (+-1.0)
TOE_R_IN = 59.0                          # toe over the ring's flange (guessed: the flange's top is 4 mm wide)
BLOCK_AZ = (-132.2, -47.8, 41.0, 139.0)  # about the cover axis: front pair and back-left measured, back-right mirrored
CONN_YZ = [(42.20, 9.48), (7.19, 9.42)]   # connector axes on the -X face: face ellipses fitted in P1, at the standoff below
                                          # (Y +-1.5 and Z +-0.5 across the ray; along it, Y -3.2 and Z +1.27 per mm of standoff)
CONN_FACE_D = 15.85                      # connector face (outer rim) diameter (+-0.4; 15.7 and 16.0; insert 14.1)
# NW10 port: its depth along the P1 camera ray is loose (back-projection from the 30 mm OD at t = 0, arc fit at t = 1,
# 33.3 mm apart). The silhouette fit against SAM 2.1's mask, constrained to clear the +X fitting that hides the
# flange's right side, gives t = 0.28 (recon/results/nw10_silhouette.json).
NW_XY = (21.74, 8.67)                    # (+-17 along the P1 ray (0.35, 0.83, -0.43), +-1.5 across it)
Z_NW_SEAL = -51.75 - 3.28                # sealing face (the vacuum_port datum): where the fit put it, flange top -51.75
                                         # (+-7 along the ray) less its back-projected rim 3.28 (+-1)
# ISO-KF NW10 flange (MKS ISO-KF data sheet, Figure 1, NW 10: rim .12 in. (3), back taper 15 deg from the face plane,
# face counterbore .48 in. (12) x .10 in. (2.5) deep for the centering ring); the rim and taper drawn until issue 48
# were the photo fit's 3.28 and a guessed 33 deg (4.2 mm rise), the counterbore a guessed 15 x 0.5
NW_RIM = 3.0
NW_TAPER = 15.0
NW_CB_D, NW_CB_DEPTH = 12.0, 2.5
Z_NW_TOP = Z_NW_SEAL + NW_RIM            # flange top (rim back), -52.03: the sealing face stays put
NW_TUBE_D = 13.3                         # (+-1; from the tube-to-flange width ratio 0.444)
# S35 male fittings (P1 limb and arc fit at the final scale, scale.json "fittings")
Z_JUNCTION, R_BALL = -38.15, 15.99       # cone-to-body junction height and body radius (+-0.4, +-0.4)
Z_ORING_TOP, Z_ORING_BOT, R_ORING = -48.65, -53.12, 15.89   # O-ring band and outer radius (+-0.3, +-0.3, +-0.2)
S35_R = 17.5                             # published: S35 socket sphere, 35 mm; the O-ring meets it 24.8 deg below
Z_S35_CENTER = (Z_ORING_TOP + Z_ORING_BOT) / 2 + math.sqrt(S35_R ** 2 - R_ORING ** 2)   # its equator (derived)

# ---------------------------------------------------------------- estimated or guessed (see part.yaml)
COVER_WALL = 4.15        # guessed so the cover's rim rests on the spigot (bore 55.3 under the spigot's 56.3)
RING_RI = 51.0           # guessed: the ring's bore; at least 50.2 so the posts (r 47.7 + 2.5, P8) pass through it
GASKET_CS = 1.6          # black line at the ring's foot: modeled as a 1.6 mm cord, 0.5 mm proud (estimated)
DISC_D, DISC_T = 32.0, 4.5     # fitting flange disc: 2011 close-up at the 80 mm scale (+-1.5)
DISC_GAP = 3.5                 # green flange O-ring between the plate and the disc (P3 close-up, +-1)
# clamp dogs (P3 close-up, 2011 shoot, scaled by the 32 mm disc; +-1.5): a stepped claw under the disc's rim, a
# threaded stud from the plate through it and a round barrel nut below
DOG_R_IN, DOG_R_OUT, DOG_W, DOG_H = 12.5, 29.5, 10.0, 11.2
DOG_STUD_R, DOG_STUD_D = 20.4, 5.0
DOG_NUT_D, DOG_NUT_H = 9.5, 6.0
DOG_AZ = 40.0                  # first dog of the +X fitting, deg from +X (+-15; P1 silhouette, recon/fit_dog_azimuth.py)
NECK_D, Z_NECK_BOT = 15.3, Z_JUNCTION + 10.8   # neck and cone (2011 close-up proportions, +-1.5)
Z_BALL_BOT = Z_ORING_BOT - 2.7     # rounded end below the O-ring (estimated)
CONN_STANDOFF = 12.0     # connector front face from the -X face (+-1.0): bodies centered in the plate's thickness; the flanges read
                         # 12.1 and 12.9 (measure_connectors.py)
# movement block, a 10.5 mm thick upright plate. P8 (cover off, P1's calibrated camera; recon/measure_p8.py) fits its
# X center, face Y, depth and height (+-0.4, +-0.6, +-1.0, +-0.6) with the width from P7 (+-0.4; P8 alone 61.8 +- 1)
MOVEMENT = (62.61, 10.52, 50.50)
MOVEMENT_XC, MOVEMENT_YF = -0.30, -10.84
# movement and beam from the cover-off front view P7 (recon/measure_p7.py -> p7_movement.json): across, the wires 80 mm
# apart; heights on P8's block height; perspective from the block's top edges (camera 0.78 m from the face) and
# the camera's height (0.2 m) from a plate screw seen in P7 and P8; the two scripts are run twice to agree
Z_BEAM = T + 30.92       # height of the beam's ends, where the wire arms leave (+-0.7; P8's hooks give 30.4 and 31.5)
BEAM_L = 68.14           # lattice beam length (+-0.4)
BEAM_END_H, BEAM_MID_H = 7.24, 13.36  # arm depth at the end and at the pivot; the top chord is straight
Z_COIL, R_COIL = T + 25.96, 19.62    # coil disc center and radius (39.23 mm across)
COIL_PROUD = 4.0                     # the coil disc stands proud of the block's face (P8 shows its near rim; depth guessed)
STRIP_W, Z_STRIP = 5.61, (T + 9.16, T + 48.44)   # vertical pivot strip and its three screws
Z_STRIP_SCREWS = (T + 44.79, T + 38.14, T + 13.02)
# two upright posts beside the movement (P8: bases back-projected onto the plate top, +-1.0 in X and +-2.4 in Y;
# heights 50.97 and 50.61 +-0.8 from the vertical line through each base; 4.9 and 5.0 across)
POSTS = ((-32.75, 34.19), (46.21, 10.31))
POST_D, POST_H = 5.0, 50.8
# yellow board behind the block: only a sliver above the block's back-top edge is seen, in P8 and in P7; the two views
# place it (measure_board.py: rows above the edge in each, and the ends, which slide with depth in P8 but not in P7)
BOARD_X = (-21.53, 20.20)                              # ends (+-0.2)
BOARD_Y = MOVEMENT_YF + MOVEMENT[1] + 15.85            # front face, 15.85 +- 0.7 behind the block's back face
BOARD_TOP = T + MOVEMENT[2] - 2.38                     # top, 2.38 +- 0.2 below the block's top
BOARD_T = 1.6                                          # guessed (a circuit board); modeled standing on the plate

COLORS = {"plate": "#c4c7cb", "cover": "#d0d3d7", "ring": "#c3c6ca", "blocks": "#b0b3b7", "screws": "#6e7175",
          "connectors": "#b9b9b2", "fittings": "#c8cbcf", "orings_black": "#202020", "gasket": "#1a1a1a", "oring_green": "#2f7d4f",
          "dogs": "#8a8d91", "nw10": "#c0c3c7", "movement": "#a4a7ab", "beam": "#d4af37", "coil": "#b08d57",
          "wires": "#444444", "posts": "#76797d", "board": "#d2cc3a"}


def _torus(r_mean: float, r_cs: float, z: float, x: float = 0.0, y: float = 0.0) -> cq.Workplane:
    s = cq.Solid.makeTorus(r_mean, r_cs, cq.Vector(x, y, z), cq.Vector(0, 0, 1))
    return cq.Workplane("XY").add(s)


def _rot_about(wp: cq.Workplane, az_deg: float, cx: float, cy: float) -> cq.Workplane:
    return wp.rotate((0, 0, 0), (0, 0, 1), az_deg).translate((cx, cy, 0))


def plate() -> cq.Workplane:
    p = L.box(-W / 2, W / 2, -D / 2, D / 2, 0.0, T).edges("|Z").chamfer(0.5)
    for x, y in HOLES:
        p = p.cut(L.cyl(HOLE_D / 2, -1, T + 1, x, y))
    for x in (XB - S_HANG / 2, XB + S_HANG / 2):        # hang-down wire bores
        p = p.cut(L.cyl(3.0, -1, T + 1, x, YB))
    p = p.cut(L.cyl(NW10_BORE / 2, -1, T + 1, *NW_XY))   # NW10 port bore
    for y, z in CONN_YZ:                                 # connector cut-outs in the -X face
        p = p.cut(cq.Workplane("YZ").circle(6.5).extrude(10.0).translate((-W / 2, y, z)))
    return p


def ring() -> cq.Workplane:
    """Cover's base ring: a flange on the plate and a narrower band up to the cover's lower edge (P1 circles).
    It comes off with the cover (the cover-off photo P7 shows a bare plate); the block toes clamp the flange."""
    flange = L.ring(R_RING, RING_RI, T, T + H_RING).edges(">Z").chamfer(0.4)
    spigot = L.ring(R_SPIGOT, RING_RI, T + H_RING, Z_COVER_BOT)
    r = flange.union(spigot)
    r = r.cut(L.ring(R_RING + 0.1, R_RING - 1.1, T - 0.1, T + GASKET_CS))       # gasket groove at the foot
    return r.translate((XC, YC, 0))


def gasket() -> cq.Workplane:
    return _torus(R_RING - 0.3, GASKET_CS / 2, T + GASKET_CS / 2, XC, YC)


def cover() -> cq.Workplane:
    c = L.cyl(R_COVER, Z_COVER_BOT, Z_COVER_TOP, XC, YC).faces(">Z").edges().fillet(1.2)
    return c.cut(L.cyl(R_COVER - COVER_WALL, Z_COVER_BOT - 1, Z_COVER_TOP - 3.0, XC, YC))


def clamp_blocks() -> tuple[cq.Workplane, cq.Workplane]:
    """Four blocks on the plate's diagonals about the cover axis, each with a screw and washer (P1, P7). The body's
    inner end stands 2.4 mm off the ring's flange (P1); a toe at the top reaches over the flange (stepped in P7)."""
    blocks, screws = None, None
    r_in = BLOCK_R_IN
    for az in BLOCK_AZ:
        b = L.box(r_in, r_in + BLOCK_L, -BLOCK_W / 2, BLOCK_W / 2, T, T + BLOCK_H)
        b = b.union(L.box(TOE_R_IN, r_in + 0.5, -BLOCK_W / 2, BLOCK_W / 2, T + H_RING, T + BLOCK_H)).edges("|Z").fillet(0.4)
        b = b.cut(L.box(r_in + 9.0, r_in + 13.5, -1.6, 1.6, T + BLOCK_H - 2.0, T + BLOCK_H + 1))  # slot (P1)
        s = L.cyl(4.5, T + BLOCK_H, T + BLOCK_H + 0.8, r_in + 5.5, 0.0)          # washer
        s = s.union(L.cyl(3.5, T + BLOCK_H + 0.8, T + BLOCK_H + 3.4, r_in + 5.5, 0.0).faces(">Z").edges().fillet(0.8))
        s = s.cut(L.box(r_in + 5.5 - 0.5, r_in + 5.5 + 0.5, -4, 4, T + BLOCK_H + 2.6, T + BLOCK_H + 4))
        b, s = _rot_about(b, az, XC, YC), _rot_about(s, az, XC, YC)
        blocks = b if blocks is None else blocks.union(b)
        screws = s if screws is None else screws.union(s)
    return blocks, screws


def connectors() -> cq.Workplane:
    out = None
    x0 = -W / 2
    for y, z in CONN_YZ:
        nut = cq.Workplane("YZ").polygon(6, 19.6).extrude(-2.5)
        body = cq.Workplane("YZ").circle(6.5).extrude(-CONN_STANDOFF + 3.0).translate((-2.5, 0, 0))
        stem = cq.Workplane("YZ").circle(6.5).extrude(10.0)                       # threaded body in the plate
        coup = cq.Workplane("YZ").circle(CONN_FACE_D / 2).extrude(-7.0).translate((-CONN_STANDOFF + 7.0, 0, 0))
        knurl = None
        for i in range(24):
            a = 2 * math.pi * i / 24
            g = cq.Workplane("YZ").circle(0.45).extrude(-5.0).translate(
                (-CONN_STANDOFF + 6.0, (CONN_FACE_D / 2) * math.cos(a), (CONN_FACE_D / 2) * math.sin(a)))
            knurl = g if knurl is None else knurl.union(g)
        insert = cq.Workplane("YZ").circle(5.5).extrude(1.0).translate((-CONN_STANDOFF, 0, 0))
        c = nut.union(body).union(stem).union(coup).cut(knurl).cut(insert)
        c = c.translate((x0, y, z))
        out = c if out is None else out.union(c)
    return out


def s35_fitting(x: float) -> dict[str, cq.Workplane]:
    """One S35 male O-ring ball fitting, its flange O-ring and its two clamp dogs, on the axis (x, YB)."""
    z_d = -DISC_GAP                                     # disc top; the green O-ring fills the gap to the plate
    r_groove = R_ORING - (Z_ORING_TOP - Z_ORING_BOT)    # O-ring groove floor (the cord sits on it)
    prof = [(3.0, z_d), (DISC_D / 2, z_d), (DISC_D / 2, z_d - DISC_T), (NECK_D / 2, z_d - DISC_T),
            (NECK_D / 2, Z_NECK_BOT), (R_BALL, Z_JUNCTION), (R_BALL, Z_ORING_TOP), (r_groove, Z_ORING_TOP),
            (r_groove, Z_ORING_BOT), (R_BALL - 1.5, Z_ORING_BOT), (6.0, Z_BALL_BOT), (3.0, Z_BALL_BOT)]
    body = L.revolve_profile(prof).translate((x, YB, 0))
    o_black = _torus(R_ORING - (Z_ORING_TOP - Z_ORING_BOT) / 2, (Z_ORING_TOP - Z_ORING_BOT) / 2,
                     (Z_ORING_TOP + Z_ORING_BOT) / 2, x, YB)
    o_green = _torus(DISC_D / 2 - 1.25 - 0.25, DISC_GAP / 2, -DISC_GAP / 2, x, YB)
    dogs = None
    for sgn in (-1, 1):
        z_lip = -DISC_GAP - DISC_T                      # the disc's lower face: the claw's lip pushes it up
        z_bot = -DISC_GAP - DOG_H
        claw = L.box(DOG_R_IN, DOG_R_OUT, -DOG_W / 2, DOG_W / 2, z_bot, -DISC_GAP)
        claw = claw.cut(L.box(DOG_R_IN - 0.5, DISC_D / 2 + 0.5, -DOG_W, DOG_W, z_lip, 0.1))  # step over the disc's rim
        claw = claw.edges("|Y").fillet(0.8)
        stud = L.cyl(DOG_STUD_D / 2, z_bot - DOG_NUT_H, 0.0, DOG_STUD_R, 0.0)        # threaded stud into the plate
        nut = L.cyl(DOG_NUT_D / 2, z_bot - DOG_NUT_H, z_bot, DOG_STUD_R, 0.0).edges("<Z").chamfer(0.6)  # barrel nut
        dog = claw.union(stud).union(nut)
        az = (DOG_AZ if x > XB else 180.0 - DOG_AZ) + (180.0 if sgn < 0 else 0.0)   # mirrored about the beam center
        dog = dog.rotate((0, 0, 0), (0, 0, 1), az)
        dog = dog.translate((x, YB, 0))
        dogs = dog if dogs is None else dogs.union(dog)
    hook = L.cyl(0.4, Z_BALL_BOT - 9.0, Z_BALL_BOT, x, YB).union(_torus(1.8, 0.4, Z_BALL_BOT - 10.6, x + 1.8, YB)
                                                                .rotate((x, YB, 0), (x, YB + 1, 0), 0))
    return {"fittings": body, "orings_black": o_black, "oring_green": o_green, "dogs": dogs, "wires": hook}


def nw10_port() -> cq.Workplane:
    z_seal = Z_NW_TOP - NW_RIM
    z_back = Z_NW_TOP + (NW10_OD / 2 - 8.6) * math.tan(math.radians(NW_TAPER))   # the 15 deg taper ends at r 8.6
    prof = [(NW10_BORE / 2, 0.0), (10.0, 0.0), (10.0, -3.0), (NW_TUBE_D / 2, -3.0), (NW_TUBE_D / 2, z_back),
            (8.6, z_back), (NW10_OD / 2, Z_NW_TOP), (NW10_OD / 2, z_seal), (NW_CB_D / 2, z_seal),
            (NW_CB_D / 2, z_seal + NW_CB_DEPTH), (NW10_BORE / 2, z_seal + NW_CB_DEPTH)]
    return L.revolve_profile(prof).translate((NW_XY[0], NW_XY[1], 0))


def _lattice_beam() -> cq.Workplane:
    """Gold lattice beam (P7, cover off, front view): two rectangular arms with an X-braced inner panel and an open
    outer panel, joined by continuous chords; local frame with the pivot at the origin, 1 mm thick in +Y."""
    t, top = 1.2, BEAM_END_H / 2
    x_in, x_post, x_end = 10.5, 25.1, BEAM_L / 2

    def zb(x):                                            # bottom chord: deepest at the pivot, sloping to the ends
        u = (abs(x) - x_in) / (x_end - x_in)
        return top - BEAM_MID_H + u * (BEAM_MID_H - BEAM_END_H) if abs(x) > x_in else top - BEAM_MID_H
    outline = [(-x_end, top), (x_end, top), (x_end, zb(x_end)), (x_in, zb(x_in)), (-x_in, zb(x_in)), (-x_end, zb(x_end))]
    beam = cq.Workplane("XZ").polyline(outline).close().extrude(-1.0)
    cut = None
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (x_in + t), sx * (x_post - t / 2)))
        xm = (x0 + x1) / 2
        inner = [(x0, zb(x0) + t), (x1, zb(x1) + t), (x1, top - t), (x0, top - t)]
        zm = np.mean([q[1] for q in inner])
        for i in range(4):                                            # four openings between the X diagonals
            tri = [inner[i], inner[(i + 1) % 4], (xm, zm)]
            c = np.mean(tri, axis=0)
            tri = [tuple(c + 0.72 * (np.array(v) - c)) for v in tri]
            o = cq.Workplane("XZ").polyline(tri).close().extrude(-3.0).translate((0, -1.0, 0))
            cut = o if cut is None else cut.union(o)
        x2, x3 = sorted((sx * (x_post + t / 2), sx * (x_end - t)))
        quad = [(x2, zb(x2) + t), (x3, zb(x3) + t), (x3, top - t), (x2, top - t)]
        o = cq.Workplane("XZ").polyline(quad).close().extrude(-3.0).translate((0, -1.0, 0))   # open end panel
        cut = cut.union(o)
    beam = beam.cut(cut)
    beam = beam.cut(L.box(-x_in + t / 2, x_in - t / 2, -1.0, 2.0, zb(0) + t, top - t))   # behind the pivot strip
    return beam


def movement() -> dict[str, cq.Workplane]:
    mw, md, mh = MOVEMENT
    x0, y_front = MOVEMENT_XC, MOVEMENT_YF
    blk = L.box(x0 - mw / 2, x0 + mw / 2, y_front, y_front + md, T, T + mh).edges("|Y").fillet(1.0)
    ym = y_front + md / 2
    blk = blk.cut(L.cyl(4.0, T + mh - 3, T + mh + 1, x0 - mw / 2 + 9, ym)).cut(L.cyl(4.0, T + mh - 3, T + mh + 1, x0 + mw / 2 - 9, ym))
    coil = (cq.Workplane("XZ").circle(R_COIL).extrude(COIL_PROUD)        # XZ extrudes toward -Y: proud of the face
            .translate((XB, y_front, Z_COIL)))
    posts = None
    for px, py in POSTS:
        p = L.cyl(POST_D / 2, T, T + POST_H - POST_D / 4, px, py).union(
            cq.Workplane("XY").sphere(POST_D / 2).translate((px, py, T + POST_H - POST_D / 2)).intersect(
                L.cyl(POST_D / 2, T + POST_H - POST_D / 2, T + POST_H, px, py)))
        posts = p if posts is None else posts.union(p)
    yb = YB + 0.5
    beam = _lattice_beam().translate((XB, yb, Z_BEAM))
    strip = L.box(XB - STRIP_W / 2, XB + STRIP_W / 2, YB - 0.5, YB + 0.5, *Z_STRIP)          # pivot strip (P7)
    for zs in Z_STRIP_SCREWS:
        strip = strip.union(cq.Workplane("XZ").circle(2.25).extrude(1.0).translate((XB, YB - 0.5, zs)))
    wires = None
    for sx in (-1, 1):
        xw = XB + sx * S_HANG / 2
        arm = cq.Workplane("YZ").circle(0.35).extrude(sx * 6.0).translate((XB + sx * BEAM_L / 2, YB, Z_BEAM))
        loop = _torus(1.6, 0.35, 0.0).rotate((0, 0, 0), (1, 0, 0), 90).translate((xw, YB, Z_BEAM - 1.6))
        wire = L.cyl(0.25, -2.0, Z_BEAM - 3.2, xw, YB)
        w = arm.union(loop).union(wire)
        wires = w if wires is None else wires.union(w)
    board = L.box(BOARD_X[0], BOARD_X[1], BOARD_Y, BOARD_Y + BOARD_T, T, BOARD_TOP)
    return {"movement": blk, "coil": coil, "beam": beam, "wires": wires, "screws": strip, "posts": posts, "board": board}


def parts(state: str = "covered") -> dict[str, tuple[cq.Workplane, str]]:
    """Colored sub-assemblies. state: 'covered' (as installed) or 'open' (cover lifted 70 mm)."""
    blocks, screws = clamp_blocks()
    out = {"plate": plate(), "ring": ring(), "gasket": gasket(), "blocks": blocks, "screws": screws, "connectors": connectors(),
           "nw10": nw10_port()}
    for x in (XB - S_HANG / 2, XB + S_HANG / 2):
        for k, v in s35_fitting(x).items():
            out[k] = v if k not in out else out[k].union(v)
    cov = cover()
    if state == "open":
        cov = cov.translate((0, 0, 70.0))
        out["ring"] = out["ring"].translate((0, 0, 70.0))
        out["gasket"] = out["gasket"].translate((0, 0, 70.0))
        for k, v in movement().items():
            out[k] = v if k not in out else out[k].union(v)
    out["cover"] = cov
    return {k: (v, COLORS[k]) for k, v in out.items()}


def _assemble(state: str) -> cq.Workplane:
    shapes = []
    for wp, _ in parts(state).values():
        shapes += [v for v in wp.vals() if isinstance(v, cq.Shape)]
    return cq.Workplane("XY").add(cq.Compound.makeCompound(shapes))


def drawing() -> cq.Workplane:
    return _assemble("covered")


def drawing_open() -> cq.Workplane:
    return _assemble("open")


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


Z_S35 = Z_ORING_BOT
DATUMS = {
    "sample_port": {"origin": (XB + S_HANG / 2, YB, Z_BALL_BOT), "normal": (0.0, 0.0, -1.0),
                    "note": "S35 O-ring ball (male) on the sample hang-down axis; the glass socket seats on the O-ring "
                            f"(band Z {Z_ORING_TOP} to {Z_ORING_BOT}); axis 80 mm from counter_port (published)"},
    "counter_port": {"origin": (XB - S_HANG / 2, YB, Z_BALL_BOT), "normal": (0.0, 0.0, -1.0),
                     "note": "S35 O-ring ball (male) on the counterweight hang-down axis"},
    "sample_s35_seat": {"origin": (XB + S_HANG / 2, YB, Z_S35_CENTER), "normal": (0.0, 0.0, -1.0),
                        "note": f"center of the S35 socket's 35 mm sphere when seated (published size); the O-ring "
                                f"(outer radius {R_ORING}) meets it {math.degrees(math.asin((Z_S35_CENTER - (Z_ORING_TOP + Z_ORING_BOT) / 2) / S35_R)):.1f} deg below its equator"},
    "counter_s35_seat": {"origin": (XB - S_HANG / 2, YB, Z_S35_CENTER), "normal": (0.0, 0.0, -1.0),
                         "note": "as sample_s35_seat, on the counterweight side"},
    "vacuum_port": {"origin": (NW_XY[0], NW_XY[1], Z_NW_TOP - NW_RIM), "normal": (0.0, 0.0, -1.0),
                    "note": "NW10 (KF10) sealing face, 30 mm OD (published flange type); position +-1.5 mm across P1's "
                            "camera ray but +-17 mm along it (direction 0.35, 0.83, -0.43): the weakest mating datum"},
    "mounting_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
                      "note": "base plate underside; the fittings and the NW10 port hang below it"},
    **{f"mount_hole_{i + 1}": {"origin": (x, y, 0.0), "normal": (0.0, 0.0, -1.0),
                               "note": f"through hole {HOLE_D} mm (M6); " + ("measured" if x < 0 else "mirrored; P8 confirms it to about 1 mm" if y > 0 else "mirrored, not seen")}
       for i, (x, y) in enumerate(HOLES)},
    "cover_top": {"origin": (XC, YC, Z_COVER_TOP), "normal": (0.0, 0.0, 1.0),
                  "note": "the cover with its base ring lifts straight up once the four block screws are loosened; "
                          "allow 70 mm (the posts inside stand 50.8 mm above the plate top, P8)"},
    "connector_a": {"origin": (-W / 2 - CONN_STANDOFF, CONN_YZ[0][0], CONN_YZ[0][1]), "normal": (-1.0, 0.0, 0.0),
                    "note": "circular DIN-style socket, about 17 mm face; balance or temperature-control cable"},
    "connector_b": {"origin": (-W / 2 - CONN_STANDOFF, CONN_YZ[1][0], CONN_YZ[1][1]), "normal": (-1.0, 0.0, 0.0),
                    "note": "circular DIN-style socket, about 17 mm face; the other of the two DISBAL cables"},
}


if __name__ == "__main__":
    wp, used = build("drawing")
    print(used, [round(v, 1) for v in L.bbox_dims(wp)])
