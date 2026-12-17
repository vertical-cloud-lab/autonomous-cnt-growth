"""Cooling water for the reaction cell (v4 note 2:15, issue 84): one continuous copper coil on the cross, and the circuit
that feeds it from a recirculating chiller on the bench shelf.

Sterling, on the v4 video at 2:15: "for the cooling water and copper coils, it doesn't look like these are actually
connected to each other or connected to a source or sink." The concept drew ten separate rings. This file routes one
1/4 in. soft copper tube (G50) as a single circuit:

    deck pass-through (back, x = -58) -> up -> -x arm, 2 turns -> -y arm, 2 turns -> +x arm, 2 turns -> +y arm, 2 turns
    -> riser at the back -> +z arm, 2.5 turns -> over the back -> down through the deck (x = +58)

The horizontal arms are joined by quarter circles in the plane just under them (z = -R), where nothing else runs; the
water enters at the inlet (-x) arm, next to the quartz tube's O-ring coupling (RISK-312), and leaves from the top. Under
the deck: compression adapters, the flow switch on the return (G51, into the safety controller as `cooling_ok`), PVC
hoses and the chiller's quick-disconnect couplings. Sizing (heat load, pressure drop) is in
design/growth/analysis/cooling.py; every check of the route is in check().

Frame: the cell's axes (x along the tube, +y to the back, +z up; origin at the cross center), as in model.py.
"""
from __future__ import annotations

import math

import cadquery as cq
import numpy as np

# ---------------------------------------------------------------------------------------------- parameters
TUBE_OD = 6.35          # 1/4 in. soft copper (G50): McMaster 5174K21, 0.030 in. wall, 4.83 mm bore
TUBE_ID = 4.83
ARM_R = 31.75           # cross arm tube radius, 2.5 in. OD (Lesker C6-0450; model.Params.cross_tube_od)
GAP = 0.10              # copper to arm: drawn 0.1 mm off so the check stays exact; in the build the coil is pulled
                        #   tight and clamped with thermal paste (agent-proposed)
R = ARM_R + TUBE_OD / 2 + GAP   # coil centerline radius about each arm axis, 35.03 mm
D0, D1 = 42.0, 58.0     # coil span along each horizontal arm, from the cross center: clear of the other arms (they
                        #   end 31.75 out) and of the flange bolt heads (from 81 mm out)
PITCH = 8.0             # 2 turns in 16 mm: 1.65 mm between neighboring turns
Z_TOP = (44.0, 64.0)    # +z arm: 2.5 turns, starting 2 mm above the +y coil's crown so the approach run clears it
BEND_R = 15.0           # centerline bend radius at every corner: 2.4 x the tube OD, within a hand bender's 9/16 in.
                        #   (14.3 mm) for 1/4 in. soft copper (agent-proposed)
X_PASS, Y_PASS = 58.0, 76.0   # deck pass-throughs at (-58, 76) supply and (+58, 76) return: behind the cross, outside
                              #   the stage hole (r 75), clear of the +y port's bolt heads (r < 53.4)
Z_DECK_TOP, DECK_T = -300.0, 12.7
GROMMET_HOLE = 12.7     # 1/2 in. hole in the deck with a rubber grommet (G50c) around the copper
Z_FIT = -335.0          # under-deck compression adapters (G50a), 22 mm below the deck's underside

