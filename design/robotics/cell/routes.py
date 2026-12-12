#!/usr/bin/env python3
"""Consumables and transfers of the robot cell, each routed physically.

The robot's transfers (coupons and carriers, grown and tested forests, the trip to the charger) are the planned
sequences S1 to S4, checked sample by sample in check.py and simulated in mujoco_sim.py. The rest are carried by a
person, with the robot parked on its charger and its arm stowed (the cell's lockout for people in the room). Those
routes are planned here on the floor plan: every collision item of the cell that stands on the floor or reaches
below 1.8 m is an obstacle (its convex footprint), the parked robot too, and a person's path from the exit door to
each destination is the shortest grid path whose clear width stays above the route's limit. The check reports the
path length and the narrowest clear width along it.

Limits:
- a person on foot: 711 mm clear (28 in., OSHA 29 CFR 1910.37(a)(3), minimum width of an exit route);
- a person with a two-cylinder hand truck: 860 mm (a 560 mm wide truck, as McMaster-Carr's cylinder hand trucks run
  about 22 in. wide, plus 150 mm each side; agent-proposed).
- fire extinguishers: every point a person can stand on is within 9.1 m walking distance of the Amerex 330 (10-B:C)
  or the Amerex 322 on the parked robot: NFPA 10 Table 6.3.1.1 puts a 10-B unit at 30 ft (9.1 m) in an ordinary
  (moderate) Class B hazard (BYU EHS classifies the room).

Units: millimeters, room frame of design/robotics.
"""
from __future__ import annotations

import heapq
import math

import numpy as np

from cell import C, P, R_, rob

RES = 20.0                         # grid cell, mm
LIMITS = {"walk": (711.0, "OSHA 29 CFR 1910.37(a)(3): exit route at least 28 in. (711 mm) wide"),
          "cart": (860.0, "two-cylinder hand truck about 560 mm wide plus 150 mm each side (agent-proposed)")}
EXT_TRAVEL = (9144.0, "NFPA 10 Table 6.3.1.1: 10-B unit, ordinary Class B hazard, 30 ft (9.1 m) travel")


def footprints(cell, z_max=1800.0, skip=("floor", "charger_keep_clear", "charging_plate", "exit_door_leaf_open")):
    """2-D convex footprints of every collision item that reaches below z_max (shapely polygons)."""
    from scipy.spatial import ConvexHull
    from shapely.geometry import MultiPoint, Polygon
    out = {}
    for n, it in cell.items.items():
        if n in skip or not it.collide:
            continue
        v = np.asarray(it.mesh.vertices)
        if len(v) == 0 or v[:, 2].min() > z_max:
            continue
        v = v[v[:, 2] <= z_max] if (v[:, 2] <= z_max).sum() >= 3 else v
        hull = None
        if len(v) >= 3:
            try:     # qhull: fast on millions of vertices (a shapely MultiPoint of them takes minutes)
                h = ConvexHull(v[:, :2])
                hull = Polygon(v[h.vertices, :2])
            except Exception:
                hull = None
        if hull is None:
            hull = MultiPoint([tuple(p) for p in v[:, :2]]).convex_hull
        if hull.area < 1.0:
            hull = hull.buffer(5.0)
        out[n] = hull
    return out


def robot_parked_footprint():
    from shapely.geometry import Polygon
    t = rob.robot_base_tf(rob.CHARGER_DOCK)
    L, Wd = P["mir_length"] / 2, P["mir_width"] / 2
    pts = [(t @ np.array([x, y, 0, 1.0]))[:2] for x, y in ((-L, -Wd), (L, -Wd), (L, Wd), (-L, Wd))]
    return Polygon(pts)


