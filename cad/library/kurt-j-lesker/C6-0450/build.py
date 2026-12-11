"""Kurt J. Lesker C6-0450: CROSS, 6-WAY, SS, 2.50" TUBE OD, 4-1/2" CF (DN63CF).

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed)
and ISO/TS 3669-2:2007; flange profiles in ../_cf.py, every number's source and uncertainty in part.yaml.
Center to face 104.775 mm (4.125 in.); the spec table's Dim A 4.12 in. is this rounded. Three 2.500 x 0.065 in.
tubes cross at the center and end in 0.305 in. deep sockets of the fixed flanges and 0.125 in. sockets of the
rotatable flanges' knife rings. Lesker's model has one rotatable flange per axis, on -x, -y and -z (in this frame,
which is Lesker's); the earlier model had them on -z and +x. The rotatable bolt rings are 19.05 mm thick, the
fixed flanges 17.272, so a bolt through a rotatable port grips 1.78 mm more (BOLT_T).
Frame: mm, center at the origin, arm axes on x, y, z; each port's DATUMS gives its face, normal and xref (holes
straddle xref). Solids: the welded body (tubes, fixed flanges, knife rings) and the three loose bolt rings.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

_s = importlib.util.spec_from_file_location("lesker_cf", HERE.parent / "_cf.py")
CF = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CF)

VENDOR, PN = "kurt-j-lesker", "C6-0450"
SIZE = "DN63CF"
S = CF.SIZES[SIZE]
C = CF._in(4.125)                       # 104.775 center to flange face, measured
TUBE_OD, WALL = CF._in(2.500), CF._in(0.065)
ROTATABLE = ("-x", "-y", "-z")          # Lesker's model: one rotatable flange per axis
AXES = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}
XREF = {"+x": (0, 0, 1), "-x": (0, 0, 1), "+y": (0, 0, 1), "-y": (0, 0, 1), "+z": (1, 0, 0), "-z": (1, 0, 0)}
BOLT_T = {k: (S["rot"]["t"] if k in ROTATABLE else S["t"]) for k in AXES}   # flange thickness at the bolt holes
DATUMS = {f"port_{k}": dict(origin=[C * a for a in v], normal=list(v), xref=list(XREF[k]),
                            note=("DN63CF rotatable" if k in ROTATABLE else "DN63CF fixed")
                            + f" face; holes straddle xref; bolt grip {BOLT_T[k]:.3f}") for k, v in AXES.items()}
DATUMS["center"] = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="cross center, arm axes on x, y, z")


def _orient(wp, port):
    from libload import place
    v = AXES[port]
    return place(wp, dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0]), at=[C * a for a in v], normal=v,
                 xref=XREF[port])


def reconstruction(parts: str = "all", lesker_simplified: bool = False) -> cq.Workplane:
    """parts 'all' or 'body'. lesker_simplified draws the flanges the way Lesker's STEP of this part does (fixed
    flanges: flat recess floor, no knife edge, square OD edges and socket mouth; bolt rings square-edged with their
    leak-check grooves), only to compare with it; Lesker's DXF drawing has the knife edges and chamfers."""
    sys.path.insert(0, str(HERE.parents[1] / "standards"))
    ro, ri = TUBE_OD / 2, TUBE_OD / 2 - WALL
    end = C - S["t"] + S["socket_l"]                       # 95.25: tube ends (same for the rotatable sockets)
    body = None
    for v in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]:
        s = cq.Solid.makeCylinder(ro, 2 * end, cq.Vector(*[-end * a for a in v]), cq.Vector(*v))
        body = s if body is None else body.fuse(s)
    for v in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]:
        body = body.cut(cq.Solid.makeCylinder(ri, 2 * end + 2, cq.Vector(*[-(end + 1) * a for a in v]), cq.Vector(*v)))
    body = cq.Workplane("XY").newObject([body.clean()])
    rings = []
    for port in AXES:
        if port in ROTATABLE:
            br, ring = CF.rotatable(SIZE, simplified=lesker_simplified, slots=True)   # the STEP has them on every ring
            body = body.union(_orient(ring, port))
            rings.append(_orient(br, port))
        else:
            body = body.union(_orient(CF.fixed(SIZE, simplified=lesker_simplified), port))
    if parts == "body":
        return body
    return CF._wp(body.solids().vals() + [r.val() for r in rings])


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