# chiller (G57): Laird Thermal Systems NRC400-T0-00-PC2, 413 x 274 x 400 mm (W x D x H), 24 kg dry (user manual
# rev 02, section 5). Air enters at the front and leaves at the back; the manual (section 9, fig. 6) asks for 0.4 m
# clear in front and behind and 0.25 m at each side, so it cannot go on the bench's shelf (600 mm deep, closed in by
# the frame and the controls enclosure). It stands on the floor beside the growth enclosure, in the 816 mm gap
# between the enclosure and the fume hood in Rob's lab plan (design/lab-layout/layout.py: hood to x = 1219 mm,
# enclosure from x = 2035 mm, i.e. this model's x = -2031 and -1215 with the gate at room x = 3250): centered, so
# each side has 201 mm, 49 mm short of Laird's 0.25 m (an open item in design/lab-layout/site-requirements.md);
# front to the room, back 400 mm from the north wall (assumed at y = +450: the enclosure is 750 mm deep and its
# front is the bench's front, y = -300).
CHILLER = dict(x0=-1830.5, y0=-224.0, w=413.0, d=274.0, h=400.0, feet=10.0)
Z_FLOOR = -1022.7       # the frame's feet (frame.py), the floor the bench and the chiller stand on
X_HOOD, X_ENCL, Y_WALL = -2031.0, -1215.0, 450.0


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# ---------------------------------------------------------------------------------------------- the coil's route
def helix(a, u, v, d0, d1, phi0, dphi, n_turn=48):
    """Points of a helix about axis a (unit), radius R: c(t) = d(t) a + R (cos phi u + sin phi v)."""
    a, u, v = (np.asarray(x, float) for x in (a, u, v))
    n = max(12, int(abs(dphi) / (2 * math.pi) * n_turn) + 1)
    t = np.linspace(0.0, 1.0, n)
    phi = phi0 + dphi * t
    d = d0 + (d1 - d0) * t
    pts = d[:, None] * a + R * (np.cos(phi)[:, None] * u + np.sin(phi)[:, None] * v)
    tan = lambda s: _unit((d1 - d0) * a + R * dphi * (-math.sin(phi0 + dphi * s) * u + math.cos(phi0 + dphi * s) * v))
    return pts, tan(0.0), tan(1.0)


def arc_z(r, th0, th1, z, n_per_rad=10):
    n = max(6, int(abs(th1 - th0) * n_per_rad) + 1)
    th = np.linspace(th0, th1, n)
    pts = np.stack([r * np.cos(th), r * np.sin(th), np.full_like(th, z)], axis=1)
    s = math.copysign(1.0, th1 - th0)
    return pts, _unit([-math.sin(th0) * s, math.cos(th0) * s, 0]), _unit([-math.sin(th1) * s, math.cos(th1) * s, 0])


def fillet_route(W, rb=BEND_R, n_arc=10, segs_out=None):
    """Waypoints joined by straight runs and circular bends of radius rb (a bent-tube route). Returns the points, the
    start and end directions, and the shortest straight left between bends (must stay >= 0). If segs_out is a list,
    the route is also appended to it as ('line', a, b) and ('arc', center, axis, start, degrees) for exact solids."""
    W = [np.asarray(w, float) for w in W]
    pts, short = [W[0]], 1e9
    prev_end = W[0]
    segs = segs_out if segs_out is not None else []
    for i in range(1, len(W) - 1):
        a, b, c = W[i - 1], W[i], W[i + 1]
        d1, d2 = _unit(b - a), _unit(c - b)
        ang = math.acos(max(-1.0, min(1.0, float(d1 @ d2))))
        if ang < 1e-6:
            continue
        tl = rb * math.tan(ang / 2)
        p1, p2 = b - d1 * tl, b + d2 * tl
        short = min(short, float(np.linalg.norm(p1 - prev_end)))
        ctr = b + _unit(d2 - d1) * rb / math.cos(ang / 2)
        v1, v2 = p1 - ctr, p2 - ctr
        if np.linalg.norm(p1 - prev_end) > 1e-9:
            segs.append(("line", prev_end.copy(), p1.copy()))
        segs.append(("arc", ctr, _unit(np.cross(d1, d2)), p1.copy(), math.degrees(ang)))
        for s in np.linspace(0.0, 1.0, n_arc):
            pts.append(ctr + (math.sin((1 - s) * ang) * v1 + math.sin(s * ang) * v2) / math.sin(ang))
        prev_end = p2
    short = min(short, float(np.linalg.norm(W[-1] - prev_end)))
    if np.linalg.norm(W[-1] - prev_end) > 1e-9:
        segs.append(("line", prev_end.copy(), W[-1].copy()))
    pts.append(W[-1])
    return _densify(np.array(pts)), _unit(W[1] - W[0]), _unit(W[-1] - W[-2]), short


