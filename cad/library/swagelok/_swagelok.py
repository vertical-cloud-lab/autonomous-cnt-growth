"""Shared geometry for the Swagelok parts in this folder (not a part itself).

Reconstructions from Swagelok's public catalogs, read 2026-12-10; no Swagelok STEP file is used
(Swagelok's CAD sits behind its configurator and an account; see each part.yaml and RECONSTRUCTION.md).
Units: mm. Every fitting is built in its own frame and returns its solid plus named port datums:

    port = {"stop": (x, y, z), "axis": (ax, ay, az), "kind": "swagelok-1/4", "nut_back": ..., ...}

`stop` is where the tube end bottoms in the fitting; `axis` points out of the fitting along the tube.
The nut's back face sits D (INSERT_D) along `axis` from `stop` with the nut finger-tight, as the catalogs
dimension it, so a tube between two ports runs stop to stop and its cut length is that centerline length.

The joint (nut, front and back ferrules, camming mouth, tube stop, 7/16-20 threads) is the MS-01-140
p. 17 cutaway, which is vector art: its polygons were read exactly and mapped to millimeters with an axial
scale of 2.3974 pt/mm (fitted to D 0.60 in. and nut L 0.50 in.) and a radial scale of 2.2804 pt/mm (fitted
to the 9/16 in. nut across corners, the 1/4 in. tube and the 7/16 in. thread). Fit residuals 0.02 to
0.10 mm; features placed from the art carry about +-0.25 mm. Table dimensions (D, L, G, E, A, F) are
matched exactly. Threads are drawn as 60 deg rings (not helices) on the ASME B1.1 diameters, with the nut's
ridges set in the body's grooves at the nut's position, so the two never overlap. See RECONSTRUCTION.md.

Catalogs (swagelok.com/downloads/webcatalogs/en/...):
  MS-01-140  Gaugeable Tube Fittings and Adapter Fittings (tables pp. 14-57, joint art p. 17)
  MS-13-151  An Installer's Pocket Guide for Swagelok Tube Fittings (product photos)
  MS-01-107  Tubing Data (required straight tube length before a bend)
  MS-01-176  Check Valves (C and CH series)
  MS-01-92   Filters (FW series)
  MS-01-165  DP Series Diaphragm Valves
  MS-01-142  Metering Valves (S series)
"""
from __future__ import annotations

import math
import sys

import cadquery as cq

IN = 25.4

# ---- 1/4 in. Swagelok tube fitting: MS-01-140 tables (exact) unless noted
TUBE_OD = 0.25 * IN            # 6.35
TUBE_WALL = 0.035 * IN         # 0.889, SS-T4-S-035 tubing
INSERT_D = 0.60 * IN           # D: nut back face to tube stop, finger-tight (15.24)
NUT_HEX = 9 / 16 * IN          # SS-402-1 G (14.29 across flats)
NUT_L = 0.50 * IN              # SS-402-1 L (12.7)
BORE = 0.19 * IN               # E, minimum opening (4.83)
THREAD_D = 7 / 16 * IN         # 7/16-20 UNF body thread of 1/4 in. fittings (11.11), ASME B1.1
PITCH = IN / 20                # 1.27
BODY_HEX = 0.50 * IN           # F of 400-9 elbows, 400-3 tees, 400-4 crosses, 400-1-2 hex (12.7)
STRAIGHT_MIN = 13 / 16 * IN    # MS-01-107 L: required straight tube length for 1/4 in. tube (20.6)
BEND_R = 0.75 * IN             # Swagelok MS-HTB-4 hand bender, 3/4 in. bend radius (19.05)
CLR = 0.05                     # radial clearance of the tube in every bore (no false overlaps)
MAKEUP_TURNS = 1.25            # MS-01-140 p. 70: 1-1/4 turns from finger-tight (1/4 in. and up)
MAKEUP_ADVANCE = MAKEUP_TURNS * PITCH   # 1.5875: nut travel from finger-tight to made up

# ---- joint profile from the calibrated p. 17 art (port frame: z from the tube stop toward the nut, r radius)
NUT_FRONT = INSERT_D - NUT_L   # 2.54 (art 2.57): nut front face, finger-tight
SOCKET_L = 8.0                 # body end face (art 8.03)
MOUTH = ((4.74, 3.15), 0.3000)  # camming mouth: passes through (z, r), slope dr/dz = tan 16.7 deg (art)
NUT_SHOULDER = 12.62           # nut's drive cone meets the back bore (art 12.64)
NUT_THREAD_END = 10.0          # last internal thread ridge (art 10.00)
NUT_COLLAR_R = 7.16            # turned collar behind the hex (art 7.16; = G/2)
NUT_HEX_Z = (3.11, 11.85)      # full hex corners between the two 30 deg chamfers (art 3.19, 11.85)
EXT_MAJOR_R, EXT_MINOR_R = 5.525, 4.76    # 7/16-20 UNF-2A: major 11.05, minor 9.52 (B1.1 2A ranges)
INT_MAJOR_R, INT_MINOR_R = 5.60, 4.875    # 7/16-20 UNF-2B: major >= 11.11, minor 9.75 (2B 9.64..9.95)
THREAD_RUNOUT = -0.68          # body thread ends 0.68 mm behind the stop (art)
RELIEF_R = 4.65                # thread relief between the thread and the body face (art 4.66)
BODY_FACE = -2.7               # typical body hex/block face behind the stop (art: -2.48 to -3.4 by body)
HEX_TOP = 2.2                  # legacy: the old box bodies' face ahead of the stop; no part here uses it, but
                               # mks-instruments/0248D-10000SV/build.py does (keep until that build drops it)