class FloorGrid:
    def __init__(self, cell, extra=None):
        from scipy import ndimage
        from shapely import contains_xy
        nx, ny = int(P["room_x"] / RES), int(P["room_y"] / RES)
        xs = (np.arange(nx) + 0.5) * RES
        ys = (np.arange(ny) + 0.5) * RES
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        occ = np.zeros((nx, ny), bool)
        self.polys = footprints(cell)
        self.polys["robot_parked"] = robot_parked_footprint()
        if extra:
            self.polys |= extra
        for n, poly in self.polys.items():
            occ |= contains_xy(poly, X, Y)
        # the walls: the room's edges are walls on all four sides (the drawn ones are west and north)
        occ[0, :] = occ[-1, :] = True
        occ[:, 0] = occ[:, -1] = True
        door0, door1 = R_["door"]
        i0, i1 = int(door0 / RES), int(door1 / RES)
        occ[i0:i1, 0] = False      # the exit door in the south wall
        self.occ = occ
        self.clear = ndimage.distance_transform_edt(~occ) * RES     # distance to the nearest obstacle, mm
        self.nx, self.ny, self.xs, self.ys = nx, ny, xs, ys

    def cell_of(self, xy):
        return (int(np.clip(xy[0] // RES, 0, self.nx - 1)), int(np.clip(xy[1] // RES, 0, self.ny - 1)))

    def path(self, a, b, half_width, reach=700.0):
        """Shortest 8-connected path over cells at least half_width from any obstacle, from the free cell nearest a
        to any free cell within `reach` of b (a person stands beside what they work on, not inside the aisle)."""
        ok = self.clear >= half_width
        s = self.nearest_ok(a, ok, reach)
        goals = self.region(b, ok, reach)
        if s is None or not goals:
            return None
        gx, gy = self.cell_of(b)
        nb = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, math.sqrt(2)), (1, -1, math.sqrt(2)),
              (-1, 1, math.sqrt(2)), (-1, -1, math.sqrt(2))]
        dist = {s: 0.0}
        prev = {}
        pq = [(0.0, 0.0, s)]
        end = None
        while pq:
            _, d, c = heapq.heappop(pq)
            if c in goals:
                end = c
                break
            if d > dist.get(c, 1e18):
                continue
            for dx, dy, w in nb:
                n = (c[0] + dx, c[1] + dy)
                if not (0 <= n[0] < self.nx and 0 <= n[1] < self.ny) or not ok[n]:
                    continue
                nd = d + w
                if nd < dist.get(n, 1e18):
                    dist[n] = nd
                    prev[n] = c
                    h = max(0.0, math.dist(n, (gx, gy)) - reach / RES)
                    heapq.heappush(pq, (nd + h, nd, n))
        if end is None:
            return None
        pts = [end]
        while pts[-1] != s:
            pts.append(prev[pts[-1]])
        pts = pts[::-1]
        xy = np.array([((i + 0.5) * RES, (j + 0.5) * RES) for i, j in pts])
        k = int(np.argmin([self.clear[p] for p in pts]))
        width = float(self.clear[pts[k]]) * 2.0
        pinch = tuple(xy[k])
        near = sorted(self.polys.items(), key=lambda kv: kv[1].distance(__import__("shapely").geometry.Point(pinch)))
        return dict(xy=xy, length_mm=float(dist[end] * RES), min_clear_width_mm=width, pinch=pinch,
                    pinch_between=[n for n, _ in near[:2]])

    def widest(self, a, b, reach=700.0, floor_half=150.0):
        """The widest route's bottleneck: the largest clear width w such that a path from a to b keeps w / 2 from
        every obstacle (maximin Dijkstra over the clearance map), and where its narrowest point is. Cells within
        `reach` of either end don't count: a person stands beside what they work on, so the standing spot is
        always close to it; the bottleneck is the aisle between."""
        ok = self.clear >= floor_half
        S, G = self.region(a, ok, reach), self.region(b, ok, reach)
        if not S or not G:
            return None
        inf = float("inf")

        def eff(c):
            return inf if (c in S or c in G) else float(self.clear[c])

        best = {c: inf for c in S}
        prev = {}
        pq = [(-inf, c) for c in S]
        heapq.heapify(pq)
        nb = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
        end = None
        while pq:
            nw, c = heapq.heappop(pq)
            w = -nw
            if c in G:
                end = c
                break
            if w < best.get(c, -1):
                continue
            for dx, dy in nb:
                n = (c[0] + dx, c[1] + dy)
                if not (0 <= n[0] < self.nx and 0 <= n[1] < self.ny) or not ok[n]:
                    continue
                wn = min(w, eff(n))
                if wn > best.get(n, -1):
                    best[n] = wn
                    prev[n] = c
                    heapq.heappush(pq, (-wn, n))
        if end is None:
            return None
        pts = [end]
        while pts[-1] in prev:
            pts.append(prev[pts[-1]])
        mid = [p for p in pts if eff(p) < inf]
        if not mid:
            return dict(width_mm=None, pinch=None, pinch_between=[], note="the two ends are within reach")
        k = int(np.argmin([self.clear[p] for p in mid]))
        pinch = ((mid[k][0] + 0.5) * RES, (mid[k][1] + 0.5) * RES)
        from shapely.geometry import Point
        near = sorted(self.polys.items(), key=lambda kv: kv[1].distance(Point(pinch)))
        return dict(width_mm=float(best[end]) * 2.0, pinch=pinch, pinch_between=[n for n, _ in near[:2]])

    def region(self, b, ok, reach):
        ci, cj = self.cell_of(b)
        r = int(reach / RES)
        out = set()
        for i in range(max(0, ci - r), min(self.nx, ci + r + 1)):
            for j in range(max(0, cj - r), min(self.ny, cj + r + 1)):
                if ok[i, j] and (i - ci) ** 2 + (j - cj) ** 2 <= r * r:
                    out.add((i, j))
        return out

    def nearest_ok(self, a, ok, reach):
        reg = self.region(a, ok, reach)
        if not reg:
            return None
        ci, cj = self.cell_of(a)
        return min(reg, key=lambda c: (c[0] - ci) ** 2 + (c[1] - cj) ** 2)

    def walking_distance(self, src_xy, half_width=250.0):
        """Walking distance (mm) from src to every free cell for a person (half_width from obstacles)."""
        ok = self.clear >= half_width
        s = self.cell_of(src_xy)
        D = np.full((self.nx, self.ny), np.inf)
        D[s] = 0.0
        pq = [(0.0, s)]
        nb = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, math.sqrt(2)), (1, -1, math.sqrt(2)),
              (-1, 1, math.sqrt(2)), (-1, -1, math.sqrt(2))]
        while pq:
            d, c = heapq.heappop(pq)
            if d > D[c]:
                continue
            for dx, dy, w in nb:
                n = (c[0] + dx, c[1] + dy)
                if 0 <= n[0] < self.nx and 0 <= n[1] < self.ny and ok[n] and d + w < D[n]:
                    D[n] = d + w
                    heapq.heappush(pq, (d + w, n))
        return D * RES, ok