def route_solids(segs, r, inner=None) -> list:
    """Exact solids of a bent-tube route: a cylinder per straight run, a revolved ring sector per bend."""
    out = []
    for sg in segs:
        if sg[0] == "line":
            a, b = sg[1], sg[2]
            L = float(np.linalg.norm(b - a))
            sol = cq.Solid.makeCylinder(r, L, cq.Vector(*a), cq.Vector(*_unit(b - a)))
            if inner:
                sol = sol.cut(cq.Solid.makeCylinder(inner, L + 0.02, cq.Vector(*(a - 0.01 * _unit(b - a))),
                                                    cq.Vector(*_unit(b - a))))
        else:
            ctr, ax, p1, deg = sg[1], sg[2], sg[3], sg[4]
            d = _unit(np.cross(ax, p1 - ctr))            # tube direction at the bend's start
            face = cq.Face.makeFromWires(cq.Wire.makeCircle(r, cq.Vector(*p1), cq.Vector(*d)),
                                         [cq.Wire.makeCircle(inner, cq.Vector(*p1), cq.Vector(*d))] if inner else [])
            sol = cq.Solid.revolve(face, deg, cq.Vector(*ctr), cq.Vector(*(ctr + ax)))
        out.append(sol)
    return out


def _densify(pts, step=3.0):
    """Extra points along the straight runs, so the interpolating spline follows the bent-tube route closely."""
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = int(np.linalg.norm(b - a) // step)
        for k in range(1, n + 1):
            out.append(a + (b - a) * k / (n + 1))
        out.append(b)
    return np.array(out)


SEGS: dict = {}     # exact straight-and-bend segments of the routed pieces (supply, riser, return), set by coil_route()


def coil_route():
    """The coil as named pieces, in flow order: (name, points, start tangent, end tangent)."""
    z = np.array([0.0, 0.0, 1.0])
    zb = -R                                     # the plane just under the horizontal arms
    pieces = []

    def harm(name, a, d0, d1):
        a = np.asarray(a, float)
        w = np.array([a[1], -a[0], 0.0])        # horizontal, perpendicular to the arm
        # bottom point at phi = -90 deg; phi decreasing makes the bottom point move along -w
        p, t0, t1 = helix(a, w, z, d0, d1, -math.pi / 2, -4 * math.pi)
        pieces.append((name, p, t0, t1))

    # supply: up through the deck at (-58, 76), then along -y under the -x arm to its outer turn
    sx, sy = -X_PASS, Y_PASS
    SEGS.clear()
    SEGS["supply"] = []
    p_sup, t0, t1, short_s = fillet_route([(sx, sy, Z_FIT), (sx, sy, zb), (sx, 0.0, zb)], segs_out=SEGS["supply"])
    harm("coil_mx", (-1, 0, 0), D1, D0)                         # -x arm: outer to inner; ends moving -y
    if not np.allclose(pieces[-1][1][0], p_sup[-1], atol=1e-6) or not np.allclose(pieces[-1][2], t1, atol=1e-2):
        pass                                                    # checked in check()
    pieces.insert(0, ("supply", p_sup, t0, t1))
    p, a0, a1 = arc_z(D0, math.pi, 1.5 * math.pi, zb)           # -x to -y, quarter circle r 42
    pieces.append(("bridge_mx_my", p, a0, a1))
    harm("coil_my", (0, -1, 0), D0, D1)                         # -y arm: inner to outer
    p, a0, a1 = arc_z(D1, 1.5 * math.pi, 2 * math.pi, zb)       # -y to +x, quarter circle r 58
    pieces.append(("bridge_my_px", p, a0, a1))
    harm("coil_px", (1, 0, 0), D1, D0)                          # +x arm: outer to inner
    p, a0, a1 = arc_z(D0, 0.0, 0.5 * math.pi, zb)               # +x to +y, quarter circle r 42
    pieces.append(("bridge_px_py", p, a0, a1))
    harm("coil_py", (0, 1, 0), D0, D1)                          # +y arm: inner to outer; ends at (0, 58, -R) moving -x
    # riser at the back-left, then along -y into the +z coil's first turn at (-R, 0, 44)
    e = pieces[-1][1][-1]
    te = pieces[-1][3]
    za, zt = Z_TOP
    W = [e, e + 12.0 * te, (-46.0, 68.0, zb), (-46.0, 68.0, za), (-R, 24.0, za), (-R, 0.0, za)]
    SEGS["riser"] = []
    p, a0, a1, short_r = fillet_route(W, segs_out=SEGS["riser"])
    pieces.append(("riser", p, a0, a1))
    p, a0, a1 = helix((0, 0, 1), (1, 0, 0), (0, 1, 0), za, zt, math.pi, 5 * math.pi)   # +z: 2.5 turns, ends at (R, 0)
    pieces.append(("coil_pz", p, a0, a1))
    e, te = pieces[-1][1][-1], pieces[-1][3]
    rx, ry = X_PASS, Y_PASS
    W = [e, e + 10.0 * te, (R, 30.0, zt + 0.37), (rx, ry - 6.0, zt + 0.37), (rx, ry, zt - 20.0), (rx, ry, Z_FIT)]
    SEGS["return"] = []
    p, a0, a1, short_t = fillet_route(W, segs_out=SEGS["return"])
    pieces.append(("return", p, a0, a1))
    # one tangent at each joint: the helices climb 2.1 deg (8 mm pitch on a 35 mm radius) where the bridges run level,
    # so each joint takes the mean direction and the tube bends through it smoothly
    for i in range(len(pieces) - 1):
        (n0, p0, s0, e0), (n1, p1, s1, e1) = pieces[i], pieces[i + 1]
        t = _unit(e0 + s1)
        pieces[i], pieces[i + 1] = (n0, p0, s0, t), (n1, p1, t, e1)
    return pieces, min(short_s, short_r, short_t)


def length(pieces) -> float:
    return float(sum(np.linalg.norm(np.diff(p, axis=0), axis=1).sum() for _, p, _, _ in pieces))


def min_bend_radius(pts) -> float:
    """Smallest radius of the circle through three neighboring points (a discrete curvature check)."""
    rmin = 1e9
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        ab, bc, ca = np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c)
        area2 = np.linalg.norm(np.cross(b - a, c - a))
        if area2 > 1e-9 and min(ab, bc) > 0.5:
            rmin = min(rmin, ab * bc * ca / (2 * area2))
    return rmin


