"""ConFlat (CF) knife-edge flange, gasket and joint geometry shared by the Kurt J. Lesker CF parts.

Reconstruction 11 (2026-12-10). Units mm. Frame of a flange: axis z, the sealing (knife-edge) face at z = 0,
the body toward -z. Bolt holes straddle +x (centers at (i + 1/2) * 360/n degrees), as in
standards/vacuum_flanges.py, so each part's xref datum still says where its holes are.

Where the numbers come from (each part.yaml lists them with uncertainties; ../RECONSTRUCTION.md has the
sources):
- ISO/TS 3669-2:2007, Table 1 and Figures 2 to 4 (public preview): recess and knife-edge diameters, knife tip
  0.65 +/- 0.05 below the face, outer flank 20 degrees from the face, inner flank 2 to 40 degrees from the
  axis, gasket 2 +/- 0.1 thick, leak-check grooves between bolt holes.
- Lesker's own tessellated models of these parts, read from its public 3D viewer as check-only references
  (kept out of the repo, never rendered or published). Every inch value below was measured on them:
  depths from planar faces, diameters from vertex radii seen over many angles (about +/-0.01 mm against the
  model). On the mating features they agree with ISO/TS 3669-2 within 0.06 mm.
- Lesker's CF technical note: tighten "until the flange faces meet", so a made-up joint has zero face gap.
Details under 0.3 mm (the 0.010 in. rounds, the recess-corner undercut, a weld relief at the socket top) are
drawn as chamfers or left out; ../RECONSTRUCTION.md lists each one.
"""
from __future__ import annotations

import math

import cadquery as cq

IN = 25.4
TAN20 = math.tan(math.radians(20.0))     # outer flank: 20 degrees from the face plane (ISO Figure 2; measured 20.0)
MADE_UP_GAP = 0.0                        # Lesker: tighten until the flange faces meet


def _in(x: float) -> float:
    return round(x * IN, 4)


# Knife-edge face as made by Lesker (both sizes). tip_z: knife tip below the face; floor_z: inner floor below
# the face; inner: inner-flank angle from the axis (measured 20.0, ISO allows 2 to 40); recess_d: gasket recess.
SIZES = {
    "DN40CF": dict(
        nominal_od=69.85, od=_in(2.720), t=_in(0.500), chamfer=_in(0.020), od_groove_r=_in(0.020),
        od_groove_depth=_in(0.010),
        bc=_in(2.312), n=6, hole=_in(0.265), hole_ch=_in(0.020),
        recess_d=_in(1.900), tip_d=_in(1.650), tip_z=_in(0.026), floor_z=_in(0.046), inner=20.0,
        bore=_in(1.440), bore_round=_in(0.010), socket_d=_in(1.5101), socket_l=_in(0.291), socket_ch=_in(0.020),
        slot_angles=(0.0, 180.0), slot_r=_in(0.09375), slot_depth=_in(0.031),   # 3/16 in. round bottom (VacuCAD STEP; was 0.186 from the mesh)
        thread="1/4-28", pitch=IN / 28, tap_drill=_in(0.2113), drill_depth=_in(0.4715), thread_depth=_in(0.375),
        csk_d=_in(0.250),
        gasket=(_in(1.8951), _in(1.4501), _in(0.080)),
        tube=(_in(1.500), _in(0.065)),
        rot=dict(t=_in(0.500), cb_d=_in(1.9019), cb_l=_in(0.300), cb_round=_in(0.010), back_d=_in(1.780),
                 back_ch=_in(0.020), ring_od=_in(1.898), tip_z=_in(0.025), floor_z=_in(0.045),
                 flank_end_d=_in(1.878), sock_d=_in(1.520), sock_l=_in(0.091), sock_ch=_in(0.020)),
    ),
    "DN63CF": dict(
        nominal_od=114.30, od=_in(4.470), t=_in(0.680), chamfer=_in(0.020), od_groove_r=_in(0.040),
        od_groove_depth=_in(0.010),
        bc=_in(3.628), n=8, hole=_in(0.332), hole_ch=_in(0.020),
        recess_d=_in(3.250), tip_d=_in(3.040), tip_z=_in(0.026), floor_z=_in(0.046), inner=20.0,
        bore=_in(2.440), bore_round=_in(0.010), socket_d=_in(2.510), socket_l=_in(0.305), socket_ch=_in(0.020),
        slot_angles=(90.0, 270.0), slot_r=_in(0.09375), slot_depth=_in(0.031),  # 3/16 in. (VacuCAD STEP and DXF; was 0.163 from the mesh)
        # 5/16-24 blind taps are not on any part of this set: I drill, depth 1.5 D, assumed by analogy
        thread="5/16-24", pitch=IN / 24, tap_drill=_in(0.272), drill_depth=_in(0.560), thread_depth=_in(0.469),
        csk_d=_in(0.3125),
        gasket=(_in(3.2409), _in(2.5060), _in(0.080)),
        tube=(_in(2.500), _in(0.065)),
        rot=dict(t=_in(0.750), cb_d=_in(3.2499), cb_l=_in(0.500), cb_round=_in(0.010), back_d=_in(2.8501),
                 back_ch=0.0, ring_od=_in(3.246), tip_z=_in(0.026), floor_z=_in(0.046),
                 flank_end_d=_in(3.246), sock_d=_in(2.520), sock_l=_in(0.125), sock_ch=0.0),
    ),
}