# ferrules, finger-tight (art, with 0.03 to 0.06 mm clearances to their neighbors)
FRONT_FERRULE = [(10.74, 4.10), (10.74, 4.62), (9.99, 4.62), (5.49, 3.32), (5.49, 3.175 + CLR),
                 (9.78, 3.175 + CLR)]
BACK_FERRULE = [(12.598, 3.175 + CLR), (12.225, 4.66), (11.53, 4.66), (11.53, 4.07), (10.77, 4.07),
                (10.20, 3.175 + CLR)]


# ------------------------------------------------------------------------------------------------ helpers
def hex_prism(af: float, z0: float, length: float) -> cq.Solid:
    """Hexagonal prism along +Z: corners on +-X, flats facing +-Y."""
    r = af / math.sqrt(3.0)
    pts = [(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)]
    w = cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(length)
    return w.val()


def zcyl(d: float, z0: float, length: float) -> cq.Solid:
    return cq.Solid.makeCylinder(d / 2, length, cq.Vector(0, 0, z0), cq.Vector(0, 0, 1))


def zcone(d0: float, d1: float, z0: float, length: float) -> cq.Solid:
    return cq.Solid.makeCone(d0 / 2, d1 / 2, length, cq.Vector(0, 0, z0), cq.Vector(0, 0, 1))


def box(x0, x1, y0, y1, z0, z1) -> cq.Solid:
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def fuse(shapes) -> cq.Shape:
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.clean()


def revolve(pts_zr) -> cq.Shape:
    """Solid of revolution about +Z from a closed (z, r) outline (r >= 0), listed in order."""
    pts = [(max(0.0, r), z) for z, r in pts_zr]
    clean = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6:
            clean.append(p)
    if abs(clean[0][0] - clean[-1][0]) < 1e-6 and abs(clean[0][1] - clean[-1][1]) < 1e-6:
        clean.pop()
    return cq.Workplane("XZ").polyline(clean).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()


def _rot_to(shape: cq.Shape, axis) -> cq.Shape:
    """Rotate a shape built along +Z so that +Z points along `axis` (one of the six signed axes)."""
    ax = tuple(round(a) for a in axis)
    rot = {(0, 0, 1): None, (0, 0, -1): ((1, 0, 0), 180), (1, 0, 0): ((0, 1, 0), 90),
           (-1, 0, 0): ((0, 1, 0), -90), (0, 1, 0): ((1, 0, 0), -90), (0, -1, 0): ((1, 0, 0), 90)}[ax]
    if rot is None:
        return shape
    return shape.rotate(cq.Vector(0, 0, 0), cq.Vector(*rot[0]), rot[1])


def thread_profile(z_lo: float, z_hi: float, r_crest: float, r_root: float, pitch: float, z_phase: float,
                   external: bool) -> list[tuple[float, float]]:
    """(z, r) points of a 60 deg thread section from z_hi down to z_lo, as rings. Crest centers (the tips:
    largest r for an external thread, smallest for an internal one) at z_phase + k * pitch. Crest flat P/8,
    flanks at 30 deg to the radial direction; the list runs in -z order and is clipped to [z_lo, z_hi]."""
    h = abs(r_crest - r_root)
    flank = h * math.tan(math.radians(30))
    cf = pitch / 8
    k0 = math.floor((z_hi - z_phase) / pitch) + 1
    pts = []
    k = k0
    while True:
        zc = z_phase + k * pitch
        for dz, r in ((cf / 2, r_crest), (-cf / 2, r_crest), (-cf / 2 - flank, r_root),
                      (-pitch + cf / 2 + flank, r_root)):
            pts.append((zc + dz, r))
        if zc - pitch < z_lo - pitch:
            break
        k -= 1
    # clip to the band: keep points inside, interpolate the ends
    out = []
    for (z1, r1), (z2, r2) in zip(pts, pts[1:]):
        if z_lo <= z1 <= z_hi:
            out.append((z1, r1))
        for zb in (z_hi, z_lo):
            if (z1 - zb) * (z2 - zb) < 0:
                t = (zb - z1) / (z2 - z1)
                out.append((zb, r1 + t * (r2 - r1)))
    out = sorted(set((round(z, 5), round(r, 5)) for z, r in out), key=lambda p: -p[0])
    return out