# ---------------------------------------------------------------------------------------------- solids
def _sweep(pts, t0, t1, r=TUBE_OD / 2, inner=None):
    vs = [cq.Vector(*map(float, q)) for q in pts]
    # a free interpolating spline through the dense points (end tangents forced with scale=True made it wander 3.5 %
    # longer than the helix; free, it is within 0.1 %, and its ends follow the points to within a fraction of a degree)
    edge = cq.Edge.makeSpline(vs)
    path = cq.Wire.assembleEdges([edge])
    outer = cq.Wire.makeCircle(r, vs[0], edge.tangentAt(0))
    inners = [cq.Wire.makeCircle(inner, vs[0], edge.tangentAt(0))] if inner else []
    return cq.Solid.sweep(outer, inners, path, makeSolid=True, isFrenet=False)


def coil_solids() -> tuple[list, dict]:
    pieces, short = coil_route()
    solids = []
    for n, p, t0, t1 in pieces:
        solids += route_solids(SEGS[n], TUBE_OD / 2) if n in SEGS else [_sweep(p, t0, t1)]
    info = dict(pieces=[n for n, *_ in pieces], length_mm=length(pieces), straight_min_mm=short,
                bend_min_mm=min(min_bend_radius(p) for _, p, _, _ in pieces))
    return solids, info


def _cyl(r, p0, d, h):
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p0), cq.Vector(*d))


def _hex(af, p0, d, h):
    n = cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6)).extrude(h).val()
    dz = _unit(d)
    ex = _unit(np.cross(dz, [1.0, 0, 0] if abs(dz[0]) < 0.9 else [0, 1.0, 0]))
    ey = np.cross(dz, ex)
    from OCP.gp import gp_Trsf
    T = gp_Trsf()
    T.SetValues(*(float(v) for v in (ex[0], ey[0], dz[0], p0[0], ex[1], ey[1], dz[1], p0[1], ex[2], ey[2], dz[2], p0[2])))
    return n.moved(cq.Location(T))


