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
POCKET_D, SIDE_HOLE_D = 9.55, 2.5     # STEP (issue 48): pocket in the base from z = 10, radial holes at z = 12.5, high
D_632_DRILL, DEPTH_632 = 2.706, 8.0          # STEP: #6-32 tap drill (No. 36) 8.0 deep; drawing thread 0.30 in (7.5 mm) deep, high

# (z0, z1, diameter) sections along the axis, from the STEP's cylinders (high)
SECTIONS = [(0.0, 15.0, 12.6), (15.0, 42.0, D_BARREL), (42.0, 43.7, 11.0), (43.7, 51.2, 12.6),
            (51.2, L_SHOULDER, D_NECK), (L_SHOULDER, L_ALL, D_TIP)]


def own():
    """Six solids, one per shell of Thorlabs' surface STEP (issue 48), overlapping where the file's shells do: the base
    cup (dia 12.6, z 0..15, a dia 9.55 pocket from z = 10 with two dia 2.5 radial holes at z = 12.5 on -x and -y, the
    #6-32 tap drill), the barrel (dia 12.7, z 15..42, stepping to dia 11.0 up to 46.5), the output collar (dia 12.6, z
    43.7..51.2, with a dia 11.4 x 1.0 recess under it and a dia 5.3 x 1.0 recess on top), the neck (dia 5.1, z 49..57),
    the removable tip (dia 11.0, z 57..60) and the side tube (dia 4.0, bore 2.4)."""
    import libcad as _L
    base = _L.revolve_profile([(D_632_DRILL / 2, 0.0), (6.3, 0.0), (6.3, 15.0), (POCKET_D / 2, 15.0), (POCKET_D / 2, 10.0),
                               (0.0, 10.0), (0.0, DEPTH_632), (D_632_DRILL / 2, DEPTH_632)])
    for ax in ((-1, 0), (0, -1)):            # the two radial holes, through the wall into the pocket
        h = cq.Workplane("YZ").circle(SIDE_HOLE_D / 2).extrude(4.0).translate((-7.0, 0, Z_TUBE))
        if ax == (0, -1):
            h = h.rotate((0, 0, 0), (0, 0, 1), 90)
        base = base.cut(h)
    barrel = _L.revolve_profile([(0.0, 15.0), (D_BARREL / 2, 15.0), (D_BARREL / 2, 42.0), (5.5, 42.0), (5.5, 46.5),
                                 (0.0, 46.5)])
    collar = _L.revolve_profile([(0.0, 44.7), (5.7, 44.7), (5.7, 43.7), (6.3, 43.7), (6.3, 51.2), (2.65, 51.2),
                                 (2.65, 50.2), (0.0, 50.2)])
    neck = _L.cyl(D_NECK / 2, 49.0, L_SHOULDER)
    tip = _L.cyl(D_TIP / 2, L_SHOULDER, L_ALL)
    tube = (cq.Workplane("XZ").center(0, Z_TUBE).circle(D_TUBE / 2).circle(1.2).extrude(-(Y_TUBE - 5.229))
            .translate((0, 5.229, 0)))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([x.val() for x in (base, barrel, collar, neck, tip, tube)])])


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
