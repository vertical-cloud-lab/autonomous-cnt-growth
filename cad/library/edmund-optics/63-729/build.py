"""Edmund Optics #63-729 TECHSPEC CompactTL 0.5X telecentric lens, 110 mm working distance, C-mount: our reconstruction and the vendor STEP.

Sources: the maker's drawing (PDF "63729", sheet 1 of 1) for the 166.55 mm overall length to the
C-mount shoulder, the 40.00 mm front barrel (61.03 mm), the 24.41 mm taper, the 18.00 mm tube
(73.11 mm), the 30.00 mm knurled ring (8.00 mm), the 4.00 mm C-mount thread (1"-32 UN-2A), the
M37 x 0.75 filter thread, the M20 x 0.5-6H internal thread 10.00 mm deep and the front element 2.00 mm
behind the front; the maker's STEP step_63729.step (cached, not committed) for the spherical blend and
30 degree cone of the taper, the twelve scallops on the ring and the set-screw hole; the product page for
the optical data (see part.yaml). The vendor STEP puts the object plane at x = 0: the 110 mm working
distance is measured from the front of the housing.

Frame: z along the optical axis, toward the object; origin on the axis at the C-mount shoulder (the
flange that seats on the camera's C-mount face); the C-mount thread reaches back to z = -4.0; the front
of the housing is at z = +166.55 and the object plane at z = +276.55. A set screw in the ring is on +y.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "edmund-optics" / "63-729" / "step_63729.step"

L = 166.55                        # drawing: overall length, front to C-mount shoulder, high
WD = 110.0                        # product page: working distance 110 mm (+/- 1 mm), high
D_FRONT, L_FRONT = 40.00, 61.03   # drawing, high
L_TAPER = 24.41                   # drawing; STEP: 10 mm spherical blend (R 20) then a 30 degree cone, high
D_TUBE, L_TUBE = 18.00, 73.11     # drawing, high
D_RING, L_RING = 30.00, 8.00      # drawing, high
D_CMOUNT, L_CMOUNT = 25.4, 4.00   # drawing: 1"-32 UN-2A, modeled at the major diameter, high
D_M20, M20_DEPTH = 19.4, 10.0     # drawing M20 x 0.5-6H, 10.00 deep; STEP bore 19.4 mm, high
D_FILTER, FRONT_RECESS = 36.2, 2.0   # drawing: M37 x 0.75 filter thread (STEP bore 36.2 mm), element 2.00 mm in, high
N_SCALLOP, R_SCALLOP, R_SCALLOP_C = 12, 3.0, 17.5   # STEP: ring scallops, high
GROOVE_Z = L - (222.15 - 110.0)   # STEP: V groove on the 18 mm tube (the line on the drawing), high


def own():
    z_tube = L - L_FRONT - L_TAPER                # where the taper meets the 18 mm tube
    z_blend = L - L_FRONT - 10.0                  # end of the spherical blend
    r_blend = math.sqrt(20.0 ** 2 - 10.0 ** 2)    # 17.32 mm
    prof = (cq.Workplane("XZ")
            .moveTo(0, -L_CMOUNT)
            .lineTo(D_CMOUNT / 2 - 0.3, -L_CMOUNT).lineTo(D_CMOUNT / 2, -L_CMOUNT + 0.3)
            .lineTo(D_CMOUNT / 2, 0).lineTo(D_RING / 2 - 0.5, 0).lineTo(D_RING / 2, 0.5)
            .lineTo(D_RING / 2, L_RING - 0.5).lineTo(D_RING / 2 - 0.5, L_RING)
            .lineTo(D_TUBE / 2, L_RING)
            .lineTo(D_TUBE / 2, z_tube)
            .lineTo(r_blend, z_blend)
            .threePointArc((20.0 * math.cos(math.radians(15)), L - L_FRONT - 20.0 * math.sin(math.radians(15))),
                           (D_FRONT / 2, L - L_FRONT))
            .lineTo(D_FRONT / 2, L - 0.5).lineTo(D_FRONT / 2 - 0.5, L)
            .lineTo(0, L).close())
    body = prof.revolve(360, (0, 0, 0), (0, 1, 0))
    # front: filter thread recess to the front element; back: M20 x 0.5 internal thread
    body = body.cut(cq.Workplane("XY").workplane(offset=L).circle(D_FILTER / 2).extrude(-FRONT_RECESS))
    body = body.cut(cq.Workplane("XY").workplane(offset=-L_CMOUNT).circle(D_M20 / 2).extrude(M20_DEPTH))
    body = body.cut(cq.Workplane("XY").workplane(offset=-L_CMOUNT + M20_DEPTH - 0.01).circle(7.8).extrude(2.0))
    # V groove on the tube, twelve scallops on the knurled ring, set-screw hole on +y
    body = body.cut(cq.Workplane("XY").workplane(offset=GROOVE_Z - 0.15).circle(D_TUBE / 2 + 1).circle(D_TUBE / 2 - 0.3)
                    .extrude(0.3))
    pts = [(R_SCALLOP_C * math.cos(math.radians(15 + 30 * i)), R_SCALLOP_C * math.sin(math.radians(15 + 30 * i)))
           for i in range(N_SCALLOP)]
    body = body.cut(cq.Workplane("XY").workplane(offset=-0.1).pushPoints(pts).circle(R_SCALLOP).extrude(L_RING + 0.2))
    body = body.cut(cq.Workplane("XZ").workplane(offset=-D_RING / 2 - 0.1).center(0, 4.0).circle(1.0).extrude(4.0))
    return body


_cache: dict = {}


def vendor():
    if not STEP.exists():
        return None
    if "v" not in _cache:
        raw = cq.importers.importStep(str(STEP))
        comp = cq.Compound.makeCompound(raw.vals())
        # maker's frame: axis along x, object plane at x = 0, front at x = 110, C-mount shoulder at
        # x = 276.55, set screw on +y. Ours: turn +90 deg about y (-x -> +z), move the shoulder to z = 0.
        o, ry = cq.Vector(0, 0, 0), cq.Vector(0, 1, 0)
        _cache["v"] = comp.rotate(o, ry, 90).translate(cq.Vector(0, 0, L + WD))
    return cq.Workplane("XY").newObject([_cache["v"]])


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    import libcad as _L          # the render guard: renders and CNT_VENDOR_CAD=off keep the reconstruction (issue 48)
    if source == "vendor" or (source == "auto" and _L.vendor_allowed()):
        v = vendor()
        if v is not None:
            _L.VENDOR_USED.add(_L.ref_of(HERE))   # arms libcad's write guard in this process
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    # seats on the camera's c_mount_face (normals opposed); thread 1"-32 UN-2A, 4.0 mm, into the SM1A10Z
    "c_mount_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1), thread='C-mount 1"-32 UN-2A, 4.00 mm'),
    "front_face": dict(origin=(0.0, 0.0, L), normal=(0, 0, 1), thread="M37 x 0.75 internal (filter)"),
    "object_plane": dict(origin=(0.0, 0.0, L + WD), normal=(0, 0, 1), tolerance=1.0,
                         fov_mm=(17.6, 13.2), fov_zelux_mm=(9.94, 7.45), depth_of_field_mm=1.9),
    # no mounting collar on this lens: clamp the 40 mm front barrel (61 mm long) or the 18 mm tube
    "clamp_barrel": dict(origin=(0.0, 0.0, L - L_FRONT / 2), normal=(0, 0, 1), d=D_FRONT, length=L_FRONT),
    "clamp_tube": dict(origin=(0.0, 0.0, L_RING + L_TUBE / 2), normal=(0, 0, 1), d=D_TUBE, length=L_TUBE),
}
