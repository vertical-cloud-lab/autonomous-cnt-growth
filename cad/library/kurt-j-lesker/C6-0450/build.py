"""Kurt J. Lesker C6-0450: CROSS, 6-WAY, SS, 2.50"TUBE OD 4-1/2"CF.

Reconstruction from Lesker's public part page (spec table and dimensional drawing C6-0450.svg); every dimension's source and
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

VENDOR, PN = "kurt-j-lesker", "C6-0450"

C = 104.648          # center to flange face, Dim A 4.12 in. (Lesker spec table)
TUBE_OD, WALL = 63.5, 1.651   # 2.5 in. tube (spec table); 0.065 in. wall agent-proposed (not on the page)
ROTATABLE = ("-z", "+x")      # the drawing shows two rotatable flanges among its four in-plane ports
AXES = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}
XREF = {"+x": (0, 0, 1), "-x": (0, 0, 1), "+y": (0, 0, 1), "-y": (0, 0, 1), "+z": (1, 0, 0), "-z": (1, 0, 0)}
DATUMS = {f"port_{k}": dict(origin=[C * a for a in v], normal=list(v), xref=list(XREF[k]),
                            note="DN63CF face; holes straddle xref") for k, v in AXES.items()}
DATUMS["center"] = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="cross center, arm axes on x, y, z")


def _orient(wp, port):
    from libload import place
    v = AXES[port]
    return place(wp, dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0]), at=[C * a for a in v], normal=v,
                 xref=XREF[port])


def reconstruction() -> cq.Workplane:
    ri, ro = TUBE_OD / 2 - WALL, TUBE_OD / 2
    t = V.CF["DN63CF"]["t"]
    body = None
    for v in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]:
        s = cq.Solid.makeCylinder(ro, 2 * (C - t) + 0.02, cq.Vector(*[-(C - t) * a - 0.01 * a for a in v]), cq.Vector(*v))
        body = s if body is None else body.fuse(s)
    for v in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]:
        body = body.cut(cq.Solid.makeCylinder(ri, 2 * C + 2, cq.Vector(*[-(C + 1) * a for a in v]), cq.Vector(*v)))
    out = cq.Workplane("XY").newObject([body.clean()])
    for port in AXES:
        fl = V.rotatable_cf_flange("DN63CF", bore=2 * ri) if port in ROTATABLE else V.cf_flange("DN63CF", bore=2 * ri)
        out = out.add(_orient(fl, port))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([s for s in out.solids().vals()])])


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
