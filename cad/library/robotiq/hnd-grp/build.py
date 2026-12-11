#!/usr/bin/env python3
"""Robotiq HND-GRP, the Hand-E gripper unit (no fingertips), part of the HND-ES-UR-KIT kit for UR e-Series.

Part frame: origin at the center of the Ø71 h8 pilot's bottom face (the face that seats in the coupling's
bore, robotiq/grp-es-cpl-077 gripper_seat, which is 11.0 mm out from the UR flange face), +Z toward the
fingers, +X along the finger stroke (toward the coupling's Ø4 dowel), the two racks' mounting lines at
Y = -14.25 (the +X finger) and Y = +14.25 (the -X finger).

    build(source="auto", stroke=None) -> (cadquery.Workplane, "vendor" | "drawing")
    carriage(side, stroke)             -> center of one rack's finger-mounting hole group (x, y, z)
    STROKE                             -> (closed, open) carriage centers along X

Each rack carries 3 x M3x0.5 tapped 6 deep on 9 mm pitch and 2 x Ø2 C9 pin holes 4 deep at +/-4.5 along X
(manual Fig. 5-4); the rack top (finger-mounting face) is 1.5 above the housing, 100.7 above the base in
Robotiq's STEP (the manual states 100.5). Body outline from STEP sections (pilot Ø71 x 3.3, Ø75 base band,
Ø51 waist, flats 62 across in Y above z = 66) and the manual's Fig. 5-1; 4 x M4x0.7 accessory holes 6 deep on
the +/-Y flats at x = +/-9, z = 76. Mass 1068 g, center of mass 59.0 and TCP 157.0 from the UR flange (the
manual's table includes the coupling). Units mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

G = dict(
    pilot_d=71.0, pilot_h=3.3, od=75.0, flats=62.0, flats_from=64.5,
    housing_top=99.2, rack_top=100.7,                       # STEP: rack 1.5 above the housing (Fig. 5-4)
    rack_line=14.25, rack_w=13.9, rack_len=45.2,            # STEP; manual: lines 28.5 apart
    rack_back=30.71, rack_front=14.49,                      # rack extent along X from the hole-group center
    m3=(-9.0, 0.0, 9.0), m3_depth=6.0, pins=(-4.5, 4.5), pin_d=2.0, pin_depth=4.0,
    stroke=(1.51, 26.51),                                   # carriage center closed / open (50 mm stroke)
    vendor_stroke=22.01,                                    # where Robotiq's no-fingertip STEP has the racks
    acc_m4=((9.0, 76.0), (-9.0, 76.0)), acc_depth=6.0,      # Fig. 5-1: 4X M4x0.7 6.0 deep, 18 apart, z 76
    mass_g=1068.0, com_from_flange=59.0, tcp_from_flange=157.0,
    m5=[(27.0, 16.0), (27.0, -16.0), (-27.0, 16.0), (-27.0, -16.0)],   # D-A01: 4 x Ø5.3 on 54 x 32
)
# outer radius along z from STEP sections (r, z); revolved, then cut to the 62 mm flats above flats_from
PROFILE = [(37.5, 3.3), (37.5, 18.0), (37.38, 20.0), (36.43, 24.0), (34.39, 28.0), (31.26, 32.0),
           (28.22, 36.0), (26.37, 40.0), (25.56, 44.0), (25.5, 48.0), (25.5, 52.0), (25.81, 56.0),
           (27.05, 60.0), (29.5, 64.0), (32.7, 68.0), (35.46, 72.0), (36.98, 76.0), (37.35, 78.0),
           (37.5, 80.0), (37.5, 99.2)]
STROKE = G["stroke"]
DATUMS = {
    "base": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "diameter": G["pilot_d"],
             "mates": "robotiq/grp-es-cpl-077 gripper_seat (z = 11.0 in the flange frame)"},
    "rack_plus_x": {"origin": (STROKE[1], -G["rack_line"], G["rack_top"]), "normal": (0.0, 0.0, 1.0),
                    "note": "finger mounting face, hole-group center at full open; 3 x M3 + 2 x Ø2 along X"},
    "rack_minus_x": {"origin": (-STROKE[1], G["rack_line"], G["rack_top"]), "normal": (0.0, 0.0, 1.0)},
    "accessory_m4": {"origin": (0.0, G["flats"] / 2, 76.0), "normal": (0.0, 1.0, 0.0),
                     "note": "2 x M4x0.7 6 deep at x = +/-9 on each flat (camera bracket)"},
}


def carriage(side: int, stroke: float):
    """Hole-group center for the +X (side=+1) or -X (side=-1) finger at carriage position stroke (mm)."""
    return (side * stroke, -side * G["rack_line"], G["rack_top"])


def body() -> cq.Workplane:
    pts = [(0.0, 0.0), (G["pilot_d"] / 2 - 0.7, 0.0), (G["pilot_d"] / 2, 0.7), (G["pilot_d"] / 2, G["pilot_h"])]
    pts += PROFILE + [(0.0, G["housing_top"])]
    s = L.revolve_profile(pts)
    for sgn in (1, -1):
        y0, y1 = sorted((sgn * G["flats"] / 2, sgn * 40.0))
        s = s.cut(L.box(-40, 40, y0, y1, G["flats_from"], 101))
    for x, z in G["acc_m4"]:
        for sgn in (1, -1):
            # the XZ workplane's normal is -Y: the extrusion spans y in [-depth, 0] before the shift
            s = s.cut(cq.Workplane("XZ").center(x, z).circle(1.7).extrude(G["acc_depth"])
                      .translate((0, sgn * G["flats"] / 2 + (0 if sgn > 0 else G["acc_depth"]), 0)))
    return s


def racks(stroke: float) -> cq.Workplane:
    out = None
    for side in (1, -1):
        cx, cy, top = carriage(side, stroke)
        x0, x1 = (cx - G["rack_back"], cx + G["rack_front"]) if side > 0 else (cx - G["rack_front"], cx + G["rack_back"])
        r = L.box(x0, x1, cy - G["rack_w"] / 2, cy + G["rack_w"] / 2, G["housing_top"] - 15.0, top)
        for dx in G["m3"]:
            r = r.cut(L.cyl(1.25, top - G["m3_depth"], top + 0.1, cx + dx, cy))
        for dx in G["pins"]:
            r = r.cut(L.cyl(G["pin_d"] / 2, top - G["pin_depth"], top + 0.1, cx + dx, cy))
        out = r if out is None else out.union(r)
    return out


def vendor():
    """Robotiq's file in the part frame without the four M5 x 25 mounting screws it draws in the base (issue 48: they
    are HND-SCREW-KIT hardware, not the gripper, and their tips made the file's box 4.9 mm deeper); used by
    check_fidelity.py. None when the file is not cached."""
    v = L.vendor_shape(HERE)
    if v is None:
        return None
    keep = []
    for x in v.vals():
        for sol in (x.Solids() if hasattr(x, "Solids") else []):
            bb = sol.BoundingBox()
            if bb.zmin < -4.0 and bb.xlen < 9.0 and bb.ylen < 9.0:     # a mounting screw (8.5 head, tip at z -4.9)
                continue
            keep.append(sol)
    return cq.Workplane("XY").add(cq.Compound.makeCompound(keep))


def drawing(stroke: float | None = None) -> cq.Workplane:
    s = body()
    # slots in the housing for the racks, then the racks themselves
    for side in (1, -1):
        cy = -side * G["rack_line"]
        s = s.cut(L.box(-38, 38, cy - G["rack_w"] / 2 - 0.3, cy + G["rack_w"] / 2 + 0.3, G["housing_top"] - 15.3, 101))
    return s.union(racks(G["vendor_stroke"] if stroke is None else stroke))


def build(source: str = "auto", stroke: float | None = None):
    if stroke is not None:          # Robotiq's STEP is at one carriage position; any other stroke is drawn
        return drawing(stroke), "drawing"
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(v, 2) for v in L.bbox_dims(wp)])