# Knife faces of Lesker's two viewports, measured on their own models (a different maker's drawing from Lesker's
# flanges): the VPZL-275Q's inner flank is vertical and its inner floor deeper; the VPZL-450's knife is 0.48 mm
# smaller than Lesker's DN63 flanges (and ISO's 77.20 +/- 0.1). The outer flank and tip depth are the same.
KNIVES = {
    "VPZL-275Q": dict(tip_d=_in(1.6501), tip_z=_in(0.026), floor_z=_in(0.051), inner=0.0, recess_d=_in(1.902)),
    "VPZL-450": dict(tip_d=_in(3.0211), tip_z=_in(0.026), floor_z=_in(0.046), inner=20.0, recess_d=_in(3.2499)),
}

# ISO/TS 3669-2:2007 Table 1 (mm), for the checks: recess l5 (+0.2/0), knife edge l6 (+/-0.1), holes, bolt circle
ISO = {"DN40CF": dict(od=69.9, recess_d=48.30, tip_d=41.90, bc=58.70, hole=6.8, t_min=12.5, ring_t_min=4.30),
       "DN63CF": dict(od=114.3, recess_d=82.50, tip_d=77.20, bc=92.20, hole=8.4, t_min=17.0, ring_t_min=6.40)}
ISO_TIP_Z = (0.60, 0.70)                 # Figure 2: 0.65 +/- 0.05 below the face (2007 corrigendum)


def size_of(size: str) -> dict:
    return SIZES[size]


def hole_angles(size: str) -> list[float]:
    n = SIZES[size]["n"]
    return [(i + 0.5) * 360.0 / n for i in range(n)]


def hole_points(size: str, bc: float | None = None) -> list[tuple[float, float]]:
    r = (bc or SIZES[size]["bc"]) / 2
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in hole_angles(size)]


def _rev(pts) -> cq.Workplane:
    """Revolve a closed (r, z) polygon about z (repeated points are dropped)."""
    q = []
    for p in pts:
        if not q or math.dist(p, q[-1]) > 1e-6:
            q.append(p)
    if math.dist(q[0], q[-1]) <= 1e-6:
        q.pop()
    return cq.Workplane("XZ").polyline(q).close().revolve(360, (0, 0, 0), (0, 1, 0))


def _wp(shapes) -> cq.Workplane:
    shapes = [s for s in shapes if s is not None]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(shapes)])


