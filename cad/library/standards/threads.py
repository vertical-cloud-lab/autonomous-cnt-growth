"""Helical screw threads for the parts library: ISO metric (ISO 68-1 basic profile, ISO 261 sizes) and Unified inch
(ASME B1.1), external and internal, right or left hand, with the maker's own form, start phase and run-out.

Units mm. The thread axis is +Z through the origin. A thread is cut with one helical "tooth": a trapezoid in the axial
half-plane (a flat at each end and two straight flanks at the form's included angle) carried along a helix. The tooth's
faces are ruled surfaces between helical wires (the way cq_warehouse's Thread class draws them: no sweep), one set of
four per turn, sewn into a closed shell with two planar end caps. One face per turn keeps OCC's default volume
integration exact (a single face spanning many turns is integrated with too few points and its volume comes out
wrong) and keeps the booleans robust. The tooth is drawn a little taller than the thread and trimmed by plain
cylinders, so the crest and root flats come out as true cylinders (what a census of mating cylinders finds) and only
the flanks are B-spline faces.

Profiles (H = 0.866025 P, the fundamental triangle of a 60 degree thread):

    iso_basic / unified_basic   ISO 68-1 = ASME B1.1 basic profile. External: crest flat P/8 at the major
                                diameter, root flat P/4 at the basic minor (depth 5H/8). Internal: crest flat P/4
                                at the minor diameter, root flat P/8 at the major.
    mcmaster_external           McMaster-Carr's CAD: crest flat P/8, depth 3H/4, root flat P/8.
    Form(...)                   any pitch, major diameter, flat widths and flank angle: a maker's own form.

Phase: `phase` is the axial position (mm; values a pitch apart are the same thread) of the middle of the external
crest flat where the thread crosses the +X half-plane (angle 0). For an internal thread it is the middle of its root
flat at the major diameter, where a mating screw's crest sits. A right-hand thread advances +P per turn going
counterclockwise seen from +Z; a left-hand one -P.

    external_cutter(form, z0, z1, phase=, hand=, runout=)  subtract from a shank drawn at the major diameter
    internal_cutter(form, z0, z1, phase=, hand=)            subtract from a body whose bore is drawn at the minor
    external(form, z0, z1, ...)                             a threaded rod between two planes
    cut(workplane_or_shape, cutter)                         the subtraction, cleaned
    mark_ring(r, z_mid, width)                              a maker's cosmetic V-groove ring where a thread starts

Each builder is cached by its arguments, so a thread is built once per process.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace
from functools import lru_cache

import cadquery as cq

IN = 25.4
H60 = math.sqrt(3) / 2          # fundamental triangle height per pitch, 60 degree thread


@dataclass(frozen=True)
class Form:
    """A symmetric thread form. crest and root are the axial widths (mm) of the flats of the thread being drawn: for an
    external thread the crest flat is at the major diameter and the root flat at the minor; for an internal one the
    crest flat is at the minor diameter (the bore) and the root flat at the major."""
    pitch: float
    major: float
    crest: float
    root: float
    angle: float = 60.0
    external: bool = True

    @property
    def tan_half(self) -> float:
        return math.tan(math.radians(self.angle / 2))

    @property
    def depth(self) -> float:
        """Radial depth from the crest flat to the root flat."""
        return (self.pitch - self.crest - self.root) / (2 * self.tan_half)

    @property
    def minor(self) -> float:
        return self.major - 2 * self.depth

    def with_depth(self, depth: float) -> "Form":
        """The same form with the crest flat kept and the root flat set by a radial depth."""
        return replace(self, root=self.pitch - self.crest - 2 * depth * self.tan_half)


def iso_basic(d: float, pitch: float, external: bool = True) -> Form:
    """ISO 68-1 basic profile for an ISO 261 thread M d x pitch (mm)."""
    p = pitch
    return Form(p, d, p / 8, p / 4, 60.0, True) if external else Form(p, d, p / 4, p / 8, 60.0, False)


def unified_basic(d_in: float, tpi: float, external: bool = True) -> Form:
    """ASME B1.1 basic profile (the same 60 degree profile as ISO 68-1) for a Unified thread: nominal diameter in
    inches, threads per inch."""
    return iso_basic(d_in * IN, IN / tpi, external)


def mcmaster_external(d: float, pitch: float) -> Form:
    """McMaster-Carr's CAD convention for external threads (measured from its STEP files): crest flat P/8 at the major
    diameter, depth 3H/4, so the root flat is P/8 too."""
    return Form(pitch, d, pitch / 8, pitch / 8, 60.0, True)


# ------------------------------------------------------------------------------------------------ the helical tooth
@lru_cache(maxsize=128)
def tooth(r_in: float, w_in: float, r_out: float, w_out: float, pitch: float, z_mid: float, n_turns: int,
          left: bool = False) -> cq.Solid:
    """A helical tooth: the trapezoid r_in..r_out with axial width w_in at r_in and w_out at r_out, centered on the
    helix through (r, 0, z_mid) at angle 0, carried n_turns whole turns (both end caps lie in the half-plane y = 0,
    x > 0). Four ruled faces per turn, sewn with the two caps into one closed shell."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid, BRepBuilderAPI_Sewing
    from OCP.BRepFill import BRepFill
    from OCP.TopoDS import TopoDS

    if not (0 < w_in < pitch and 0 < w_out < pitch and 0 < r_in < r_out and n_turns >= 1):
        raise ValueError(f"tooth: bad profile r {r_in}..{r_out}, widths {w_in}, {w_out}, pitch {pitch}, turns {n_turns}")
    corners = [(r_in, -w_in / 2), (r_out, -w_out / 2), (r_out, w_out / 2), (r_in, w_in / 2)]
    hel = [cq.Wire.makeHelix(pitch, pitch, r, center=cq.Vector(0, 0, z_mid + dz), lefthand=left).Edges()[0]
           for r, dz in corners]
    turn = [cq.Face(BRepFill.Face_s(hel[i].wrapped, hel[(i + 1) % 4].wrapped)) for i in range(4)]
    sew = BRepBuilderAPI_Sewing(1e-6)
    for k in range(n_turns):
        for f in turn:
            sew.Add((f.translate(cq.Vector(0, 0, pitch * k)) if k else f).wrapped)
    for k, end in ((0, 0.0), (n_turns - 1, 1.0)):
        pts = [cq.Vector(*h.positionAt(end).toTuple()) + cq.Vector(0, 0, pitch * k) for h in hel]
        sew.Add(cq.Face.makeFromWires(cq.Wire.makePolygon(pts + [pts[0]])).wrapped)
    sew.Perform()
    solid = cq.Solid(BRepBuilderAPI_MakeSolid(TopoDS.Shell_s(sew.SewedShape())).Solid())
    if solid.Volume() < 0:
        solid = cq.Solid(solid.wrapped.Reversed())
    return solid


