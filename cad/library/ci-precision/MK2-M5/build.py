"""CI Precision MK2-M5 recording microbalance head (hang-down): SPACE-CLAIM ENVELOPE ONLY.

CI Precision publishes no dimensions, drawing or CAD for the head (archived product pages read
2026-12-10; the live site returned 502). The archived page says: vacuum-tight cylindrical aluminum
enclosure, two hang-down ports and a vacuum (purge) port. Everything below is agent-assumed to claim
space above the top port, and must be replaced from the maker's drawing before any design use.
Part frame: +Z up; origin at the center of the bottom face; the sample hang-down port at x = +25.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

D, H, PORT_D, PORT_L, PORT_X = 160.0, 180.0, 25.0, 30.0, 25.0     # all agent-assumed
DATUMS = {"sample_port": {"origin": (PORT_X, 0.0, -PORT_L), "normal": (0.0, 0.0, -1.0), "note": "assumed position"},
          "counter_port": {"origin": (-PORT_X, 0.0, -PORT_L), "normal": (0.0, 0.0, -1.0), "note": "assumed position"}}


def drawing():
    body = L.cyl(D / 2, 0.0, H)
    for x in (-PORT_X, PORT_X):
        body = body.union(L.ring(PORT_D / 2, PORT_D / 2 - 3.0, -PORT_L, 0.0).translate((x, 0, 0)))
    vac = cq.Workplane("YZ").circle(10.0).extrude(25.0).translate((D / 2 - 1.0, 0, H * 0.7))
    return body.union(vac)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