def knife(size: str, kind: str = "fixed", **over) -> dict:
    """Knife-edge face geometry: tip radius and depth, inner-flank base, wall radius and depth at the wall."""
    s = SIZES[size]
    k = dict(tip_d=s["tip_d"], tip_z=s["tip_z"], floor_z=s["floor_z"], inner=s["inner"], recess_d=s["recess_d"])
    if kind == "rotatable":
        r = s["rot"]
        k.update(tip_z=r["tip_z"], floor_z=r["floor_z"], recess_d=r["cb_d"])
    elif kind in KNIVES:
        k.update(KNIVES[kind])
    elif kind != "fixed":
        raise ValueError(kind)
    k.update(over)
    tip_r = k["tip_d"] / 2
    k["tip_r"] = tip_r
    k["base_r"] = tip_r - (k["floor_z"] - k["tip_z"]) * math.tan(math.radians(k["inner"]))
    k["wall_r"] = k["recess_d"] / 2
    k["wall_z"] = k["tip_z"] + (k["wall_r"] - tip_r) * TAN20      # the outer flank runs into the recess wall
    return k


def recess_cutter(k: dict, bore_r: float, bore_round: float = 0.0, top: float = 1.0) -> cq.Workplane:
    """The empty space above a knife-edge face (flange frame): the inner floor, the knife's two flanks and the
    gasket recess, from r = bore_r (0 for a blank) to the recess wall."""
    r0 = max(bore_r - 0.5, 0.0)
    pts = []
    if bore_r > 0:
        pts += [(r0, -k["floor_z"] - bore_round), (bore_r, -k["floor_z"] - bore_round)]
        pts += [(bore_r + bore_round, -k["floor_z"])]
    else:
        pts += [(0.0, -k["floor_z"])]
    pts += [(k["base_r"], -k["floor_z"]), (k["tip_r"], -k["tip_z"]), (k["wall_r"], -k["wall_z"]),
            (k["wall_r"], top), (r0, top)]
    return _rev(pts)


RELIEF_R, RELIEF_FLANK = 0.378, 32.0   # socket-floor relief groove: arc radius, lower flank from the axis (deg)


def relief_cutter(r_wall: float, z_floor: float) -> cq.Workplane:
    """Relief groove where a tube socket's wall meets its floor (the socket opens toward -z). On Lesker's detailed
    models (FN-0275's sockets, F0450XQF63's CF socket; same on DN40 and DN63): an arc of radius 0.378 centered on the
    wall line 0.378 below the floor, from the floor corner out to 0.378 deep, then a 32 degree flank tangent to it back
    to the wall, 1.09 below the floor. Circle fit rms 0.003 mm; the flank +-2 degrees."""
    R, th = RELIEF_R, math.radians(RELIEF_FLANK)
    cz = z_floor - R
    p1 = (r_wall + R * math.cos(th), cz - R * math.sin(th))
    z_end = p1[1] - (p1[0] - r_wall) / math.tan(th)
    mid = (r_wall + R * math.cos(math.radians(29.0)), cz + R * math.sin(math.radians(29.0)))
    prof = (cq.Workplane("XZ").moveTo(r_wall - 0.05, z_floor).lineTo(r_wall, z_floor).threePointArc(mid, p1)
            .lineTo(r_wall, z_end).lineTo(r_wall - 0.05, z_end).close())
    return prof.revolve(360, (0, 0, 0), (0, 1, 0))


def _hole_cutter(r: float, ch: float, z_top: float, z_bot: float, x: float, y: float) -> cq.Solid:
    """Through hole from z_top down to z_bot with ch x 45 degree chamfers at both ends."""
    h = z_top - z_bot
    c = cq.Solid.makeCylinder(r, h + 2, cq.Vector(x, y, z_bot - 1), cq.Vector(0, 0, 1))
    if ch > 0:
        top = cq.Solid.makeCone(r + ch + 0.5, r - 0.01, ch + 0.5 + 0.01, cq.Vector(x, y, z_top + 0.5),
                                cq.Vector(0, 0, -1))
        bot = cq.Solid.makeCone(r + ch + 0.5, r - 0.01, ch + 0.5 + 0.01, cq.Vector(x, y, z_bot - 0.5),
                                cq.Vector(0, 0, 1))
        c = c.fuse(top).fuse(bot)
    return c


def clearance_holes(size: str, z_top: float, z_bot: float, bc: float | None = None,
                    ch: float | None = None, hole: float | None = None) -> cq.Workplane:
    s = SIZES[size]
    ch = s["hole_ch"] if ch is None else ch
    return _wp([_hole_cutter((hole or s["hole"]) / 2, ch, z_top, z_bot, x, y) for x, y in hole_points(size, bc)])


