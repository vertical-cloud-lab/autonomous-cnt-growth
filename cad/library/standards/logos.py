"""Makers' logos as flat outlines (XY faces) for markings.py: each traced from the maker's own public render or photo
(cited per logo and in the part.yaml that uses it), rectified onto the part's face and redrawn from straight lines and
circular arcs, so the outline is ours. The source images stay in the runner's /tmp and are never committed.

Each function returns faces in XY with the logo's bottom-left corner at the origin, reading along +x, `height` mm tall;
place them with markings.engrave_tool(), raised() or printed().

Units mm.
"""
from __future__ import annotations

import math

import markings as M

# ------------------------------------------------------------------------------------------------ MiR
# Traced from MiR's MiR Charge 48V product render (https://a.storyblok.com/f/230581/4096x4096/175e1da639/charger-48v.png,
# served at 2000 x 1287), rectified onto the charger's front face by a homography from five corners of the face and the
# VL-marker window (residuals 0.6 mm or less), at 0.25 mm per pixel; the gray wordmark measures 178 x 80 mm there.
# Coordinates below are in that frame (mm, logo 80 tall); about 0.6 mm per source pixel, so +/-1 mm.
MIR_W, MIR_H = 178.0, 80.0


def _mir_contours():
    m = [(0.0, 0.0), ("line", (16.2, 0.0)), ("line", (16.2, 47.0)), ("line", (36.2, 14.0)), ("line", (44.6, 14.0)),
         ("line", (65.0, 47.0)), ("line", (65.0, 0.0)), ("line", (81.6, 0.0)), ("line", (81.6, 80.0)),
         ("line", (65.6, 80.0)), ("line", (40.6, 38.8)), ("line", (16.6, 80.0)), ("line", (0.0, 80.0)),
         ("line", (0.0, 0.0))]
    # the "i": a stem cut at 42 deg on top, and above it the dot as a right-pointing triangle (MiR's arrow)
    stem = [(89.9, 0.0), ("line", (105.7, 0.0)), ("line", (105.7, 56.3)), ("line", (89.9, 42.1)), ("line", (89.9, 0.0))]
    flag = [(90.2, 50.2), ("line", (105.9, 65.1)), ("line", (90.2, 80.0)), ("line", (90.2, 50.2))]
    cx, cy, ro = 148.0, 52.9, 27.1                       # R: bowl a half circle on a flat top, straight leg
    a0 = math.atan2(29.0 - cy, 161.0 - cx)
    am = (a0 + math.pi / 2) / 2
    r_out = [(114.3, 0.0), ("line", (130.0, 0.0)), ("line", (130.0, 26.0)), ("line", (145.3, 26.0)),
             ("line", (160.6, 0.0)), ("line", (178.0, 0.0)), ("line", (cx + ro * math.cos(a0), cy + ro * math.sin(a0))),
             ("arc", (cx + ro * math.cos(am), cy + ro * math.sin(am)), (cx, cy + ro)), ("line", (114.3, 80.0)),
             ("line", (114.3, 0.0))]
    ci, ri = (147.2, 53.35), 11.35
    r_in = [(130.4, ci[1] - ri), ("line", (ci[0], ci[1] - ri)), ("arc", (ci[0] + ri, ci[1]), (ci[0], ci[1] + ri)),
            ("line", (130.4, ci[1] + ri)), ("line", (130.4, ci[1] - ri))]
    return [[m], [stem], [flag], [r_out, r_in]]


def mir(height: float = MIR_H) -> list:
    """MiR's wordmark ("MiR", the i's dot an arrow pointing right), `height` mm tall and 2.225 x as wide."""
    s = height / MIR_H
    out = []
    for cons in _mir_contours():
        f = M.outline_face(cons)
        out.append(f.scale(s) if s != 1.0 else f)
    return out
