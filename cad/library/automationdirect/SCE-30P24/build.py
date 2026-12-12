"""AutomationDirect (Saginaw) SCE-30P24: subpanel for 30 x 24 in. enclosures, 27 x 21 in. nominal,
11 gauge carbon steel, white powder coat.

Part frame: origin at the center of the subpanel's front (mounting) face; X right, Y up, Z toward the
door. Reconstruction: plate and rear flanges measured on Saginaw's STEP (531.8 x 684.2 mm, flanges to
22.2 mm behind the face, on all four edges) with the 3.04 mm (11 gauge) plate of AutomationDirect's page (the STEP
draws 1/8 in., 3.175: the fidelity check's variant, cad_true=True); four 12.7 mm holes on the enclosure's
19.25 x 25.25 in. stud pattern (enclosure drawing SCE-30H2408LP) and four 7.137 mm holes (STEP, issue 48).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W, H = 531.8, 684.2          # measured on Saginaw's STEP (nominal 21 x 27 in.)
T = 3.04                     # 11 gauge (AutomationDirect page)
T_STEP = 3.175               # Saginaw's STEP draws 1/8 in. plate (issue 48): fidelity check only
FLANGE = 22.225              # depth behind the face, Saginaw STEP
STUD_X, STUD_Y = 19.25 * 25.4, 25.25 * 25.4   # enclosure drawing: stud pattern; the STEP's holes sit on it
HOLE_D = 12.7                # stud holes (STEP, issue 48; was an 8.0 estimate)
# Issue 48, from the STEP: four more 7.137 holes at (+-228.76, +-304.96); flanges on all four edges, the long
# ones over y +-291.306 and the short ones over x +-215.106 (corner reliefs between them), bent at outer r 6.02.
AUX_HOLES, AUX_D = (228.76, 304.96), 7.137
FLANGE_Y_SPAN, FLANGE_X_SPAN, BEND_R = 291.306, 215.106, 6.02

DATUMS = {
    "front_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "note": "rails, duct and the battery shelf mount here"},
    "stud_holes": {"points": [(sx * STUD_X / 2, sy * STUD_Y / 2, 0.0) for sx in (-1, 1) for sy in (-1, 1)],
                   "normal": (0.0, 0.0, -1.0), "note": "onto the enclosure's collar studs"},
}


def drawing(cad_true: bool = False) -> cq.Workplane:
    T = T_STEP if cad_true else globals()["T"]  # noqa: N806
    plate = L.box(-W / 2 + BEND_R, W / 2 - BEND_R, -H / 2 + BEND_R, H / 2 - BEND_R, -T, 0.0)
    for sx in (-1, 1):  # flanges bent back on the long sides (bends drawn square)
        x0, x1 = sorted((sx * W / 2, sx * (W / 2 - T)))
        plate = plate.union(L.box(x0, x1, -FLANGE_Y_SPAN, FLANGE_Y_SPAN, -FLANGE, 0.0))
        plate = plate.union(L.box(min(sx * (W / 2 - BEND_R), sx * W / 2), max(sx * (W / 2 - BEND_R), sx * W / 2),
                                  -FLANGE_Y_SPAN, FLANGE_Y_SPAN, -T, 0.0))
    for sy in (-1, 1):  # and on the short sides
        y0, y1 = sorted((sy * H / 2, sy * (H / 2 - T)))
        plate = plate.union(L.box(-FLANGE_X_SPAN, FLANGE_X_SPAN, y0, y1, -FLANGE, 0.0))
        plate = plate.union(L.box(-FLANGE_X_SPAN, FLANGE_X_SPAN, min(sy * (H / 2 - BEND_R), sy * H / 2),
                                  max(sy * (H / 2 - BEND_R), sy * H / 2), -T, 0.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            plate = plate.cut(L.cyl(HOLE_D / 2, -T - 1, 1, sx * STUD_X / 2, sy * STUD_Y / 2))
            plate = plate.cut(L.cyl(AUX_D / 2, -T - 1, 1, sx * AUX_HOLES[0], sy * AUX_HOLES[1]))
    return plate


def build(source: str = "auto", cad_true: bool = False):
    """cad_true=True draws the STEP's 3.175 mm plate (issue 48; the fidelity check's variant)."""
    if cad_true:
        return drawing(cad_true=True), "drawing"
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
