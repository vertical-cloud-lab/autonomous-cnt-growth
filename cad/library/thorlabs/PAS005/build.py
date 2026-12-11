"""Thorlabs PAS005 preloaded piezo actuator (20 um, 1/2 in barrel, removable tip): our reconstruction and the vendor STEP.

Sources: the maker's drawing 12763-e0w.pdf (DWG 12763-E01 rev A, "PIEZOELECTRIC ACTUATOR WITH FEEDBACK",
inches with mm in parentheses) for the overall lengths, diameters, the side tube and the #6-32 tapped
hole, and the maker's STEP 12763-e0w.step (cached, not committed) for the section lengths the drawing
does not dimension (see part.yaml).

Frame: z along the actuation axis, origin on the axis at the fixed (base) end face, the tip toward +z;
y toward the side tube (the feedback/drive lead exit); x completes a right-handed frame. The 20 um
stroke is not modeled (the tip face is at its rest position).
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "thorlabs" / "PAS005" / "12763-e0w.step"

L_ALL = 60.0          # drawing: 2.36 in (60 mm) base face to tip face, high
L_SHOULDER = 57.0     # drawing: 2.24 in (57 mm) base face to the tip's shoulder, high
D_BARREL = 12.7       # drawing: dia 0.50 in (13 mm); STEP 12.70, high
D_NECK = 5.1          # drawing: dia 0.20 in (5.1 mm), high
D_TIP = 11.0          # STEP: removable tip (PAA001) disk dia 11.0, 3.0 thick, high
D_TUBE, Y_TUBE, Z_TUBE = 4.0, 17.23, 12.5  # drawing: dia 0.16 in (4 mm), 0.93 in (24 mm) across body + tube; STEP position, high
D_632_DRILL, DEPTH_632 = 2.706, 8.0          # STEP: #6-32 tap drill (No. 36) 8.0 deep; drawing thread 0.30 in (7.5 mm) deep, high

# (z0, z1, diameter) sections along the axis, from the STEP's cylinders (high)
SECTIONS = [(0.0, 15.0, 12.6), (15.0, 42.0, D_BARREL), (42.0, 43.7, 11.0), (43.7, 51.2, 12.6),
            (51.2, L_SHOULDER, D_NECK), (L_SHOULDER, L_ALL, D_TIP)]


def own():
    body = None
    for z0, z1, d in SECTIONS:
        lap = 0.01 if z0 > 0 else 0.0          # overlap the previous section so the union fuses
        c = cq.Workplane("XY").circle(d / 2).extrude(z1 - z0 + lap).translate((0, 0, z0 - lap))
        body = c if body is None else body.union(c)
    tube = cq.Workplane("XZ").center(0, Z_TUBE).circle(D_TUBE / 2).extrude(-(Y_TUBE - 5.0)).translate((0, 5.0, 0))
    bore = cq.Workplane("XZ").center(0, Z_TUBE).circle(1.2).extrude(-(Y_TUBE - 5.0) - 1).translate((0, 6.0, 0))
    body = body.union(tube).cut(bore)
    body = body.cut(cq.Workplane("XY").circle(D_632_DRILL / 2).extrude(DEPTH_632))   # #6-32 UNC at the base face
    return body


def vendor():
    if not STEP.exists():
        return None
    raw = cq.importers.importStep(str(STEP)).val()
    # maker's frame: axis along z at (x, y) = (-25.378, -12.828), tip toward -z, base face at z = 18.332, tube toward +y.
    # Ours: x = -(x_m + 25.378), y = y_m + 12.828, z = 18.332 - z_m, a 180 degree turn about y.
    out = [s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 180).translate(cq.Vector(-25.378, 12.828, 18.332))
           for s in raw.Shells()]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(out)])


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
    "base_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1), thread="#6-32 UNC-2B, 7.5 mm deep"),
    "tip_face": dict(origin=(0.0, 0.0, L_ALL), normal=(0, 0, 1)),
    "tip_shoulder": dict(origin=(0.0, 0.0, L_SHOULDER), normal=(0, 0, 1)),
    "barrel": dict(origin=(0.0, 0.0, 15.0), normal=(0, 0, 1), diameter=D_BARREL, length=27.0),
    "cable_exit": dict(origin=(0.0, Y_TUBE, Z_TUBE), normal=(0, 1, 0)),
}
