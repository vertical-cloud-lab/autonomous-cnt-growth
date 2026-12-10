"""Agilent IDP3B01: IDP-3 dry scroll vacuum pump, 1 phase, 115 V, 60 Hz, NW16 inlet.

Reconstruction from Agilent's interface drawing S5215 rev 2 ("Callisto interface & installation", IDP-3 manual
699904350 Figure 1; the same numbers are in data sheet 5991-7601EN). Agilent publishes a 3D model without a
sign-in, but its site terms forbid public redistribution, so it is never committed: a person can save it in
cad/vendor-cache/agilent/IDP3B01/, list it in part.yaml `vendor_cad.files`, and build() returns it instead.
Every feature's source and confidence is in part.yaml.

Frame (mm): origin on the base plane (bottom of the feet), on the pump's long centerline, at the exhaust-end
face; +Y runs along the pump toward the fan end, +Z up, the NW16 inlet on the +X side of the centerline.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "agilent", "IDP3B01"

L, W, H = 358.0, 140.0, 181.0       # length, width, height to the top of the NW16 flange (drawing, stated)
INLET = (32.0, 121.0)               # 32 off the long centerline (stated); 128 - 7 from the exhaust face (stated sum)
SLOTS = dict(across=127.0, along=102.0, first=128.0, w=7.0, l=17.0)   # mounting slots (drawing, stated)
EXHAUST_Z = 42.0                    # exhaust port above the base, on the centerline (drawing, stated)
FOOT_H = 8.0                        # rubber feet (drawn, not dimensioned): agent-proposed
BODY_TOP = 161.0                    # housing top under the inlet flange: read off the side view (about 20 below H)
SCROLL_L = 153.0                    # scroll housing length from the exhaust face: read off the side view
INLET_TUBE_OD = 19.05               # inlet stub under the NW16 flange: agent-proposed
BARB = (6.0, 8.0)                   # exhaust fitting and 10 mm hose barb beyond the end face: read off the side view
DATUMS = dict(
    inlet=dict(origin=[INLET[0], INLET[1], H], normal=[0, 0, 1], xref=[1, 0, 0],
               note="NW16 (KF16) sealing face, pointing up"),
    base=dict(origin=[0, L / 2, 0], normal=[0, 0, -1], xref=[1, 0, 0], note="bottom of the feet"),
    exhaust=dict(origin=[0, 0, EXHAUST_Z], normal=[0, -1, 0], xref=[1, 0, 0],
                 note="1/4 in. female NPT with a 10 mm hose barb, on the exhaust-end face"),
    slots=dict(origin=[0, SLOTS["first"], FOOT_H], normal=[0, 0, -1], xref=[1, 0, 0],
               note="4 slots 7 x 17 (long axis along +Y) at x = +-63.5, y = 128 and 230; 1/4 in. or M6"),
)


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def reconstruction() -> cq.Workplane:
    hw = W / 2
    plate = _box(-hw, hw, SLOTS["first"] - 28, SLOTS["first"] + SLOTS["along"] + 28, FOOT_H, FOOT_H + 4.0)
    for x in (-SLOTS["across"] / 2, SLOTS["across"] / 2):
        for y in (SLOTS["first"], SLOTS["first"] + SLOTS["along"]):
            plate = plate.cut(cq.Workplane("XY").slot2D(SLOTS["l"], SLOTS["w"], angle=90).extrude(10)
                              .translate((x, y, FOOT_H - 1)))
    feet = cq.Workplane("XY").pushPoints([(sx * 48.0, y) for sx in (-1, 1)
                                          for y in (SLOTS["first"], SLOTS["first"] + SLOTS["along"])]
                                         ).circle(10.0).extrude(FOOT_H + 0.01)
    scroll = _box(-hw, hw, 0, SCROLL_L, FOOT_H + 4.0, BODY_TOP).edges("|Y").fillet(14.0)
    motor = _box(-hw + 12, hw - 12, SCROLL_L - 0.01, L - 60, FOOT_H + 4.0, BODY_TOP - 12).edges("|Y").fillet(12.0)
    cowl = (cq.Workplane("XZ", origin=(0, L - 60, 0)).center(0, (BODY_TOP + FOOT_H - 8) / 2).rect(W - 24, BODY_TOP - FOOT_H - 16)
            .workplane(offset=-60).rect(W - 40, BODY_TOP - FOOT_H - 46).loft())
    grille = cq.Workplane("XZ", origin=(0, L - 1.0, 0)).center(0, (BODY_TOP + FOOT_H - 8) / 2).rect(W - 52, BODY_TOP - FOOT_H - 60).extrude(-1.0)
    handle = _box(-38, 38, SCROLL_L + 30, SCROLL_L + 50, BODY_TOP - 12 - 0.01, BODY_TOP - 4)
    kd = V.kf_flange_depth("KF16", INLET_TUBE_OD)
    stub = cq.Workplane("XY").circle(INLET_TUBE_OD / 2).extrude(H - kd - BODY_TOP + 0.02).translate((INLET[0], INLET[1], BODY_TOP - 0.01))
    flange = V.kf_flange("KF16", INLET_TUBE_OD, 0.0).translate((INLET[0], INLET[1], H))
    barb = (cq.Workplane("XZ", origin=(0, 0.01, EXHAUST_Z)).circle(7.0).extrude(BARB[0])          # NPT fitting
            .union(cq.Workplane("XZ", origin=(0, -BARB[0], EXHAUST_Z)).circle(5.0).extrude(BARB[1])))  # 10 mm barb
    body = plate.union(feet).union(scroll).union(motor).union(cowl).union(grille).union(handle)
    body = body.union(stub).union(flange).union(barb)
    bore = cq.Workplane("XY").circle(8.0).extrude(30).translate((INLET[0], INLET[1], H - 29.99))
    return body.cut(bore)


def build(source: str = "auto", **kw):
    """(Workplane, source used): Agilent's model from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from drawing S5215."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    print(PN, used, round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1))
