"""LabJack T7: USB/Ethernet DAQ, 14 analog inputs (DigiKey 2173-T7-ND); enclosure with screw terminals and two end mounting slots for #8 screws.

Reconstruction from the maker's drawing and data (part.yaml lists every number with its source and
confidence). Frame: Vendor STEP frame: X along the length (+-93.98 with the mounting tabs), Y up from the base (base at y = -17.34, top y = 14.29), Z across (-40.13 to 37.54).

    build(source="auto") -> (cq.Workplane, source used); drawing() -> cq.Workplane; DATUMS
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402
from libcad import box  # noqa: E402

L_BODY, L_TABS = 150.0, 187.96    # enclosure body and the length over the mounting tabs (vendor STEP 187.96; body agent-read)
Y0, Y1 = -17.34, 14.29            # base and top (vendor STEP)
Z0, Z1 = -40.13, 37.54            # across (vendor STEP)
TAB_T = 3.0                       # tab thickness (agent estimate)
SLOT_D = 4.4                      # #8 screw slot (LabJack: '#8 panhead screws')


def drawing() -> cq.Workplane:
    body = box(-L_BODY / 2, L_BODY / 2, Y0, Y1, Z0, Z1)
    for s in (-1, 1):
        x0, x1 = sorted((s * L_BODY / 2, s * L_TABS / 2))
        tab = box(x0, x1, Y0, Y0 + TAB_T, -12.0, 12.0).cut(
            cq.Workplane("XZ").circle(SLOT_D / 2).extrude(-10).translate((s * (L_TABS / 2 - 8.0), Y0 - 1, 0)))
        body = body.union(tab)
    return body


DATUMS = {"base": {"origin": (0.0, Y0, 0.0), "normal": (0.0, -1.0, 0.0)},
          "mount_slots": {"points": [(-(L_TABS / 2 - 8.0), Y0, 0.0), (L_TABS / 2 - 8.0, Y0, 0.0)], "screw": "#8 or M4 pan head"}}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")
