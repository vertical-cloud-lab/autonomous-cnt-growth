"""Kurt J. Lesker MH-QF-B24: FLEX HOSE, SS, 24 in. OAL, QF25 FLGS, 1 in. ID, 0.008 in. WALL.

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and
measured in /tmp; never committed or rendered) and checked against Lesker's spec table (24 in., 1 in. ID, 0.008 in.
wall). The hose is drawn with its real convolutions: 103 hydroformed U-convolutions at 5.500 pitch, crest OD 36.0,
root ID 26.1, wall 0.203, semicircular crests and roots joined by radial flanks; each end is a stub KF25 flange
(15 deg taper onto a 27.2 neck, a 30 deg cone out to the 37.5 cuff the end convolution is welded to).
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own model.
Frame: straight hose along z, end_a's KF25 face at z = 0 (hose toward -z), end_b's face at z = -L.
build(path=[...]) sweeps the hose along a centerline (first and last points on the two faces, end segments along the
face normals); each convolution is placed on the curve with its axis along the local tangent.
build(path=[...], envelope=True) draws the check envelope instead (real end flanges, a solid of the crest OD between
the cuffs): use it for interference checks and assembly replays, the convolutions for exports and renders.
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import cadquery as cq

_s = importlib.util.spec_from_file_location("lesker_kf", Path(__file__).resolve().parent.parent / "_kf.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "MH-QF-B24"

L = 609.6            # flange face to flange face, 24 in. (spec table; Lesker's model 609.592)
ID = 25.4            # nominal ID 1 in. (spec table); the convolution roots are 26.1 (model)
OD = 36.0            # convolution crest OD (model 36.001)
ROOT_ID = 26.1       # convolution root ID (model 26.099)
WALL = 0.203         # 0.008 in. (spec table; model)
PITCH = 5.500        # (model)
N_CONV = 103         # crests (model)
CREST_R = 1.276      # mid-wall radius of the crest arc (model 1.276)
ROOT_R = PITCH / 2 - CREST_R    # 1.474 (model 1.477): semicircular crests and roots, radial flanks
FLANGE_LEN = 19.996  # face to the end of the cuff (model)
FL = dict(od=39.878, bore=24.000, cb=26.416, neck_od=27.200, cuff_od=37.500,      # end flange (model)
          rim_end=3.048, taper_end=4.746, neck_end=15.520, cone_end=18.493, cuff_end=FLANGE_LEN)
LEAD = (L - 2 * FLANGE_LEN - N_CONV * PITCH) / 2      # plain root-diameter lead at each end (1.55)
CUFF_OD = FL["cuff_od"]
# Minimum centerline bend radius. Lesker publishes none; Leybold's catalog (p. 27) gives a DN25 hydroformed hose of
# the same OD (33 to 36) an inside bend radius of 63 mm once and 103 mm for repeated bending: plus half the 36.0 OD.
MIN_BEND_R = 63.0 + OD / 2              # 81.0: single (static) bend, centerline (rule; see part.yaml)
MIN_BEND_R_REPEATED = 103.0 + OD / 2    # 121.0: repeated bending, centerline (rule)
ENVELOPE_PAD = 0.1                      # envelope_hose(): radial margin over the crest OD (see there)
DATUMS = dict(end_a=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="KF25 face, straight hose"),
              end_b=dict(origin=[0, 0, -L], normal=[0, 0, -1], xref=[1, 0, 0], note="KF25 face, straight hose"))


def path_length(pts) -> float:
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def end_flange() -> cq.Workplane:
    """Stub KF25 flange, face at z = 0, body toward -z (to the cuff end at -FLANGE_LEN)."""
    f = FL
    R, rb, cb = f["od"] / 2, f["bore"] / 2, f["cb"] / 2
    pts = [(cb, 0), (R, 0), (R, -f["rim_end"]), (f["neck_od"] / 2, -f["taper_end"]), (f["neck_od"] / 2, -f["neck_end"]),
           (f["cuff_od"] / 2, -f["cone_end"]), (f["cuff_od"] / 2, -f["cuff_end"]), (rb, -f["cuff_end"]),
           (rb, -kf.CB_DEPTH), (cb, -kf.CB_DEPTH)]
    return kf._rev(pts)


def _radii():
    w2 = WALL / 2
    r_root = ROOT_ID / 2 + w2                     # mid-wall radius at the root bottom
    r_crest = OD / 2 - w2
    rrc, rcc = r_root + ROOT_R, r_crest - CREST_R  # root and crest arc centers (radius)
    return w2, r_root, rrc, rcc


def convolutions(n: int = N_CONV, lead0: float = LEAD, lead1: float = LEAD, pitch: float = PITCH) -> cq.Workplane:
    """n convolutions as one revolved thin wall along +z, from z = -lead0 to n * pitch + lead1 (root bottoms at
    z = 0 and n * pitch). Exact arcs: the outer (air) side has crest radius CREST_R + w/2 and root radius
    ROOT_R - w/2, the inner (vacuum) side CREST_R - w/2 and ROOT_R + w/2."""
    s = pitch / PITCH
    cr, rr = CREST_R * s, ROOT_R * s
    w2, r_root, rrc, rcc = _radii()
    rrc, rcc = r_root + rr, (OD / 2 - w2) - cr
    c45 = math.cos(math.radians(45))
    V = lambda r, z: cq.Vector(r, 0, z)              # noqa: E731  (the profile lies in the x-z plane)
    edges, cur = [], [V(r_root + w2, -lead0)]

    def line(r, z):
        p = V(r, z)
        if (p - cur[0]).Length > 1e-9:
            edges.append(cq.Edge.makeLine(cur[0], p))
            cur[0] = p

    def arc(rm, zm, r, z):
        p = V(r, z)
        edges.append(cq.Edge.makeThreePointArc(cur[0], V(rm, zm), p))
        cur[0] = p

    line(r_root + w2, 0.0)
    for i in range(n):                                       # outer surface, +z
        z0 = i * pitch
        a, b, zc = rr - w2, cr + w2, z0 + pitch / 2
        arc(rrc - a * c45, z0 + a * c45, rrc, z0 + a)
        line(rcc, z0 + a)
        arc(rcc + b, zc, rcc, zc + b)
        line(rrc, zc + b)
        arc(rrc - a * c45, z0 + pitch - a * c45, rrc - a, z0 + pitch)
    zt = n * pitch
    line(r_root + w2, zt + lead1)
    line(r_root - w2, zt + lead1)
    line(r_root - w2, zt)
    for i in reversed(range(n)):                             # inner surface, -z
        z0 = i * pitch
        a, b, zc = rr + w2, cr - w2, z0 + pitch / 2
        arc(rrc - a * c45, z0 + pitch - a * c45, rrc, z0 + pitch - a)
        line(rcc, zc + b)
        arc(rcc + b, zc, rcc, zc - b)
        line(rrc, z0 + a)
        arc(rrc - a * c45, z0 + a * c45, rrc - a, z0)
    line(r_root - w2, -lead0)
    line(r_root + w2, -lead0)
    face = cq.Face.makeFromWires(cq.Wire.assembleEdges(edges))
    return cq.Workplane("XY").newObject([cq.Solid.revolve(face, 360, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))])


def straight() -> cq.Workplane:
    a = end_flange()
    b = end_flange().rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, -L))
    hose = convolutions().rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, -FLANGE_LEN - LEAD))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(a.solids().vals() + b.solids().vals()
                                                                  + hose.solids().vals())])


def _at(seg, total, s):
    """Point at arc length s along the polyline (list of (a, b, length))."""
    s = min(max(s, 0.0), total)
    acc = 0.0
    for a, b, l in seg:
        if acc + l >= s and l > 0:
            return a + (b - a) * ((s - acc) / l)
        acc += l
    return seg[-1][1]


def swept(path) -> cq.Workplane:
    """The hose along `path`: end flanges on the end segments, one convolution per pitch placed on the curve
    (axis along the chord over that pitch), each overlapping its neighbors by a short root-diameter lead so the
    outside of a bend stays closed."""
    from libload import place
    p = [cq.Vector(*q) for q in path]
    seg = [(a, b, (b - a).Length) for a, b in zip(p, p[1:])]
    total = sum(x[2] for x in seg)
    pitch = (total - 2 * FLANGE_LEN - 2 * LEAD) / N_CONV       # the path is solved to the hose length: = PITCH
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    solids = []
    for q, n in ((p[0], (p[0] - p[1]).normalized()), (p[-1], (p[-1] - p[-2]).normalized())):
        xr = (1, 0, 0) if abs(n.x) < 0.9 else (0, 1, 0)
        solids += place(end_flange(), f0, at=tuple(q), normal=tuple(n), xref=xr).solids().vals()
    one = convolutions(1, 0.6, 0.6, pitch).translate((0, 0, -pitch / 2))   # centered on z = 0
    for i in range(N_CONV):
        sc = FLANGE_LEN + LEAD + (i + 0.5) * pitch
        c = _at(seg, total, sc)
        t = (_at(seg, total, sc + pitch / 2) - _at(seg, total, sc - pitch / 2)).normalized()
        xr = (1, 0, 0) if abs(t.x) < 0.9 else (0, 1, 0)
        solids += place(one, f0, at=tuple(c), normal=tuple(t), xref=xr).solids().vals()
    for k, sgn in ((FLANGE_LEN, 1), (total - FLANGE_LEN - LEAD, 1)):        # the two end leads
        a, b = _at(seg, total, k), _at(seg, total, k + LEAD)
        t = (b - a).normalized()
        xr = (1, 0, 0) if abs(t.x) < 0.9 else (0, 1, 0)
        w2, r_root, _, _ = _radii()
        lead = kf._tube(r_root + w2, r_root - w2, 0.0, LEAD + 0.3)
        solids += place(lead, f0, at=tuple(a), normal=tuple(t), xref=xr).solids().vals()
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def envelope_hose(path=None) -> cq.Workplane:
    """Check envelope of the hose: the two real end flanges and, between the cuff ends, one solid of the 36.0 crest
    OD plus ENVELOPE_PAD along the centerline (a cylinder per path segment, a sphere at each inner vertex so the outside of a bend
    stays closed). It contains every convolution, so a check that finds nothing in it finds nothing in the hose;
    the bore is drawn solid (nothing belongs inside it). A Boolean against it takes well under a second, against
    the 103 separate convolutions about 55 s (integration pass of PR 40)."""
    if path is None:
        path = [(0, 0, 0), (0, 0, -L)]
    p = [cq.Vector(*q) for q in path]
    seg = [(a, b, (b - a).Length) for a, b in zip(p, p[1:])]
    total = sum(x[2] for x in seg)
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    from libload import place
    solids = []
    for q, n in ((p[0], (p[0] - p[1]).normalized()), (p[-1], (p[-1] - p[-2]).normalized())):
        xr = (1, 0, 0) if abs(n.x) < 0.9 else (0, 1, 0)
        solids += place(end_flange(), f0, at=tuple(q), normal=tuple(n), xref=xr).solids().vals()
    s0, s1 = FLANGE_LEN, total - FLANGE_LEN          # the convolved length, cuff end to cuff end
    pts, acc = [_at(seg, total, s0)], 0.0
    for a, b, ln in seg:
        acc += ln
        if s0 + 1e-6 < acc < s1 - 1e-6:
            pts.append(b)
    pts.append(_at(seg, total, s1))
    r = OD / 2 + ENVELOPE_PAD                       # a convolution placed on a chord pokes up to 0.05 mm past
    body = []
    for a, b in zip(pts, pts[1:]):
        if (b - a).Length > 1e-6:
            body.append(cq.Solid.makeCylinder(r, (b - a).Length, a, (b - a).normalized()))
    body += [cq.Solid.makeSphere(r, q, cq.Vector(0, 0, 1), -90, 90, 360) for q in pts[1:-1]]
    hose = body[0].fuse(*body[1:]).clean() if len(body) > 1 else body[0]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids + hose.Solids())])


def reconstruction(path=None, envelope: bool = False) -> cq.Workplane:
    """Straight hose, or the hose swept along `path`. envelope=True: the check envelope (envelope_hose)."""
    if envelope:
        return envelope_hose(path)
    return straight() if path is None else swept(path)


def vendor():
    return None


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: Lesker's STEP from cad/vendor-cache/ when
    part.yaml lists it and the hash matches, otherwise the reconstruction ("drawing"). Options (kw) always use the
    reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 3), "cm3")