# phase shared by every 1/4 in. body thread: crest centers at 0.70 + k * P from the stop. A helical thread's
# phase in a section depends only on the section azimuth, so it is set to match the MS-01-140 p. 17 cutaway
# (crests measured at 0.66 to 0.75 mod P). The nut's ridges sit half a pitch from them wherever the nut is.
EXT_PHASE = 0.70 + 5 * PITCH


# ------------------------------------------------------------------------------------------------ the port
def port_body(s: float, face: float = BODY_FACE, relief_r: float = RELIEF_R, runout: float = THREAD_RUNOUT,
              lead_in: float | None = None) -> cq.Shape:
    """Body side of a 1/4 in. port along +Z with its tube stop at z = s: the 7/16-20 stub from the body
    face (z = s + face) to the end face (s + SOCKET_L), with its thread relief (radius `relief_r`, up to
    0.3 mm before the thread starts at s + `runout`) and a 45 deg end chamfer. With `lead_in` set, the thread
    also starts with a 45 deg chamfer rising from the relief at z = s + lead_in. Defaults: the p. 17 art.
    Fuse it to the body, then cut port_bore(s)."""
    th = thread_profile(s + runout, s + SOCKET_L, EXT_MAJOR_R, EXT_MINOR_R, PITCH,
                        s + EXT_PHASE, external=True)
    pts = [(s + face - 0.6, 0.0), (s + face - 0.6, relief_r), (s + runout - 0.3, relief_r),
           (s + runout, EXT_MINOR_R)]
    pts += sorted(th, key=lambda p: p[0]) + [(s + SOCKET_L, 0.0)]
    # 45 deg end chamfer from below the minor diameter, as a cone the threaded stub is clipped to (so a
    # chamfered crest only ever loses material and never fills the groove the nut ridge sits in)
    r_end, big = EXT_MINOR_R - 0.1, 12.0
    cone = revolve([(s + face - 1.0, 0.0), (s + face - 1.0, big), (s + SOCKET_L - (big - r_end), big),
                    (s + SOCKET_L, r_end), (s + SOCKET_L, 0.0)])
    out = revolve(pts).intersect(cone)
    if lead_in is not None:                   # the same way: a clip that only ever removes material
        z0, r0 = s + lead_in, relief_r + 1e-3
        out = out.intersect(revolve([(s + face - 1.0, 0.0), (s + face - 1.0, r0), (z0, r0), (z0 + big - r0, big),
                                     (s + SOCKET_L + 1.0, big), (s + SOCKET_L + 1.0, 0.0)]))
    return out


def port_bore(s: float, depth_below: float = 30.0, bore: float = BORE) -> cq.Shape:
    """Tube socket (tube OD + clearance) from the stop to the mouth, the camming mouth (16.7 deg half angle)
    to the end face, and the flow bore E below the stop (the tube stop is the shoulder between them)."""
    (zm, rm), k = MOUTH
    r_sock = TUBE_OD / 2 + CLR
    z_mouth = zm + (r_sock - rm) / k
    r_end = rm + k * (SOCKET_L - zm)
    pts = [(s - depth_below, 0.0), (s - depth_below, bore / 2), (s, bore / 2), (s, r_sock),
           (s + z_mouth, r_sock), (s + SOCKET_L + 0.01, r_end + 0.003), (s + SOCKET_L + 0.01, 0.0)]
    return revolve(pts)


NUT_FACE_R = 7.27              # where the front 30 deg chamfer leaves the nut's front face (art)
# The nut as Swagelok's STEP of SS-400-3 draws it (TraceParts, issue 50): a hex 0.064 mm smaller across flats than the
# catalog's 9/16 in., 30 deg chamfers starting on the across-flats circle, and the collar at that diameter. This is the
# CAD-true variant (`nut_kw=NUT_CAD`) the fidelity checks compare; the default keeps the catalog's hex and the p. 17 art.
NUT_CAD = {"af": 0.560 * IN, "face_r": 0.280 * IN, "hex_z": (0.125 * IN, 0.455 * IN), "collar_r": 0.280 * IN}


