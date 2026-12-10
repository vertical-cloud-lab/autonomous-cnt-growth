"""Sherwood 8074 series CGA 350 brass diaphragm cylinder valve, 807435065-XXX (3/4-14 NGT inlet).

The supplier (Airgas) fits a 316L restrictive flow orifice (RFO) into the outlet's 5/16-24 UNF tap;
the valve comes on the H2 and C2H4 cylinders, so it is modeled to place the cylinder, regulator and
pigtail, not to be bought separately.

Part frame (part.yaml `frame`): origin on the valve axis at the small end of the inlet thread; +Z up
the stem toward the handwheel; +X out of the CGA 350 outlet; +Y = Z x X. Dimensioned on Sherwood's
8074 drawing (datasheet p. 56): inlet bottom to outlet centerline 52.3 (2.06 in.), outlet centerline
to handwheel top 74.7 (2.94 in.), outlet face 29.5 (1.16 in.) from the axis, PRD centerline 42.7
(1.68 in.) above the inlet bottom with its end 33.8 (1.33 in.) from the axis. Handwheel diameter is
scaled (estimate); body, bonnet and stem sizes are estimates (low), flagged in part.yaml.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
Z_OUT = 2.06 * IN          # 52.3, inlet bottom to outlet centerline (drawing)
H_TOTAL = 5.0 * IN         # 127.0, inlet bottom to handwheel top (2.06 + 2.94, drawing)
X_OUT_FACE = 1.16 * IN     # 29.5, outlet face from the axis (drawing)
Z_PRD, X_PRD_END = 1.68 * IN, 1.33 * IN   # 42.7 and 33.8 (drawing)
D_WHEEL = 2.5 * IN         # 63.5, scaled from the drawing (estimate)
WHEEL_T = 14.0             # estimate
D_OUTLET = 0.825 * IN      # 20.96, CGA 350 .825-14 NGO LH external thread major diameter (CGA V-1)
D_RFO_TAP, RFO_DEPTH = 5 / 16 * IN, 0.375 * IN   # 5/16-24 UNF tap; RFO insert about 3/8 in. long
INLET_LEN = 22.0           # 3/4-14 NGT valve inlet thread length (estimate)
D_INLET_GAUGE = 1.050 * IN # 26.67, 3/4 in. pipe-thread OD at the large end (taper 1:16 on diameter)
D_BODY, BODY_TOP = 35.0, 68.0          # estimates
BONNET_AF, BONNET_TOP = 28.6, 90.0     # 1 1/8 in. hex bonnet nut (estimate)
D_STEM = 10.0                          # estimate
D_PRD = 15.0                           # PRD cap hex about 9/16 in. AF (estimate)

DATUMS = {
    "inlet_bottom": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "thread": "3/4-14 NGT"},
    "neck_seat": {"origin": (0.0, 0.0, INLET_LEN), "normal": (0.0, 0.0, -1.0),
                  "note": "valve body shoulder on the cylinder neck (estimate; NGT makeup sets the real height)"},
    "outlet_cga350": {"origin": (X_OUT_FACE, 0.0, Z_OUT), "normal": (1.0, 0.0, 0.0),
                      "thread": ".825-14 NGO LH external (CGA 350)", "mates": "regulator or pigtail CGA 350 nut and nipple"},
    "rfo_tap": {"origin": (X_OUT_FACE, 0.0, Z_OUT), "axis": (-1.0, 0.0, 0.0), "thread": "5/16-24 UNF",
                "depth": RFO_DEPTH, "note": "supplier-fitted 316L RFO (0.004 in. H2, 0.006 in. C2H4)"},
    "prd": {"origin": (-X_PRD_END, 0.0, Z_PRD), "normal": (-1.0, 0.0, 0.0), "note": "CGA S1.1 burst disc + fuse metal; keep clear"},
    "handwheel_top": {"origin": (0.0, 0.0, H_TOTAL), "normal": (0.0, 0.0, 1.0), "diameter": D_WHEEL},
}


def _x_cyl(r: float, x0: float, x1: float, z: float) -> cq.Workplane:
    """Cylinder along +X from x0 to x1 at height z on the XZ plane (y = 0)."""
    return L.cyl(r, x0, x1).rotate((0, 0, 0), (0, 1, 0), 90).translate((0, 0, z))


def drawing() -> cq.Workplane:
    r_small = D_INLET_GAUGE / 2 - INLET_LEN / 32.0
    inlet = L.revolve_profile([(0.0, 0.0), (r_small, 0.0), (D_INLET_GAUGE / 2, INLET_LEN), (0.0, INLET_LEN)])
    body = L.cyl(D_BODY / 2, INLET_LEN, BODY_TOP)
    outlet = _x_cyl(D_OUTLET / 2, 0.0, X_OUT_FACE, Z_OUT)
    outlet = outlet.cut(_x_cyl(D_RFO_TAP / 2, X_OUT_FACE - RFO_DEPTH, X_OUT_FACE + 1, Z_OUT))
    prd = _x_cyl(D_PRD / 2, -X_PRD_END, 0.0, Z_PRD)
    bonnet = cq.Workplane("XY").polygon(6, BONNET_AF / 0.8660254).extrude(BONNET_TOP - BODY_TOP).translate((0, 0, BODY_TOP))
    stem = L.cyl(D_STEM / 2, BONNET_TOP, H_TOTAL - WHEEL_T + 1)
    wheel = L.ring(D_WHEEL / 2, D_WHEEL / 2 - 5.0, H_TOTAL - WHEEL_T, H_TOTAL)
    wheel = wheel.union(L.cyl(D_WHEEL / 2 - 1, H_TOTAL - 5.0, H_TOTAL)).union(L.cyl(9.0, H_TOTAL - WHEEL_T, H_TOTAL))
    for k in range(6):  # finger grips around the rim
        wheel = wheel.cut(L.cyl(4.0, H_TOTAL - WHEEL_T - 1, H_TOTAL + 1, D_WHEEL / 2 + 1.5).rotate((0, 0, 0), (0, 0, 1), 60 * k))
    v = inlet.union(body).union(outlet).union(prd).union(bonnet).union(stem).union(wheel)
    return v.clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)], "x", round(bb.xmin, 2), round(bb.xmax, 2), "z", round(bb.zmin, 2), round(bb.zmax, 2))
