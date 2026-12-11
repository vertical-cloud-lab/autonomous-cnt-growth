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
of the housing is at z = +166.55 and the object plane at z = +276.55. Two set screws in the ring, on +y and -y.
The M20 bore's entry chamfer and thread relief and the 45 degree edges where the ring meets the body are measured on
the STEP (issue 48).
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
D_FILTER, FRONT_RECESS = 36.2, 2.0   # drawing: M37 x 0.75 filter thread (STEP bore 36.2 mm, 0.5 x 45 deg entry), element 2.00 mm in, high
N_SCALLOP, R_SCALLOP, R_SCALLOP_C = 12, 3.0, 17.5   # STEP: ring scallops, high
GROOVE_Z = L - (222.15 - 110.0)   # STEP: V groove on the 18 mm tube (the line on the drawing), high
# measured on Edmund's STEP (issue 48)
M20_CH, M20_RELIEF_D, M20_RELIEF_Z = 0.3, 20.2, 5.2   # bore entry chamfer; thread relief 20.2 dia from z 5.2 to 6.0
GROOVE_DEPTH = 0.3                # the tube's two sawtooth grooves (a wall, then a 45 deg flank): at GROOVE_Z and the taper
RETAINER_T, RETAINER_IN, RETAINER_IN_TOP = 0.4076, 15.52, 16.39   # front element's retaining ring: 65 deg inner cone
SLOT_W, SLOT_DEG = 0.8, -0.441    # its spanner slot, across the ring
BODY_TOP, BODY_R, RING_IN = 7.8, 12.4, 12.8   # the body's face inside the ring (z 7.8, out to r 12.4) and the ring's
#                                               inner edge (r 12.8 at z 8.0): 45 deg chamfers on both meet at z 7.7


def own():
    z_tube = L - L_FRONT - L_TAPER                # where the taper meets the 18 mm tube
    z_blend = L - L_FRONT - 10.0                  # end of the spherical blend
    r_blend = math.sqrt(20.0 ** 2 - 10.0 ** 2)    # 17.32 mm
    prof = (cq.Workplane("XZ")
            .moveTo(0, -L_CMOUNT)
            .lineTo(D_CMOUNT / 2 - 0.3, -L_CMOUNT).lineTo(D_CMOUNT / 2, -L_CMOUNT + 0.3)
            .lineTo(D_CMOUNT / 2, 0).lineTo(D_RING / 2 - 0.5, 0).lineTo(D_RING / 2, 0.5)
            .lineTo(D_RING / 2, L_RING - 0.5).lineTo(D_RING / 2 - 0.5, L_RING)
            .lineTo(RING_IN, L_RING).lineTo(RING_IN - (L_RING - BODY_TOP + 0.1), BODY_TOP - 0.1)
            .lineTo(BODY_R, BODY_TOP).lineTo(D_TUBE / 2, BODY_TOP)
            .lineTo(D_TUBE / 2, GROOVE_Z - GROOVE_DEPTH).lineTo(D_TUBE / 2 - GROOVE_DEPTH, GROOVE_Z - GROOVE_DEPTH)
            .lineTo(D_TUBE / 2, GROOVE_Z)
            .lineTo(D_TUBE / 2, z_tube - GROOVE_DEPTH).lineTo(D_TUBE / 2 - GROOVE_DEPTH, z_tube)
            .lineTo(D_TUBE / 2, z_tube)
            .lineTo(r_blend, z_blend)
            .threePointArc((20.0 * math.cos(math.radians(15)), L - L_FRONT - 20.0 * math.sin(math.radians(15))),
                           (D_FRONT / 2, L - L_FRONT))
            .lineTo(D_FRONT / 2, L - 0.5).lineTo(D_FRONT / 2 - 0.5, L)
            .lineTo(0, L).close())
    body = prof.revolve(360, (0, 0, 0), (0, 1, 0))
    # front: filter thread recess to the front element; back: M20 x 0.5 internal thread
    body = body.cut(cq.Workplane("XY").workplane(offset=L).circle(D_FILTER / 2).extrude(-FRONT_RECESS))
    body = body.cut(cq.Workplane("XZ").polyline([(0, L - 0.5), (D_FILTER / 2, L - 0.5), (D_FILTER / 2 + 0.51, L + 0.01),
                                                 (0, L + 0.01)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    z_el = L - FRONT_RECESS                                   # the front element's face, and its retaining ring
    ret = (cq.Workplane("XZ").polyline([(RETAINER_IN, z_el - 0.01), (D_FILTER / 2 + 0.01, z_el - 0.01),
                                        (D_FILTER / 2 + 0.01, z_el + RETAINER_T), (RETAINER_IN_TOP, z_el + RETAINER_T)])
           .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    slot = cq.Workplane("XY").box(2 * D_FILTER, SLOT_W, RETAINER_T + 0.02).translate((0, 0, z_el + RETAINER_T / 2))
    body = body.union(ret.cut(slot.rotate((0, 0, 0), (0, 0, 1), SLOT_DEG)))
    body = body.cut(cq.Workplane("XZ").moveTo(0, -L_CMOUNT - 0.01).lineTo(D_M20 / 2 + M20_CH + 0.01, -L_CMOUNT - 0.01)
                    .lineTo(D_M20 / 2, -L_CMOUNT + M20_CH).lineTo(D_M20 / 2, M20_RELIEF_Z)
                    .lineTo(M20_RELIEF_D / 2, M20_RELIEF_Z).lineTo(M20_RELIEF_D / 2, -L_CMOUNT + M20_DEPTH)
                    .lineTo(0, -L_CMOUNT + M20_DEPTH).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    body = body.cut(cq.Workplane("XY").workplane(offset=-L_CMOUNT + M20_DEPTH - 0.01).circle(7.8).extrude(2.0))
    # V groove on the tube, twelve scallops on the knurled ring (its two set screws, on +-y, are drawn in place: the
    # STEP has them flush with the ring; issue 48)
    pts = [(R_SCALLOP_C * math.cos(math.radians(15 + 30 * i)), R_SCALLOP_C * math.sin(math.radians(15 + 30 * i)))
           for i in range(N_SCALLOP)]
    body = body.cut(cq.Workplane("XY").workplane(offset=-0.1).pushPoints(pts).circle(R_SCALLOP).extrude(L_RING + 0.2))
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
