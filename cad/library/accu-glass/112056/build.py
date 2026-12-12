"""Accu-Glass Products 112056 (PHTL-K40-1): manual push-pull linear feedthrough, 1 in. travel,
bellows sealed, on an ISO NW40 KF flange. Our reconstruction, and the vendor STEP when cached.

Sources: Accu-Glass outline drawing 112056_1.pdf (rev A, 2/19/2019) and STEP 112056.zip, both from
the product page's Downloads tab (fetched 2026-12-10; the drawing says reproduction without written
permission is prohibited, so neither is committed: see part.yaml). Dimensions in inches on the drawing.

Frame: axis z; the KF40 seal face at z = 0; vacuum side toward +z (the 1/4 in. shaft), air side toward
-z (the body and the ball knob). own(stroke) moves the shaft and knob together: stroke 0 is the shaft
fully withdrawn (3.60 in. past the seal face) and 25.4 fully pushed in (4.60 in.). The vendor STEP is
drawn at about 4.8 mm of stroke (its shaft end is 96.28 mm past the face).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
CACHE = ROOT / "cad/vendor-cache/accu-glass/112056/112056.stp"
_s = importlib.util.spec_from_file_location("ag_kf40", HERE.parent / "_kf40.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)

IN = 25.4
SHAFT_D = 0.250 * IN                 # drawing Detail A
SHAFT_MIN = 3.60 * IN                # drawing: 3.60 ~ 4.60 past the flange
STROKE = 1.00 * IN                   # drawing note 1: 1-inch travel
FLAT_LEN, FLAT_ACROSS = 0.75 * IN, 0.21 * IN     # drawing: .75 flat, .21 to flat
HOLE_1, HOLE_PITCH = 0.18 * IN, 0.380 * IN       # drawing: #6-32 UNC 2x
D_632 = 0.138 * IN
BODY_D, BODY_END = 1.58 * IN, 5.14 * IN          # drawing: dia 1.58 body, 5.14 to the flange
NECK_D = 0.75 * IN                   # measured on the vendor STEP (r = 9.52 behind the flange)
NECK_LEN = 0.88 * IN                 # scaled from the drawing, medium
CAP_D, CAP_LEN = 1.65 * IN, 0.38 * IN            # knob-end cap, scaled from the drawing, medium
KNOB_D, KNOB_OUT = 1.25 * IN, 3.62 * IN          # drawing: dia 1.25 knob, 3.62 ~ 2.62 past the body
STEM_D = 0.50 * IN                   # scaled from the drawing, medium
BELLOWS_EFF_D = 37.0                 # upper bound for the pressure area: the body bore (not on the drawing)


def own(stroke: float = 0.0, knob: bool = True):
    """knob=False leaves the ball knob off (it unscrews from the stem): the stem then ends at the
    ball's center, where a push pad threads on (assumption: the knob's thread is not on the drawing)."""
    f = kf.flange(bore=SHAFT_D + 1.0, groove=True)
    neck = cq.Workplane("XY").circle(NECK_D / 2).extrude(-(NECK_LEN + 1)).translate((0, 0, -kf.DEPTH + 0.5))
    z_body0 = -kf.DEPTH - NECK_LEN
    body = cq.Workplane("XY").circle(BODY_D / 2).extrude(-(BODY_END + z_body0) + 0.01).translate((0, 0, z_body0))
    body = body.cut(cq.Workplane("XZ").center(-8.0, -70.0).slot2D(30.0, 5.0, 0).extrude(-30)
                    .translate((0, -10.0, 0)))                    # scale window (cosmetic)
    cap = cq.Workplane("XY").circle(CAP_D / 2).extrude(-CAP_LEN).translate((0, 0, -BODY_END + CAP_LEN))
    lock = cq.Workplane("XZ").circle(4.0).extrude(-8.0).translate((0, -BODY_D / 2 + 1.0, -BODY_END + 20.0)) \
        .rotate((0, 0, 0), (0, 0, 1), 180)                        # travel lock screw (cosmetic, medium)
    s = stroke
    shaft = cq.Workplane("XY").circle(SHAFT_D / 2).extrude(SHAFT_MIN + s + 30.0).translate((0, 0, -30.0))
    tip_z = SHAFT_MIN + s
    flat = cq.Workplane("XY").box(10, 10, FLAT_LEN, centered=(True, False, False)) \
        .translate((0, -SHAFT_D / 2 + FLAT_ACROSS, tip_z - FLAT_LEN))
    shaft = shaft.cut(flat)
    for k in range(2):
        z = tip_z - HOLE_1 - k * HOLE_PITCH
        shaft = shaft.cut(cq.Workplane("XZ").center(0, z).circle(D_632 / 2).extrude(10, both=True))
    knob_end = -(BODY_END + KNOB_OUT - s)
    if not knob:
        stem = cq.Workplane("XY").circle(STEM_D / 2).extrude(-(KNOB_OUT - s - KNOB_D / 2) - 1).translate((0, 0, -BODY_END + 1))
        return f.union(neck).union(body).union(cap).union(lock).union(shaft).union(stem)
    stem = cq.Workplane("XY").circle(STEM_D / 2).extrude(-(KNOB_OUT - s - KNOB_D / 2) - 2).translate((0, 0, -BODY_END + 1))
    ball = cq.Workplane("XY").sphere(KNOB_D / 2).translate((0, 0, knob_end + KNOB_D / 2))
    return f.union(neck).union(body).union(cap).union(lock).union(shaft).union(stem).union(ball)


def vendor():
    if not CACHE.exists():
        return None
    return cq.importers.importStep(str(CACHE))      # already in this frame (seal face z = 0, shaft +z)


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


def datums(stroke: float = 0.0) -> dict:
    tip = SHAFT_MIN + stroke
    return {
        "seal_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
        "shaft_end": dict(origin=(0.0, 0.0, tip), normal=(0, 0, 1)),
        "shaft_flat": dict(origin=(0.0, -SHAFT_D / 2 + FLAT_ACROSS, tip - FLAT_LEN / 2), normal=(0, 1, 0)),
        "shaft_hole_1": dict(origin=(0.0, 0.0, tip - HOLE_1), normal=(0, 1, 0)),
        "shaft_hole_2": dict(origin=(0.0, 0.0, tip - HOLE_1 - HOLE_PITCH), normal=(0, 1, 0)),
        "body_back": dict(origin=(0.0, 0.0, -BODY_END), normal=(0, 0, -1)),
        "knob_end": dict(origin=(0.0, 0.0, -(BODY_END + KNOB_OUT - stroke)), normal=(0, 0, -1)),
        "stem_end": dict(origin=(0.0, 0.0, -(BODY_END + KNOB_OUT - stroke) + KNOB_D / 2), normal=(0, 0, -1),
                         note="the stem's end with the knob off (own(knob=False)); stem dia 12.7"),
    }


DATUMS = datums()