# Where a person stands to do each job (agent-proposed access points, mm), with the source of the destination
DOOR_IN = ((R_["door"][0] + R_["door"][1]) / 2, 300.0)


def destinations(cell):
    if getattr(cell, "lab", None):
        import cell as CM
        return CM.LAB.destinations(cell)
    sts = cell.sts
    hot = sts["hotel"].handoff
    gro = sts["growth"].handoff
    mec = sts["mechanical"].handoff
    cab = R_["cabinet"]
    waste = R_["waste_bin"]
    return {
        "hotel": ((hot[0] + 420.0, hot[1]), "in front of the sample hotel on the west bench"),
        "cabinet": ((cab[1][0] + 380.0, (cab[0][1] + cab[1][1]) / 2), "in front of the consumables cabinet"),
        "waste": ((waste[1][0] + 380.0, (waste[0][1] + waste[1][1]) / 2), "beside the sealed CNT waste bin"),
        "growth": ((gro[0], gro[1] - 520.0), "at the growth module's front (load-lock tray, quartz parts)"),
        "atline": ((mec[0] - 450.0, mec[1] + 560.0), "at the at-line indenter's open front (tips)"),
        "gas_cabinet": ((6100.0, 4050.0), "in front of the 1179F gas cabinet doors"),
    }


