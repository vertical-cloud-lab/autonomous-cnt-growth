"""Agilent IDP3B01: IDP-3 dry scroll vacuum pump, 1 phase, 115 V, 60 Hz, NW16 inlet.

Reconstruction from Agilent's interface drawing S5215 rev 2 ("Callisto interface & installation", IDP-3 manual
699904350 Figure 1; the same numbers are in data sheet 5991-7601EN). Agilent publishes a 3D model without a
sign-in, but its site terms forbid public redistribution, so it is never committed: a person can save it in
cad/vendor-cache/agilent/IDP3B01/, list it in part.yaml `vendor_cad.files`, and build() returns it instead.
Every feature's source and confidence is in part.yaml.

Frame (mm): origin on the base plane (bottom of the feet), on the pump's long centerline, at the exhaust-end
face; +Y runs along the pump toward the fan end, +Z up, the NW16 inlet on the -X side of the centerline
(on the left seen from the exhaust end).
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
INLET = (-32.0, 121.0)              # 32 off the long centerline (stated), on the left seen from the exhaust end (end view);
                                    # 128 - 7 from the exhaust face (stated sum)
SLOTS = dict(across=127.0, along=102.0, first=128.0, w=7.0, l=17.0)   # mounting slots (drawing, stated)
EXHAUST_Z = 42.0                    # exhaust port above the base, on the centerline (drawing, stated)
FOOT_H = 8.0                        # rubber feet (drawn, not dimensioned): agent-proposed
BODY_TOP = 161.0                    # housing top under the inlet flange: read off the side view (about 20 below H)
SCROLL_L = 226.0                    # full-height, full-width section from the exhaust face: read off the side view to scale
                                    # (0.975 mm per pixel; the base plate in the bottom view ends at 262), medium
MOTOR = dict(w=109.0, z0=17.0, z1=141.0, nose=20.0)   # motor and fan section to the far end: bottom and side views
INLET_TUBE_OD = 19.05               # inlet stub under the NW16 flange: agent-proposed
RECESS = dict(w=131.0, depth=34.0, z0=14.0, z1=65.0)   # exhaust-end recess the fitting sits in (end and side views, to scale)
BARB = (17.0, 4.0)                  # NPT fitting length in the recess; 10 mm barb tip beyond the end face (side and bottom views)
END_R = 25.0                        # plan-view rounding of the exhaust-end corners (bottom view, to scale)
DATUMS = dict(
    inlet=dict(origin=[INLET[0], INLET[1], H], normal=[0, 0, 1], xref=[1, 0, 0],
               note="NW16 (KF16) sealing face, pointing up"),
    base=dict(origin=[0, L / 2, 0], normal=[0, 0, -1], xref=[1, 0, 0], note="bottom of the feet"),
    exhaust=dict(origin=[0, -BARB[1], EXHAUST_Z], normal=[0, -1, 0], xref=[1, 0, 0],
                 note="tip of the 10 mm hose barb (1/4 in. NPT fitting in the exhaust-end recess)"),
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
    scroll = _box(-hw, hw, 0, SCROLL_L, FOOT_H + 4.0, BODY_TOP).edges("|Z and <Y").fillet(END_R)
    scroll = scroll.cut(_box(-RECESS["w"] / 2, RECESS["w"] / 2, -1.0, RECESS["depth"], RECESS["z0"], RECESS["z1"]))
    motor = _box(-MOTOR["w"] / 2, MOTOR["w"] / 2, SCROLL_L + MOTOR["nose"] - 0.01, L, MOTOR["z0"], MOTOR["z1"])
    motor = motor.edges("|Y").fillet(12.0).edges("|Z and >Y").fillet(10.0)
    zc0, h0 = (FOOT_H + 4.0 + BODY_TOP) / 2, BODY_TOP - FOOT_H - 4.0 - 2.0
    zc1, h1 = (MOTOR["z0"] + MOTOR["z1"]) / 2, MOTOR["z1"] - MOTOR["z0"]
    nose = (cq.Workplane("XZ", origin=(0, SCROLL_L - 0.01, 0)).center(0, zc0).rect(W - 2.0, h0)
            .workplane(offset=-MOTOR["nose"]).center(0, zc1 - zc0).rect(MOTOR["w"], h1).loft())   # sloped step (side view)
    handle = _box(-38, 38, 58.0, 90.0, BODY_TOP - 0.01, BODY_TOP + 7.0)                      # raised grip (side view)
    kd = V.kf_flange_depth("KF16", INLET_TUBE_OD)
    stub = cq.Workplane("XY").circle(INLET_TUBE_OD / 2).extrude(H - kd - BODY_TOP + 0.02).translate((INLET[0], INLET[1], BODY_TOP - 0.01))
    flange = V.kf_flange("KF16", INLET_TUBE_OD, 0.0).translate((INLET[0], INLET[1], H))
    y_fit = RECESS["depth"] - BARB[0]
    barb = (cq.Workplane("XZ", origin=(0, RECESS["depth"] + 0.01, EXHAUST_Z)).circle(7.15).extrude(BARB[0] + 0.01)   # NPT fitting
            .union(cq.Workplane("XZ", origin=(0, y_fit + 0.01, EXHAUST_Z)).circle(5.0).extrude(y_fit + BARB[1] + 0.01)))  # 10 mm barb
    body = plate.union(feet).union(scroll).union(nose).union(motor).union(handle)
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