def tapped_holes(size: str, z_face: float = 0.0, direction: float = -1.0) -> cq.Workplane:
    """Blind tapped holes from a face at z_face going along `direction` (-1: into -z): tap drill to the drill depth
    with a 118 degree point and a 90 degree entry countersink to the thread's major diameter. The thread is
    cosmetic (its depth is in SIZES and the part's DATUMS)."""
    s = SIZES[size]
    rd, dd = s["tap_drill"] / 2, s["drill_depth"]
    tip = rd / math.tan(math.radians(59.0))
    cut = []
    for x, y in hole_points(size):
        d = cq.Vector(0, 0, direction)
        o = cq.Vector(x, y, z_face - direction * 0.5)
        c = cq.Solid.makeCylinder(rd, dd + 0.5, o, d)
        c = c.fuse(cq.Solid.makeCone(rd, 0.0, tip, cq.Vector(x, y, z_face + direction * dd), d))
        cr = s["csk_d"] / 2
        c = c.fuse(cq.Solid.makeCone(cr + 0.5, rd - 0.01, cr + 0.5 - rd + 0.01, o, d))
        cut.append(c)
    return _wp(cut)


def leak_slots(size: str, k: dict, od: float, angles=None, r: float | None = None,
               depth: float | None = None) -> cq.Workplane:
    """Leak-check grooves across the sealing face from the recess to the OD: a round-bottomed groove (radius
    slot_r, depth slot_depth), cut along the radius at the given angles (between two bolt holes)."""
    s = SIZES[size]
    rs, d = r or s["slot_r"], depth or s["slot_depth"]
    out = []
    for a in (angles if angles is not None else s["slot_angles"]):
        u = cq.Vector(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        r0 = k["wall_r"] - 0.5
        out.append(cq.Solid.makeCylinder(rs, od / 2 - r0 + 2, u * r0 + cq.Vector(0, 0, rs - d), u))
    return _wp(out)


def od_groove(od: float, t: float, r: float, depth: float | None = None) -> cq.Workplane:
    """Arc groove around the OD at mid-thickness: an arc of radius r cut `depth` deep (None: r, a semicircle).
    On Lesker's own flange models (circle fits, rms 0.001 to 0.003 mm): DN40 r 0.020 in. x 0.010 in. deep (0.883
    wide), DN63 r 0.040 in. x 0.010 in. deep (1.341 wide); the VPZL-450 has r 0.041 in., the VPZL-275Q none."""
    depth = r if depth is None else depth
    return cq.Workplane("XY").newObject([cq.Solid.makeTorus(od / 2 + r - depth, r, pnt=cq.Vector(0, 0, -t / 2),
                                                            dir=cq.Vector(0, 0, 1))])


def disc(od: float, t: float, bore_r: float, ch: float, z0: float = 0.0) -> cq.Workplane:
    """Flat disc from z0 down to z0 - t, with 45 degree chamfers ch on both OD edges."""
    R = od / 2
    pts = [(bore_r, z0), (R - ch, z0), (R, z0 - ch), (R, z0 - t + ch), (R - ch, z0 - t), (bore_r, z0 - t)]
    return _rev(pts)


def fixed(size: str, bore: float | None = None, t: float | None = None, od: float | None = None,
          blank: bool = False, holes: str = "clear", socket: bool | tuple = True, slots: bool = True,
          groove: bool = True, knife_over: dict | None = None, simplified: bool = False,
          hole: float | None = None, hole_ch: float | None = None) -> cq.Workplane:
    """Fixed (one-piece) CF flange, face at z = 0, body to -t. holes: 'clear' (through, chamfered both ends),
    'tapped' (blind from the face) or 'none'. socket: True for the tube socket of this size, a (d, depth)
    tuple, or False. bore None: this size's bore. hole_ch: the clearance holes' 45 degree chamfer at both ends
    (None: this size's, or square-edged when simplified). simplified: the way some of Lesker's own models draw
    the flange (a flat recess floor at the inner-floor depth, no knife edge, square OD edges, no OD groove);
    only for comparing with those models, never for the instrument."""
    s = SIZES[size]
    t = t or s["t"]
    od = od or s["od"]
    bore_r = 0.0 if blank else (bore if bore is not None else s["bore"]) / 2
    k = knife(size, **(knife_over or {}))
    body = disc(od, t, 0.0, 0.0 if simplified else s["chamfer"])
    if simplified:
        groove = False
        body = body.cut(cq.Workplane("XY").circle(k["wall_r"]).extrude(k["floor_z"] + 1).translate((0, 0, -k["floor_z"])))
    else:
        body = body.cut(recess_cutter(k, bore_r, 0.0 if blank else s["bore_round"]))
    if bore_r > 0:
        body = body.cut(cq.Workplane("XY").circle(bore_r).extrude(t + 2).translate((0, 0, -t - 1)))
    if socket and not blank:
        sd, sl = (s["socket_d"], s["socket_l"]) if socket is True else socket
        if sd / 2 > bore_r + 0.05:
            sc = 0.0 if simplified else s["socket_ch"]      # Lesker's flat-recess STEPs leave the socket mouth sharp
            body = body.cut(_rev([(bore_r - 0.5, -t - 1), (sd / 2 + sc + 1, -t - 1), (sd / 2, -t + sc),
                                  (sd / 2, -t + sl), (bore_r - 0.5, -t + sl)]))
            if not simplified:
                body = body.cut(relief_cutter(sd / 2, -t + sl))
    if groove:
        body = body.cut(od_groove(od, t, s["od_groove_r"], s["od_groove_depth"]))
    if holes == "clear":
        ch = hole_ch if hole_ch is not None else (0.0 if simplified else None)
        body = body.cut(clearance_holes(size, 0.0, -t, ch=ch, hole=hole))
    elif holes == "tapped":
        body = body.cut(tapped_holes(size, 0.0, -1.0))
    if slots:
        body = body.cut(leak_slots(size, k, od))
    return body


def rotatable(size: str, bore: float | None = None, socket: bool = True, groove: bool = True,
              parts: str = "both", simplified: bool = False, hole: float | None = None, slots: bool | None = None):
    """Rotatable CF flange made up (knife ring seated on the bolt ring's step), face at z = 0, body toward -z.
    The bolt ring carries the holes and a counterbore that is also the gasket recess; the knife ring carries
    the knife edge and the tube socket on its back. parts: 'both' (a list of two solids), 'bolt_ring', 'ring'.
    The bolt ring's face carries two leak-check grooves, as on the fixed flange.
    simplified: square-edged bolt ring and holes, no OD groove or leak-check grooves, as on Lesker's C6-0450 model
    (comparison only). slots: the bolt ring's leak-check grooves (None: unless simplified); Lesker's C6-0450 STEP
    has them on its square-edged bolt rings."""
    s = SIZES[size]
    r = s["rot"]
    bore_r = (bore if bore is not None else s["bore"]) / 2
    T, R, c = r["t"], s["od"] / 2, 0.0 if simplified else s["chamfer"]
    groove = groove and not simplified
    cb, br, cr, bc = r["cb_d"] / 2, r["back_d"] / 2, 0.0 if simplified else r["cb_round"], r["back_ch"]
    ring_pts = [(cb + cr, 0.0), (R - c, 0.0), (R, -c), (R, -T + c), (R - c, -T), (br + bc, -T), (br, -T + bc),
                (br, -r["cb_l"]), (cb, -r["cb_l"]), (cb, -cr)]
    bolt_ring = _rev(ring_pts)
    if groove:
        bolt_ring = bolt_ring.cut(od_groove(s["od"], T, s["od_groove_r"], s["od_groove_depth"]))
    bolt_ring = bolt_ring.cut(clearance_holes(size, 0.0, -T, ch=0.0 if simplified else None, hole=hole))
    if (not simplified) if slots is None else slots:    # the fixed flange's two leak-check grooves (FN-0275's model)
        bolt_ring = bolt_ring.cut(leak_slots(size, {"wall_r": cb + 0.5}, s["od"]))
    k = knife(size, "rotatable")
    ro, fe = r["ring_od"] / 2, r["flank_end_d"] / 2
    fz = k["tip_z"] + (fe - k["tip_r"]) * TAN20
    bround = 0.0 if simplified else s["bore_round"]     # the simplified STEP leaves the bore edge sharp
    pts = [(bore_r + bround, -k["floor_z"]), (k["base_r"], -k["floor_z"]), (k["tip_r"], -k["tip_z"]),
           (fe, -fz)]
    if ro > fe + 0.01:
        pts.append((ro, -fz - (ro - fe)))
    zb = -r["cb_l"]
    pts.append((ro, zb))
    if socket:
        sr, sl, sc = r["sock_d"] / 2, r["sock_l"], r["sock_ch"]
        pts += [(sr + sc, zb), (sr, zb + sc), (sr, zb + sl), (bore_r, zb + sl)]
    else:
        pts.append((bore_r, zb))
    pts.append((bore_r, -k["floor_z"] - bround))
    ring = _rev(pts)
    if socket and not simplified:
        ring = ring.cut(relief_cutter(r["sock_d"] / 2, zb + r["sock_l"]))
    if parts == "bolt_ring":
        return bolt_ring
    if parts == "ring":
        return ring
    return [bolt_ring, ring]


def tube(od: float, id_: float, z0: float, z1: float) -> cq.Workplane:
    lo, hi = min(z0, z1), max(z0, z1)
    return cq.Workplane("XY").circle(od / 2).circle(id_ / 2).extrude(hi - lo).translate((0, 0, lo))


def flip(wp: cq.Workplane, z: float) -> cq.Workplane:
    """Turn a flange-frame shape to face -z with its face at z (rotation about x keeps the hole pattern)."""
    return wp.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, z))