ROUTES = [
    # consumable, mover, from, to, how often, notes
    ("Catalyst coupons, boxed (25 mm Si with catalyst film)", "walk", "door", "cabinet",
     "a box of coupons a week", "stored dry in the cabinet until loaded"),
    ("Coupons onto clean carriers in the hotel's fresh pockets", "walk", "cabinet", "hotel",
     "up to 24 at a time", "the person loads; S1 takes them one by one"),
    ("Tested forests out of the hotel's archive pockets", "walk", "hotel", "door",
     "when the archive fills", "lidded archive box to storage or analysis"),
    ("Spent forests, wipes and failed coupons to CNT waste", "walk", "hotel", "waste",
     "as made", "sealed bin, CNT waste rules (safety task)"),
    ("CNT waste bin out to EHS pickup", "walk", "waste", "door", "when full", "bin closed before it moves"),
    ("Quartz parts (preheater tube, viewport windows) to the growth module", "walk", "cabinet", "growth",
     "at maintenance", "growth module vented and cool; robot on its charger"),
    ("Indenter tips (punches M13, M13b, M14, M25) at the tip rack", "walk", "cabinet", "atline",
     "when a tip wears", "the person swaps the punch; robot on its charger"),
    ("Gas cylinders (H2, C2H4, Ar) on a hand truck", "cart", "door", "gas_cabinet",
     "when a cylinder empties", "cylinder caps on; robot on its charger"),
]
if __import__("cell").LAYOUT == "lab":
    ROUTES.append(("Loose CNT handling at the fume hood (forest offcuts, wipes)", "walk", "hotel", "hood",
                   "as needed", "NIOSH: handle loose nanomaterial in a hood; then to the waste bin"))


def run(cell, log=print) -> dict:
    g = FloorGrid(cell)
    dst = destinations(cell)
    pts = {"door": DOOR_IN} | {k: v[0] for k, v in dst.items()}
    rows, fails = [], []
    for what, mover, a, b, freq, note in ROUTES:
        lim, src = LIMITS[mover]
        r = g.path(pts[a], pts[b], lim / 2)
        wd = g.widest(pts[a], pts[b]) or {}
        if r is None:
            # report the widest it could be
            best = None
            for hw in np.arange(lim / 2, 100.0, -20.0):
                r2 = g.path(pts[a], pts[b], hw)
                if r2 is not None:
                    best = r2
                    break
            rows.append(dict(what=what, mover=mover, frm=a, to=b, freq=freq, note=note, ok=False, limit_mm=lim,
                             length_m=None if best is None else best["length_mm"] / 1000,
                             width_mm=wd.get("width_mm"), xy=None if best is None else best["xy"],
                             pinch=wd.get("pinch"), pinch_between=wd.get("pinch_between")))
            fails.append(what)
            continue
        rows.append(dict(what=what, mover=mover, frm=a, to=b, freq=freq, note=note, ok=True, limit_mm=lim,
                         length_m=r["length_mm"] / 1000, width_mm=wd.get("width_mm"), xy=r["xy"],
                         pinch=wd.get("pinch"), pinch_between=wd.get("pinch_between")))
    # extinguisher walking distance: the wall unit and the robot's own unit (robot parked at the charger)
    ext_xy = [(R_["ext330_at"][0], 250.0)]
    t = rob.robot_base_tf(rob.CHARGER_DOCK)
    ext_xy.append(tuple((t @ np.array([0.0, -P["mir_width"] / 2 - 260.0, 0, 1.0]))[:2]))
    Dmin = None
    for e in ext_xy:
        D, ok = g.walking_distance(e)
        Dmin = D if Dmin is None else np.minimum(Dmin, D)
    reach = Dmin[ok & np.isfinite(Dmin)]
    worst = float(reach.max()) if len(reach) else float("inf")
    wi = np.unravel_index(np.argmax(np.where(ok & np.isfinite(Dmin), Dmin, -1)), Dmin.shape)
    ext = dict(worst_mm=worst, at=(float(g.xs[wi[0]]), float(g.ys[wi[1]])), limit_mm=EXT_TRAVEL[0],
               ok=worst <= EXT_TRAVEL[0], free_cells=int(ok.sum()), unreached=int((ok & ~np.isfinite(Dmin)).sum()))
    if not ext["ok"]:
        fails.append("extinguisher travel distance")
    log(f"routes: {sum(r['ok'] for r in rows)} of {len(rows)} pass; farthest walk to an extinguisher "
        f"{worst / 1000:.1f} m (limit {EXT_TRAVEL[0] / 1000:.1f} m)")
    return dict(rows=rows, fails=fails, ext=ext, grid=g, points=pts, dest=dst)
