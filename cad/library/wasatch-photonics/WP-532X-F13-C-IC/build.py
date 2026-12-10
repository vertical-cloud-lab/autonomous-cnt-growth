"""Wasatch Photonics WP-532X-F13-C-IC: 532 nm Raman spectrometer, f/1.3, TEC-cooled, fiber input.

Part frame: origin at the center of the base; +X along the 243.3 length away from the fiber-input end
(input end face at x = -121.65); +Y across; +Z up. From Wasatch's drawing (P/N 140692-23 rev 1) as
summarized from the PDF: 243.3 x 172.0 x 60.0, SMA 905 input on the 172 end face 26.5 from a side edge
and 24.2 up, 3 x M6x1.0 taps in the base. Wasatch marks its drawing and STEP proprietary: both are
used for checks from the cache only and never committed. Which side edge the input sits near is not
confirmed against the STEP (drawn at -Y).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

LX, LY, LZ = 243.3, 172.0, 60.0
SMA = (-LX / 2, -LY / 2 + 26.5, 24.2)
HOLES = [(-LX / 2 + 83.5, -LY / 2 + 160.0), (-LX / 2 + 198.5, -LY / 2 + 160.0), (-LX / 2 + 228.5, -LY / 2 + 20.0)]
DATUMS = {"base": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "holes": "3 x M6x1.0-6H at " + str(HOLES)},
          "fiber_input": {"origin": SMA, "normal": (-1.0, 0.0, 0.0), "connector": "SMA 905"}}


def drawing():
    body = L.box(-LX / 2, LX / 2, -LY / 2, LY / 2, 0.0, LZ)
    sma = cq.Workplane("YZ").circle(3.15).extrude(-4.26).translate(SMA)
    for x, y in HOLES:
        body = body.cut(L.cyl(2.5, -0.1, 8.0, x, y))
    for x in (-105.0, 105.0):                     # four feet, read off Wasatch's STEP (not on the drawing)
        for y in (-77.0, 77.0):
            body = body.union(L.cyl(4.4, -1.73, 0.3, x, y))
    conn = L.box(107.2, 123.1, 0.4, 11.5, 9.5, 20.5)  # +X end connector, read off Wasatch's STEP
    return body.union(sma).union(conn)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
