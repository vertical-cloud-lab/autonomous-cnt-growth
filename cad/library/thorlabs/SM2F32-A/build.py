"""Thorlabs SM2F32-A adjustable collimation adapter, 2 in. aspheric condenser (ACL50832U-A), AR 350-700 nm: our reconstruction and the vendor STEP.

What it is (drawing): not a fixed condenser but an SM2 zoom housing holding an ACL50832U-A aspheric
condenser lens (2 in., f = 32 mm) whose position is adjusted over 20 mm by turning the knurled ring and
locked with a 2 mm hex setscrew. A removable SM1A2 thread adapter (SM1 external thread) screws it into
the SM1 internal thread of a Thorlabs mounted LED such as the M530L4; the output end carries an
M62 x 0.75 external / SM2 internal thread adapter. Clear aperture 47.0 mm.

Sources: the maker's drawing mtn006603-e0w.pdf (rev A, "ADJUSTABLE COLLIMATION OPTIC FOR VIS", section
A-A and expanded view) for the 74.5 mm knurled ring, the 87.9 mm length, the 3.0 mm SM1 thread, the
4.8 mm output adapter and the notes; the maker's STEP mtn006603-e0w.step (cached, not committed) for the
64 mm housing, the 55.9 mm SM1A2 flange, the lens position and shape and the locking screw (see part.yaml).

Frame: z along the optical axis, toward the object (away from the LED); origin on the axis at the face of
the SM1A2 flange that seats on the LED's housing face; the SM1 thread reaches back to z = -3.05; the
output face is at z = +84.82; the locking setscrew is on +y. The lens is at the position of the vendor
STEP (one point of the 20 mm adjustment).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "thorlabs" / "SM2F32-A" / "mtn006603-e0w.step"

DZ = 0.818                        # vendor frame -> ours: the STEP's flange face is at x = -0.818
L_SM1, D_SM1, D_BORE1 = 3.048, 26.289, 24.0   # drawing 3.0 mm; STEP 3.05 mm, SM1 major, 24.0 mm bore, high
D_FLANGE, FLANGE_T = 55.88, 4.318 # STEP: SM1A2 flange, high
D_BODY, BODY_Z1 = 64.0, 81.818    # STEP: SM2 housing 64 mm, ends at x = 81.0, high
D_KNURL, KNURL_Z0, KNURL_Z1 = 74.5, 4.318, 60.318   # drawing 74.5 mm; STEP span, high
N_RIB, RIB_DEPTH = 24, 0.8        # STEP: 24 ribs on the two end bands of the ring (depth assumed), high / low
BANDS = ((4.818, 15.318), (49.318, 59.818))   # STEP: ribbed bands, high
N_FLAT, FLAT_R, GRIP = 12, 36.1, (16.118, 48.518)   # STEP: 12-lobe grip band, the +y flat 36.1 from the axis (issue 48), high
D_OUT, OUT_Z0, OUT_Z1 = 69.0, 81.818, 84.818        # STEP: output thread adapter flange, high
D_OUT_BORE = 53.2                 # STEP: SM2 internal thread at the output face (modeled at the major diameter), high
D_CA = 47.0                       # drawing: clear aperture, high
LENS_Z0, LENS_Z1, D_LENS = 18.007, 43.007, 50.8     # STEP: ACL50832U-A apex to apex, 2 in., high
LENS_EDGE0, LENS_EDGE1 = 21.228, 23.403             # STEP: where the two lens faces meet the edge, high
SCREW_Z = 43.3                    # STEP: locking setscrew (4 mm, solid 9) on +y, high


def _lens():
    # LED-side face: shallow (3.2 mm sag); output face: steep asphere, drawn as a paraboloid (conic -1), medium
    pts = [(0, LENS_Z0)]
    pts += [(r, LENS_Z0 + (LENS_EDGE0 - LENS_Z0) * (r / (D_LENS / 2)) ** 2) for r in (8.0, 16.0, 22.0)]
    pts += [(D_LENS / 2, LENS_EDGE0), (D_LENS / 2, LENS_EDGE1)]
    pts += [(r, LENS_Z1 - (LENS_Z1 - LENS_EDGE1) * (r / (D_LENS / 2)) ** 2) for r in (22.0, 18.0, 13.0, 7.0)]
    pts += [(0, LENS_Z1)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def own():
    # SM1A2 thread adapter: SM1 male hub, 0.76 mm plate, rim with the SM2 internal thread (STEP), high
    part = cq.Workplane("XY").circle(D_SM1 / 2).circle(D_BORE1 / 2).extrude(-L_SM1)
    part = part.union(cq.Workplane("XY").circle(D_FLANGE / 2).circle(D_BORE1 / 2).extrude(0.76))
    part = part.union(cq.Workplane("XY").circle(D_FLANGE / 2).circle(25.845).extrude(FLANGE_T))
    # SM2 housing: male SM2 stub inside the SM1A2 rim, end wall, 2 mm wall tube to the output (STEP), high
    part = part.union(cq.Workplane("XY").workplane(offset=DZ).circle(25.845).circle(24.0).extrude(FLANGE_T - DZ))
    part = part.union(cq.Workplane("XY").workplane(offset=FLANGE_T).circle(D_BODY / 2).circle(24.0).extrude(2.0))
    part = part.union(cq.Workplane("XY").workplane(offset=FLANGE_T).circle(D_BODY / 2).circle(30.0).extrude(BODY_Z1 - FLANGE_T))
    # knurled adjustment ring (STEP: 2.85 mm wall at 74.5 mm), lips to the housing, ribs (low)
    knurl = cq.Workplane("XY").workplane(offset=KNURL_Z0).circle(D_KNURL / 2).circle(34.4).extrude(KNURL_Z1 - KNURL_Z0)
    for z0 in (KNURL_Z0, KNURL_Z1 - 2.0):
        knurl = knurl.union(cq.Workplane("XY").workplane(offset=z0).circle(34.5).circle(D_BODY / 2).extrude(2.0))
    rib_pts = [((D_KNURL / 2) * math.cos(2 * math.pi * i / N_RIB), (D_KNURL / 2) * math.sin(2 * math.pi * i / N_RIB))
               for i in range(N_RIB)]
    for z0, z1 in BANDS:
        knurl = knurl.cut(cq.Workplane("XY").workplane(offset=z0).pushPoints(rib_pts).circle(RIB_DEPTH * 1.6).extrude(z1 - z0))
    for i in range(N_FLAT):
        knurl = knurl.cut(cq.Workplane("XY").box(20, 80, GRIP[1] - GRIP[0], centered=(False, True, False))
                          .translate((FLAT_R, 0, GRIP[0])).rotate((0, 0, 0), (0, 0, 1), 360.0 * i / N_FLAT))
    part = part.union(knurl)
    # output thread adapter: M62 x 0.75 male part inside the housing, 69 mm flange, SM2 internal (STEP), high
    part = part.union(cq.Workplane("XY").workplane(offset=OUT_Z0 - 4.0).circle(30.0).circle(D_OUT_BORE / 2).extrude(4.0))
    part = part.union(cq.Workplane("XY").workplane(offset=OUT_Z0).circle(D_OUT / 2).circle(D_OUT_BORE / 2)
                      .extrude(OUT_Z1 - OUT_Z0))
    # inner lens tube (slides in the housing), lens seat, lens, SM2 retaining ring (STEP), high / medium
    part = part.union(cq.Workplane("XY").workplane(offset=7.318).circle(30.0).circle(27.2).extrude(50.0))
    part = part.union(cq.Workplane("XY").workplane(offset=LENS_EDGE0).circle(27.2).circle(D_LENS / 2 - 0.01)
                      .extrude(LENS_EDGE1 - LENS_EDGE0))
    part = part.union(_lens())
    part = part.union(cq.Workplane("XY").workplane(offset=25.818).circle(27.2).circle(23.5).extrude(10.0))
    # locking setscrew (M4, 2 mm hex key) in the +y flat of the grip band: its hole through the ring wall
    part = part.cut(cq.Workplane("XZ").workplane(offset=-FLAT_R - 0.1).center(0, SCREW_Z).circle(2.0).extrude(3.0))
    return part


_cache: dict = {}


def vendor():
    if not STEP.exists():
        return None
    if "v" not in _cache:
        raw = cq.importers.importStep(str(STEP))
        comp = cq.Compound.makeCompound(raw.vals())
        # maker's frame: axis +x toward the object, flange face at x = -0.818, setscrew on +y.
        # Ours: turn -90 deg about y (+x -> +z), then move the flange face to z = 0.
        o, ry = cq.Vector(0, 0, 0), cq.Vector(0, 1, 0)
        _cache["v"] = comp.rotate(o, ry, -90).translate(cq.Vector(0, 0, DZ))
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
    # seats on the LED's front_face; the SM1 thread (3.05 mm) goes into the LED's 6 mm SM1 internal thread
    "led_side_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1), thread='SM1 1.035"-40 external, 3.05 mm'),
    "sm1_thread_end": dict(origin=(0.0, 0.0, -L_SM1), normal=(0, 0, -1)),
    "output_face": dict(origin=(0.0, 0.0, OUT_Z1), normal=(0, 0, 1), thread='SM2 2.035"-40 internal; M62 x 0.75 external'),
    "lens_apex_output": dict(origin=(0.0, 0.0, LENS_Z1), normal=(0, 0, 1)),
    "lens_apex_led": dict(origin=(0.0, 0.0, LENS_Z0), normal=(0, 0, -1)),
    "locking_screw": dict(origin=(0.0, FLAT_R, SCREW_Z), normal=(0, 1, 0), note="M4 setscrew, 2 mm hex key"),
}
