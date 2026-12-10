"""Swagelok SS-CHS8-1/3: 316 SS CH series poppet check valve, 1/2 in. tube fittings, 1/3 psig cracking.

Process exhaust check valve. Part frame (part.yaml `frame`): origin on the flow axis at the middle of
the valve; +X along the flow arrow (inlet at -X, outlet at +X); +Z up through a body flat; +Y = Z x X.
Swagelok MS-01-176 p. 12 (nuts finger-tight): A = 2.96 in. (75.2 mm) end to end, B = 1 in. body
flat. The 1/2 in. tube-fitting nut is 7/8 in. hex; nut length, body-hex length and tube insertion
depth are estimates (flagged in part.yaml). No STEP without the Swagelok 'View CAD' login.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
A = 2.96 * IN            # 75.2 end to end, nuts finger-tight (MS-01-176 p. 12)
B_AF = 1.0 * IN          # body flat (MS-01-176 p. 12)
NUT_AF = 7 / 8 * IN      # 1/2 in. Swagelok nut hex
NUT_LEN = 16.5           # estimate
BODY_HALF = 20.0         # body hex from -20 to +20 (estimate)
D_THREAD = 0.75 * IN     # 3/4-20 UNEF body thread under the nut (1/2 in. fitting)
D_TUBE = 0.5 * IN        # 12.7 tube OD
INSERT = 17.5            # tube insertion depth from the nut face (estimate)

DATUMS = {
    "inlet_port": {"origin": (-A / 2, 0.0, 0.0), "normal": (-1.0, 0.0, 0.0), "tube_od": D_TUBE,
                   "insertion_depth_est": INSERT, "note": "nut face, finger-tight"},
    "outlet_port": {"origin": (A / 2, 0.0, 0.0), "normal": (1.0, 0.0, 0.0), "tube_od": D_TUBE,
                    "insertion_depth_est": INSERT},
    "flow_direction": {"origin": (0.0, 0.0, 0.0), "axis": (1.0, 0.0, 0.0), "note": "flow arrow on the body flat at +Z"},
}


def _hex_x(af: float, x0: float, x1: float) -> cq.Workplane:
    """Hex prism along +X, flats at +/-Z (top flat carries the arrow)."""
    return cq.Workplane("YZ").polygon(6, af / 0.8660254).extrude(x1 - x0).translate((x0, 0, 0))


def _cyl_x(r: float, x0: float, x1: float) -> cq.Workplane:
    return cq.Workplane("YZ").circle(r).extrude(x1 - x0).translate((x0, 0, 0))


def drawing() -> cq.Workplane:
    v = _hex_x(B_AF, -BODY_HALF, BODY_HALF)
    v = v.union(_cyl_x(D_THREAD / 2 - 0.3, -A / 2 + 2, A / 2 - 2))
    for s in (-1, 1):
        x0, x1 = (A / 2 - NUT_LEN, A / 2) if s > 0 else (-A / 2, -A / 2 + NUT_LEN)
        v = v.union(_hex_x(NUT_AF, x0, x1))
    v = v.cut(_cyl_x(D_TUBE / 2, -A / 2 - 1, -A / 2 + INSERT)).cut(_cyl_x(D_TUBE / 2, A / 2 - INSERT, A / 2 + 1))
    v = v.cut(_cyl_x(5.0, -A / 2, A / 2))  # flow bore
    z_flat = B_AF / 2
    arrow = (cq.Workplane("XY").polyline([(-10, -1.5), (4, -1.5), (4, -4), (10, 0), (4, 4), (4, 1.5), (-10, 1.5)]).close()
             .extrude(0.6).translate((0, 0, z_flat - 0.3)))
    return v.cut(arrow).clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