def nut(s: float, advance: float = 0.0, af: float = NUT_HEX, face_r: float = NUT_FACE_R,
        hex_z: tuple = NUT_HEX_Z, collar_r: float = NUT_COLLAR_R) -> cq.Shape:
    """SS-402-1 female nut on a port along +Z with its stop at z = s, `advance` mm past finger-tight
    (MAKEUP_ADVANCE = made up). 9/16 in. hex with 30 deg chamfers both ends, turned collar behind the hex,
    7/16-20 internal thread, counterbore, drive cone for the back ferrule, back bore and entry chamfer.
    `af`, `face_r`, `hex_z` and `collar_r` override the hex, the front chamfer's start, the hex corners' end
    (hex_z[1]) and the collar (NUT_CAD: Swagelok's STEP)."""
    a = -advance
    f, b = s + NUT_FRONT + a, s + INSERT_D + a
    rh = af / math.sqrt(3.0)                                  # hex corner radius
    rc = rh + 0.35                                            # beyond the hex corners (8.6)
    t30 = math.tan(math.radians(60))                          # 30 deg chamfer: dr/dz = tan 60
    outer = [(f, 0.0), (f, face_r), (f + (rc - face_r) / t30, rc), (s + hex_z[1] + a - (rc - rh) / t30, rc),
             (s + hex_z[1] + a + (rh - collar_r) / t30, collar_r),
             (b - 0.4, collar_r), (b - 0.12, collar_r - 0.12), (b, collar_r - 0.4), (b, 0.0)]
    body = revolve(outer).intersect(hex_prism(af, f - 1, NUT_L + 2))
    # cavity: internal thread ridges half a pitch from the body's crests, wherever the nut is
    th = thread_profile(f - 0.01, s + NUT_THREAD_END + a, INT_MINOR_R, INT_MAJOR_R, PITCH,
                        s + EXT_PHASE + PITCH / 2, external=False)
    cav = [(f - 0.02, 0.0)] + sorted(th, key=lambda p: p[0])
    zc = s + NUT_SHOULDER + a
    cav += [(s + NUT_THREAD_END + a, INT_MINOR_R), (zc - 0.26 * (INT_MINOR_R - 3.26), INT_MINOR_R), (zc, 3.26),
            (b - 0.58, 3.26), (b + 0.01, 3.76), (b + 0.01, 0.0)]
    sink = zcone(2 * INT_MAJOR_R + 0.2, 2 * INT_MINOR_R, f - 0.01, 0.55)     # thread-entry countersink
    return body.cut(revolve(cav)).cut(sink)


def ferrules(s: float, advance: float = 0.0, nut_solid: cq.Shape | None = None) -> list[cq.Shape]:
    """SS-403-1 front and SS-404-1 back ferrule, finger-tight shapes (the swage at make-up is not modeled:
    with advance > 0 the back ferrule is trimmed where the advanced nut overlaps it)."""
    fr = revolve([(s + z, r) for z, r in FRONT_FERRULE])
    bk = revolve([(s + z, r) for z, r in BACK_FERRULE])
    if advance > 0 and nut_solid is not None:
        fr, bk = fr.cut(nut_solid), bk.cut(nut_solid)
    return [fr, bk]


def nut_and_ferrules(s: float, advance: float = 0.0, nut_kw: dict | None = None) -> cq.Shape:
    """Nut plus both ferrules on a port along +Z whose tube stop is at z = s (compound of three solids)."""
    n = nut(s, advance, **(nut_kw or {}))
    return cq.Compound.makeCompound([n] + ferrules(s, advance, n))


def tube_port(s: float, axis=(0, 0, 1), origin=(0, 0, 0), face: float = BODY_FACE, advance: float = 0.0,
              bore: float = BORE, depth: float = 30.0, relief_r: float = RELIEF_R, runout: float = THREAD_RUNOUT,
              lead_in: float | None = None, nut_kw: dict | None = None, threads: bool = False):
    """(body stub, bore cut, nut+ferrules) for a port whose stop is `s` along `axis` from `origin`; the body's
    hex or block face toward this port is `face` mm from the stop (negative: behind it). `depth` is how far
    the flow bore runs past the stop: a branch bore ends at the run's axis (s), not through the far wall.
    `relief_r`, `runout`, `lead_in` (port_body) and `nut_kw` (nut) let a part whose maker's file gives them
    pass its own; the defaults are the p. 17 art and the catalog. threads=True draws the stub's and the nut's
    7/16-20 threads as right-hand helices (port_body_helix, nut_helix) instead of rings."""
    if threads:
        n = nut(s, advance, **(nut_kw or {}))
        parts = [port_body_helix(s, face, relief_r, runout, lead_in), port_bore(s, depth_below=depth, bore=bore),
                 cq.Compound.makeCompound([nut_helix(n, s, advance)] + ferrules(s, advance, n))]
    else:
        parts = [port_body(s, face, relief_r, runout, lead_in), port_bore(s, depth_below=depth, bore=bore),
                 nut_and_ferrules(s, advance, nut_kw)]
    out = []
    for p in parts:
        q = _rot_to(p, axis)
        out.append(q.translate(cq.Vector(*origin)))
    return out


# ------------------------------------------------------------------------------------------------ helical threads
# threads=True: the rings' own profile carried along a right-hand helix (cad/library/standards/threads.py), as
# SS-400-3's build.py first drew it. Crest flat P/8 and 60 deg flanks; crest on the UNF-2A major and root on the 2A
# minor (body), crest on the 2B minor and root on the 2B major (nut). Phase: the rings' crests where the helix crosses
# the port's local +X (the phase is a free choice: none of these parts has a maker's file to fit it to). The nut's
# root flats sit on the body's helix, so its ridges stay half a pitch from the body's crests wherever it is turned to.
def threads_module():
    """cad/library/standards/threads.py, imported only when a part asks for threads (the default builds never load it)."""
    from pathlib import Path
    std = str(Path(__file__).resolve().parents[1] / "standards")
    if std not in sys.path:
        sys.path.insert(0, std)
    import threads
    return threads