def flip_shape(sh: cq.Shape, z: float) -> cq.Shape:
    return sh.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate(cq.Vector(0, 0, z))


# ------------------------------------------------------------------------------------------------ gaskets
def tooth(k: dict) -> cq.Workplane:
    """The knife's tooth (flange frame): the metal between the inner flank and the outer flank, from the tip
    down to 3 mm below it. Used to press the knife's groove into an installed gasket."""
    d = 3.0
    zt = -k["tip_z"]
    pts = [(k["tip_r"] - d * math.tan(math.radians(k["inner"])), zt - d), (k["tip_r"], zt),
           (k["tip_r"] + d / TAN20, zt - d)]
    return _rev(pts)


def gasket(od: float, id_: float, t: float, installed: bool = False, knives=None, gap: float = MADE_UP_GAP,
           recess_d: float | None = None) -> cq.Workplane:
    """Copper gasket. Free: the flat ring as sold, z from 0 to t. Installed: centered on the joint plane z = 0
    of a joint whose faces are `gap` apart, with both knives' grooves pressed in (knives = (k_top, k_bottom),
    knife() dicts) and the outside pushed out to the recess wall, where the displaced copper goes."""
    if not installed:
        return cq.Workplane("XY").circle(od / 2).circle(id_ / 2).extrude(t).translate((0, 0, -t / 2))
    return gasket_installed(od, id_, t, knives, gap, recess_d)[0]


