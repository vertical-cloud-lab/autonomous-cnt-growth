"""McMaster-Carr 5537T902: T-slotted framing rail, single 4-slot, 30 mm square, hollow, silver, cut to length.

Reconstruction from McMaster's dimensioned drawing (30 mm square, 8 mm slot, 9 mm slot depth, 16.5 mm
undercut, 7 mm center hole); the features the drawing does not dimension (lip, undercut walls, corner
cavities, center-hole ears, mouth recess, drill-mark notches) were measured from McMaster's 3-D viewer
model of the same part, sliced at mid-length. part.yaml gives every number with its source. McMaster's
viewer file is not committed (part.yaml has its hash); fidelity.py compares against it when cached.

    build(source="auto", length=300.0) -> (cq.Workplane, source used)   rail along +Z from z = 0 to
                                     `length`, centered on the Z axis (McMaster STEP: none cached)
    solid(length) -> cq.Solid        the same rail as a bare solid (cached per length)
    section_area() -> float          mm^2 (vendor model: 281.59)
"""
from __future__ import annotations

import cadquery as cq

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

W = 30.0            # rail width and height (drawing)
R_OUT = 2.0         # outer corner radius (viewer model)
SLOT_W = 8.0        # slot opening (drawing)
SLOT_D = 9.0        # face to slot floor (drawing)
UNDERCUT_W = 16.5   # undercut width (drawing)
LIP = 2.0           # face to the underside of the lip (viewer model)
MOUTH_W = 9.1       # mouth recess at the face (viewer model)
MOUTH_D = 1.0 / 3   # mouth recess depth, 0.333 mm (viewer model)
UNDERCUT_WALL = 3.336   # straight undercut wall below the lip, 13.000 to 9.664 (viewer model)
SLOT_FLOOR_W = 9.172    # slot floor width, 2 x 4.586; the undercut walls slope at 45 degrees (viewer model)
NOTCH_W, NOTCH_D = 1.072, 0.375   # drill-mark V notch in each slot floor (viewer model)
CAV_IN, CAV_OUT, CAV_R = 9.25, 14.0, 1.0   # four corner cavities, square 9.25 to 14.0, 1 mm corners (viewer model)
BORE_D = 7.0        # center hole (drawing; McMaster lists 7 mm)
EAR_W, EAR_R = 2.0, 5.354   # four 45-degree ears on the center hole: width, reach from the axis (viewer model)

_CACHE: dict = {}


def _slot_profile() -> list[tuple[float, float]]:
    """Top slot (opening toward +Y) as a closed polygon that ends 1 mm outside the face."""
    h = W / 2
    yl = h - LIP                         # underside of the lip, 13.0
    yw = yl - UNDERCUT_WALL              # end of the straight undercut wall, 9.664
    yf = h - SLOT_D                      # slot floor, 6.0
    u, f, m, o = UNDERCUT_W / 2, SLOT_FLOOR_W / 2, MOUTH_W / 2, SLOT_W / 2
    return [(-m, h + 1), (-m, h - MOUTH_D), (-o, h - MOUTH_D), (-o, yl), (-u, yl), (-u, yw), (-f, yf),
            (-NOTCH_W / 2, yf), (0.0, yf - NOTCH_D), (NOTCH_W / 2, yf), (f, yf), (u, yw), (u, yl), (o, yl),
            (o, h - MOUTH_D), (m, h - MOUTH_D), (m, h + 1)]


def _section_face() -> cq.Face:
    if "face" not in _CACHE:
        body = cq.Workplane("XY").rect(W, W).extrude(1.0).edges("|Z").fillet(R_OUT)
        cut = None
        for k in range(4):
            s = (cq.Workplane("XY").polyline(_slot_profile()).close().extrude(1.0)
                 .rotate((0, 0, 0), (0, 0, 1), 90 * k))
            cut = s if cut is None else cut.union(s)
        c, a = (CAV_IN + CAV_OUT) / 2, CAV_OUT - CAV_IN
        for sx in (1, -1):
            for sy in (1, -1):
                cut = cut.union(cq.Workplane("XY").center(sx * c, sy * c).rect(a, a).extrude(1.0)
                                .edges("|Z").fillet(CAV_R))
        bore = cq.Workplane("XY").circle(BORE_D / 2).extrude(1.0)
        for k in range(4):
            bore = bore.union(cq.Workplane("XY").center(EAR_R / 2, 0).rect(EAR_R, EAR_W).extrude(1.0)
                              .rotate((0, 0, 0), (0, 0, 1), 45 + 90 * k))
        slab = body.cut(cut.union(bore))
        _CACHE["face"] = slab.faces("<Z").val()
        _CACHE["area"] = slab.val().Volume()
    return _CACHE["face"]


def solid(length: float) -> cq.Solid:
    """The rail as a bare OCC solid (cached per length), z = 0 to `length`."""
    key = ("L", round(length, 3))
    if key not in _CACHE:
        _CACHE[key] = cq.Solid.extrudeLinear(_section_face(), cq.Vector(0, 0, length))
    return _CACHE[key]


def drawing(length: float = 300.0) -> cq.Workplane:
    return cq.Workplane("XY").newObject([solid(length)])


VENDOR_LENGTH = 304.8   # McMaster's STEP is the rail cut to 12 in. (part.yaml vendor_cad build_kwargs)


def build(source: str = "auto", length: float = 300.0):
    if source == "auto" and abs(length - VENDOR_LENGTH) > 0.01:
        source = "drawing"                    # the vendor file has one length; other lengths are drawn
    return libcad.choose(HERE, lambda: drawing(length), source)


# mating datums in the rail frame (part.yaml `datums`); the slot faces carry T-nuts, the ends take tapped M8
DATUMS = {
    "end_low": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "bore_d": BORE_D, "tap": "M8 x 1.25"},
    "face_px": {"origin": (W / 2, 0.0, 0.0), "normal": (1.0, 0.0, 0.0), "slot_w": SLOT_W, "slot_floor": SLOT_D},
    "face_nx": {"origin": (-W / 2, 0.0, 0.0), "normal": (-1.0, 0.0, 0.0), "slot_w": SLOT_W, "slot_floor": SLOT_D},
    "face_py": {"origin": (0.0, W / 2, 0.0), "normal": (0.0, 1.0, 0.0), "slot_w": SLOT_W, "slot_floor": SLOT_D},
    "face_ny": {"origin": (0.0, -W / 2, 0.0), "normal": (0.0, -1.0, 0.0), "slot_w": SLOT_W, "slot_floor": SLOT_D},
    "lip_underside": {"depth_below_face": LIP},
}


def section_area() -> float:
    _section_face()
    return _CACHE["area"]


if __name__ == "__main__":
    r, used = build(length=304.8)
    print(f"section area {section_area():.2f} mm2; 304.8 mm rail volume {r.val().Volume():.0f} mm3 "
          f"(vendor viewer model 85830 mm3); bbox {r.val().BoundingBox().xlen:.2f} x {r.val().BoundingBox().ylen:.2f}")
