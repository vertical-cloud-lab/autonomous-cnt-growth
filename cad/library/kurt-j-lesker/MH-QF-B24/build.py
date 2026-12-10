"""Kurt J. Lesker MH-QF-B24: FLEX HOSE,SS,24"OAL,QF25 FLGS, 1"ID,.008"WALL.

Reconstruction from Lesker's public part page (spec table); every dimension's source and
confidence is in part.yaml. Lesker's own STEP is behind a login, so it is not used here: a person can save
it in cad/vendor-cache/kurt-j-lesker/<part number>/, list it in part.yaml `vendor_cad.files` (file and
sha256), and build() will return it instead.
Frame: mm; see DATUMS (origin, outward normal, xref) for the mating faces.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "MH-QF-B24"

L = 609.6            # free length flange face to flange face, 24 in. (Lesker spec table)
ID = 25.4            # bellows ID 1 in. (Lesker spec table)
OD = 34.0            # convolution OD: agent-proposed (no drawing), confidence low
CUFF_OD, CUFF_L = 28.6, 12.0  # plain cuff between the flange and the convolutions: agent-proposed
MIN_BEND_R = 51.0    # minimum centerline bend radius for static bends: agent-proposed (2 x ID), to confirm
DATUMS = dict(end_a=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="KF25 face, straight hose"),
              end_b=dict(origin=[0, 0, -L], normal=[0, 0, -1], xref=[1, 0, 0], note="KF25 face, straight hose"))


def path_length(pts) -> float:
    import math
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def reconstruction(path=None) -> cq.Workplane:
    """Straight hose, or a hose swept along `path` (list of points, first and last at the flange faces,
    the first and last segments along the flange normals). Convolutions drawn as a smooth tube."""
    kd = V.kf_flange_depth("KF25", CUFF_OD)
    if path is None:
        a = V.kf_flange("KF25", CUFF_OD, ID)
        b = V.flip(V.kf_flange("KF25", CUFF_OD, ID), -L)
        cuffs = V.tube(CUFF_OD, ID, -kd + 0.01, -kd - CUFF_L).union(V.tube(CUFF_OD, ID, -L + kd + CUFF_L, -L + kd - 0.01))
        hose = V.tube(OD, ID, -kd - CUFF_L, -L + kd + CUFF_L)
        return a.union(b).union(cuffs).union(hose)
    from libload import place
    p = [cq.Vector(*q) for q in path]
    n0, n1 = (p[0] - p[1]).normalized(), (p[-1] - p[-2]).normalized()
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    solids = []
    for q, n in ((p[0], n0), (p[-1], n1)):                # flanges and plain cuffs on the end segments
        xr = (1, 0, 0) if abs(n.x) < 0.9 else (0, 1, 0)
        solids += place(V.kf_flange("KF25", CUFF_OD, ID), f0, at=tuple(q), normal=tuple(n), xref=xr).solids().vals()
        solids.append(_seg(q - n * (kd - 0.01), q - n * (kd + CUFF_L), CUFF_OD / 2, ID / 2, ext=0.0))
    # convolutions drawn as a smooth tube: short straight segments along the centerline (a spline sweep in
    # OpenCascade was slow and unreliable for this path), overlapping 0.3 mm at each joint
    pts = _trim(p, kd + CUFF_L, kd + CUFF_L)
    for a_, b_ in zip(pts, pts[1:]):
        solids.append(_seg(a_, b_, OD / 2, ID / 2))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def _seg(a, b, ro, ri, ext=0.3):
    d = b - a
    u = d.normalized()
    s = cq.Solid.makeCylinder(ro, d.Length + 2 * ext, a - u * ext, u)
    return s.cut(cq.Solid.makeCylinder(ri, d.Length + 2 * ext + 2, a - u * (ext + 1), u))


def _trim(p, d0, d1):
    """Points of the polyline p from arc length d0 to (total - d1)."""
    seg = [(a, b, (b - a).Length) for a, b in zip(p, p[1:])]
    total = sum(s[2] for s in seg)
    out, acc = [], 0.0
    for a, b, l in seg:
        for d in (d0, total - d1):
            if acc <= d <= acc + l and l > 0:
                out.append((d, a + (b - a) * ((d - acc) / l)))
        if d0 < acc < total - d1:
            out.append((acc, a))
        acc += l
    return [q for _, q in sorted(out, key=lambda t: t[0])]


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