def thread_forms(pitch: float, ext: tuple, int_: tuple):
    """threads.Form pair (external, internal) for a Swagelok nut thread drawn as its rings are: crest flat P/8, 60 deg,
    external crest and root on ext = (major_r, minor_r), internal crest and root on int_ = (minor_r, major_r)."""
    TH = threads_module()
    e = TH.Form(pitch, 2 * ext[0], pitch / 8, pitch / 8).with_depth(ext[0] - ext[1])
    i = TH.Form(pitch, 2 * int_[1], pitch / 8, pitch / 8, external=False).with_depth(int_[1] - int_[0])
    return e, i


def _forms_7_16():
    return thread_forms(PITCH, (EXT_MAJOR_R, EXT_MINOR_R), (INT_MINOR_R, INT_MAJOR_R))


def port_body_helix(s: float, face: float = BODY_FACE, relief_r: float = RELIEF_R, runout: float = THREAD_RUNOUT,
                    lead_in: float | None = None) -> cq.Shape:
    """port_body(...) with a helical 7/16-20 thread in place of the rings: the stub drawn at the major diameter from
    the thread's start, the groove cut, then the same 45 deg end chamfer and (with `lead_in`) lead-in clips."""
    TH = threads_module()
    ext, _ = _forms_7_16()
    big, r_end = 12.0, EXT_MINOR_R - 0.1
    z_end = s + SOCKET_L
    plain = revolve([(s + face - 0.6, 0.0), (s + face - 0.6, relief_r), (s + runout - 0.3, relief_r),
                     (s + runout, EXT_MINOR_R), (s + runout, EXT_MAJOR_R), (z_end, EXT_MAJOR_R), (z_end, 0.0)])
    # the groove reaches no deeper than the minor radius, so running it past both ends cuts nothing more there
    phase = round((s + EXT_PHASE) % PITCH, 6)
    out = plain.cut(TH.external_cutter(ext, round(s + runout, 6), round(z_end, 6), phase, "right", limit=False))
    out = out.intersect(revolve([(s + face - 1.0, 0.0), (s + face - 1.0, big), (z_end - (big - r_end), big),
                                 (z_end, r_end), (z_end, 0.0)]))
    if lead_in is not None:
        z0, r0 = s + lead_in, relief_r + 1e-3
        out = out.intersect(revolve([(s + face - 1.0, 0.0), (s + face - 1.0, r0), (z0, r0), (z0 + big - r0, big),
                                     (z_end + 1.0, big), (z_end + 1.0, 0.0)]))
    return out.clean()


def nut_helix(n: cq.Shape, s: float, advance: float = 0.0) -> cq.Shape:
    """A nut(s, advance, ...) solid with its rings filled back to the minor diameter, the entry countersink cut again,
    and the helical 7/16-20 groove cut from the front face to the last ridge (NUT_THREAD_END)."""
    TH = threads_module()
    _, inn = _forms_7_16()
    f, z_end = s + NUT_FRONT - advance, s + NUT_THREAD_END - advance
    out = n.fuse(TH.annulus(INT_MINOR_R, INT_MAJOR_R + 0.05, f, z_end))
    out = out.cut(zcone(2 * INT_MAJOR_R + 0.2, 2 * INT_MINOR_R, f - 0.01, 0.55))
    phase = round((s + EXT_PHASE) % PITCH, 6)
    return out.cut(TH.internal_cutter(inn, round(f - 1.0, 6), round(z_end, 6), phase, "right")).clean()


def ext_thread_helix(z_lo: float, z_hi: float, z_phase: float) -> cq.Shape:
    """ext_thread(z_lo, z_hi, z_phase) as a right-hand helix: the major cylinder, the groove (crests at z_phase + k P
    where the helix crosses +X), and the same 45 deg end clips down to just under the minor radius."""
    TH = threads_module()
    ext, _ = _forms_7_16()
    r0 = EXT_MINOR_R - 0.1
    rise = min(1.5, (z_hi - z_lo) / 2 - 0.01)
    clip = revolve([(z_lo, 0.0), (z_lo, r0), (z_lo + rise, r0 + rise), (z_hi - rise, r0 + rise), (z_hi, r0),
                    (z_hi, 0.0)])
    plain = zcyl(2 * EXT_MAJOR_R, z_lo, z_hi - z_lo)
    g = TH.external_cutter(ext, round(z_lo, 6), round(z_hi, 6), round(z_phase % PITCH, 6), "right", limit=False)
    return plain.cut(g).intersect(clip).clean()


