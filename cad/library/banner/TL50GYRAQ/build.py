"""Banner TL50GYRAQ tower light: 50 mm, green/yellow/red with standard audible element, 18-30 VDC,
integral 5-pin M12 quick-disconnect at the base.

Part frame: +Z up the light's axis; origin on the axis at the mounting face (the top of the M30 x 1.5
threaded base, where the light seats on the enclosure roof or bracket). Reconstruction from Banner's
TL50 datasheet 142406 (dimensions page): 50 mm diameter, tower height H = 173.4 mm for 3 colors with
the standard audible, M30 x 1.5 base 19 mm long with its nut, M12 connector 8.3 mm below the base.
Banner publishes no STEP for this model (its current TL50B-GYRAQ file is 186 mm tall, a different
model), so there is no vendor file; the base housing diameter and the split between segments are
from the datasheet's table (40.7 mm per color segment) and the TL50B file's base (medium confidence).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

D = 50.0                 # datasheet 142406
H = 173.4                # 3 colors + standard audible (datasheet table)
SEG = 40.7               # per color segment: 142.6 - 101.9 (non-audible column)
BASE_H = 61.2 - SEG      # 20.5: base housing plus top cap of a 1-color model (non-audible column)
BASE_D = 44.0            # base housing diameter: TL50B file (r 21.4 to 22.2), medium confidence
THREAD_D, THREAD_L = 30.0, 19.0   # M30 x 1.5, 19 mm (datasheet)
NUT_AF, NUT_T = 36.0, 6.0          # mounting nut (included): size not on the datasheet, agent estimate
QD_D, QD_L = 12.0, 8.3             # M12 x 1 male QD below the thread: 12 major diameter (ISO 261), 8.3 mm long (datasheet; was an estimated 14 dia)
Z_SEG0 = BASE_H - 10.0             # colored segments start above a 10.5 mm base housing (TL50B file)
COLORS = ("green", "yellow", "red")  # assumed bottom to top (red on top, as listed G-Y-R); confirm on delivery

DATUMS = {
    "mounting_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
                      "note": "seats on the roof or bracket; M30 x 1.5 thread and nut below, 30.5 mm hole"},
    "qd_connector": {"origin": (0.0, 0.0, -THREAD_L - QD_L), "normal": (0.0, 0.0, -1.0), "thread": "M12 x 1, 5-pin"},
    "top": {"origin": (0.0, 0.0, H), "normal": (0.0, 0.0, 1.0)},
}


def segments():
    """(name, z0, z1, diameter) of the stacked modules, bottom to top."""
    out = [("base", 0.0, Z_SEG0, BASE_D)]
    z = Z_SEG0
    for c in COLORS:
        out.append((c, z, z + SEG, D))
        z += SEG
    out.append(("audible", z, H, D))
    return out


def drawing() -> cq.Workplane:
    body = L.cyl(QD_D / 2, -THREAD_L - QD_L, -THREAD_L).union(L.cyl(THREAD_D / 2, -THREAD_L, 0.0))
    body = body.union(cq.Workplane("XY").polygon(6, NUT_AF / 0.8660254).extrude(NUT_T).translate((0, 0, -NUT_T - 2.0)))
    for name, z0, z1, d in segments():
        seg = L.cyl(d / 2, z0, z1)
        if name in COLORS:  # 1 mm groove between segments (visible on Banner's photos)
            seg = seg.cut(L.ring(d / 2 + 1, d / 2 - 0.8, z0, z0 + 1.0))
        if name == "audible":  # sound port grille on the top cap (photo-based)
            for i in range(6):
                seg = seg.cut(L.box(-12 + 4.5 * i, -10 + 4.5 * i, -1.2, 1.2, z1 - 2.0, z1 + 1))
        body = body.union(seg)
    return body


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