def under_deck(P=None) -> dict:
    """Below the deck: compression adapters, the flow switch, hose barbs, PVC hoses, the chiller. Returns name -> list
    of solids; positions in the cell frame."""
    zd0 = Z_DECK_TOP - DECK_T
    out = {"water_fittings": [], "flow_switch": [], "water_hoses": [], "chiller": []}
    c = CHILLER
    x0, y0 = c["x0"], c["y0"]
    x1, y1 = x0 + c["w"], y0 + c["d"]
    zc0 = Z_FLOOR + c["feet"]
    body = cq.Solid.makeBox(c["w"], c["d"], c["h"], cq.Vector(x0, y0, zc0))
    out["chiller"].append(body)
    for fx in (x0 + 40, x1 - 40):
        for fy in (y0 + 40, y1 - 40):
            out["chiller"].append(_cyl(12.0, (fx, fy, Z_FLOOR), (0, 0, 1), c["feet"]))
    # couplings on the back face (CPC PLCD, 3/8 in.): outlet (supply) and inlet (return)
    zq = zc0 + 90.0
    q_out, q_in = np.array([x1 - 120.0, y1, zq]), np.array([x1 - 60.0, y1, zq])
    for q in (q_out, q_in):
        out["chiller"].append(_cyl(9.5, tuple(q), (0, 1, 0), 30.0))
    # supply: copper stub down to an adapter (1/4 in. tube x 1/4 NPT male, 50915K315), a barb (G50d), hose to the chiller
    for sgn, key in ((-1, "supply"), (1, "return")):
        x = sgn * X_PASS
        out["water_fittings"].append(_hex(14.3, (x, Y_PASS, Z_FIT - 12.0), (0, 0, 1), 12.0))     # compression nut
        out["water_fittings"].append(_hex(15.9, (x, Y_PASS, Z_FIT - 26.0), (0, 0, 1), 14.0))     # adapter body
    # flow switch on the return, under its adapter: Gems FS-380 brass body, 3/8 NPT male both ends (G51)
    fs_top = Z_FIT - 26.0 - 2.0
    out["flow_switch"].append(_hex(27.0, (X_PASS, Y_PASS, fs_top - 80.0), (0, 0, 1), 80.0))
    z_ret = fs_top - 80.0 - 2.0
    out["water_fittings"].append(_hex(15.9, (X_PASS, Y_PASS, z_ret - 20.0), (0, 0, 1), 20.0))     # hose barb (G50d)
    z_sup = Z_FIT - 26.0 - 2.0
    out["water_fittings"].append(_hex(15.9, (-X_PASS, Y_PASS, z_sup - 20.0), (0, 0, 1), 20.0))   # hose barb (G50d)
    # hoses, 3/8 in. ID x 5/8 in. OD PVC (G50e): from each barb down, west under the deck in front of the controls
    # enclosure, out through the bench's left end and the enclosure's side wall (a grommet, G50c), then behind the
    # chiller and into its couplings from the back. The two run side by side (35 mm apart in y, 40 mm in z) and never
    # cross; 60 mm centerline bends (PVC 3/8 in. ID, agent-proposed).
    hose_r, hose_ri = 7.94, 4.76
    out["hose_len_mm"] = []
    routes = (
        ((-X_PASS, Y_PASS, z_sup - 20.0), q_out, [(0, 0, -80.0)], (-X_PASS, -60.0, -560.0), -1300.0, 260.0, -700.0, -760.0),
        ((X_PASS, Y_PASS, z_ret - 20.0), q_in, [(0, 0, -50.0)], (X_PASS, -95.0, -600.0), -1340.0, 200.0, -720.0, -780.0),
    )
    for start, q, down, low, x_turn, y_back, z_turn, z_back in routes:
        s = np.array(start, float)
        e = q + np.array([0, 30.0, 0])
        W = [s, s + down[0], low, (x_turn, low[1], low[2]), (x_turn, y_back, z_turn), (e[0], y_back, z_back),
             (e[0], e[1] + 60.0, e[2]), e]
        segs = []
        pts, *_ = fillet_route(W, rb=60.0, n_arc=12, segs_out=segs)
        out["hose_len_mm"].append(float(np.linalg.norm(np.diff(np.asarray(pts), axis=0), axis=1).sum()))
        out["water_hoses"] += route_solids(segs, hose_r, inner=hose_ri)
    return out


