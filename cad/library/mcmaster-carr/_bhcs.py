"""Button head hex-drive screw (ISO 7380 shape) as McMaster's STEPs draw it (issue 48): a short cylindrical rim, a
spherical dome with a flat top, a hex socket with a flat floor and a 90 degree countersink round its corners, and a
45 degree point chamfer. The thread is drawn at its major diameter (the thread form is not drawn).

Local frame: head on top, bearing face at z = 0, shank along -Z to z = -length. The socket's flats face +-y.

    bhcs(d, length, head_d, head_h, rim_h, top_d, key, socket_depth, tip_chamfer) -> cq.Solid
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402


def dome(head_d: float, head_h: float, rim_h: float, top_d: float) -> tuple[float, float]:
    """(center z, radius) of the sphere through the rim's top edge (head_d / 2, rim_h) and the flat top's edge
    (top_d / 2, head_h), centered on the axis."""
    r1, z1, r2, z2 = head_d / 2, rim_h, top_d / 2, head_h
    zc = (r1 ** 2 - r2 ** 2 + z1 ** 2 - z2 ** 2) / (2 * (z1 - z2))
    return zc, math.hypot(r1, z1 - zc)


def bhcs(d: float, length: float, head_d: float, head_h: float, rim_h: float, top_d: float, key: float,
         socket_depth: float, tip_chamfer: float) -> cq.Solid:
    """rim_h: height of the head's cylindrical rim above the bearing face; top_d: diameter of the flat top; key: hex
    socket across flats; socket_depth: from the top face to the socket's flat floor; tip_chamfer: the 45 degree point
    chamfer's radial depth. The countersink at the socket mouth reaches the hex's corners (its diameter at the top face
    is the across-corners size)."""
    zc, rs = dome(head_d, head_h, rim_h, top_d)
    a1 = math.atan2(rim_h - zc, head_d / 2)
    a2 = math.atan2(head_h - zc, top_d / 2)
    am = (a1 + a2) / 2
    head = (cq.Workplane("XZ").moveTo(0, 0).lineTo(head_d / 2, 0).lineTo(head_d / 2, rim_h)
            .threePointArc((rs * math.cos(am), zc + rs * math.sin(am)), (top_d / 2, head_h))
            .lineTo(0, head_h).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    ac = key / math.cos(math.pi / 6)                                     # across corners
    sock = (cq.Workplane("XY").polygon(6, ac).extrude(socket_depth + 0.05)
            .translate((0, 0, head_h - socket_depth)))
    e = 0.05                                                             # cone starts above the top face
    r = ac / 2 + e
    csk = cq.Solid.makeCone(r, 0.0, r, cq.Vector(0, 0, head_h + e), cq.Vector(0, 0, -1))
    head = head.cut(sock).cut(cq.Workplane("XY").newObject([csk]))
    shank = L.cyl(d / 2, -length, 0.0).faces("<Z").edges().chamfer(tip_chamfer)
    return head.union(shank).val().clean()