def gasket_installed(od, id_, t, knives, gap=MADE_UP_GAP, recess_d=None):
    """(shape, balance): the installed gasket and its copper balance. The knives' grooves displace copper; it
    fills the clearance to the recess wall first and the rest is taken up by a smaller bore, so the volume
    equals the free gasket's (copper does not compress)."""
    ka, kb = knives
    top = tooth(ka).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, gap / 2))   # flange above, facing -z
    bot = tooth(kb).translate((0, 0, -gap / 2))                                     # flange below, facing +z
    o = max(recess_d or od, od)
    v_free = math.pi / 4 * (od ** 2 - id_ ** 2) * t

    def make(i):
        g = cq.Workplane("XY").circle(o / 2).circle(i / 2).extrude(t).translate((0, 0, -t / 2))
        return g.cut(top).cut(bot)

    g = make(id_)
    deficit = v_free - g.val().Volume()
    i2 = math.sqrt(max(id_ ** 2 - 4 * deficit / (math.pi * t), 1.0)) if deficit > 0 else id_
    g = make(i2)
    grooves = math.pi / 4 * (o ** 2 - id_ ** 2) * t - make(id_).val().Volume()
    return g, dict(groove_mm3=round(grooves, 1), to_wall_mm3=round(math.pi / 4 * (o ** 2 - od ** 2) * t, 1),
                   bore_shrink_mm=round(id_ - i2, 3), vol_free=round(v_free, 1), vol_installed=round(g.val().Volume(), 1))