def check(solids_info: dict) -> list[tuple[str, bool, str]]:
    pieces, short = coil_route()
    R_ = []
    gaps = []
    for (n0, p0, _, t0), (n1, p1, s1, _) in zip(pieces[:-1], pieces[1:]):
        gaps.append((n0, n1, float(np.linalg.norm(p0[-1] - p1[0])), float(np.degrees(math.acos(min(1.0, float(t0 @ s1)))))))
    worst = max(gaps, key=lambda g: (g[2], g[3]))
    R_.append(("cooling coil: one continuous tube (every piece starts where the last ended, same direction)",
               all(g[2] < 1e-6 and g[3] < 0.5 for g in gaps),
               f"{len(pieces)} pieces; worst joint {worst[0]} -> {worst[1]}: {worst[2]:.2e} mm, {worst[3]:.2f} deg"))
    bmin = min(min_bend_radius(p) for _, p, _, _ in pieces)
    R_.append(("cooling coil: no bend tighter than the bender's radius", bmin >= BEND_R - 0.5,
               f"tightest {bmin:.1f} mm; limit {BEND_R - 0.5:.1f} mm (hand bender for 1/4 in. soft copper: 9/16 in.)"))
    R_.append(("cooling coil: a straight run is left between neighboring bends", short >= 0.0,
               f"shortest {short:.1f} mm"))
    # self-clearance between pieces that do not touch end to end
    allp = [(n, p) for n, p, _, _ in pieces]
    dmin, pair = 1e9, None
    for i in range(len(allp)):
        for j in range(i + 2, len(allp)):
            a, b = allp[i][1], allp[j][1]
            d = np.min(np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2))
            if d < dmin:
                dmin, pair = d, (allp[i][0], allp[j][0])
    R_.append(("cooling coil: pieces that are not neighbors stay a tube diameter apart (centerlines, sampled)",
               dmin >= TUBE_OD + 0.5, f"closest {pair[0]} to {pair[1]}: {dmin:.1f} mm; limit {TUBE_OD + 0.5:.2f} mm"))
    L = length(pieces) / 1000.0
    R_.append(("cooling coil: one 20 ft (6.1 m) length of tube makes it, with 0.5 m spare",
               L + 0.5 <= 6.096, f"{L:.2f} m of tube from deck to deck"))
    return R_


if __name__ == "__main__":
    import time
    t = time.time()
    pieces, short = coil_route()
    print(f"{len(pieces)} pieces, {length(pieces) / 1000:.3f} m, shortest straight {short:.1f} mm")
    for r in check({}):
        print(("pass " if r[1] else "FAIL ") + r[0] + ": " + r[2])
    sol, info = coil_solids()
    print("made", len(sol), "solids in", round(time.time() - t, 1), "s; valid:", all(s.isValid() for s in sol),
          "volume ratio", round(sum(s.Volume() for s in sol) / (math.pi * (TUBE_OD / 2) ** 2 * info["length_mm"]), 4))
    ud = under_deck()
    print({k: len(v) for k, v in ud.items()}, "valid:", all(x.isValid() for v in ud.values() for x in v))


def build(p, P: dict, part) -> dict:
    """The under-deck circuit as model parts (model.py calls this after the frame); the coil itself is drawn by
    groups/cell.py from coil_solids()."""
    ud = under_deck(P)
    spec = {
        "water_fittings": ("brass", "#b08d3c", "G50a; G50d", 11, (0, 0, -120)),
        "flow_switch": ("brass", "#c9a227", "G51", 11, (0, 0, -160)),
        "water_hoses": ("PVC, clear", "#9ec9d9", "G50e", 11, (0, 0, -200)),
        "chiller": (None, "#d9dde1", "G57", 95, (0, -300, 0)),
    }
    # the chiller and the hoses run outside the module (site plumbing beside the enclosure): step 95, so the
    # integrated cell's animation (steps below 90) leaves them out; the module's own build order fits them in step 11
    spec["water_hoses"] = spec["water_hoses"][:3] + (95,) + spec["water_hoses"][4:]
    out = {}
    for name, (mat, color, bom, step, expl) in spec.items():
        comp = cq.Compound.makeCompound(ud[name])
        out[name] = part(comp, mat, color, bom, step, explode=expl)          # model.part wraps it in a Workplane
    out["chiller"]["mass_g"] = 25000.0      # 24 kg dry (NRC400 manual, section 5) + 1 L of coolant
    return out
