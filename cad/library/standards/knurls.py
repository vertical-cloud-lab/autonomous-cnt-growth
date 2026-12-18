"""Straight knurls for the parts library (units mm, axis +Z): the V-grooves a maker cuts or rolls along a cylinder's
side, such as the grip knurl on a socket head cap screw's head.

    straight_cutter(n, root_r, included_deg, first_deg, r_out, z0, z1) -> cq.Solid   subtract it from the part

Each groove is a V with its root (an axial line) at root_r and its two flat flanks opening outward symmetrically at
the included angle; the first groove's root lies first_deg counterclockwise from +X, the others every 360/n degrees.
The cutter runs from z0 to z1 and out to r_out (a little past the cylinder; keep it close, so neighboring
grooves' prisms do not overlap), and the part's own chamfers bound the grooves.
"""
from __future__ import annotations

import math
from functools import lru_cache

import cadquery as cq


@lru_cache(maxsize=32)
def straight_cutter(n: int, root_r: float, included_deg: float, first_deg: float, r_out: float, z0: float,
                    z1: float) -> cq.Solid:
    half = math.radians(included_deg / 2)
    reach = (r_out - root_r) / math.cos(half)                # along a flank, out to about r_out
    prisms = []
    for k in range(n):
        phi = math.radians(first_deg + 360.0 * k / n)
        p0 = (root_r * math.cos(phi), root_r * math.sin(phi))
        pts = [p0] + [(p0[0] + reach * math.cos(phi + s * half), p0[1] + reach * math.sin(phi + s * half))
                      for s in (1, -1)]
        prisms.append(cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0).val())
    return cq.Compound.makeCompound(prisms)