def locknut_helix(af: float, z0: float, t: float, z_phase: float) -> cq.Shape:
    """locknut(af, z0, t, z_phase) with a right-hand helical 7/16-20 thread: root flats on the external thread's helix
    (crests at z_phase), so the ridges sit half a pitch from its crests."""
    TH = threads_module()
    _, inn = _forms_7_16()
    out = body_hex(af, z0, z0 + t).cut(zcyl(2 * INT_MINOR_R, z0 - 1.0, t + 2.0))
    out = out.cut(TH.internal_cutter(inn, round(z0 - 1.0, 6), round(z0 + t + 1.0, 6), round(z_phase % PITCH, 6),
                                     "right"))
    for k in (zcone(2 * INT_MAJOR_R + 0.2, 2 * INT_MINOR_R, z0 - 0.01, 0.55),
              zcone(2 * INT_MINOR_R, 2 * INT_MAJOR_R + 0.2, z0 + t - 0.54, 0.55)):
        out = out.cut(k)
    return out.clean()


def npt_male_helix(length: float = 0.392 * IN, e0: float = 0.36351, tpi: float = 27.0, phase: float = 0.0,
                   chamfer: float = 0.35) -> cq.Shape:
    """1/8-27 NPT male thread along -Z from z = 0 (large end) to z = -length (small end, the thread's end) as a
    right-hand tapered helix (threads.tapered_external_cutter): ASME B1.20.1 basic form (60 deg, flanks square to the
    axis, h = 0.8 P, flats 0.038 P), pitch diameter e0 in. at the small end, 1:16 taper on the diameter, complete
    threads over the whole length (the standard's vanish and imperfect threads past L2 are not drawn), and a 45 deg
    chamfer at the small end from `chamfer` mm under the minor diameter. `phase`: the crests' axial position, mod P,
    where the helix crosses +X, measured from the small end toward the large end."""
    TH = threads_module()
    f = TH.npt(tpi, e0)
    tz = 1 / 32
    r_maj = lambda z: f.major / 2 + z * tz          # noqa: E731  z from the small end
    blank = cq.Solid.makeCone(r_maj(0.0), r_maj(length), length, cq.Vector(0, 0, 0))
    g = TH.tapered_external_cutter(f, 0.0, 0.0, round(length, 6), round(phase % f.pitch, 6), "right")
    r_end, big = f.minor / 2 - chamfer, 12.0
    clip = revolve([(0.0, 0.0), (0.0, r_end), (big - r_end, big), (length + 1.0, big), (length + 1.0, 0.0)])
    th = blank.cut(g).intersect(clip)
    return th.translate(cq.Vector(0, 0, -length)).clean()


def port_datum(s: float, axis, origin=(0, 0, 0), kind: str = "swagelok-1/4", face: float = BODY_FACE) -> dict:
    """Named datums of a 1/4 in. port (finger-tight unless noted): stop, axis, nut back face, nut front
    face, the hex flats' extent (where an open-end wrench bites), the body face and the gaps."""
    def at(d):
        return tuple(o + (s + d) * a for o, a in zip(origin, axis))
    return {"stop": at(0.0), "axis": tuple(float(a) for a in axis), "kind": kind,
            "nut_back": at(INSERT_D), "nut_front": at(NUT_FRONT),
            "nut_flats": [at(NUT_HEX_Z[0]), at(NUT_HEX_Z[1])],
            "body_face": at(face), "gap_finger_tight": NUT_FRONT - face,
            "gap_made_up": NUT_FRONT - face - MAKEUP_ADVANCE, "makeup_advance": MAKEUP_ADVANCE,
            "thread_engagement": {"finger_tight": SOCKET_L - NUT_FRONT,
                                  "made_up": SOCKET_L - (NUT_FRONT - MAKEUP_ADVANCE)}}


def assemble(body: cq.Shape, ports: list) -> cq.Shape:
    """Fuse each port's thread stub to the body, cut every bore, then add the nuts and ferrules (separate
    solids in one compound, so the nut does not merge with the body)."""
    b = body
    for stub, _bore, _nut in ports:
        b = b.fuse(stub)
    for _stub, bore, _nut in ports:
        b = b.cut(bore)
    solids = [b.clean()]
    for _s, _b, nf in ports:
        solids += list(nf.Solids())
    return cq.Compound.makeCompound(solids)