def _span(form: Form, z0: float, z1: float, z_center: float, margin: float):
    """(z_mid of the first turn at angle 0, whole turns) for a tooth centered on z_center (mod pitch) that covers
    z0 - margin .. z1 + margin."""
    p = form.pitch
    k0 = math.floor((z0 - margin - z_center) / p) - 1
    z_mid = z_center + k0 * p
    return z_mid, int(math.ceil((z1 + margin - z_mid) / p)) + 1


def _cyl(r: float, z0: float, z1: float) -> cq.Solid:
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(0, 0, z0))


def _left(hand: str) -> bool:
    if hand not in ("right", "left"):
        raise ValueError(hand)
    return hand == "left"


def _cone_solid(z_apex: float, half_deg: float, opens: int, r_max: float) -> cq.Solid:
    """The solid cone with its apex at z_apex on the axis, widening at half_deg toward z * opens (+1 or -1), out to
    radius r_max: the material a run-out keeps."""
    h = r_max / math.tan(math.radians(half_deg))
    return cq.Solid.makeCone(r_max, 0.0, h, cq.Vector(0, 0, z_apex + opens * h), cq.Vector(0, 0, -opens))


def _groove_tooth(form: Form, z0: float, z1: float, phase: float, left: bool, margin: float) -> tuple:
    """The groove between an external thread's turns as a tooth: its flat at the root, widening outward past the major
    diameter. Returns (tooth, r_out). It reaches a little inside the root so the root cylinder trims it flat."""
    t = form.tan_half
    R, d, p = form.major / 2, form.depth, form.pitch
    e_out = form.crest / (4 * t)                 # past the crest: leaves half the crest flat between turns
    e_in = form.root / (4 * t)                   # into the core: the groove keeps half its root flat there
    r_out, r_in = R + e_out, R - d - e_in
    w_out = p - form.crest + 2 * e_out * t
    w_in = form.root - 2 * e_in * t
    z_mid, n = _span(form, z0, z1, phase + p / 2, margin)
    return tooth(round(r_in, 7), round(w_in, 7), round(r_out, 7), round(w_out, 7), p, round(z_mid, 7), n, left), r_out


