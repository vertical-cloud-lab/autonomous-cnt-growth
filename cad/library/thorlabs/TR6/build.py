"""Thorlabs TR6, 1/2 in. dia optical post, stainless, L = 6 in., 8-32 setscrew, 1/4-20 tap.

Part frame: +Z along the post axis; origin on the axis at the 1/4-20 tapped end face; the end with the
removable SS8E50D 8-32 double-ended setscrew at z = 152.4 (stud protrudes up to 5.3 mm). From
Thorlabs drawing TR6 (rev F): 12.7 dia x 152.4, 1/4-20 hole 8.6 deep, 3.2 cross hole, stud 4.6 to
5.3 above the end. In design/in-situ the post is used tap end up (a 1/4-20 setscrew joins it to
the Edmund #63-442 clamp).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, TAP_D, TAP_DEPTH, STUD = 12.7, 152.4, 5.1, 8.6, 5.0

DATUMS = {
    "tap_end": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "thread": "1/4-20, 8.6 deep"},
    "stud_end": {"origin": (0.0, 0.0, LEN), "normal": (0.0, 0.0, 1.0), "thread": "8-32 setscrew SS8E50D, 4.6-5.3 proud"},
    "axis": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": D},
}


def drawing():
    post = L.cyl(D / 2, 0.0, LEN).cut(L.cyl(TAP_D / 2, -1.0, TAP_DEPTH))
    post = post.cut(L.cyl(3.4 / 2, LEN - 6.0, LEN + 1.0))
    post = post.union(L.cyl(4.17 / 2, LEN - 6.0, LEN + STUD))
    cross = cq.Workplane("YZ").circle(3.2 / 2).extrude(D + 2).translate((-(D / 2 + 1), 0, LEN - 12.7))
    return post.cut(cross)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