# ------------------------------------------------------------------------------------------------- checks
def joint(size: str, a: str = "fixed", b: str = "fixed", gap: float = MADE_UP_GAP, gasket_t: float | None = None,
          gasket_od: float | None = None, gasket_id: float | None = None, ka: dict | None = None,
          kb: dict | None = None) -> dict:
    """Gasket crush in a CF joint between flanges of kind a and b (or explicit knife dicts ka, kb)."""
    s = SIZES[size]
    ka = ka or knife(size, a)
    kb = kb or knife(size, b)
    t = gasket_t or s["gasket"][2]
    god = gasket_od or s["gasket"][0]
    gid = gasket_id or s["gasket"][1]
    tip_gap = gap + ka["tip_z"] + kb["tip_z"]
    pa = t / 2 - (gap / 2 + ka["tip_z"])
    pb = t / 2 - (gap / 2 + kb["tip_z"])
    wall = min(ka["wall_r"], kb["wall_r"]) * 2
    return dict(size=size, kinds=(a, b), face_gap=gap, gasket_t=t, tip_to_tip=round(tip_gap, 3),
                hand_tight_gap=round(t - ka["tip_z"] - kb["tip_z"], 3),
                penetration=(round(pa, 3), round(pb, 3)), crush_pct=round(100 * (pa + pb) / t, 1),
                copper_left=round(tip_gap, 3), radial_clear=round((wall - god) / 2, 3),
                tip_from_id=round(min(ka["tip_r"], kb["tip_r"]) - gid / 2, 3),
                tip_from_od=round(god / 2 - max(ka["tip_r"], kb["tip_r"]), 3))


def through_bolt(length: float, grip: float, washer_t: float, nut_h: float, washers: int = 2) -> float:
    """Thread past the nut (mm) for a bolt of `length` under the head through a joint `grip` thick."""
    return length - grip - washers * washer_t - nut_h


def stud(length: float, engage: float, grip: float, washer_t: float, nut_h: float) -> float:
    """Thread past the nut (mm) for a stud screwed `engage` into a tapped flange, through a flange `grip` thick."""
    return length - engage - grip - washer_t - nut_h


# ------------------------------------------------------------------------------------------- bolt-set hardware
# Lesker's CF bolt-set hardware, measured on its HBS25028138 and HBS31224200 models (in.): hex head AF and height,
# nut AF and height, washer OD x ID x t. Its models draw the threaded length at the major diameter (a cosmetic
# thread). Heads (outer face only) and nuts (both faces) carry a 30 degree chamfer cone that leaves a bearing circle
# of AF x cos 30 on the face: vertex profiles of both models give 4.12/4.81 mm (1/4-28 head/nut) and 5.50/5.50 mm
# (5/16-24 head/nut) radius at the face and 30.0 degrees, against 4.12, 4.81 and 5.50 for AF x cos 30 / 2.
# Stud sets (HSS) and set-screw studs (HCUU) have no Lesker model: same nut and washer as the 1/4-28 bolt set,
# a 1/8 in. hex socket (ASME B18.3) and a cup point, assumed.
HARDWARE = {
    "1/4-28": dict(d=_in(0.250), pitch=IN / 28, head_af=_in(0.375), head_h=_in(0.156), nut_af=_in(0.4375),
                   nut_h=_in(0.21875), washer=(_in(0.500), _in(0.265), _in(0.032)), thread_d=_in(0.250),
                   key=_in(0.125), key_depth=_in(0.125), chamfer=True),
    "5/16-24": dict(d=_in(0.3125), pitch=IN / 24, head_af=_in(0.500), head_h=_in(0.203), nut_af=_in(0.500),
                    nut_h=_in(0.21875), washer=(_in(0.5625), _in(0.328), _in(0.032)), thread_d=_in(0.3125),
                    key=_in(0.15625), key_depth=_in(0.156), chamfer=True),
}