@lru_cache(maxsize=64)
def external_cutter(form: Form, z0: float, z1: float, phase: float = 0.0, hand: str = "right",
                    runout: tuple | None = None, limit: bool = True) -> cq.Solid:
    """The groove between the turns of an external thread from z0 to z1: subtract it from a shank drawn at the major
    diameter (with its own chamfers) to leave the thread; the shank's own cylinder stays as the crest flats.

    runout: (z_apex, half_angle_deg, opens) of a cone on the axis, widening toward z * opens (+1 or -1), that the
    groove's floor follows where the thread fades out: McMaster's run-out under a screw head, where the groove's depth
    grows from nothing to the full depth along a cone. Material inside the cone is kept.
    limit: trim the cutter to z0..z1 (planar ends); False leaves it a pitch or two longer (where a run-out cone or the
    open end of the shank already bounds it)."""
    left = _left(hand)
    R, d, p = form.major / 2, form.depth, form.pitch
    g, r_out = _groove_tooth(form, z0, z1, phase, left, 2 * p)
    zl, zh = (z0, z1) if limit else (z0 - 2 * p, z1 + 2 * p)
    g = g.cut(_cyl(R - d, zl - p, zh + p))                     # the root: a true cylinder
    if limit:
        g = g.intersect(_cyl(r_out + 1.0, z0, z1))
    if runout is not None:
        za, half, opens = runout
        reach = max(abs(za - z0), abs(za - z1)) + 4 * p
        g = g.cut(_cone_solid(za, half, opens, r_out + 1.0 + reach * math.tan(math.radians(half))))
    return g.clean()


@lru_cache(maxsize=64)
def internal_cutter(form: Form, z0: float, z1: float, phase: float = 0.0, hand: str = "right") -> cq.Solid:
    """The helical groove of an internal thread from z0 to z1, out to the major diameter (a true cylinder there): subtract
    it from a body whose bore is drawn at the minor diameter. The cutter reaches into the bore, so the bore's own
    cylinder stays as the crest flats. Extend z0..z1 past the body's faces for a through thread."""
    left = _left(hand)
    t = form.tan_half
    R, d, p = form.major / 2, form.depth, form.pitch
    e_out = form.root / (4 * t)
    e_in = min(form.crest / (4 * t), 0.5 * (R - d))
    r_out, r_in = R + e_out, R - d - e_in
    w_out = form.root - 2 * e_out * t
    w_in = p - form.crest + 2 * e_in * t
    z_mid, n = _span(form, z0, z1, phase, 2 * p)
    g = tooth(round(r_in, 7), round(w_in, 7), round(r_out, 7), round(w_out, 7), p, round(z_mid, 7), n, left)
    return g.intersect(_cyl(R, z0, z1)).clean()