def npt_male(length: float = 9.97, d_large: float = 10.29, tpi: float = 27.0, rings: bool = True) -> cq.Shape:
    """1/8-27 NPT male thread along -Z from z = 0 (ASME B1.20.1: OD 0.405 in. at the large end, L4 0.392 in.),
    taper 1:16 on diameter, drawn as 60 deg rings (0.8 x 0.866 P deep, flat crests and roots) on the taper."""
    d_small = d_large - length / 16.0
    if not rings:
        return zcone(d_small, d_large, -length, length)
    p = IN / tpi
    h = 0.8 * 0.866 * p

    def rc(z):                                   # crest radius on the taper at z (z <= 0)
        return (d_large + z / 16.0) / 2

    pts = [(0.0, 0.0), (0.0, rc(0.0) - h)]
    zc = -0.5 * p
    while zc - 0.5 * p > -length + 0.2:
        pts += [(zc + 0.4 * p, rc(zc) - h + 0.05 * h), (zc + 0.05 * p, rc(zc)), (zc - 0.05 * p, rc(zc)),
                (zc - 0.4 * p, rc(zc) - h + 0.05 * h)]
        zc -= p
    pts += [(-length + 0.35, rc(-length) - h), (-length, rc(-length) - h - 0.35), (-length, 0.0)]
    return revolve(pts)


def body_hex(af: float, z0: float, z1: float, chamfer: bool = True) -> cq.Shape:
    """Hex along +Z from z0 to z1, corners turned to a 30 deg chamfer at both ends (like the catalog art)."""
    hx = hex_prism(af, z0, z1 - z0)
    if not chamfer:
        return hx
    rc = af / math.sqrt(3.0)
    t = math.tan(math.radians(60))
    r0 = af / 2 * 1.005
    prof = [(z0, 0.0), (z0, r0), (z0 + (rc + 0.4 - r0) / t, rc + 0.4), (z1 - (rc + 0.4 - r0) / t, rc + 0.4),
            (z1, r0), (z1, 0.0)]
    return hx.intersect(revolve(prof))


def forged_body(path, thick: float, ends, ch: float = 0.4) -> cq.Shape:
    """Forged tee, cross or elbow body: a closed outline in the XZ plane, extruded +-thick/2 along Y (the
    wrench flats), with `ch` mm chamfers on every outline edge of both flats and on the arm-end corners.
    `path` starts with a point; each later item is a point (line to it) or (mid, end) (arc through mid).
    `ends` lists the arm-end planes as ('x', value) or ('z', value)."""
    wp = cq.Workplane("XZ").moveTo(*path[0])
    for seg in path[1:]:
        wp = wp.lineTo(*seg) if isinstance(seg[0], (int, float)) else wp.threePointArc(seg[0], seg[1])
    solid = wp.close().extrude(thick / 2, both=True).val()

    def along_y(e):
        d = e.endPoint() - e.startPoint()
        return d.Length > 1e-6 and abs(abs(d.y) - d.Length) < 1e-6

    def on_end(e):
        c = e.Center()
        return any(abs((c.x if ax == "x" else c.z) - v) < 1e-6 for ax, v in ends)

    edges = [e for e in solid.Edges() if (along_y(e) and on_end(e)) or abs(abs(e.Center().y) - thick / 2) < 1e-6]
    try:
        return solid.chamfer(ch, None, edges).clean()
    except Exception:                                   # OCC refuses: keep the arm-end corners only
        return solid.chamfer(ch, None, [e for e in solid.Edges() if along_y(e) and on_end(e)]).clean()


def ext_thread(z_lo: float, z_hi: float, z_phase: float, runout: float = 0.6) -> cq.Shape:
    """Plain 7/16-20 external thread (rings) from z_lo to z_hi with 45 deg runouts to the minor radius at both
    ends; crest centers at z_phase + k * P."""
    th = thread_profile(z_lo, z_hi, EXT_MAJOR_R, EXT_MINOR_R, PITCH, z_phase, external=True)
    pts = [(z_lo, 0.0)] + sorted(th, key=lambda p: p[0]) + [(z_hi, 0.0)]
    r0 = EXT_MINOR_R - 0.1
    rise = min(1.5, (z_hi - z_lo) / 2 - 0.01)             # 45 deg chamfers that clear the major radius
    clip = revolve([(z_lo, 0.0), (z_lo, r0), (z_lo + rise, r0 + rise), (z_hi - rise, r0 + rise), (z_hi, r0),
                    (z_hi, 0.0)])
    return revolve(pts).intersect(clip)


def locknut(af: float, z0: float, t: float, z_phase: float) -> cq.Shape:
    """Hex locknut (7/16-20 internal rings, ridges half a pitch from the external thread's crests at z_phase),
    30 deg chamfered corners and 0.5 mm thread countersinks at both faces, from z0 to z0 + t."""
    body = body_hex(af, z0, z0 + t)
    th = thread_profile(z0 - 0.01, z0 + t + 0.01, INT_MINOR_R, INT_MAJOR_R, PITCH, z_phase + PITCH / 2,
                        external=False)
    cav = revolve([(z0 - 0.02, 0.0)] + sorted(th, key=lambda p: p[0]) + [(z0 + t + 0.02, 0.0)])
    sinks = [zcone(2 * INT_MAJOR_R + 0.2, 2 * INT_MINOR_R, z0 - 0.01, 0.55),
             zcone(2 * INT_MINOR_R, 2 * INT_MAJOR_R + 0.2, z0 + t - 0.54, 0.55)]
    out = body.cut(cav)
    for k in sinks:
        out = out.cut(k)
    return out


