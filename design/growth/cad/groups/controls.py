"""Growth module controls: enclosure on the shelf and its DIN-rail contents, heater power supply.

BOM lines `growth: controls` (G80 to G85). Called once from `model.build()`. Coordinates as in model.py.
"""
from __future__ import annotations

import cadquery as cq

BOX = (-760.0, -360.0, -160.0, 160.0, 300.0)   # x0, x1, y0, y1, height on the shelf (concept model)


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def footprint(p):
    """(x0, x1, y0, y1) the enclosure takes on the shelf, with 15 mm around it (frame.py keeps screws out)."""
    x0, x1, y0, y1, _ = BOX
    return (x0 - 15, x1 + 15, y0 - 15, y1 + 15)


def shelf_holes(p):
    """(x, y, diameter) holes the shelf needs for the enclosure's mounting (none for the concept box)."""
    return []


def build(p, P: dict, part) -> dict:
    """Return the controls parts. p: model Params; P: the parts built so far; part: model.part()."""
    zs = p.shelf_z + 6.35
    x0, x1, y0, y1, hgt = BOX
    return {"controls_box": part(_box(x0, x1, y0, y1, zs, zs + hgt), None, "#4a4a4a", "G80", 1)}
