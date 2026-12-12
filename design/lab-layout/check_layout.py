"""Plan-view checks of the lab layout against the MiR250's published spacing, the codes and the cell's own rules.

    python design/lab-layout/check_layout.py            # check layout.DEFAULTS, write out/layout_checks.json
    python design/lab-layout/check_layout.py --search   # search for the smallest room that passes

The 3-D checks (reach, joint limits, the exact collision check of every 10 ms sample, MuJoCo, the charger dock, people
routes and planted faults) are ping A's scripts run on this layout (CNT_CELL_LAYOUT=lab); see README.md.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layout as LY  # noqa: E402
from layout import R, rect  # noqa: E402

OUT = HERE / "out"


def swept(pl):
    """Union of the base's footprints over every pose of every trip, plus each pivot's circumscribed circle."""
    polys = []
    for a, b, hub, poses in pl.trips:
        for p in poses[::2] + [poses[-1]]:
            polys.append(LY.footprint(*p))
        for c in LY.pivots(poses):
            polys.append(Point(c).buffer(math.hypot(LY.ROBOT["length"], LY.ROBOT["width"]) / 2, 48))
    for d in pl.docks.values():
        polys.append(LY.footprint(*d))
    return unary_union(polys)


def open_legs(pl):
    """Straight open-floor legs of each trip: entry -> hub -> entry."""
    legs = []
    for a, b, hub, poses in pl.trips:
        ea, eb = pl.entries[a], pl.entries[b]
        pts = [ea[:2]] + [q for q in LY.hub_points(hub) if math.dist(q, ea[:2]) > 1 and math.dist(q, eb[:2]) > 1] \
            + [eb[:2]]
        for p0, p1 in zip(pts[:-1], pts[1:]):
            if math.dist(p0, p1) > 1:
                legs.append((a, b, p0, p1))
    return legs


def check(pl, quick=False):
    res = []

    def add(rule, ok, detail, value=None, limit=None):
        res.append(dict(rule=rule, ok=bool(ok), detail=detail, value=value, limit=limit))

    room = rect(0, 0, pl.L, pl.W)
    F = pl.fixtures
    # 0. everything inside the room, nothing overlapping
    for f in F.values():
        if not room.buffer(1.0).contains(f.poly):
            add("inside the room", False, f"{f.name} sticks out of the room")
    names = list(F)
    for i, j in itertools.combinations(names, 2):
        a, b = F[i], F[j]
        if a.poly.intersection(b.poly).area > 1.0 and not (a.kind == "marker" and b.kind == "bench" and
                                                            a.station in ("hotel", "balance")):
            add("no overlaps", False, f"{i} overlaps {j}")
    # 1. pivots
    ok_trips = LY.plan_trips(pl)
    for a, b, hub, poses in pl.trips:
        for c in LY.pivots(poses):
            ok, why = LY.free_circle(pl, c, R["mir_pivot"] / 2)
            add("MiR pivot circle 1,800 mm", ok, f"{a}->{b} turn at ({c[0]:.0f}, {c[1]:.0f})" +
                ("" if ok else f": hits {why}"), limit=R["mir_pivot"])
    if not ok_trips:
        add("MiR pivot circle 1,800 mm", False, "some trip has no turn spot with a free pivot circle")
    # 2. open-floor corridor
    obs = pl.obstacles()
    for a, b, p0, p1 in open_legs(pl):
        corr = LineString([p0, p1]).buffer(R["mir_corridor"] / 2, cap_style=2)
        hits = [f.name for f in obs if f.poly.intersects(corr)]
        if not room.buffer(1.0).contains(corr):
            hits.append("wall")
        dmin = min([LineString([p0, p1]).distance(f.poly) for f in obs] + [9e9])
        add("MiR corridor 1,450 mm", not hits, f"{a}->{b} leg ({p0[0]:.0f},{p0[1]:.0f})->({p1[0]:.0f},{p1[1]:.0f})"
            + (f": {', '.join(hits)} inside" if hits else ""), value=round(2 * dmin), limit=R["mir_corridor"])
    # 3. lanes: footprint + 50 mm clear of fixed things
    for a, b, hub, poses in pl.trips:
        for nm in (a, b):
            for p in LY.lane(pl.entries[nm], pl.docks[nm]):
                fp = LY.footprint(*p, grow=R["lane_clear"])
                hits = [f.name for f in obs if f.poly.intersects(fp) and not (nm == "charger" and f.name == "charger")]
                if hits or not room.contains(fp):
                    add("lane clearance 50 mm", False, f"{nm} lane at ({p[0]:.0f},{p[1]:.0f},{p[2]:.0f}): "
                        f"{', '.join(hits) or 'wall'}")
                    break
            else:
                continue
    add("lane clearance 50 mm", True, "every lane pose checked")
    # 4. VL-marker front zones
    for n, d in pl.docks.items():
        if n == "charger":
            continue
        z = LY.marker_front_zone(d)
        own = {"hotel": ["bench_s1"], "balance": ["bench_s1"], "mechanical": ["bench_s2"],
               "growth": ["growth_enclosure"]}.get(n, [])
        hits = [f.name for f in pl.obstacles(kinds=("bench", "floor", "marker", "wall_low"))
                if f.name != "vl_" + n and f.name not in own and f.poly.intersects(z)]
        add("VL-marker zone (2,400 mm front, 150 mm sides)", not hits, f"{n}" + (f": {', '.join(hits)}" if hits
                                                                                 else ""))
        face, side = pl.faces[n]
        gap = abs(d[1] - face)
        lim = R["vl_wall_left"]
        add("VL-marker wall spacing 500 mm (left)", gap >= lim - 0.5, f"{n}: docking axis {gap:.0f} mm from the "
            f"station face", value=round(gap), limit=lim)
    # 5. MiR Charge 48V, as design/robotics/cell/dock.py checks it (ping G): MiR's free space in front of the unit's
    # face (2,800 mm, the unit's width plus 550 mm each side) and beside it (550 mm), free of anything that reaches
    # below 1,300 mm (dock_check's z_top: the docked robot's top plus 100 mm), and the marker's side-wall distances
    low = [f for f in F.values() if f.name != "charger" and f.kind in ("bench", "floor", "marker", "wall_low", "wall")
           and f.z[0] < 1300.0]
    for zn, rule in (("charger_front", "MiR Charge 48V front 2,800 mm"), ("charger_sides", "MiR Charge 48V sides 550 mm")):
        z = pl.zones[zn]
        hits = sorted(f.name for f in low if f.poly.intersection(z).area > 1.0)
        near = min(((f.poly.distance(z), f.name) for f in low if f.name not in hits), default=(9e9, ""))
        add(rule, not hits, (f"{', '.join(hits)} inside" if hits else f"free; closest {near[1]} {near[0]:.0f} mm"),
            value=round(near[0]))
    my = pl.charger["marker_y"]
    add("MiR Charge 48V marker to the walls (700 mm right, 350 mm left)",
        my >= R["charger_wall_right"] and pl.W - my >= R["charger_wall_left"],
        f"{my:.0f} mm to the south wall (its right), {pl.W - my:.0f} mm to the north wall (its left)")
    if quick and not all(r["ok"] for r in res):
        return res
    sw = swept(pl)
    # 6. REQ-704 gas keep-out
    d = sw.distance(F["gas_cabinet"].poly)
    add("REQ-704 gas cabinet keep-out 500 mm (plan view)", d >= R["keepout_gas"], f"closest base pose {d:.0f} mm",
        value=round(d), limit=R["keepout_gas"])
    # 7. hood face zone, hood to door
    if "hood_face" in pl.zones:
        dz = sw.distance(pl.zones["hood_face"].buffer(-0.01))
        inter = sw.intersection(pl.zones["hood_face"]).area
        add("hood face zone 1,000 mm free of robot motion", inter < 1.0,
            f"robot's swept area {'enters' if inter >= 1 else 'stays out of'} the zone in front of the sash "
            f"(closest {dz:.0f} mm)", value=round(dz))
        door = rect(pl.door[0], -50.0, pl.door[1], 0.0)
        dd = F["hood"].poly.distance(door)
        add("hood 10 ft from the door", dd >= R["hood_door"], f"{dd:.0f} mm", value=round(dd), limit=R["hood_door"])
    # 8. NEC panel working space
    if pl.panel:
        ws = pl.zones["panel_working_space"]
        hits = [f.name for f in pl.obstacles(kinds=("bench", "floor", "marker", "wall_low"))
                if f.name != "panel" and f.poly.intersects(ws)]
        docks_in = [n for n, dk in pl.docks.items() if LY.footprint(*dk).intersects(ws)]
        add("NEC 110.26 panel working space", not hits and not docks_in,
            "clear" if not (hits or docks_in) else ", ".join(hits + [f"robot docked at {n}" for n in docks_in]))
    # 9. gas cabinet front, door landing
    gz = pl.zones.get("gas_front")
    if gz is not None:
        hits = [f.name for f in pl.obstacles(kinds=("bench", "floor", "marker", "wall_low")) if
                f.name != "gas_cabinet" and f.poly.intersects(gz)]
        add("gas cabinet front 914 mm clear", not hits, "clear" if not hits else ", ".join(hits))
    hits = [f.name for f in pl.obstacles(kinds=("bench", "floor", "marker", "wall_low"))
            if f.poly.intersects(pl.zones["door_landing"])]
    add("door landing clear (915 x 1,000 mm)", not hits, "clear" if not hits else ", ".join(hits))
    return res


def summary(pl, res):
    fails = [r for r in res if not r["ok"]]
    return dict(L_mm=pl.L, W_mm=pl.W, area_m2=round(pl.L * pl.W / 1e6, 2), yc=pl.yc, params=pl.params,
                n_checks=len(res), n_fail=len(fails), fails=fails, checks=res,
                docks={k: [round(v, 1) for v in d] for k, d in pl.docks.items()},
                entries={k: [round(v, 1) for v in d] for k, d in pl.entries.items()},
                hubs={f"{a}->{b}": [[round(v, 1) for v in q] for q in LY.hub_points(h)] for a, b, h, _ in pl.trips})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--search", action="store_true")
    args = ap.parse_args()
    if args.search:
        return search()
    pl = LY.build()
    res = check(pl)
    s = summary(pl, res)
    OUT.mkdir(exist_ok=True)
    (OUT / "layout_checks.json").write_text(json.dumps(s, indent=1))
    for r in res:
        if not r["ok"]:
            print("FAIL", r["rule"], "-", r["detail"])
    print(f"{s['n_checks'] - s['n_fail']}/{s['n_checks']} pass; room {pl.L:.0f} x {pl.W:.0f} mm = {s['area_m2']} m2")
    return 0 if s["n_fail"] == 0 else 1


def shrink(base, dim, step=25.0, span=1500.0):
    """Shrink one side of the room from the plan's size in `step` mm until a rule fails: the last size that passes
    and the rules that fail one step below it (what sets the minimum)."""
    v, last_ok, fails = base[dim], None, []
    while v > base[dim] - span:
        pl = LY.build(dict(base, **{dim: v}))
        fails = [r for r in check(pl, quick=True) if not r["ok"]]
        if fails:
            break
        last_ok = v
        v -= step
    return dict(dim=dim, start=base[dim], min_pass=last_ok, fails_at=v,
                rules=sorted({f"{r['rule']}: {r['detail']}" for r in fails}))


def search():
    """What sets the room's size: shrink W, then L, for the lab plan (benches and hood) and for the tidy-room option
    (no hood on the robot's side of the room). Writes out/layout_search.json."""
    out = {}
    for variant, extra in (("lab", {}), ("tidy_room_no_hood", {"hood": False})):
        base = dict(LY.DEFAULTS, **extra)
        out[variant] = [shrink(base, "W"), shrink(base, "L")]
        for r in out[variant]:
            print(f"{variant}: {r['dim']} {r['start']:.0f} -> passes down to {r['min_pass']}; at {r['fails_at']:.0f}:")
            for x in r["rules"]:
                print("   ", x)
    OUT.mkdir(exist_ok=True)
    (OUT / "layout_search.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