def hex_prism(af: float, z0: float, z1: float, top: bool = True, bottom: bool = False,
              face: float | None = None) -> cq.Workplane:
    """Hex prism from z0 to z1 (across flats af). A chamfered end gets a 30 degree cone that leaves a bearing circle
    of diameter `face` on the end face (default af x cos 30, measured on Lesker's hardware models) and runs out at
    the corners."""
    ac = af / math.cos(math.pi / 6)
    face = af * math.cos(math.pi / 6) if face is None else face
    h = cq.Workplane("XY").polygon(6, ac).extrude(z1 - z0).translate((0, 0, z0))
    R = ac / 2 + 0.5
    dz = (R - face / 2) * math.tan(math.radians(30))
    pts = [(0, z0), (face / 2, z0), (R, z0 + dz)] if bottom else [(0, z0 - 1), (R, z0 - 1)]
    pts += [(R, z1 - dz), (face / 2, z1), (0, z1)] if top else [(R, z1 + 1), (0, z1 + 1)]
    return h.intersect(_rev(pts))


def hex_bolt(size: str, length: float, unthreaded: float) -> cq.Workplane:
    """Hex bolt, head bearing face at z = 0, head toward -z, shank toward +z: plain shank at the nominal diameter,
    then the threaded length at the cosmetic thread diameter with a 45 degree point chamfer."""
    h = HARDWARE[size]
    head = hex_prism(h["head_af"], -h["head_h"], 0.0, top=False, bottom=h["chamfer"])
    c = 0.254                       # point chamfer 0.010 in. (Lesker's VacuCAD STEPs of both bolt sets; was 0.4)
    shank = _rev([(0, 0), (h["d"] / 2, 0), (h["d"] / 2, unthreaded), (h["thread_d"] / 2, unthreaded),
                  (h["thread_d"] / 2, length - c), (h["thread_d"] / 2 - c, length), (0, length)])
    return head.union(shank)


def hex_nut(size: str, z: float, turn: float = 0.0) -> cq.Workplane:
    """Hex nut from z to z + nut_h (chamfered both sides where Lesker's model is), bored to the nominal diameter,
    turned `turn` degrees about z from the head's clocking (cosmetic)."""
    h = HARDWARE[size]
    n = hex_prism(h["nut_af"], z, z + h["nut_h"], top=h["chamfer"], bottom=h["chamfer"]).cut(
        cq.Workplane("XY").circle(h["d"] / 2).extrude(h["nut_h"] + 2).translate((0, 0, z - 1)))
    return n.rotate((0, 0, 0), (0, 0, 1), turn) if turn else n


def washer(size: str, z: float) -> cq.Workplane:
    o, i, t = HARDWARE[size]["washer"]
    return cq.Workplane("XY").circle(o / 2).circle(i / 2).extrude(t).translate((0, 0, z))


def set_screw(size: str, length: float) -> cq.Workplane:
    """Socket set screw used as a stud, from z = 0 (socket end) to z = length (cup point), drawn at the cosmetic
    thread diameter with 45 degree end chamfers, a hex socket and a 118 degree cup."""
    h = HARDWARE[size]
    r, c = h["thread_d"] / 2, 0.4
    body = _rev([(0, 0), (r - c, 0), (r, c), (r, length - c), (r - c, length), (0, length)])
    ac = h["key"] / math.cos(math.pi / 6)
    sock = cq.Workplane("XY").polygon(6, ac).extrude(h["key_depth"] + 0.01).translate((0, 0, -0.01))
    cup_r = 0.55 * r
    cup = cq.Workplane("XY").newObject([cq.Solid.makeCone(cup_r, 0.0, cup_r / math.tan(math.radians(59)),
                                                          cq.Vector(0, 0, length + 0.001), cq.Vector(0, 0, -1))])
    return body.cut(sock).cut(cup)
