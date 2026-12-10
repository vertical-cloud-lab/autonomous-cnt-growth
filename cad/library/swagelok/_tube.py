"""Bent 1/4 in. tube between Swagelok tube-fitting stops: straights plus constant-radius bends.

A route is a polyline of centerline points from one tube stop to the other; every interior point is the
corner (intersection of the tangents) of a bend of radius R. The tube is built from hollow cylinders and
revolved annular sectors, so the bends are exact tori, not a faceted sweep.

Rules checked (sources):
- Required straight length from each tube end to the start of a bend: 13/16 in. (20.6 mm) for 1/4 in. tube
  (Swagelok MS-01-107, "Tubing Data", table "Required straight tube length L", read 2026-12-10).
- Bend radius 3/4 in. (19.05 mm): Swagelok hand tube bender MS-HTB-4 for 1/4 in. tube (MS-01-179 lists
  the bend radius per bender; 9/16 in. for the MS-HTB-4T variant).
- Consecutive bends may not overlap (the straight between two tangent points must be >= 0); straights
  shorter than one bender shoe (agent rule: 25.4 mm) are reported as warnings to check on the bender.
- A straight tube between two fittings must leave a gap between the two nuts (agent rule: >= 6 mm, so the
  tube is >= 2 x 15.24 + 6 = 36.5 mm stop to stop).
Cut length = developed centerline length from stop to stop (tube bottomed in both fittings).
"""
from __future__ import annotations

import math

import cadquery as cq
import numpy as np

OD = 6.35
WALL = 0.889
R_BEND = 19.05
L_STRAIGHT_MIN = 13 / 16 * 25.4      # 20.64
NUT_TO_STOP = 15.24                  # D, MS-01-140
NUT_GAP_MIN = 6.0                    # agent rule
BENDER_SHOE = 25.4                   # agent rule (warning only)


def _v(p):
    return cq.Vector(float(p[0]), float(p[1]), float(p[2]))


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def geometry(points, r=R_BEND):
    """Return segments [(kind, data)], developed length, and per-route metrics."""
    P = [np.asarray(p, float) for p in points]
    n = len(P)
    if n < 2:
        raise ValueError("route needs at least two points")
    d = [_unit(P[i + 1] - P[i]) for i in range(n - 1)]
    tang = []  # (t_in, t_out, center, axis, angle) per interior corner
    for i in range(1, n - 1):
        d1, d2 = d[i - 1], d[i]
        c = float(np.clip(np.dot(d1, d2), -1, 1))
        ang = math.acos(c)
        if ang < 1e-9:
            tang.append(None)
            continue
        t = r * math.tan(ang / 2)
        t1, t2 = P[i] - d1 * t, P[i] + d2 * t
        nvec = _unit(d2 - np.dot(d2, d1) * d1)
        center = t1 + nvec * r
        axis = _unit(np.cross(d1, d2))
        tang.append((t1, t2, center, axis, ang, t))
    segs, straights, bends = [], [], []
    cur = P[0]
    for i in range(1, n - 1):
        tg = tang[i - 1]
        if tg is None:
            continue
        t1, t2, center, axis, ang, t = tg
        L = float(np.dot(t1 - cur, d[i - 1]))
        segs.append(("line", (cur, t1, L)))
        straights.append(L)
        segs.append(("arc", (t1, center, axis, ang, d[i - 1])))
        bends.append(math.degrees(ang))
        cur = t2
    L = float(np.dot(P[-1] - cur, d[-1]))
    segs.append(("line", (cur, P[-1], L)))
    straights.append(L)
    developed = sum(s for s in straights) + sum(math.radians(b) * r for b in bends)
    return segs, straights, bends, developed


def check(points, r=R_BEND):
    """Return (ok, messages, metrics) for one route."""
    segs, straights, bends, developed = geometry(points, r)
    msgs, ok = [], True
    if bends:
        for name, L in (("start", straights[0]), ("end", straights[-1])):
            if L < L_STRAIGHT_MIN - 1e-6:
                ok = False
                msgs.append(f"{name} straight {L:.1f} mm < required {L_STRAIGHT_MIN:.1f} mm (MS-01-107)")
        for L in straights[1:-1]:
            if L < -1e-6:
                ok = False
                msgs.append(f"bends overlap (straight between tangents {L:.1f} mm)")
            elif L < BENDER_SHOE:
                msgs.append(f"warning: {L:.1f} mm straight between bends; check on the bender")
    else:
        if developed < 2 * NUT_TO_STOP + NUT_GAP_MIN - 1e-6:
            ok = False
            msgs.append(f"straight tube {developed:.1f} mm leaves < {NUT_GAP_MIN} mm between the nuts")
    return ok, msgs, {"straights": straights, "bends_deg": bends, "developed": developed}


def solid(points, r=R_BEND, od=OD, wall=WALL) -> cq.Shape:
    """Hollow tube along the route (compound of straight and bend solids)."""
    ro, ri = od / 2, od / 2 - wall
    segs, *_ = geometry(points, r)
    parts = []
    for kind, data in segs:
        if kind == "line":
            a, b, L = data
            if L <= 1e-6:
                continue
            dvec = _unit(np.asarray(b) - np.asarray(a))
            outer = cq.Solid.makeCylinder(ro, L, _v(a), _v(dvec))
            inner = cq.Solid.makeCylinder(ri, L + 0.02, _v(np.asarray(a) - dvec * 0.01), _v(dvec))
            parts.append(outer.cut(inner))
        else:
            t1, center, axis, ang, d1 = data
            wo = cq.Wire.makeCircle(ro, _v(t1), _v(d1))
            wi = cq.Wire.makeCircle(ri, _v(t1), _v(d1))
            face = cq.Face.makeFromWires(wo, [wi])
            parts.append(cq.Solid.revolve(face, math.degrees(ang), _v(center), _v(np.asarray(center) + axis)))
    return cq.Compound.makeCompound(parts)