@lru_cache(maxsize=64)
def external(form: Form, z0: float, z1: float, phase: float = 0.0, hand: str = "right") -> cq.Solid:
    """A threaded rod from z0 to z1 with flat ends."""
    return _cyl(form.major / 2, z0, z1).cut(external_cutter(form, z0, z1, phase, hand)).clean()


@lru_cache(maxsize=16)
def mark_ring(r: float, z_mid: float, width: float, included: float = 60.0, out: float = 0.01) -> cq.Solid:
    """A cosmetic thread mark: the V-groove ring some makers' CAD cuts round a cylinder of radius r where its thread
    starts, instead of drawing the helix (Lesker's VacuCAD bolts: 60 degrees, 0.025 mm wide). Subtract it."""
    t = math.tan(math.radians(included / 2))
    depth = width / 2 / t
    hw = width / 2 + out * t
    prof = [(r + out, z_mid - hw), (r - depth, z_mid), (r + out, z_mid + hw)]
    return cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()


# ------------------------------------------------------------------------------------------------ tapered threads
@lru_cache(maxsize=32)
def tooth_tapered(corners: tuple, pitch: float, z_mid: float, n_turns: int, half_deg: float,
                  left: bool = False) -> cq.Solid:
    """tooth() on a taper: each corner (r, dz) of the section at angle 0 (r at z = z_mid + dz) runs along a conical
    helix of half angle half_deg (positive: the radius grows toward +z), so the section moves pitch along the axis
    and pitch * tan(half_deg) outward per turn, keeping its shape (an NPT thread's flanks stay square to the axis).
    Each turn is drawn from its own helices (a turn is not a translate of the last one on a cone)."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid, BRepBuilderAPI_Sewing
    from OCP.BRepFill import BRepFill
    from OCP.TopoDS import TopoDS

    if len(corners) != 4 or n_turns < 1:
        raise ValueError(f"tooth_tapered: bad corners {corners} or turns {n_turns}")
    a = math.radians(half_deg)
    tz, pv = math.tan(a), pitch / math.cos(a)        # makeHelix's pitch runs along the cone's slant
    sew = BRepBuilderAPI_Sewing(1e-6)
    first = last = None
    for k in range(n_turns):
        hel = [cq.Wire.makeHelix(pv, pv, r + k * pitch * tz, center=cq.Vector(0, 0, z_mid + dz + k * pitch),
                                 angle=half_deg, lefthand=left).Edges()[0] for r, dz in corners]
        for i in range(4):
            sew.Add(BRepFill.Face_s(hel[i].wrapped, hel[(i + 1) % 4].wrapped))
        if k == 0:
            first = [cq.Vector(*h.positionAt(0.0).toTuple()) for h in hel]
        if k == n_turns - 1:
            last = [cq.Vector(*h.positionAt(1.0).toTuple()) for h in hel]
    for pts in (first, last):
        sew.Add(cq.Face.makeFromWires(cq.Wire.makePolygon(pts + [pts[0]])).wrapped)
    sew.Perform()
    solid = cq.Solid(BRepBuilderAPI_MakeSolid(TopoDS.Shell_s(sew.SewedShape())).Solid())
    if solid.Volume() < 0:
        solid = cq.Solid(solid.wrapped.Reversed())
    return solid


def npt(tpi: float, e0: float) -> Form:
    """ASME B1.20.1 NPT basic form at the small end of an external thread: 60 deg, flanks square to the axis, thread
    height h = 0.8 P, crest and root truncated 0.033 P (the basic, minimum truncation: flats 0.038 P wide). e0 is the
    pitch diameter at the small end (in.; 1/8-27: 0.36351), so the major there is e0 + h."""
    p = IN / tpi
    flat = 2 * 0.033 * p * math.tan(math.radians(30))
    return Form(p, e0 * IN + 0.8 * p, flat, flat, 60.0, True)


NPT_HALF_DEG = math.degrees(math.atan(1 / 32))     # 1:16 taper on the diameter


@lru_cache(maxsize=16)
def tapered_external_cutter(form: Form, z_ref: float, z0: float, z1: float, phase: float = 0.0,
                            hand: str = "right", half_deg: float = NPT_HALF_DEG) -> cq.Solid:
    """The groove of a tapered external thread from z0 to z1 (planar ends): form.major is the major diameter at
    z = z_ref and grows by 2 tan(half_deg) per mm toward +z (NPT: 1/16). Subtract it from a blank turned on the major
    cone; the groove's root is trimmed by the minor cone (a true cone), its crest is the blank's. The section at angle
    0 has its flanks at +-angle/2 from the radial direction through the groove's middle (phase + P/2), and its top and
    bottom run parallel to the taper a little past the crest and root, as in external_cutter."""
    left = _left(hand)
    t, tz = form.tan_half, math.tan(math.radians(half_deg))
    R, d, p = form.major / 2, form.depth, form.pitch
    z_mid, n = _span(form, z0, z1, phase + p / 2, 2 * p)
    r_pitch = R - d / 2 + (z_mid - z_ref) * tz           # mid-depth radius at the groove's middle
    e_out, e_in = form.crest / (4 * t), form.root / (4 * t)
    h_out, h_in = d / 2 + e_out, -(d / 2 + e_in)          # the section's top and bottom from the pitch line
    q = (p - form.crest + form.root) / 2                  # the groove's axial width at mid-depth
    corners = []
    for h, sides in ((h_in, (-1, 1)), (h_out, (1, -1))):
        for sgn in sides:                                 # left (-) and right (+) corner on that line
            u = (q / 2 + h * t) / (1 - sgn * tz * t)      # half width where the flank meets the tapered line
            corners.append((round(r_pitch + h + sgn * u * tz, 7), round(sgn * u, 7)))
    corners = (corners[0], corners[3], corners[2], corners[1])   # in, out on the left; out, in on the right
    g = tooth_tapered(tuple(corners), p, round(z_mid, 7), n, half_deg, left)
    zl, zh = z0 - 3 * p, z1 + 3 * p
    r_root = lambda z: R - d + (z - z_ref) * tz           # noqa: E731
    g = g.cut(cq.Solid.makeCone(r_root(zl), r_root(zh), zh - zl, cq.Vector(0, 0, zl)))
    r_big = R + (zh - z_ref) * tz + p + 1.0
    return g.intersect(_cyl(r_big, z0, z1)).clean()


def annulus(r_in: float, r_out: float, z0: float, z1: float) -> cq.Solid:
    return _cyl(r_out, z0, z1).cut(_cyl(r_in, z0 - 1.0, z1 + 1.0))


def cut(obj, cutter: cq.Solid):
    """obj minus the cutter, cleaned; obj a Workplane (returns a Workplane) or a Shape."""
    if isinstance(obj, cq.Workplane):
        return cq.Workplane("XY").newObject([obj.val().cut(cutter).clean()])
    return obj.cut(cutter).clean()


def transformed(cutter: cq.Solid, flip: bool = False, z: float = 0.0, x: float = 0.0, y: float = 0.0,
                axis: tuple | None = None) -> cq.Solid:
    """A cutter built on +Z moved into a part frame: flip turns it end for end (a 180 degree turn about X, which keeps
    the hand), then it is turned so +Z points along `axis` and moved to (x, y, z)."""
    s = cutter
    if flip:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    if axis is not None:
        a = cq.Vector(*axis).normalized()
        zc = cq.Vector(0, 0, 1)
        c = zc.cross(a)
        if c.Length > 1e-12:
            ang = math.degrees(math.atan2(c.Length, zc.dot(a)))
            s = s.rotate(cq.Vector(0, 0, 0), c, ang)
        elif zc.dot(a) < 0:
            s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    return s.translate(cq.Vector(x, y, z))