def hex_cone(s: float, face: float, r_face: float, r_end: float, length: float) -> cq.Shape:
    """Conical shoulder from a body hex's port-side face (r_face at stop-relative `face`) down to r_end over
    `length` toward the port, on a port along +Z with its stop at z = s (rotate with the port)."""
    z0 = s + face
    return revolve([(z0 - 0.3, 0.0), (z0 - 0.3, r_face), (z0, r_face), (z0 + length, r_end), (z0 + length, 0.0)])


def engraved_arrow(x_surf: float, length: float = 10.0, width: float = 4.0, depth: float = 0.12) -> cq.Shape:
    """Flow arrow (along +Z) as a solid to cut from a surface at x = x_surf (normal +X), depth mm deep."""
    h, w = length / 2, width / 2
    pts = [(-h, -w * 0.35), (h - w, -w * 0.35), (h - w, -w), (h, 0.0), (h - w, w), (h - w, w * 0.35), (-h, w * 0.35)]
    wp = cq.Workplane("YZ").polyline([(y, z) for z, y in pts]).close()
    return wp.extrude(depth + 2.0).val().translate(cq.Vector(x_surf - depth, 0, 0))


# ------------------------------------------------------------------------------------------------ outputs
def render_png(shape, path, color="#b9c2ca", size=(900, 700), view=(1, -1.3, 0.8), label: str = "",
               up=(0, 0, 1)) -> None:
    """Small still of one part (render, not a photo), labeled with PIL."""
    import tempfile
    from pathlib import Path

    import pyvista as pv
    from PIL import Image, ImageDraw
    with tempfile.TemporaryDirectory() as td:
        stl = Path(td) / "p.stl"
        cq.exporters.export(cq.Workplane().add(shape), str(stl), tolerance=0.02, angularTolerance=0.08)
        mesh = pv.read(str(stl))
        pl = pv.Plotter(off_screen=True, window_size=size)
        pl.set_background("white")
        pl.add_mesh(mesh, color=color, smooth_shading=True, split_sharp_edges=True, specular=0.5, specular_power=20)
        edges = mesh.extract_feature_edges(35)
        if edges.n_points:
            pl.add_mesh(edges, color="#4a5560", line_width=1)
        c = mesh.center
        L = max(mesh.bounds[1] - mesh.bounds[0], mesh.bounds[3] - mesh.bounds[2], mesh.bounds[5] - mesh.bounds[4])
        v = [x / math.sqrt(sum(y * y for y in view)) for x in view]
        pl.camera_position = [tuple(c[i] + 2.0 * L * v[i] for i in range(3)), tuple(c), up]
        pl.reset_camera()          # keep the view direction, fit the whole part in the frame
        pl.camera.zoom(0.92)
        pl.enable_anti_aliasing("ssaa")
        img = pl.screenshot(return_img=True)
        pl.close()
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    try:
        from PIL import ImageFont
        f1, f2 = ImageFont.load_default(size=17), ImageFont.load_default(size=14)
    except TypeError:          # Pillow < 10.1
        f1 = f2 = None
    d.text((12, 10), label, fill=(20, 20, 20), font=f1)
    d.text((12, size[1] - 24), "render from a reconstruction (not a photo, not vendor CAD); mm", fill=(90, 90, 90), font=f2)
    im.save(path)


def lib_build(here, drawing, source: str = "auto"):
    """The parts library's convention (cad/library/libcad.py): build(source) -> (cadquery.Workplane, source
    used). No vendor STEP is cached for these parts, so "auto" returns the reconstruction (`drawing`)."""
    from pathlib import Path as _P
    lib = str(_P(here).resolve().parents[1])
    if lib not in sys.path:
        sys.path.insert(0, lib)
    import libcad
    return libcad.choose(_P(here), drawing, source)


def cli(build_fn, label: str, datums_fn=None, view=(1, -1.3, 0.8)) -> None:
    """Command line shared by the build.py files: --step, --render, and a bounding-box print."""
    import argparse
    import json
    from pathlib import Path
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", type=Path)
    ap.add_argument("--render", type=Path)
    ap.add_argument("--datums", action="store_true", help="print the datums as JSON")
    a = ap.parse_args()
    w = build_fn()
    if a.step:
        cq.exporters.export(w, str(a.step))
    if a.render:
        render_png(w.val(), a.render, label=label, view=view)
    bb = w.val().BoundingBox()
    print(f"bbox x {bb.xmin:.2f}..{bb.xmax:.2f} y {bb.ymin:.2f}..{bb.ymax:.2f} z {bb.zmin:.2f}..{bb.zmax:.2f}; "
          f"volume {w.val().Volume():.0f} mm3")
    if a.datums and datums_fn:
        print(json.dumps(datums_fn(), indent=1, default=float))
